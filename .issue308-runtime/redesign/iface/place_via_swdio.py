import sys
import pcbnew as p
from xcheck import XCheck
MM = 1e6
b = p.LoadBoard("work-west.kicad_pcb")
xc = XCheck(b)
for (x, y) in [(79.45, 122.90), (79.40, 122.90), (79.45, 122.85)]:
    viol = xc.check('SWDIO', [], [(x, y)], margin=0.001)
    print((x, y), viol[:2] if viol else "clean")
if '--commit' in sys.argv:
    v = p.PCB_VIA(b)
    v.SetPosition(p.VECTOR2I(int(79.45*MM), int(122.90*MM)))
    v.SetWidth(int(0.6*MM)); v.SetDrill(int(0.3*MM))
    v.SetLayerPair(p.F_Cu, p.B_Cu); v.SetNet(b.FindNet('SWDIO'))
    b.Add(v)
    zf = p.ZONE_FILLER(b); zf.Fill(b.Zones())
    p.SaveBoard("work-swdio0.kicad_pcb", b)
    print("saved work-swdio0.kicad_pcb")
