#!/usr/bin/env python3
"""Transplant tracks/vias of given nets from a donor board into the current
board, keeping only items that clear ALL current other-net copper under the
board rules (copper >= 0.2, hole >= 0.25, edge >= 0.5). Items are tested
sequentially; accepted items become obstacles for later candidates.
Usage: transplant2.py <current.kicad_pcb> <donor.kicad_pcb> <NET,NET,...> <xmin>
Only donor items touching x < xmin are considered."""
import sys, os
import pcbnew
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "pylib"))
from shapely.geometry import Polygon, Point, LineString

MM = 1e6
def mm(v): return v / MM
cur_path, don_path, nets_csv, xmin = sys.argv[1], sys.argv[2], sys.argv[3], float(sys.argv[4])
NETS = set(nets_csv.split(","))
CU = [pcbnew.F_Cu, pcbnew.In1_Cu, pcbnew.In2_Cu, pcbnew.B_Cu]

cur = pcbnew.LoadBoard(cur_path)
don = pcbnew.LoadBoard(don_path)

def pad_geom(p):
    bb = p.GetBoundingBox()
    return Polygon([(mm(bb.GetLeft()), mm(bb.GetTop())), (mm(bb.GetRight()), mm(bb.GetTop())),
                    (mm(bb.GetRight()), mm(bb.GetBottom())), (mm(bb.GetLeft()), mm(bb.GetBottom()))])

# outline polygon (same chaining as stitch2)
def board_outline(b):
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
    start = segs[0][0]; pts = [start]; prev, c = None, start
    for _ in range(len(segs) + 2):
        cands = [q for q in adj[(round(c[0], 4), round(c[1], 4))]
                 if prev is None or (round(q[0], 4), round(q[1], 4)) != (round(prev[0], 4), round(prev[1], 4))]
        if not cands: break
        nb = cands[0]
        if (round(nb[0], 4), round(nb[1], 4)) == (round(start[0], 4), round(start[1], 4)): break
        pts.append(nb); prev, c = c, nb
    return Polygon(pts)

outline = board_outline(cur)

# obstacles from current board: (net, layers, geom)
obs = []
for fp in cur.GetFootprints():
    for p in fp.Pads():
        n = str(p.GetNetname()) if p.GetNet() else ""
        ls = {l for l in CU if p.GetLayerSet().Contains(l)}
        obs.append((n, ls, pad_geom(p)))
for t in cur.GetTracks():
    n = str(t.GetNetname())
    if isinstance(t, pcbnew.PCB_VIA):
        obs.append((n, set(CU), Point(mm(t.GetPosition().x), mm(t.GetPosition().y)).buffer(0.3)))
    else:
        g = LineString([(mm(t.GetStart().x), mm(t.GetStart().y)), (mm(t.GetEnd().x), mm(t.GetEnd().y))]).buffer(mm(t.GetWidth()) / 2)
        obs.append((n, {t.GetLayer()}, g))

def track_ok(net, layer, a, b, w):
    g = LineString([a, b]).buffer(w / 2)
    if outline.boundary.distance(g) < 0.5 - 1e-9: return False
    for n2, ls, g2 in obs:
        if n2 == net or layer not in ls: continue
        if g.distance(g2) < 0.2 - 1e-9: return False
    return True

def via_ok(net, at):
    g = Point(at).buffer(0.3); drill = Point(at).buffer(0.15)
    if outline.boundary.distance(g) < 0.5 - 1e-9: return False
    for n2, ls, g2 in obs:
        if n2 == net: continue
        if g.distance(g2) < 0.2 - 1e-9: return False
        if drill.distance(g2) < 0.25 - 1e-9: return False
    return True

kept, dropped = 0, 0
for t in list(don.GetTracks()):
    n = str(t.GetNetname())
    if n not in NETS: continue
    if isinstance(t, pcbnew.PCB_VIA):
        at = (mm(t.GetPosition().x), mm(t.GetPosition().y))
        if at[0] >= xmin + 0.3: continue
        if via_ok(n, at):
            v = pcbnew.PCB_VIA(cur)
            v.SetPosition(pcbnew.VECTOR2I(int(round(at[0] * MM)), int(round(at[1] * MM))))
            v.SetNet(cur.GetNetInfo().GetNetItem(n)); v.SetWidth(int(round(0.6 * MM))); v.SetDrill(int(round(0.3 * MM)))
            cur.Add(v); obs.append((n, set(CU), Point(at).buffer(0.3))); kept += 1
        else: dropped += 1
    else:
        a = (mm(t.GetStart().x), mm(t.GetStart().y)); b = (mm(t.GetEnd().x), mm(t.GetEnd().y))
        if min(a[0], b[0]) >= xmin: continue
        w = mm(t.GetWidth())
        if track_ok(n, t.GetLayer(), a, b, w):
            nt = pcbnew.PCB_TRACK(cur)
            nt.SetStart(pcbnew.VECTOR2I(int(round(a[0] * MM)), int(round(a[1] * MM))))
            nt.SetEnd(pcbnew.VECTOR2I(int(round(b[0] * MM)), int(round(b[1] * MM))))
            nt.SetLayer(t.GetLayer()); nt.SetWidth(t.GetWidth()); nt.SetNet(cur.GetNetInfo().GetNetItem(n))
            cur.Add(nt)
            obs.append((n, {t.GetLayer()}, LineString([a, b]).buffer(w / 2))); kept += 1
        else: dropped += 1
print(f"kept {kept}, dropped {dropped}")
pcbnew.SaveBoard(cur_path, cur)
