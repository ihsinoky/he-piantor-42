import pcbnew as p
MM = 1e6
CU = [p.F_Cu, p.In1_Cu, p.In2_Cu, p.B_Cu]
b = p.LoadBoard("cleanup.kicad_pcb")
# build GND tracks-only components, find the one containing U1.14
items = []
for fp in b.GetFootprints():
    for pad in fp.Pads():
        if str(pad.GetNetname()) == 'GND':
            items.append(([(lay, pad.GetEffectiveShape(lay)) for lay in CU if pad.IsOnLayer(lay)], f"{fp.GetReference()}.{pad.GetNumber()}", None))
for t in b.GetTracks():
    if str(t.GetNetname()) != 'GND': continue
    if t.Type() == p.PCB_VIA_T:
        items.append(([(lay, t.GetEffectiveShape(lay)) for lay in CU], None, ('via', t.GetPosition().x/MM, t.GetPosition().y/MM)))
    else:
        s = t.GetStart(); e = t.GetEnd()
        items.append(([(t.GetLayer(), t.GetEffectiveShape(t.GetLayer()))], None, ('trk', s.x/MM, s.y/MM, e.x/MM, e.y/MM, t.GetLayer())))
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
for i, it in enumerate(items): comps[find(i)].append(it)
for root, its in comps.items():
    pads = [p for (_, p, _) in its if p]
    if 'U1.14' in pads:
        print("cluster pads:", pads)
        for (_, _, geo) in its:
            if geo: print("  ", geo)
