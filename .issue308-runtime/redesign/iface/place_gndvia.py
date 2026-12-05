import sys
import pcbnew as p
from xcheck import XCheck
MM = 1e6
b = p.LoadBoard("work-se8.kicad_pcb")
xc = XCheck(b)
CANDS = [(79.1, 124.15), (79.25, 121.05), (79.55, 121.15)]
for (x, y) in CANDS:
    viol = xc.check('GND', [], [(x, y)], margin=0.001)
    print((x, y), viol[:2] if viol else "clean")
if '--commit' in sys.argv:
    v = p.PCB_VIA(b)
    v.SetPosition(p.VECTOR2I(int(79.1*MM), int(124.15*MM)))
    v.SetWidth(int(0.6*MM)); v.SetDrill(int(0.3*MM))
    v.SetLayerPair(p.F_Cu, p.B_Cu); v.SetNet(b.FindNet('GND'))
    b.Add(v)
    zf = p.ZONE_FILLER(b); zf.Fill(b.Zones())
    p.SaveBoard("work-g3.kicad_pcb", b)
    print("saved work-g3.kicad_pcb")
