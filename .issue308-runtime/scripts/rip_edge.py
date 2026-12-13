#!/usr/bin/env python3
"""Rip any track/via whose copper edge comes within EDGE_CLR of the board
outline (post-outline-change cleanup; the router re-routes affected nets).
Usage: rip_edge.py <board.kicad_pcb> <outline poly key in study_polygons.json | -> [edge_clr=0.3]
With poly key '-', the outline is chained from the board's own Edge.Cuts."""
import sys, os, json, math, hashlib
import pcbnew
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "pylib"))
from shapely.geometry import Polygon, Point, LineString

MM = 1e6
def mm(v): return v / MM

board_path = sys.argv[1]
poly_key = sys.argv[2]
EDGE_CLR = float(sys.argv[3]) if len(sys.argv) > 3 else 0.3
RT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

if poly_key != "-":
    polys = json.load(open(os.path.join(RT, "study_polygons.json")))
    poly = Polygon([tuple(p) for p in polys[poly_key]])
else:
    segs = []
    b0 = pcbnew.LoadBoard(board_path)
    for dr in b0.GetDrawings():
        if dr.GetLayer() == pcbnew.Edge_Cuts and dr.GetShape() == pcbnew.SHAPE_T_SEGMENT:
            segs.append(((mm(dr.GetStart().x), mm(dr.GetStart().y)), (mm(dr.GetEnd().x), mm(dr.GetEnd().y))))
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
    poly = Polygon(pts)

b = pcbnew.LoadBoard(board_path)
pro_path = board_path.replace(".kicad_pcb", ".kicad_pro")
pro_before = hashlib.sha256(open(pro_path, "rb").read()).hexdigest() if os.path.exists(pro_path) else None
boundary = poly.boundary
ripped = {}
for t in list(b.GetTracks()):
    net = str(t.GetNetname())
    if isinstance(t, pcbnew.PCB_VIA):
        p = Point(mm(t.GetPosition().x), mm(t.GetPosition().y))
        d = boundary.distance(p) - mm(t.GetWidth(pcbnew.F_Cu)) / 2
    else:
        ls = LineString([(mm(t.GetStart().x), mm(t.GetStart().y)), (mm(t.GetEnd().x), mm(t.GetEnd().y))])
        d = boundary.distance(ls) - mm(t.GetWidth()) / 2
    if d < EDGE_CLR + 0.02:
        ripped[net] = ripped.get(net, 0) + 1
        b.Remove(t)
print("edge-ripped:", dict(sorted(ripped.items())))
pcbnew.SaveBoard(board_path, b)
if pro_before:
    print("kicad_pro changed:", hashlib.sha256(open(pro_path, "rb").read()).hexdigest() != pro_before)
print("saved", board_path)
