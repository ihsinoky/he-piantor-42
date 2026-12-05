import sys
import pcbnew as p
from xcheck import XCheck
MM = 1e6
b = p.LoadBoard("work-gndl7.kicad_pcb")
xc = XCheck(b)
SEGS = [('B', 81.126, 95.840, 82.900, 97.750, 0.20), ('B', 82.900, 97.750, 84.000, 97.400, 0.20)]
viol = xc.check('GND', SEGS, [], margin=0.001)
print("viol:", viol if viol else "clean")
if not viol and '--commit' in sys.argv:
    for (lay, x1, y1, x2, y2, w) in SEGS:
        nt = p.PCB_TRACK(b)
        nt.SetStart(p.VECTOR2I(int(round(x1*MM)), int(round(y1*MM))))
        nt.SetEnd(p.VECTOR2I(int(round(x2*MM)), int(round(y2*MM))))
        nt.SetWidth(int(w*MM)); nt.SetLayer(p.B_Cu); nt.SetNet(b.FindNet('GND'))
        b.Add(nt)
    zf = p.ZONE_FILLER(b); zf.Fill(b.Zones())
    p.SaveBoard("work-gndl8.kicad_pcb", b)
    print("saved work-gndl8.kicad_pcb")
