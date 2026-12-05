import pcbnew as p
from xcheck import XCheck
MM = 1e6
b = p.LoadBoard("work-se6.kicad_pcb")
xc = XCheck(b)
viol = xc.check('SWDIO', [], [(81.3, 124.15)], margin=0.001)
print("via:", viol[:2] if viol else "clean")
if not viol:
    v = p.PCB_VIA(b)
    v.SetPosition(p.VECTOR2I(int(81.3*MM), int(124.15*MM)))
    v.SetWidth(int(0.6*MM)); v.SetDrill(int(0.3*MM))
    v.SetLayerPair(p.F_Cu, p.B_Cu); v.SetNet(b.FindNet('SWDIO'))
    b.Add(v)
    zf = p.ZONE_FILLER(b); zf.Fill(b.Zones())
    p.SaveBoard("work-se7.kicad_pcb", b)
    print("saved work-se7.kicad_pcb")
