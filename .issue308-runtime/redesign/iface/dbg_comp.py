import sys
import pcbnew as p
MM = 1e6
CU = [p.F_Cu, p.In1_Cu, p.In2_Cu, p.B_Cu]
b = p.LoadBoard("work-g16.kicad_pcb")
for net in sys.argv[1:]:
    items = []
    for fp in b.GetFootprints():
        for pad in fp.Pads():
            if str(pad.GetNetname()) == net:
                items.append(([(lay, pad.GetEffectiveShape(lay)) for lay in CU if pad.IsOnLayer(lay)], f"{fp.GetReference()}.{pad.GetNumber()}"))
    nseg = 0
    for t in b.GetTracks():
        if str(t.GetNetname()) != net: continue
        nseg += 1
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
        for j in range(i+1, len(items)):
            if find(i) != find(j) and touch(items[i][0], items[j][0]): par[find(i)] = find(j)
    from collections import defaultdict
    comps = defaultdict(list)
    for i, (s, lbl) in enumerate(items): comps[find(i)].append((s, lbl))
    print(f"== {net}: {nseg} tracks, {len(comps)} components")
    for c in comps.values():
        pads = [lbl for (s, lbl) in c if lbl]
        xs, ys = [], []
        for (s, lbl) in c:
            for (lay, sh) in s:
                bb = sh.BBox(); xs += [bb.GetLeft()/MM, bb.GetRight()/MM]; ys += [bb.GetTop()/MM, bb.GetBottom()/MM]
        print("   pads:", pads, "bbox x", round(min(xs),1), round(max(xs),1), "y", round(min(ys),1), round(max(ys),1), "shapes", sum(len(s) for s, l in c))
