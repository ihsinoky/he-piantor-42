"""Case redesign (bake-off round 3, v6 outline + north battery row, D-071/D-072)
— extract fixed board geometry of record into asm-frame inputs (inputs.json).

Sources (Main from worktree, others read-only via `git show`; ZERO board files modified in the worktree):
- Main (D-079 worktree):  hardware/kicad/qualification/issue-292-wmain/wmain.kicad_pcb
  (v6 outline + D-072 circuit correction + JINT via relocation)
- WingR (17800248c): hardware/kicad/qualification/issue-299-wwing/17R/wwing-17r.kicad_pcb
  (Carbon F-05 wiring complete)
- WingL (17800248c): hardware/kicad/qualification/issue-299-wwing/17L/wwing-17l.kicad_pcb
  (Carbon F-05 wiring complete)
- Interface (0f3d69f45): .issue308-runtime/redesign/iface/design.json
- Power board (17800248c): hardware/kicad/qualification/issue-303-pwr/pwr-row.kicad_pcb
  (176.0 x 15.4 x 0.8 mm north-row board, D-073 Candidate 1 contact fix)

Parser fixes vs prior case lineage:
- Removed naive `;`-stripping outside quote context (which corrupted footprints
  whose `descr` strings contain semicolons, previously dropping U1/JBATT/DLEDs/J1).
- Added exact cubic Bezier (`gr_curve`) sampling for Main's v6 Hermite-blend
  Edge.Cuts outline.

Transforms:
- Main:        asm = board + (-100.0, -70.0)
- Wings:       proper rigid Kabsch fit on the 14 JINT pad pairs (with D-070
               V1 east-row shift (+2.313, -0.450) on Wing R)
- Power board: asm = local + (-88.0, -62.2)

Run with cad-venv python (or system python3 with shapely).
"""
import hashlib, json, math, os, re, subprocess

BOARD_REF = "17800248c"
INTERFACE_REF = "0f3d69f45"


MAIN_PATH = "hardware/kicad/qualification/issue-292-wmain/wmain.kicad_pcb"
WR_PATH = "hardware/kicad/qualification/issue-299-wwing/17R/wwing-17r.kicad_pcb"
WL_PATH = "hardware/kicad/qualification/issue-299-wwing/17L/wwing-17l.kicad_pcb"
DESIGN_PATH = ".issue308-runtime/redesign/iface/design.json"
PWR_PATH = "hardware/kicad/qualification/issue-303-pwr/pwr-row.kicad_pcb"

WING_R_V1_SHIFT = (2.313, -0.450)
PWR_ASM_OFFSET = (-88.0, -62.2)

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = os.path.join(HERE, "inputs.json")


def git_show_bytes(ref, path):
    return subprocess.check_output(
        ["git", "-C", REPO, "show", f"{ref}:{path}"]
    )


# ------------------------------------------------------------ s-expr
def tokenize(txt):
    toks, i, n = [], 0, len(txt)
    while i < n:
        c = txt[i]
        if c in " \t\r\n":
            i += 1
        elif c in "()":
            toks.append(c); i += 1
        elif c == '"':
            j = i + 1
            while j < n and txt[j] != '"':
                j += 2 if txt[j] == "\\" else 1
            toks.append(txt[i:j + 1]); i = j + 1
        else:
            j = i
            while j < n and txt[j] not in " \t\r\n()":
                j += 1
            toks.append(txt[i:j]); i = j
    return toks


def parse(toks):
    stack = [[]]
    for t in toks:
        if t == "(":
            node = []
            stack[-1].append(node); stack.append(node)
        elif t == ")":
            stack.pop()
        else:
            stack[-1].append(t)
    return stack[0][0]


def unq(s):
    return s[1:-1] if isinstance(s, str) and s.startswith('"') else s


def children(node, head):
    return [c for c in node if isinstance(c, list) and c and c[0] == head]


def get_at(node):
    for c in children(node, "at"):
        return [float(v) for v in c[1:]]
    return None


def get_layer(node):
    for c in children(node, "layer"):
        return unq(c[1])
    return None


def get_prop(node, name):
    for c in children(node, "property"):
        if unq(c[1]) == name:
            return unq(c[2])
    return None


# ------------------------------------------------------------ geometry
def arc_pts(cx, cy, r, a0, a1, mid=None):
    import cmath
    if mid is not None:
        pm = complex(mid[0] - cx, mid[1] - cy)
        am = math.degrees(cmath.phase(pm))
        def sweep(a_from, a_to, ccw):
            return (a_to - a_from) % 360 if ccw else (a_from - a_to) % 360
        d_ccw = sweep(a0, a1, True); d_cw = sweep(a0, a1, False)
        dm_ccw = sweep(a0, am, True)
        ccw = dm_ccw <= d_ccw + 1e-9
        total = d_ccw if ccw else -d_cw
    else:
        total = (a1 - a0) % 360
        if total > 180:
            total -= 360
    steps = max(8, int(abs(total) / 2.0))
    return [(cx + r * math.cos(math.radians(a0 + total * i / steps)),
             cy + r * math.sin(math.radians(a0 + total * i / steps)))
            for i in range(steps + 1)]


def cubic_bezier(p0, p1, p2, p3, steps=40):
    out = []
    for i in range(steps + 1):
        t = i / steps
        mt = 1.0 - t
        x = mt**3 * p0[0] + 3 * mt**2 * t * p1[0] + 3 * mt * t**2 * p2[0] + t**3 * p3[0]
        y = mt**3 * p0[1] + 3 * mt**2 * t * p1[1] + 3 * mt * t**2 * p2[1] + t**3 * p3[1]
        out.append((x, y))
    return out


def loops_from_pcb(root):
    segs = []
    for kind in ("gr_line", "gr_arc", "gr_curve", "gr_rect", "gr_circle", "gr_poly"):
        for g in children(root, kind):
            if get_layer(g) != "Edge.Cuts":
                continue
            if kind == "gr_line":
                st = children(g, "start")[0]; en = children(g, "end")[0]
                segs.append([(float(st[1]), float(st[2])),
                             (float(en[1]), float(en[2]))])
            elif kind == "gr_curve":
                pts = children(g, "pts")[0]
                xy = [(float(p[1]), float(p[2])) for p in children(pts, "xy")]
                segs.append(cubic_bezier(*xy, steps=40) if len(xy) == 4 else xy)
            elif kind == "gr_arc":
                st = children(g, "start")[0]; md = children(g, "mid")[0]
                en = children(g, "end")[0]
                p0 = (float(st[1]), float(st[2])); pm = (float(md[1]), float(md[2]))
                p1 = (float(en[1]), float(en[2]))
                ax, ay = p0; bx, by = pm; cx, cy = p1
                d = 2 * (ax * (by - cy) + bx * (cy - ay) + cx * (ay - by))
                if abs(d) < 1e-12:
                    segs.append([p0, pm, p1]); continue
                ux = ((ax**2 + ay**2) * (by - cy) + (bx**2 + by**2) * (cy - ay)
                      + (cx**2 + cy**2) * (ay - by)) / d
                uy = ((ax**2 + ay**2) * (cx - bx) + (bx**2 + by**2) * (ax - cx)
                      + (cx**2 + cy**2) * (bx - ax)) / d
                r = math.hypot(ax - ux, ay - uy)
                a0 = math.degrees(math.atan2(ay - uy, ax - ux))
                a1 = math.degrees(math.atan2(cy - uy, cx - ux))
                segs.append(arc_pts(ux, uy, r, a0, a1, mid=pm))
            elif kind == "gr_rect":
                st = children(g, "start")[0]; en = children(g, "end")[0]
                x0, y0 = float(st[1]), float(st[2]); x1, y1 = float(en[1]), float(en[2])
                segs.append([(x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0)])
            elif kind == "gr_circle":
                ce = children(g, "center")[0]; en = children(g, "end")[0]
                cx, cy = float(ce[1]), float(ce[2])
                r = math.hypot(float(en[1]) - cx, float(en[2]) - cy)
                segs.append(arc_pts(cx, cy, r, 0, 360))
            elif kind == "gr_poly":
                pts = children(g, "pts")[0]
                ring = [(float(p[1]), float(p[2])) for p in children(pts, "xy")]
                segs.append(ring)

    def key(p):
        return (round(p[0], 3), round(p[1], 3))

    loops = []
    pool = [list(s) for s in segs]
    while pool:
        loop = pool.pop(0)
        changed = True
        while changed:
            changed = False
            for s in list(pool):
                if key(s[0]) == key(loop[-1]):
                    loop += s[1:]; pool.remove(s); changed = True
                elif key(s[-1]) == key(loop[-1]):
                    loop += s[::-1][1:]; pool.remove(s); changed = True
                elif key(s[-1]) == key(loop[0]):
                    loop = s[:-1] + loop; pool.remove(s); changed = True
                elif key(s[0]) == key(loop[0]):
                    loop = s[::-1][:-1] + loop; pool.remove(s); changed = True
        loops.append(loop)

    def area(loop):
        return abs(sum(loop[i][0] * loop[(i + 1) % len(loop)][1]
                       - loop[(i + 1) % len(loop)][0] * loop[i][1]
                       for i in range(len(loop)))) / 2

    loops.sort(key=area, reverse=True)
    return loops, [area(l) for l in loops]


def footprints(root):
    out = {}
    for fp in children(root, "footprint"):
        ref = get_prop(fp, "Reference")
        fpname = unq(fp[1]) if len(fp) > 1 else ""
        if ref is None:
            continue
        at = get_at(fp)
        layer = get_layer(fp)
        fx, fy = at[0], at[1]
        rot = math.radians(at[2]) if len(at) > 2 else 0.0
        c, s = math.cos(rot), math.sin(rot)
        pads = {}
        for pad in children(fp, "pad"):
            num = unq(pad[1])
            pa = get_at(pad)
            if pa is None:
                continue
            dx, dy = pa[0], pa[1]
            pads[num] = (fx + dx * c + dy * s, fy - dx * s + dy * c)
        out[ref] = {"at": at, "layer": layer, "fp": fpname, "pads": pads}
    return out


def kabsch(src, dst):
    n = len(src)
    cs = (sum(p[0] for p in src) / n, sum(p[1] for p in src) / n)
    cd = (sum(p[0] for p in dst) / n, sum(p[1] for p in dst) / n)
    sxx = sxy = syx = syy = 0.0
    for (x, y), (u, v) in zip(src, dst):
        x -= cs[0]; y -= cs[1]; u -= cd[0]; v -= cd[1]
        sxx += x * u; sxy += x * v; syx += y * u; syy += y * v
    theta = math.atan2(sxy - syx, sxx + syy)
    c, s = math.cos(theta), math.sin(theta)
    tx = cd[0] - (c * cs[0] - s * cs[1])
    ty = cd[1] - (s * cs[0] + c * cs[1])
    return (theta, tx, ty)


def apply_T(T, p):
    th, tx, ty = T
    c, s = math.cos(th), math.sin(th)
    return (c * p[0] - s * p[1] + tx, s * p[0] + c * p[1] + ty)


def poly_area(pts):
    return sum(pts[i][0] * pts[(i + 1) % len(pts)][1]
               - pts[(i + 1) % len(pts)][0] * pts[i][1]
               for i in range(len(pts))) / 2


def depanel_main(loops):
    """Clip the two M1 bridges at the nominal west edges, retaining F-10."""
    from shapely.geometry import Polygon, LineString, Point
    outside, slot, channel = loops
    a, b, c = (82.882, 74.734), (77.874, 100.5), (63.5, 118.)
    assert Polygon(outside, [slot, channel]).is_valid
    assert min(x for x, y in slot) > 100 and b in channel
    # Use the actual CNC land edge and the continuation below the south web.
    north = LineString([a, b])
    south = LineString([b, c])
    assert any(LineString([p, q]).length > 19 and
               all(north.distance(Point(t)) < 1e-6 for t in (p, q))
               for p, q in zip(channel, channel[1:]))
    ring = outside[:-1]
    if ring[(ring.index(a) + 1) % len(ring)][0] > a[0]:
        ring.reverse()
    ring = ring[ring.index(a):] + ring[:ring.index(a)]
    i = ring.index(c)
    assert south.distance(Point(ring[i-1])) < 1e-6
    assert all(x < a[0] and y < c[1] for x, y in ring[1:i])
    main = [a, b] + ring[i:] + [a]
    # Keep the historical start vertex so exported profiles compare directly.
    j = min(range(len(main)-1), key=lambda i: math.dist(main[i], (127.359449, 124.658233)))
    main = main[j:-1] + main[:j+1]
    assert Polygon(main, [slot]).is_valid
    # Burr envelope includes the end margins out to the router tangencies.
    burrs = []
    for edge, start, end in [(north, 0, 6.67), (south, .53, 11.65)]:
        p, q = [complex(*edge.interpolate(d).coords[0]) for d in (start, end)]
        delta = .30j * (q-p) / abs(q-p)
        burrs.append([[z.real-100, z.imag-70] for z in (p, q, q+delta, p+delta)])
    return [main, slot], burrs


def main():
    with open(os.path.join(REPO, MAIN_PATH), "rb") as source:
        main_bytes = source.read()
    wr_bytes = git_show_bytes(BOARD_REF, WR_PATH)
    wl_bytes = git_show_bytes(BOARD_REF, WL_PATH)
    design_bytes = git_show_bytes(INTERFACE_REF, DESIGN_PATH)
    pwr_bytes = git_show_bytes(BOARD_REF, PWR_PATH)

    design = json.loads(design_bytes.decode("utf-8"))
    data = {
        "sources": {
            "main_pcb": f"worktree:{MAIN_PATH}",
            "wing_r_pcb": f"{BOARD_REF}:{WR_PATH}",
            "wing_l_pcb": f"{BOARD_REF}:{WL_PATH}",
            "design_json": f"{INTERFACE_REF}:{DESIGN_PATH}",
            "pwr_pcb": f"{BOARD_REF}:{PWR_PATH}",
        },
        "sha256": {
            "main_pcb": hashlib.sha256(main_bytes).hexdigest(),
            "wing_r_pcb": hashlib.sha256(wr_bytes).hexdigest(),
            "wing_l_pcb": hashlib.sha256(wl_bytes).hexdigest(),
            "design_json": hashlib.sha256(design_bytes).hexdigest(),
            "pwr_pcb": hashlib.sha256(pwr_bytes).hexdigest(),
        },
        "checks": {},
    }
    chk = data["checks"]

    # ---------------- Main
    root_m = parse(tokenize(main_bytes.decode("utf-8")))
    m_loops, _ = loops_from_pcb(root_m)
    fps_m = footprints(root_m)

    if "JIDC" in fps_m:
        m_loops, data["main_burrs"] = depanel_main(m_loops)
        for ref in ("JIDC", "MBN", "MBS"):
            del fps_m[ref]

    def tmain(p):
        return (p[0] - 100.0, p[1] - 70.0)

    main_asm = [tmain(p) for p in m_loops[0]]
    assert len(m_loops) == 2, "Expected outside and F-10 router loop"
    data["main_slot"] = [tmain(p) for p in m_loops[1]]
    data["main_outline"] = [[round(x, 3), round(y, 3)] for x, y in main_asm]
    chk["main_outline_area"] = round(abs(poly_area(main_asm)), 3)
    mp = {}
    for ref, info in fps_m.items():
        a = info["at"]
        mp[ref] = {
            "board": a,
            "asm": [round(a[0] - 100.0, 3), round(a[1] - 70.0, 3)],
            "layer": info["layer"],
            "fp": info["fp"],
        }
    data["main_fp"] = mp
    errs = []
    for side, ref in (("R", "JINT_R"), ("L", "JINT_L")):
        pads = fps_m[ref]["pads"]
        sh = WING_R_V1_SHIFT if side == "R" else (0.0, 0.0)
        for p in design["sides"][side]["pads"]:
            got = pads[str(p["k"] + 1)]
            errs.append(math.hypot(got[0] - (p["centre_main"][0] + sh[0]),
                                   got[1] - (p["centre_main"][1] + sh[1])))
    chk["main_jint_pad_parse_max_err_mm"] = max(errs)
    chk["main_pcb_sha256"] = data["sha256"]["main_pcb"]
    chk["wing_r_v1_shift"] = list(WING_R_V1_SHIFT)

    def pad_asm(side, p):
        q = tmain(p["centre_main"])
        if side == "R":
            q = (q[0] + WING_R_V1_SHIFT[0], q[1] + WING_R_V1_SHIFT[1])
        return q

    data["jint_main_pads"] = {
        side: {str(p["k"] + 1): [round(v, 3) for v in pad_asm(side, p)]
               for p in design["sides"][side]["pads"]}
        for side in ("R", "L")
    }

    # ---------------- Wings
    for side, raw_b, mside in (("r", wr_bytes, "R"), ("l", wl_bytes, "L")):
        root_w = parse(tokenize(raw_b.decode("utf-8")))
        w_loops, _ = loops_from_pcb(root_w)
        fps_w = footprints(root_w)
        werrs = []
        jpads = fps_w["JINT"]["pads"]
        for p in design["sides"][mside]["pads"]:
            got = jpads[str(p["k"] + 1)]
            werrs.append(math.hypot(got[0] - p["centre_wing"][0],
                                    got[1] - p["centre_wing"][1]))
        chk[f"wing_{side}_jint_pad_parse_max_err_mm"] = max(werrs)
        src = [tuple(p["centre_wing"]) for p in design["sides"][mside]["pads"]]
        dst = [tuple(tmain(p["centre_main"])) for p in design["sides"][mside]["pads"]]
        if mside == "R":
            dst = [(q[0] + WING_R_V1_SHIFT[0], q[1] + WING_R_V1_SHIFT[1])
                   for q in dst]
        T = kabsch(src, dst)
        resid = max(math.hypot(apply_T(T, s)[0] - d[0], apply_T(T, s)[1] - d[1])
                    for s, d in zip(src, dst))
        chk[f"wing_{side}_kabsch_theta_deg"] = round(math.degrees(T[0]), 4)
        chk[f"wing_{side}_kabsch_resid_max_mm"] = resid
        chk[f"wing_{side}_transform"] = [round(math.degrees(T[0]), 4),
                                         round(T[1], 3), round(T[2], 3)]
        was = [apply_T(T, p) for p in w_loops[0]]
        data[f"wing_{side}_outline"] = [[round(x, 3), round(y, 3)] for x, y in was]
        chk[f"wing_{side}_area"] = round(abs(poly_area(was)), 3)
        chk[f"wing_{side}_north_tip_y"] = round(min(p[1] for p in was), 3)
        chk[f"wing_{side}_bbox"] = [round(min(p[0] for p in was), 3),
                                    round(min(p[1] for p in was), 3),
                                    round(max(p[0] for p in was), 3),
                                    round(max(p[1] for p in was), 3)]
        wf = {}
        for ref, info in fps_w.items():
            a = info["at"]
            wf[ref] = {
                "board": a,
                "asm": [round(v, 3) for v in apply_T(T, (a[0], a[1]))],
                "layer": info["layer"],
                "fp": info["fp"],
            }
        data[f"wing_{side}_fp"] = wf
        centres = [apply_T(T, tuple(p["centre_wing"]))
                   for p in design["sides"][mside]["pads"]]
        data[f"jint_wing_pads_{side}"] = [[round(x, 3), round(y, 3)]
                                          for x, y in centres]
        keys = []
        for ref, info in fps_w.items():
            if re.fullmatch(r"U_H[ABC]\d+", ref or ""):
                keys.append(apply_T(T, (info["at"][0], info["at"][1])))
        keys.sort(key=lambda p: (round(p[1]), p[0]))
        data[f"keys_{side}"] = [[round(x, 3), round(y, 3)] for x, y in keys]
        chk[f"keys_{side}_count"] = len(keys)

    # ---------------- Power board (north-row board, 17800248c)
    root_p = parse(tokenize(pwr_bytes.decode("utf-8")))
    p_loops, _ = loops_from_pcb(root_p)
    fps_p = footprints(root_p)

    def tpwr(p):
        return (p[0] + PWR_ASM_OFFSET[0], p[1] + PWR_ASM_OFFSET[1])

    pwr_asm = [tpwr(p) for p in p_loops[0]]
    data["pwr_outline"] = [[round(x, 3), round(y, 3)] for x, y in pwr_asm]
    slots_asm = []
    for sl in p_loops[1:]:
        sa = [tpwr(p) for p in sl]
        slots_asm.append([[round(x, 3), round(y, 3)] for x, y in sa])
    slots_asm.sort(key=lambda pts: min(p[0] for p in pts))
    data["pwr_slots"] = slots_asm
    pp = {}
    for ref, info in fps_p.items():
        a = info["at"]
        pp[ref] = {
            "board": a,
            "asm": [round(a[0] + PWR_ASM_OFFSET[0], 3),
                    round(a[1] + PWR_ASM_OFFSET[1], 3)],
            "layer": info["layer"],
            "fp": info["fp"],
        }
    data["pwr_fp"] = pp
    chk["pwr_outline_area"] = round(abs(poly_area(pwr_asm)), 3)
    chk["pwr_slot_count"] = len(slots_asm)

    # Board union & cross-checks
    from shapely.geometry import Polygon
    MR = Polygon(data["main_outline"]).buffer(0)
    WRp = Polygon(data["wing_r_outline"]).buffer(0)
    WLp = Polygon(data["wing_l_outline"]).buffer(0)
    PRp = Polygon(data["pwr_outline"]).buffer(0)
    uni = MR.union(WRp).union(WLp).union(PRp)
    chk["board_union_bbox"] = [round(v, 3) for v in uni.bounds]
    chk["board_union_span"] = [round(uni.bounds[2] - uni.bounds[0], 3),
                               round(uni.bounds[3] - uni.bounds[1], 3)]
    chk["main_wing_dist_r"] = round(MR.distance(WRp), 3)
    chk["main_wing_dist_l"] = round(MR.distance(WLp), 3)
    chk["wing_wing_dist"] = round(WRp.distance(WLp), 3)
    chk["pwr_wing_r_plan_ov_mm2"] = round(PRp.intersection(WRp).area, 4)
    chk["pwr_wing_l_plan_ov_mm2"] = round(PRp.intersection(WLp).area, 4)
    chk["main_north_y"] = round(MR.bounds[1], 3)
    chk["main_south_y"] = round(MR.bounds[3], 3)

    j1_a = pp["J1"]["asm"]
    jb_a = mp["JBATT"]["asm"]
    chk["j1_to_jbatt_straight_mm"] = round(math.hypot(j1_a[0] - jb_a[0], j1_a[1] - jb_a[1]), 3)

    # LED centres directly from extracted Main footprints (D-072 symmetric positions)
    data["led_centres"] = {
        k: mp[k]["asm"] for k in ("DLED_L", "DLED", "DLED_R")
    }
    json.dump(data, open(OUT, "w"), indent=1)
    print(json.dumps(chk, indent=1))
    print("main fp of interest:",
          {k: mp[k]["asm"] for k in ("H1", "H2", "H3", "SW1", "JBATT", "J4",
                                     "JPAD", "JSWD", "U1", "L1", "DLED_L",
                                     "DLED", "DLED_R") if k in mp})
    print("pwr fp of interest:",
          {k: pp[k]["asm"] for k in ("J1", "J2", "F1", "BT1",
                                     "BT3", "TP1", "TP2") if k in pp})


if __name__ == "__main__":
    main()
