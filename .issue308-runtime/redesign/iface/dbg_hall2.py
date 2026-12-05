import pcbnew as p
MM = 1e6
CU = [p.F_Cu, p.In1_Cu, p.In2_Cu, p.B_Cu]
b = p.LoadBoard("work-nw2.kicad_pcb")
for fp in b.GetFootprints():
    if str(fp.GetReference()) in ('RPD2', 'RPD3'):
        for pad in fp.Pads():
            pos = pad.GetPosition()
            print(str(fp.GetReference()) + "." + str(pad.GetNumber()), str(pad.GetNetname()), round(pos.x/MM, 2), round(pos.y/MM, 2))
# HALL_3V3 dangling endpoints: track endpoints not touching anything
items = []
for fp in b.GetFootprints():
    for pad in fp.Pads():
        if str(pad.GetNetname()) == 'HALL_3V3':
            items.append([(lay, pad.GetEffectiveShape(lay)) for lay in CU if pad.IsOnLayer(lay)])
segs = []
for t in b.GetTracks():
    if str(t.GetNetname()) != 'HALL_3V3': continue
    if t.Type() == p.PCB_VIA_T:
        items.append([(lay, t.GetEffectiveShape(lay)) for lay in CU])
    else:
        items.append([(t.GetLayer(), t.GetEffectiveShape(t.GetLayer()))])
        s, e = t.GetStart(), t.GetEnd()
        segs.append((t.GetLayer(), s.x/MM, s.y/MM, e.x/MM, e.y/MM))
def touchpt(shapes, x, y):
    pt = p.SHAPE_CIRCLE(p.VECTOR2I(int(x*MM), int(y*MM)), 1)
    for (lay, sh) in shapes:
        pass
    return False
# endpoint degree: count segment endpoints at each point; a dangling end has degree 1 and touches no pad/via shape
from collections import Counter
deg = Counter()
for (L, x1, y1, x2, y2) in segs:
    deg[(round(x1,3), round(y1,3))] += 1
    deg[(round(x2,3), round(y2,3))] += 1
print("HALL endpoints with degree 1:")
for (pt, d) in deg.items():
    if d == 1: print("   ", pt)
