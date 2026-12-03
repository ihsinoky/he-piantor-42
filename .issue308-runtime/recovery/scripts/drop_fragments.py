#!/usr/bin/env python3
"""Delete padless, non-largest track/via clusters of NET (transplant debris).
Usage: drop_fragments.py <board> <NET>"""
import sys, os
import pcbnew
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "pylib"))
from shapely.geometry import Polygon, Point, LineString

MM = 1e6
def mm(v): return v / MM
board_path, NET = sys.argv[1], sys.argv[2]
CU = [pcbnew.F_Cu, pcbnew.In1_Cu, pcbnew.In2_Cu, pcbnew.B_Cu]
b = pcbnew.LoadBoard(board_path)

items = []  # (geom, layers, obj or None, padlabel or None)
for fp in b.GetFootprints():
    for p in fp.Pads():
        n = str(p.GetNetname()) if p.GetNet() else ""
        if n != NET: continue
        bb = p.GetBoundingBox()
        g = Polygon([(mm(bb.GetLeft()), mm(bb.GetTop())), (mm(bb.GetRight()), mm(bb.GetTop())),
                     (mm(bb.GetRight()), mm(bb.GetBottom())), (mm(bb.GetLeft()), mm(bb.GetBottom()))])
        items.append((g, {l for l in CU if p.GetLayerSet().Contains(l)}, None, f"{fp.GetReference()}.{p.GetNumber()}"))
for t in b.GetTracks():
    if str(t.GetNetname()) != NET: continue
    if isinstance(t, pcbnew.PCB_VIA):
        items.append((Point(mm(t.GetPosition().x), mm(t.GetPosition().y)).buffer(0.3), set(CU), t, None))
    else:
        g = LineString([(mm(t.GetStart().x), mm(t.GetStart().y)), (mm(t.GetEnd().x), mm(t.GetEnd().y))]).buffer(mm(t.GetWidth()) / 2)
        items.append((g, {t.GetLayer()}, t, None))
parent = list(range(len(items)))
def find(i):
    while parent[i] != i: parent[i] = parent[parent[i]]; i = parent[i]
    return i
for i in range(len(items)):
    for j in range(i + 1, len(items)):
        if items[i][1] & items[j][1] and items[i][0].distance(items[j][0]) < 0.01:
            pi, pj = find(i), find(j)
            if pi != pj: parent[pi] = pj
groups = {}
for i in range(len(items)): groups.setdefault(find(i), []).append(i)
clusters = []
for idxs in groups.values():
    pads = [items[i][3] for i in idxs if items[i][3]]
    objs = [items[i][2] for i in idxs if items[i][2] is not None]
    area = sum(items[i][0].area for i in idxs)
    clusters.append((pads, objs, area))
clusters.sort(key=lambda c: c[2], reverse=True)
print(f"{NET}: {len(clusters)} clusters")
for k, (pads, objs, area) in enumerate(clusters):
    print(f"  cluster{k}: pads={pads} objs={len(objs)} area={area:.2f}")
    if k > 0 and not pads:
        for o in objs: b.Remove(o)
        print(f"    -> deleted {len(objs)} objects")
pcbnew.SaveBoard(board_path, b)
