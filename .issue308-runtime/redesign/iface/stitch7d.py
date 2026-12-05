import sys
import pcbnew as p
from xcheck import XCheck
MM = 1e6
b = p.LoadBoard("work-gndl8c.kicad_pcb")
xc = XCheck(b)
LAY = {'B': p.B_Cu, 'In2': p.In2_Cu, 'F': p.F_Cu}
SEGS = [('B', 82.093, 90.853, 81.400, 91.075, 0.20),
        ('F', 81.400, 91.075, 81.170, 92.200, 0.20),
        ('F', 81.170, 92.200, 81.170, 93.800, 0.20),
        ('F', 81.170, 93.800, 81.800, 93.800, 0.20),
        ('F', 81.800, 93.800, 81.950, 93.300, 0.20),
        ('F', 81.950, 93.300, 82.900, 93.300, 0.20),
        ('F', 82.900, 93.300, 82.900, 95.000, 0.20),
        ('F', 82.900, 95.000, 82.250, 95.900, 0.20)]
VIAS = []
viol = xc.check('GND', SEGS, VIAS, margin=0.001)
print("viol:", viol[:4] if viol else "clean")
if not viol and '--commit' in sys.argv:
    for (x, y) in VIAS:
        v = p.PCB_VIA(b)
        v.SetPosition(p.VECTOR2I(int(round(x*MM)), int(round(y*MM))))
        v.SetWidth(int(0.6*MM)); v.SetDrill(int(0.3*MM))
        v.SetLayerPair(p.F_Cu, p.B_Cu); v.SetNet(b.FindNet('GND'))
        b.Add(v)
    for (lay, x1, y1, x2, y2, w) in SEGS:
        nt = p.PCB_TRACK(b)
        nt.SetStart(p.VECTOR2I(int(round(x1*MM)), int(round(y1*MM))))
        nt.SetEnd(p.VECTOR2I(int(round(x2*MM)), int(round(y2*MM))))
        nt.SetWidth(int(w*MM)); nt.SetLayer(LAY[lay]); nt.SetNet(b.FindNet('GND'))
        b.Add(nt)
    zf = p.ZONE_FILLER(b); zf.Fill(b.Zones())
    p.SaveBoard("work-gndl9.kicad_pcb", b)
    print("saved work-gndl9.kicad_pcb")
