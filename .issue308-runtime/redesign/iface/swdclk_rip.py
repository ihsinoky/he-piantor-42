import pcbnew as p
from xcheck import XCheck
MM = 1e6
b = p.LoadBoard("work-swdio1.kicad_pcb")
def at(pos, x, y): return abs(pos.x/MM - x) < 0.01 and abs(pos.y/MM - y) < 0.01
n = 0
for t in list(b.GetTracks()):
    if str(t.GetNetname()) != 'SWDCLK': continue
    if t.Type() == p.PCB_VIA_T and at(t.GetPosition(), 79.40, 122.25):
        b.Remove(t); n += 1; print("removed SWDCLK via")
    elif t.Type() != p.PCB_VIA_T and at(t.GetStart(), 79.40, 122.25) and at(t.GetEnd(), 80.00, 122.25):
        b.Remove(t); n += 1; print("removed SWDCLK In2 hop")
print("removed", n)
xc = XCheck(b)
viol = xc.check('SWDIO', [], [(79.42, 122.80)], margin=0.001)
print("SWDIO via:", viol[:3] if viol else "clean")
if not viol:
    v = p.PCB_VIA(b)
    v.SetPosition(p.VECTOR2I(int(79.42*MM), int(122.80*MM)))
    v.SetWidth(int(0.6*MM)); v.SetDrill(int(0.3*MM))
    v.SetLayerPair(p.F_Cu, p.B_Cu); v.SetNet(b.FindNet('SWDIO'))
    b.Add(v)
    zf = p.ZONE_FILLER(b); zf.Fill(b.Zones())
    p.SaveBoard("work-swdio2.kicad_pcb", b)
    print("saved work-swdio2.kicad_pcb")
