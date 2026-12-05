#!/usr/bin/env python3
"""Overlap-solder study: extract measured data from the three board files.
Read-only. Outputs extract.json next to this script.
Run: system python3 with PYTHONPATH=<kicad dist-packages>:<pylibs>, LD_LIBRARY_PATH set.
"""
import json, math, os, re, sys
import pcbnew

HERE = os.path.dirname(os.path.abspath(__file__))
MAIN = os.path.expanduser("~/workspace/projects/he-piantor-interfacedesign/hardware/kicad/qualification/issue-292-wmain/wmain.kicad_pcb")
WR = os.path.expanduser("~/workspace/projects/he-piantor-interfacedesign/hardware/kicad/qualification/issue-299-wwing/17R/wwing-17r.kicad_pcb")
WL = os.path.expanduser("~/workspace/projects/he-piantor-interfacedesign/hardware/kicad/qualification/issue-299-wwing/17L/wwing-17l.kicad_pcb")

# ---------------- s-expr outline (same algorithm as case extract_boards.py)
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
            node = []; stack[-1].append(node); stack.append(node)
        elif t == ")":
            stack.pop()
        else:
            stack[-1].append(t)
    return stack[0][0]

def unq(s):
    return s[1:-1] if isinstance(s, str) and s.startswith('"') else s

def children(node, head):
    return [c for c in node if isinstance(c, list) and c and c[0] == head]

def get_layer(node):
    for c in children(node, "layer"):
        return unq(c[1])
    return None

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
    for kind in ("gr_line", "gr_arc", "gr_rect", "gr_circle", "gr_poly"):
        for g in children(root, kind):
            if get_layer(g) != "Edge.Cuts":
                continue
            if kind == "gr_line":
                st = children(g, "start")[0]; en = children(g, "end")[0]
                segs.append([(float(st[1]), float(st[2])), (float(en[1]), float(en[2]))])
            elif kind == "gr_arc":
                st = children(g, "start")[0]; md = children(g, "mid")[0]; en = children(g, "end")[0]
                p0 = (float(st[1]), float(st[2])); pm = (float(md[1]), float(md[2])); p1 = (float(en[1]), float(en[2]))
                ax, ay = p0; bx, by = pm; cx, cy = p1
                d = 2 * (ax * (by - cy) + bx * (cy - ay) + cx * (ay - by))
                if abs(d) < 1e-12:
                    segs.append([p0, pm, p1]); continue
                ux = ((ax**2 + ay**2) * (by - cy) + (bx**2 + by**2) * (cy - ay) + (cx**2 + cy**2) * (ay - by)) / d
                uy = ((ax**2 + ay**2) * (cx - bx) + (bx**2 + by**2) * (ax - cx) + (cx**2 + cy**2) * (bx - ax)) / d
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
        return abs(sum(loop[i][0] * loop[(i + 1) % len(loop)][1] - loop[(i + 1) % len(loop)][0] * loop[i][1]
                       for i in range(len(loop)))) / 2
    loops.sort(key=area, reverse=True)
    return loops[0], [round(area(l), 2) for l in loops]

def stackup_thickness(path):
    txt = open(path).read()
    m = re.search(r"\(stackup(.*?)\n  \)", txt, re.S)
    if not m:
        return None, []
    block = m.group(1)
    layers = []
    total = 0.0
    for lm in re.finditer(r'\(layer\s+"([^"]+)"(.*?)(?=\(layer\s+"|\Z)', block, re.S):
        name, body = lm.group(1), lm.group(2)
        tm = re.search(r"\(thickness\s+([0-9.]+)\)", body)
        t = float(tm.group(1)) if tm else None
        layers.append((name, t))
        if t:
            total += t
    return round(total, 4), layers

# ---------------- pcbnew extraction
def mm(v):
    return pcbnew.ToMM(v)

def extract(path):
    board = pcbnew.LoadBoard(path)
    root = parse(tokenize(open(path).read()))
    loop, areas = outline_from_pcb(root)
    thick, stack = stackup_thickness(path)
    fps = []
    for fp in board.GetFootprints():
        bb = fp.GetBoundingBox()
        pads = []
        for pad in fp.Pads():
            pads.append({
                "num": pad.GetNumber(),
                "net": pad.GetNetname(),
                "pos": [round(mm(pad.GetPosition().x), 3), round(mm(pad.GetPosition().y), 3)],
                "size": [round(mm(pad.GetSize().x), 3), round(mm(pad.GetSize().y), 3)],
                "F": bool(pad.IsOnLayer(pcbnew.F_Cu)),
                "B": bool(pad.IsOnLayer(pcbnew.B_Cu)),
                "type": "smd" if pad.GetAttribute() == pcbnew.PAD_ATTRIB_SMD else "tht/other",
            })
        fps.append({
            "ref": fp.GetReference(),
            "value": fp.GetValue(),
            "fp": str(fp.GetFPID().GetLibItemName()) if fp.GetFPID() else "",
            "pos": [round(mm(fp.GetPosition().x), 3), round(mm(fp.GetPosition().y), 3)],
            "rot": round(fp.GetOrientationDegrees(), 2),
            "flipped": bool(fp.IsFlipped()),
            "layer": "B" if fp.IsFlipped() else "F",
            "bbox": [round(mm(bb.GetLeft()), 3), round(mm(bb.GetTop()), 3),
                     round(mm(bb.GetRight()), 3), round(mm(bb.GetBottom()), 3)],
            "pads": pads,
        })
    zones = []
    for z in board.Zones():
        bb = z.GetBoundingBox()
        zones.append({"net": z.GetNetname(), "layer": board.GetLayerName(z.GetLayer()),
                      "bbox": [round(mm(bb.GetLeft()), 3), round(mm(bb.GetTop()), 3),
                               round(mm(bb.GetRight()), 3), round(mm(bb.GetBottom()), 3)]})
    tracks = []
    for t in board.GetTracks():
        if t.GetClass() == "PCB_VIA":
            tracks.append({"via": True, "net": t.GetNetname(),
                           "pos": [round(mm(t.GetPosition().x), 3), round(mm(t.GetPosition().y), 3)],
                           "d": round(mm(t.GetWidth(pcbnew.F_Cu)), 3)})
        else:
            tracks.append({"via": False, "net": t.GetNetname(), "layer": board.GetLayerName(t.GetLayer()),
                           "a": [round(mm(t.GetStart().x), 3), round(mm(t.GetStart().y), 3)],
                           "b": [round(mm(t.GetEnd().x), 3), round(mm(t.GetEnd().y), 3)],
                           "w": round(mm(t.GetWidth()), 3)})
    return {"path": path, "outline": [[round(x, 3), round(y, 3)] for x, y in loop],
            "outline_areas": areas, "thickness_mm": thick, "stackup": stack,
            "footprints": fps, "zones": zones, "tracks": tracks}

out = {"main": extract(MAIN), "wing_r": extract(WR), "wing_l": extract(WL)}
with open(os.path.join(HERE, "extract3.json"), "w") as f:
    json.dump(out, f)
for k, v in out.items():
    print(k, "outline pts", len(v["outline"]), "area", v["outline_areas"][:2],
          "thickness", v["thickness_mm"], "fps", len(v["footprints"]), "tracks", len(v["tracks"]))
