import sys
import pcbnew as p
from xcheck import XCheck
MM = 1e6
b = p.LoadBoard("work-swdio2.kicad_pcb")
xc = XCheck(b)
SEGS = [('F', 79.450, 122.900, 79.120, 123.500, 0.05),
        ('F', 79.120, 123.500, 79.000, 124.300, 0.05),
        ('F', 79.000, 124.300, 79.000, 125.400, 0.05)]
VIAS = [(79.000, 125.400)]
viol = xc.check('SWDIO', SEGS, VIAS, margin=0.001)
print("viol:", viol[:4] if viol else "clean")
if not viol and '--commit' in sys.argv:
    for (x, y) in VIAS:
        v = p.PCB_VIA(b)
        v.SetPosition(p.VECTOR2I(int(round(x*MM)), int(round(y*MM))))
        v.SetWidth(int(0.6*MM)); v.SetDrill(int(0.3*MM))
        v.SetLayerPair(p.F_Cu, p.B_Cu); v.SetNet(b.FindNet('SWDIO'))
        b.Add(v)
    for (lay, x1, y1, x2, y2, w) in SEGS:
        nt = p.PCB_TRACK(b)
        nt.SetStart(p.VECTOR2I(int(round(x1*MM)), int(round(y1*MM))))
        nt.SetEnd(p.VECTOR2I(int(round(x2*MM)), int(round(y2*MM))))
        nt.SetWidth(int(w*MM)); nt.SetLayer(p.F_Cu); nt.SetNet(b.FindNet('SWDIO'))
        b.Add(nt)
    zf = p.ZONE_FILLER(b); zf.Fill(b.Zones())
    p.SaveBoard("work-swdio2.kicad_pcb", b)
    print("saved work-swdio2.kicad_pcb")
