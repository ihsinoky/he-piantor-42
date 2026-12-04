#!/usr/bin/env python3
"""Hand-placed tracks/vias with exact clearance validation (shapely).
Usage: stitch.py <board.kicad_pcb> <plan.json> [--dry]
plan: {"ops": [{"net": N, "type": "track", "layer": "B.Cu", "a": [x,y], "b": [x,y], "width": 0.1},
               {"net": N, "type": "via", "at": [x,y]}]}
Rules checked per op against all OTHER-net copper (incl. ops added earlier
in the same plan): track/via copper clearance >= 0.2; via drill to other
copper >= 0.25; copper edge clearance to outline >= 0.5; rule areas
(no_tracks / no_vias) not intersected. Atomic: writes only if all clean."""
import sys, os, json, math, hashlib
import pcbnew
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "pylib"))
from shapely.geometry import Polygon, Point, LineString

MM = 1e6
def mm(v): return v / MM

board_path, plan_path = sys.argv[1], sys.argv[2]
dry = "--dry" in sys.argv
plan = json.load(open(plan_path))
b = pcbnew.LoadBoard(board_path)
pro_path = board_path.replace(".kicad_pcb", ".kicad_pro")
pro_before = hashlib.sha256(open(pro_path, "rb").read()).hexdigest() if os.path.exists(pro_path) else None
LAY = {"F.Cu": pcbnew.F_Cu, "B.Cu": pcbnew.B_Cu, "In1.Cu": pcbnew.In1_Cu, "In2.Cu": pcbnew.In2_Cu}
CU = [pcbnew.F_Cu, pcbnew.In1_Cu, pcbnew.In2_Cu, pcbnew.B_Cu]

# outline polygon (chain segments; arcs densified by midpoint)
segs = []
for dr in b.GetDrawings():
    if dr.GetLayer() == pcbnew.Edge_Cuts:
        if dr.GetShape() == pcbnew.SHAPE_T_SEGMENT:
            segs.append(((mm(dr.GetStart().x), mm(dr.GetStart().y)), (mm(dr.GetEnd().x), mm(dr.GetEnd().y))))
        elif dr.GetShape() == pcbnew.SHAPE_T_ARC:
            segs.append(((mm(dr.GetStart().x), mm(dr.GetStart().y)), (mm(dr.GetArcMid().x), mm(dr.GetArcMid().y))))
            segs.append(((mm(dr.GetArcMid().x), mm(dr.GetArcMid().y)), (mm(dr.GetEnd().x), mm(dr.GetEnd().y))))
from collections import defaultdict
adj = defaultdict(list)
for a, bb in segs:
    adj[(round(a[0], 4), round(a[1], 4))].append(bb)
    adj[(round(bb[0], 4), round(bb[1], 4))].append(a)
start = segs[0][0]; pts = [start]; prev, cur = None, start
for _ in range(len(segs) + 2):
    cands = [p for p in adj[(round(cur[0], 4), round(cur[1], 4))]
             if prev is None or (round(p[0], 4), round(p[1], 4)) != (round(prev[0], 4), round(prev[1], 4))]
    if not cands: break
    nb = cands[0]
    if (round(nb[0], 4), round(nb[1], 4)) == (round(start[0], 4), round(start[1], 4)): break
    pts.append(nb); prev, cur = cur, nb
outline = Polygon(pts)

rule_track, rule_via = [], []
for z in b.Zones():
    if z.GetIsRuleArea():
        ls = set(z.GetLayerSet().Seq())
        o = z.Outline()
        for i in range(o.OutlineCount()):
            ch = o.Outline(i)
            pp = [(mm(ch.CPoint(j).x), mm(ch.CPoint(j).y)) for j in range(ch.PointCount())]
            if len(pp) >= 3:
                if z.GetDoNotAllowTracks(): rule_track.append((Polygon(pp), ls))
                if z.GetDoNotAllowVias(): rule_via.append((Polygon(pp), ls))

# copper items: (net, layers, geom, label)
items = []
for f in b.GetFootprints():
    for p in f.Pads():
        net = str(p.GetNetname())
        if not net: continue
        ls = {l for l in CU if p.GetLayerSet().Contains(l)}
        bb = p.GetBoundingBox()
        g = Polygon([(mm(bb.GetLeft()), mm(bb.GetTop())), (mm(bb.GetRight()), mm(bb.GetTop())),
                     (mm(bb.GetRight()), mm(bb.GetBottom())), (mm(bb.GetLeft()), mm(bb.GetBottom()))])
        items.append((net, ls, g, f"{f.GetReference()}.{p.GetNumber()}"))
def add_track_item(net, layer, a, bb, w, label):
    g = LineString([a, bb]).buffer(w / 2, cap_style=1)
    items.append((net, {layer}, g, label))
for t in b.GetTracks():
    net = str(t.GetNetname())
    if isinstance(t, pcbnew.PCB_VIA):
        g = Point(mm(t.GetPosition().x), mm(t.GetPosition().y)).buffer(0.3)
        items.append((net, set(CU), g, f"via@({mm(t.GetPosition().x):.2f},{mm(t.GetPosition().y):.2f})"))
    else:
        add_track_item(net, t.GetLayer(), (mm(t.GetStart().x), mm(t.GetStart().y)),
                       (mm(t.GetEnd().x), mm(t.GetEnd().y)), mm(t.GetWidth()), "track")

violations = []
def check_track(net, layer, a, bb, w):
    g = LineString([a, bb]).buffer(w / 2, cap_style=1)
    for n2, ls, g2, lab in items:
        if n2 == net or layer not in ls: continue
        d = g.distance(g2)
        if d < 0.2 - 1e-9:
            violations.append(f"track {net} {a}->{bb}: clearance {d:.3f} < 0.2 vs {lab} [{n2}]")
    if outline.boundary.distance(g) < 0.5 - 1e-9:
        violations.append(f"track {net} {a}->{bb}: edge clearance {outline.boundary.distance(g):.3f} < 0.5")
    for pg, ls in rule_track:
        if layer in ls and g.intersects(pg):
            violations.append(f"track {net} {a}->{bb}: enters rule area")
def check_via(net, at):
    g = Point(at).buffer(0.3)
    drill = Point(at).buffer(0.15)
    for n2, ls, g2, lab in items:
        if n2 == net: continue
        d = g.distance(g2)
        if d < 0.2 - 1e-9:
            violations.append(f"via {net} @{at}: copper clearance {d:.3f} < 0.2 vs {lab} [{n2}]")
        dh = drill.distance(g2)
        if dh < 0.25 - 1e-9:
            violations.append(f"via {net} @{at}: hole clearance {dh:.3f} < 0.25 vs {lab} [{n2}]")
    if outline.boundary.distance(g) < 0.5 - 1e-9:
        violations.append(f"via {net} @{at}: edge clearance < 0.5")
    for pg, ls in rule_via:
        if g.intersects(pg):
            violations.append(f"via {net} @{at}: inside rule area (no vias)")

new_items = []
for op in plan["ops"]:
    net = op["net"]
    if op["type"] == "track":
        layer = LAY[op["layer"]]
        check_track(net, layer, tuple(op["a"]), tuple(op["b"]), op.get("width", 0.1))
        new_items.append(("track", op))
    else:
        check_via(net, tuple(op["at"]))
        new_items.append(("via", op))
    # register for subsequent ops' checks
    if op["type"] == "track":
        add_track_item(net, LAY[op["layer"]], tuple(op["a"]), tuple(op["b"]), op.get("width", 0.1), "new-track")
    else:
        items.append((net, set(CU), Point(op["at"]).buffer(0.3), "new-via"))

if violations:
    print("VIOLATIONS:")
    for v in violations: print("  !!", v)
    sys.exit(1)
print("all ops clean")
if dry:
    print("dry run — not written")
    sys.exit(0)
for kind, op in new_items:
    ni = b.GetNetInfo().GetNetItem(op["net"])
    if kind == "track":
        t = pcbnew.PCB_TRACK(b)
        t.SetStart(pcbnew.VECTOR2I(int(round(op["a"][0] * MM)), int(round(op["a"][1] * MM))))
        t.SetEnd(pcbnew.VECTOR2I(int(round(op["b"][0] * MM)), int(round(op["b"][1] * MM))))
        t.SetWidth(int(round(op.get("width", 0.1) * MM)))
        t.SetLayer(LAY[op["layer"]])
        t.SetNet(ni)
        b.Add(t)
    else:
        via = pcbnew.PCB_VIA(b)
        via.SetPosition(pcbnew.VECTOR2I(int(round(op["at"][0] * MM)), int(round(op["at"][1] * MM))))
        via.SetWidth(int(round(0.6 * MM)))
        via.SetDrill(int(round(0.3 * MM)))
        via.SetNet(ni)
        b.Add(via)
pcbnew.SaveBoard(board_path, b)
if pro_before:
    print("kicad_pro changed:", hashlib.sha256(open(pro_path, "rb").read()).hexdigest() != pro_before)
print(f"wrote {len(new_items)} ops to {board_path}")
