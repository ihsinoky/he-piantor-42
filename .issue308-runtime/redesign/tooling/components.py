#!/usr/bin/env python3
"""Copper components per net (union-find over pads/tracks/vias/zone fills
by exact shape touching, vias join layers). Prints each component with
pad membership and item summary.
Usage: components.py <board> NET1,NET2,... [--refill]"""
import sys
import pcbnew as p

args = [a for a in sys.argv[1:] if not a.startswith('--')]
path = args[0]
targets = set(args[1].split(',')) if len(args) > 1 else None
b = p.LoadBoard(path)
if '--refill' in sys.argv:
    zf = p.ZONE_FILLER(b)
    zf.Fill(b.Zones())
MM = 1e6
CU = [p.F_Cu, p.In1_Cu, p.In2_Cu, p.B_Cu]
LAYN = {0: 'F', 4: 'In1', 6: 'In2', 2: 'B'}

class Item:
    __slots__ = ('kind', 'label', 'net', 'shapes', 'bbox')
    def __init__(self, kind, label, net):
        self.kind, self.label, self.net = kind, label, net
        self.shapes = []  # (layer, shape)
        self.bbox = None

items = []
for fp in b.GetFootprints():
    for pad in fp.Pads():
        net = str(pad.GetNetname())
        if not net or (targets and net not in targets):
            continue
        it = Item('pad', f"{fp.GetReference()}.{pad.GetNumber()}", net)
        for lay in CU:
            if pad.IsOnLayer(lay):
                it.shapes.append((lay, pad.GetEffectiveShape(lay)))
        items.append(it)
for t in b.GetTracks():
    net = str(t.GetNetname())
    if not net or (targets and net not in targets):
        continue
    if t.Type() == p.PCB_VIA_T:
        pos = t.GetPosition()
        it = Item('via', f"via@({pos.x/MM:.3f},{pos.y/MM:.3f})", net)
        for lay in CU:
            it.shapes.append((lay, t.GetEffectiveShape(lay)))
    else:
        s, e = t.GetStart(), t.GetEnd()
        kind = 'arc' if t.Type() == p.PCB_ARC_T else 'trk'
        it = Item(kind, f"{LAYN[t.GetLayer()]}({s.x/MM:.2f},{s.y/MM:.2f})->({e.x/MM:.2f},{e.y/MM:.2f})w{t.GetWidth()/MM:.2f}", net)
        it.shapes.append((t.GetLayer(), t.GetEffectiveShape(t.GetLayer())))
    items.append(it)
for z in b.Zones():
    if z.GetIsRuleArea():
        continue
    net = str(z.GetNetname())
    if not net or (targets and net not in targets):
        continue
    for lay in CU:
        if z.IsOnLayer(lay):
            fill = z.GetFilledPolysList(lay)
            if fill and fill.OutlineCount() > 0:
                it = Item('zone', f"zone@{lay}", net)
                it.shapes.append((lay, fill))
                items.append(it)

for it in items:
    bb = None
    for (lay, sh) in it.shapes:
        b2 = sh.BBox()
        if bb is None:
            bb = [b2.GetLeft(), b2.GetTop(), b2.GetRight(), b2.GetBottom()]
        else:
            bb[0] = min(bb[0], b2.GetLeft()); bb[1] = min(bb[1], b2.GetTop())
            bb[2] = max(bb[2], b2.GetRight()); bb[3] = max(bb[3], b2.GetBottom())
    it.bbox = bb

parent = list(range(len(items)))
def find(x):
    while parent[x] != x:
        parent[x] = parent[parent[x]]
        x = parent[x]
    return x
def union(a, c):
    ra, rc = find(a), find(c)
    if ra != rc:
        parent[ra] = rc

def touches(a, b):
    for (la, sa) in a.shapes:
        for (lb, sb) in b.shapes:
            if la == lb and sa.Collide(sb, 0):
                return True
    return False

for i in range(len(items)):
    for j in range(i + 1, len(items)):
        a, c = items[i], items[j]
        if a.net != c.net:
            continue
        ba, bc = a.bbox, c.bbox
        if ba is None or bc is None:
            continue
        if ba[2] < bc[0] or bc[2] < ba[0] or ba[3] < bc[1] or bc[3] < ba[1]:
            continue
        if touches(a, c):
            union(i, j)

from collections import defaultdict
comps = defaultdict(list)
for i, it in enumerate(items):
    comps[(it.net, find(i))].append(it)
bynets = defaultdict(list)
for (net, root), its in comps.items():
    bynets[net].append(its)
for net in sorted(bynets):
    cs = sorted(bynets[net], key=lambda its: -len(its))
    print(f"== {net}: {len(cs)} components")
    for k, its in enumerate(cs):
        pads = [it.label for it in its if it.kind == 'pad']
        kinds = defaultdict(int)
        for it in its:
            kinds[it.kind] += 1
        xs = [it.bbox[0] / MM for it in its if it.bbox] + [it.bbox[2] / MM for it in its if it.bbox]
        ys = [it.bbox[1] / MM for it in its if it.bbox] + [it.bbox[3] / MM for it in its if it.bbox]
        print(f"  C{k}: pads={pads} items={dict(kinds)} bbox x[{min(xs):.2f},{max(xs):.2f}] y[{min(ys):.2f},{max(ys):.2f}]")
