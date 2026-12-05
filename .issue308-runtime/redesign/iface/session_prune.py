#!/usr/bin/env python3
"""Delete floating (pad-less) components of one net — re-fanout debris that
belongs to no pad group. Usage: session_prune.py <in> <out> <net>"""
import sys
import pcbnew as p

MM = 1e6
CU = [p.F_Cu, p.In1_Cu, p.In2_Cu, p.B_Cu]
SRC, OUT, NET = sys.argv[1], sys.argv[2], sys.argv[3]
b = p.LoadBoard(SRC)
pad_shapes = []
for fp in b.GetFootprints():
    for pad in fp.Pads():
        if str(pad.GetNetname()) == NET:
            pad_shapes.append([(lay, pad.GetEffectiveShape(lay)) for lay in CU if pad.IsOnLayer(lay)])
tracks = [t for t in b.GetTracks() if str(t.GetNetname()) == NET]
def tshapes(t):
    if t.Type() == p.PCB_VIA_T:
        return [(lay, t.GetEffectiveShape(lay)) for lay in CU]
    return [(t.GetLayer(), t.GetEffectiveShape(t.GetLayer()))]
items = [(tshapes(t), t) for t in tracks]
par = list(range(len(items)))
def find(x):
    while par[x] != x: par[x] = par[par[x]]; x = par[x]
    return x
def touch(sa, sb):
    for (la, sha) in sa:
        for (lb, shb) in sb:
            if la == lb and sha.Collide(shb, 0): return True
    return False
for i in range(len(items)):
    for j in range(i + 1, len(items)):
        if find(i) != find(j) and touch(items[i][0], items[j][0]): par[find(i)] = find(j)
from collections import defaultdict
comps = defaultdict(list)
for i, (s, t) in enumerate(items): comps[find(i)].append((s, t))
removed = 0
for c in comps.values():
    has_pad = any(touch(s, ps) for (s, t) in c for ps in pad_shapes)
    if not has_pad:
        for (s, t) in c:
            b.Remove(t); removed += 1
print(f"{NET}: removed {removed} floating tracks/vias in {sum(1 for c in comps.values() if not any(touch(s, ps) for (s, t) in c for ps in pad_shapes))} components")
zf = p.ZONE_FILLER(b); zf.Fill(b.Zones())
p.SaveBoard(OUT, b)
print("saved", OUT)
