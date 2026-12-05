import sys
import pcbnew as p
from xcheck import XCheck
MM = 1e6
b = p.LoadBoard("work-gndl8c.kicad_pcb")
xc = XCheck(b)
LAY = {'B': p.B_Cu, 'In2': p.In2_Cu, 'F': p.F_Cu}
CANDS = [
  [('B', 82.093, 90.853, 81.400, 91.075, 0.20),
   ('In2', 81.400, 91.075, 80.780, 91.700, 0.20),
   ('In2', 80.780, 91.700, 80.780, 96.300, 0.20),
   ('In2', 80.780, 96.300, 81.275, 96.900, 0.20)],
]
for i, cand in enumerate(CANDS):
    viol = xc.check('GND', cand, [], margin=0.001)
    print("cand", i, "viol:", viol[:3] if viol else "clean")
if '--commit' in sys.argv:
    for (lay, x1, y1, x2, y2, w) in CANDS[int(sys.argv[1]) if len(sys.argv) > 1 and sys.argv[1].isdigit() else 0]:
        nt = p.PCB_TRACK(b)
        nt.SetStart(p.VECTOR2I(int(round(x1*MM)), int(round(y1*MM))))
        nt.SetEnd(p.VECTOR2I(int(round(x2*MM)), int(round(y2*MM))))
        nt.SetWidth(int(w*MM)); nt.SetLayer(LAY[lay]); nt.SetNet(b.FindNet('GND'))
        b.Add(nt)
    zf = p.ZONE_FILLER(b); zf.Fill(b.Zones())
    p.SaveBoard("work-gndl9.kicad_pcb", b)
    print("saved work-gndl9.kicad_pcb")
