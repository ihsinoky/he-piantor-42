#!/usr/bin/env python3
"""Per net: cluster list with pads, and for the two largest clusters the
nearest-point pair between them. Usage: gap_report.py <board> NET [NET...]"""
import sys, os
import pcbnew
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "pylib"))
from shapely.geometry import Polygon, Point, LineString
from shapely.ops import unary_union, nearest_points

MM = 1e6
def mm(v): return v / MM
b = pcbnew.LoadBoard(sys.argv[1])
CU = [pcbnew.F_Cu, pcbnew.In1_Cu, pcbnew.In2_Cu, pcbnew.B_Cu]
for NET in sys.argv[2:]:
    items = []
    for fp in b.GetFootprints():
        for p in fp.Pads():
            if (str(p.GetNetname()) if p.GetNet() else "") != NET: continue
            bb = p.GetBoundingBox()
            g = Polygon([(mm(bb.GetLeft()), mm(bb.GetTop())), (mm(bb.GetRight()), mm(bb.GetTop())),
                         (mm(bb.GetRight()), mm(bb.GetBottom())), (mm(bb.GetLeft()), mm(bb.GetBottom()))])
            items.append((g, {l for l in CU if p.GetLayerSet().Contains(l)}, f"PAD {fp.GetReference()}.{p.GetNumber()} @({mm(p.GetPosition().x):.2f},{mm(p.GetPosition().y):.2f})"))
    for t in b.GetTracks():
        if str(t.GetNetname()) != NET: continue
        if isinstance(t, pcbnew.PCB_VIA):
            items.append((Point(mm(t.GetPosition().x), mm(t.GetPosition().y)).buffer(0.3), set(CU), f"VIA @({mm(t.GetPosition().x):.2f},{mm(t.GetPosition().y):.2f})"))
        else:
            g = LineString([(mm(t.GetStart().x), mm(t.GetStart().y)), (mm(t.GetEnd().x), mm(t.GetEnd().y))]).buffer(mm(t.GetWidth()) / 2)
            items.append((g, {t.GetLayer()}, f"TRK {b.GetLayerName(t.GetLayer())} ({mm(t.GetStart().x):.2f},{mm(t.GetStart().y):.2f})->({mm(t.GetEnd().x):.2f},{mm(t.GetEnd().y):.2f})"))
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
    gs = sorted(groups.values(), key=lambda idxs: sum(items[i][0].area for i in idxs), reverse=True)
    print(f"== {NET}: {len(gs)} clusters")
    unions = []
    for k, idxs in enumerate(gs):
        pads = [items[i][2] for i in idxs if items[i][2].startswith("PAD")]
        unions.append(unary_union([items[i][0] for i in idxs]))
        print(f"  C{k} ({len(idxs)} items): {pads}")
    for k in range(1, len(gs)):
        n0, n1 = nearest_points(unions[0], unions[k])
        print(f"  gap C0<->C{k}: ({n0.x:.2f},{n0.y:.2f}) <-> ({n1.x:.2f},{n1.y:.2f}) d={unions[0].distance(unions[k]):.2f}")
