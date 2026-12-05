import pcbnew as p
MM = 1e6
CU = [p.F_Cu, p.In1_Cu, p.In2_Cu, p.B_Cu]
b = p.LoadBoard("work-ledl5.kicad_pcb")
items = []
for fp in b.GetFootprints():
    for pad in fp.Pads():
        if str(pad.GetNetname()) == 'LED_DRV_L':
            items.append(([(lay, pad.GetEffectiveShape(lay)) for lay in CU if pad.IsOnLayer(lay)], f"{fp.GetReference()}.{pad.GetNumber()}"))
for t in b.GetTracks():
    if str(t.GetNetname()) != 'LED_DRV_L': continue
    if t.Type() == p.PCB_VIA_T:
        items.append(([(lay, t.GetEffectiveShape(lay)) for lay in CU], None))
    else:
        items.append(([(t.GetLayer(), t.GetEffectiveShape(t.GetLayer()))], None))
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
comps = {}
for i, (s, lbl) in enumerate(items):
    c = comps.setdefault(find(i), {'shapes': [], 'pads': []})
    c['shapes'].extend(s)
    if lbl: c['pads'].append(lbl)
for c in comps.values():
    xs, ys = [], []
    for (lay, sh) in c['shapes']:
        bb = sh.BBox()
        xs += [bb.GetLeft()/MM, bb.GetRight()/MM]; ys += [bb.GetTop()/MM, bb.GetBottom()/MM]
    print("comp pads", c['pads'], "bbox x", round(min(xs),2), round(max(xs),2), "y", round(min(ys),2), round(max(ys),2), "nshapes", len(c['shapes']))
