#!/usr/bin/env python3
"""Pad-level connectivity census: per net, union-find over pads, tracks,
vias and zone fills (as saved). Reports nets with >1 cluster and the pads
in each non-main cluster (residual islands).
Usage: verify_conn.py <board.kicad_pcb> [--nets A,B,C] [--quiet]"""
import sys, os
import pcbnew
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "pylib"))
from shapely.geometry import Polygon, Point, LineString

MM = 1e6
def mm(v): return v / MM

path = sys.argv[1]
only = None
if "--nets" in sys.argv:
    only = set(sys.argv[sys.argv.index("--nets") + 1].split(","))
quiet = "--quiet" in sys.argv

b = pcbnew.LoadBoard(path)
CU = [pcbnew.F_Cu, pcbnew.In1_Cu, pcbnew.In2_Cu, pcbnew.B_Cu]

items = []  # (net, layers:set, geom, label)
for f in b.GetFootprints():
    for p in f.Pads():
        net = str(p.GetNetname())
        if not net: continue
        ls = {l for l in CU if p.GetLayerSet().Contains(l)}
        if not ls: continue
        bb = p.GetBoundingBox()
        g = Polygon([(mm(bb.GetLeft()), mm(bb.GetTop())), (mm(bb.GetRight()), mm(bb.GetTop())),
                     (mm(bb.GetRight()), mm(bb.GetBottom())), (mm(bb.GetLeft()), mm(bb.GetBottom()))])
        items.append((net, ls, g, f"{f.GetReference()}.{p.GetNumber()}"))
for t in b.GetTracks():
    net = str(t.GetNetname())
    if not net: continue
    if isinstance(t, pcbnew.PCB_VIA):
        g = Point(mm(t.GetPosition().x), mm(t.GetPosition().y)).buffer(mm(t.GetWidth(pcbnew.F_Cu)) / 2)
        items.append((net, set(CU), g, f"via@({mm(t.GetPosition().x):.1f},{mm(t.GetPosition().y):.1f})"))
    else:
        g = LineString([(mm(t.GetStart().x), mm(t.GetStart().y)),
                        (mm(t.GetEnd().x), mm(t.GetEnd().y))]).buffer(mm(t.GetWidth()) / 2, cap_style=1)
        items.append((net, {t.GetLayer()}, g, "track"))
for z in b.Zones():
    net = str(z.GetNetname())
    if not net or z.GetIsRuleArea(): continue
    for l in CU:
        if not z.GetLayerSet().Contains(l): continue
        fp = z.GetFilledPolysList(l)
        for i in range(fp.OutlineCount()):
            ch = fp.Outline(i)
            pts = [(mm(ch.CPoint(j).x), mm(ch.CPoint(j).y)) for j in range(ch.PointCount())]
            if len(pts) >= 3:
                items.append((net, {l}, Polygon(pts), f"fill[{z.GetZoneName()}]"))

from collections import defaultdict
by_net = defaultdict(list)
for it in items: by_net[it[0]].append(it)

bad = 0
for net in sorted(by_net):
    if only and net not in only: continue
    its = by_net[net]
    parent = list(range(len(its)))
    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]; i = parent[i]
        return i
    for i in range(len(its)):
        for j in range(i + 1, len(its)):
            if its[i][1] & its[j][1] and its[i][2].buffer(0.002).intersects(its[j][2]):
                pi, pj = find(i), find(j)
                if pi != pj: parent[pi] = pj
    clusters = defaultdict(list)
    for i, it in enumerate(its): clusters[find(i)].append(it)
    if len(clusters) > 1:
        bad += 1
        print(f"{net}: {len(clusters)} clusters")
        cls = sorted(clusters.values(), key=len, reverse=True)
        for cl in cls[1:]:
            pads = [it[3] for it in cl if not it[3].startswith(("track", "fill", "via"))]
            vias = [it[3] for it in cl if it[3].startswith("via")]
            print(f"    island: pads {pads} vias {vias} items {len(cl)}")
    elif not quiet:
        print(f"{net}: connected ({len(its)} items)")
print("nets with >1 cluster:", bad)
sys.exit(1 if bad else 0)
