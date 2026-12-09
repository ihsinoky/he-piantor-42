"""Case redesign (overlap-solder board set, D-069) — extract board
geometry of record into asm-frame inputs (inputs.json).

Sources (read-only; the Main file is checked out in this
worktree from branch interface-overlap-solder tip 8e5cabf65,
the Wing files are byte-identical on both branches):
- Main:  hardware/kicad/qualification/issue-292-wmain/wmain.kicad_pcb
- WingR: hardware/kicad/qualification/issue-299-wwing/17R/wwing-17r.kicad_pcb
- WingL: hardware/kicad/qualification/issue-299-wwing/17L/wwing-17l.kicad_pcb
- .issue308-runtime/redesign/iface/design.json (interface design v2:
  JINT pad centres on Main and on each Wing, in board frames).

Transforms:
- Main: asm = board + (-100, -70)  (unchanged anchor of record).
- Wings: proper rigid transform fitted (Kabsch) on the 14 JINT pad
  pairs: Wing pad centre (Wing board frame) -> Main pad centre
  (asm frame). The Stage-1 report verified pad coincidence
  <= 0.00009 mm at this pose, so the fit residual must be ~0;
  it is reported in checks. Cross-checks: Wing north tips
  (-54.24 R / -54.72 L, REPORT-interface-overlap SS7) and the
  Wing x bay-rect coverage (R 447 / L 394 mm2, same source).

Decagon follow-up (D-070): Main is now the symmetric decagon
(board sha256 e7e9865b...) with its EAST JINT row translated by
t = (+2.313, -0.450) (asm frame; the same vector in board frame,
the Main anchor being a pure translation). Wing R's assembly
pose shifts by the same t (variant V1 — the Wing board files
are unchanged), so the Kabsch target for side R is
design centre_main + t and the Main pad-parse validation expects
the same offset on side R. Wing L is untouched.

Key centres: the 21 U_H* (TMAG) footprint origins per Wing,
cross-checked against the wa3 study keys (old pose) + the
design.json shifts, and against MH_n_1/MH_n_2 midpoints.

Run with system python3 (stdlib only).
"""
import hashlib, json, math, os, re

# D-070 variant V1: Wing R pose shift / Main east-row translation.
WING_R_V1_SHIFT = (2.313, -0.450)

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
# Bake-off 3: board inputs are read from fixed git refs, checked out
# (git show) into BOARD_DIR — interface-overlap-solder 0f3d69f45 for
# Main/Wing, power-board-row-redesign e834bde68 for pwr-row.
BOARD_DIR = os.environ.get("BOARD_DIR", f"{REPO}/.bakeoff3-runtime/boards")
MAIN_PCB = f"{BOARD_DIR}/main/wmain.kicad_pcb"
WR_PCB = f"{BOARD_DIR}/17R/wwing-17r.kicad_pcb"
WL_PCB = f"{BOARD_DIR}/17L/wwing-17l.kicad_pcb"
DESIGN = f"{REPO}/.issue308-runtime/redesign/iface/design.json"
WA3 = os.path.expanduser(
    "~/workspace/projects/he-piantor-wingangle/.issue296-runtime/wa3_results.json")
OUT = os.path.join(HERE, "inputs.json")

# ------------------------------------------------------------ s-expr
def tokenize(txt):
    txt = re.sub(r";[^\n]*", "", txt)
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
    steps = max(4, int(abs(total) / 3))
    return [(cx + r * math.cos(math.radians(a0 + total * i / steps)),
             cy + r * math.sin(math.radians(a0 + total * i / steps)))
            for i in range(steps + 1)]

def outline_from_pcb(root):
    segs = []
    for kind in ("gr_line", "gr_arc", "gr_rect", "gr_circle", "gr_poly",
                 "gr_curve"):
        for g in children(root, kind):
            if get_layer(g) != "Edge.Cuts":
                continue
            if kind == "gr_line":
                st = children(g, "start")[0]; en = children(g, "end")[0]
                segs.append([(float(st[1]), float(st[2])),
                             (float(en[1]), float(en[2]))])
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
            elif kind == "gr_curve":
                # cubic Bezier (v6 Main outline blends; bake-off 3 fix:
                # the earlier parser dropped these segments silently)
                q = [(float(p[1]), float(p[2]))
                     for p in children(children(g, "pts")[0], "xy")]
                segs.append([tuple((1-t)**3*q[0][i] + 3*(1-t)**2*t*q[1][i]
                                   + 3*(1-t)*t*t*q[2][i] + t**3*q[3][i]
                                   for i in (0, 1))
                             for t in [k / 40 for k in range(41)]])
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
    return loops[0], [area(l) for l in loops]

def footprints(root):
    """ref -> {at, layer, fp, pads: {num: board-frame centre}}.
    Pad centres use the KiCad convention bx = fx + dx*cos + dy*sin,
    by = fy - dx*sin + dy*cos (file y-down, angle CCW on screen);
    validated against design.json below."""
    out = {}
    for fp in children(root, "footprint"):
        ref = get_prop(fp, "Reference")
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
        out[ref] = {"at": at, "layer": layer,
                    "fp": unq(fp[1]) if len(fp) > 1 else "", "pads": pads}
    return out

def lost_refs(path):
    """Footprints whose Reference property the stdlib s-expr walk
    loses (huge descr strings): recover (ref, at, layer, fp) from the
    raw text blocks."""
    import re as _re
    txt = open(path).read()
    out = {}
    for blk in txt.split("\n\t(footprint ")[1:]:
        m = _re.search(r'\(property "Reference" "([^"]+)"', blk)
        a = _re.search(r'\n\t\t\(at ([\-\d\.]+) ([\-\d\.]+)(?: ([\-\d\.]+))?\)', blk)
        l = _re.search(r'\n\t\t\(layer "([^"]+)"\)', blk)
        nm = blk.split('"')[1]
        if m and a:
            out[m.group(1)] = {"at": [float(a.group(1)), float(a.group(2)),
                                      float(a.group(3) or 0)],
                               "layer": l.group(1) if l else "F.Cu", "fp": nm}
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

def main():
    design = json.load(open(DESIGN))
    data = {"sources": {"main_pcb": MAIN_PCB, "wing_r_pcb": WR_PCB,
                        "wing_l_pcb": WL_PCB, "design_json": DESIGN},
            "checks": {}}
    chk = data["checks"]

    # ---------------- Main
    root = parse(tokenize(open(MAIN_PCB).read()))
    loop, _ = outline_from_pcb(root)
    fps_m = footprints(root)
    def tmain(p):
        return (p[0] - 100.0, p[1] - 70.0)
    main_asm = [tmain(p) for p in loop]
    data["main_outline"] = [[round(x, 3), round(y, 3)] for x, y in main_asm]
    chk["main_outline_area"] = abs(poly_area(main_asm))
    mp = {}
    for ref, info in fps_m.items():
        a = info["at"]
        mp[ref] = {"board": a, "asm": [round(a[0] - 100.0, 3),
                                       round(a[1] - 70.0, 3)],
                   "layer": info["layer"], "fp": info["fp"]}
    for ref, info in lost_refs(MAIN_PCB).items():
        if ref not in mp:
            a = info["at"]
            mp[ref] = {"board": a, "asm": [round(a[0] - 100.0, 3),
                                           round(a[1] - 70.0, 3)],
                       "layer": info["layer"], "fp": info["fp"]}
    data["main_fp"] = mp
    # U1 (ISP1807-LR): its Reference property node is lost by the
    # stdlib s-expr parse (huge descr string in that footprint);
    # recover it by footprint name — position verified against the
    # Stage-1 record (U1 final (75.750, 124.850) board).
    if "U1" not in mp:
        for fp in children(root, "footprint"):
            if len(fp) > 1 and "ISP1807" in unq(fp[1]):
                a = get_at(fp)
                mp["U1"] = {"board": a,
                            "asm": [round(a[0] - 100.0, 3),
                                    round(a[1] - 70.0, 3)],
                            "layer": get_layer(fp), "fp": unq(fp[1])}
                chk["u1_recovered_by_name"] = mp["U1"]["asm"]
    # validate pad-parse convention on Main JINT pads vs design.json
    # (side R expects the D-070 east-row translation on top)
    errs = []
    for side, ref in (("R", "JINT_R"), ("L", "JINT_L")):
        pads = fps_m[ref]["pads"]
        sh = WING_R_V1_SHIFT if side == "R" else (0.0, 0.0)
        for p in design["sides"][side]["pads"]:
            got = pads[str(p["k"] + 1)]
            errs.append(math.hypot(got[0] - (p["centre_main"][0] + sh[0]),
                                   got[1] - (p["centre_main"][1] + sh[1])))
    chk["main_jint_pad_parse_max_err_mm"] = max(errs)
    chk["main_pcb_sha256"] = hashlib.sha256(
        open(MAIN_PCB, "rb").read()).hexdigest()
    chk["wing_r_v1_shift"] = list(WING_R_V1_SHIFT)
    def pad_asm(side, p):
        q = tmain(p["centre_main"])
        if side == "R":
            q = (q[0] + WING_R_V1_SHIFT[0], q[1] + WING_R_V1_SHIFT[1])
        return q
    data["jint_main_pads"] = {
        side: {str(p["k"] + 1): [round(v, 3) for v in pad_asm(side, p)]
               for p in design["sides"][side]["pads"]}
        for side in ("R", "L")}

    # ---------------- Wings: Kabsch on JINT pad pairs
    wa3 = json.load(open(WA3)) if os.path.exists(WA3) else None
    for side, pcb, mside in (("r", WR_PCB, "R"), ("l", WL_PCB, "L")):
        root_w = parse(tokenize(open(pcb).read()))
        loop_w, _ = outline_from_pcb(root_w)
        fps_w = footprints(root_w)
        # validate Wing pad parse vs design.json centre_wing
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
            # D-070 V1: Wing R's pose shifts by t with the Main
            # east row, so the fit targets move by the same t.
            dst = [(q[0] + WING_R_V1_SHIFT[0], q[1] + WING_R_V1_SHIFT[1])
                   for q in dst]
        T = kabsch(src, dst)
        resid = max(math.hypot(*(lambda q: (q[0] - d[0], q[1] - d[1]))(apply_T(T, s)), )
                    if False else
                    math.hypot(apply_T(T, s)[0] - d[0], apply_T(T, s)[1] - d[1])
                    for s, d in zip(src, dst))
        chk[f"wing_{side}_kabsch_theta_deg"] = round(math.degrees(T[0]), 4)
        chk[f"wing_{side}_kabsch_resid_max_mm"] = resid
        chk[f"wing_{side}_transform"] = [round(math.degrees(T[0]), 4),
                                         round(T[1], 3), round(T[2], 3)]
        was = [apply_T(T, p) for p in loop_w]
        data[f"wing_{side}_outline"] = [[round(x, 3), round(y, 3)] for x, y in was]
        chk[f"wing_{side}_area"] = abs(poly_area(was))
        chk[f"wing_{side}_north_tip_y"] = min(p[1] for p in was)
        chk[f"wing_{side}_bbox"] = [round(min(p[0] for p in was), 2),
                                    round(min(p[1] for p in was), 2),
                                    round(max(p[0] for p in was), 2),
                                    round(max(p[1] for p in was), 2)]
        wf = {}
        for ref, info in fps_w.items():
            a = info["at"]
            wf[ref] = {"board": a,
                       "asm": [round(v, 3) for v in apply_T(T, (a[0], a[1]))],
                       "layer": info["layer"], "fp": info["fp"]}
        data[f"wing_{side}_fp"] = wf
        # JINT pad field polygon (asm): pad centres + pad rect corners
        centres = [apply_T(T, tuple(p["centre_wing"]))
                   for p in design["sides"][mside]["pads"]]
        data[f"jint_wing_pads_{side}"] = [[round(x, 3), round(y, 3)]
                                          for x, y in centres]
        # key centres: U_H* origins; MH midpoints as alternative
        keys = []
        for ref, info in fps_w.items():
            if re.fullmatch(r"U_H[ABC]\d+", ref or ""):
                keys.append(apply_T(T, (info["at"][0], info["at"][1])))
        keys.sort(key=lambda p: (round(p[1]), p[0]))
        data[f"keys_{side}"] = [[round(x, 3), round(y, 3)] for x, y in keys]
        chk[f"keys_{side}_count"] = len(keys)
        nn = []
        for i, p in enumerate(keys):
            ds = [math.hypot(p[0] - q[0], p[1] - q[1])
                  for j, q in enumerate(keys) if j != i]
            nn.append(min(ds))
        chk[f"keys_{side}_nn_minmax"] = [round(min(nn), 3), round(max(nn), 3)]
        if wa3 is not None:
            shift = design["shift_r"] if side == "r" else design["shift_l"]
            ref = [[p[0] + shift[0], p[1] + shift[1]]
                   for p in wa3["keys_new_r"]]
            if side == "l":
                ref = [[-p[0], p[1]] for p in ref]
            dev = []
            for p in keys:
                dev.append(min(math.hypot(p[0] - q[0], p[1] - q[1])
                               for q in ref))
            chk[f"keys_{side}_vs_wa3shift_max_mm"] = max(dev)

    # board-union bbox + bay coverage (REPORT-interface-overlap SS7 rect)
    from shapely.geometry import Polygon, box as sbox
    MR = Polygon(data["main_outline"]); WRp = Polygon(data["wing_r_outline"])
    WLp = Polygon(data["wing_l_outline"])
    uni = MR.union(WRp).union(WLp)
    chk["board_union_bbox"] = [round(v, 2) for v in uni.bounds]
    chk["board_union_span"] = [round(uni.bounds[2] - uni.bounds[0], 2),
                               round(uni.bounds[3] - uni.bounds[1], 2)]
    bayrect = sbox(-24.25, -64.37, 24.25, -8.37)
    chk["wing_r_bay_coverage_mm2"] = round(WRp.intersection(bayrect).area, 1)
    chk["wing_l_bay_coverage_mm2"] = round(WLp.intersection(bayrect).area, 1)
    chk["main_wing_dist_r"] = round(MR.distance(WRp), 3)
    chk["main_wing_dist_l"] = round(MR.distance(WLp), 3)
    chk["wing_wing_dist"] = round(WRp.distance(WLp), 3)
    chk["main_north_y"] = round(min(p[1] for p in data["main_outline"]), 3)
    chk["main_south_y"] = round(max(p[1] for p in data["main_outline"]), 3)

    # ---------------- power board (row board, asm = local + (-88, -62.2))
    PW_PCB = f"{BOARD_DIR}/pwr/pwr-row.kicad_pcb"
    root_p = parse(tokenize(open(PW_PCB).read()))
    loop_p, _ = outline_from_pcb(root_p)
    fps_p = footprints(root_p)
    tp = lambda p: (p[0] - 88.0, p[1] - 62.2)
    # local frame: board origin at the file's outline min corner?
    lx0 = min(p[0] for p in loop_p); ly0 = min(p[1] for p in loop_p)
    chk["pwr_outline_min_file"] = [lx0, ly0]
    PO = (lx0, ly0)
    tp = lambda p: (p[0] - PO[0] - 88.0, p[1] - PO[1] - 62.2)
    data["pwr_outline"] = [[round(v, 3) for v in tp(p)] for p in loop_p]
    for ref, info in lost_refs(PW_PCB).items():
        if ref not in fps_p:
            fps_p[ref] = {"at": info["at"], "layer": info["layer"],
                          "fp": info["fp"]}
    data["pwr_fp"] = {r: {"asm": [round(v, 3) for v in tp(i["at"][:2])],
                          "rot": i["at"][2] if len(i["at"]) > 2 else 0.0,
                          "layer": i["layer"], "fp": i["fp"]}
                      for r, i in fps_p.items()}
    chk["pwr_pcb_sha256"] = hashlib.sha256(open(PW_PCB, "rb").read()).hexdigest()
    chk["pwr_area"] = abs(poly_area(data["pwr_outline"]))
    chk["pwr_bbox"] = [round(min(p[0] for p in data["pwr_outline"]), 3),
                       round(min(p[1] for p in data["pwr_outline"]), 3),
                       round(max(p[0] for p in data["pwr_outline"]), 3),
                       round(max(p[1] for p in data["pwr_outline"]), 3)]
    data["led_centres"] = {"DLED_L": [-8.0, 13.0], "DLED": [0.0, 13.0],
                           "DLED_R": [8.0, 13.0]}
    json.dump(data, open(OUT, "w"), indent=1)
    print(json.dumps(chk, indent=1))
    print("main fp of interest:",
          {k: mp[k]["asm"] for k in ("H1", "H2", "H3", "J4", "SW1", "U1",
                                     "JINT_R", "JINT_L") if k in mp})

if __name__ == "__main__":
    main()
