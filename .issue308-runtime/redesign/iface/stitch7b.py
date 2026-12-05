import sys
import pcbnew as p
from xcheck import XCheck
MM = 1e6
b = p.LoadBoard("work-gndl8.kicad_pcb")
xc = XCheck(b)
SEGS = [('B', 82.093, 90.853, 82.356, 90.343, 0.20),
        ('B', 82.356, 90.343, 85.203, 90.896, 0.20),
        ('B', 85.203, 90.896, 83.650, 90.300, 0.20),
        ('B', 83.650, 90.300, 83.650, 89.000, 0.20)]
for m in (0.001, 0.0):
    viol = xc.check('GND', SEGS, [], margin=m)
    print("margin", m, "viol:", viol[:3] if viol else "clean")
if '--commit' in sys.argv:
    for (lay, x1, y1, x2, y2, w) in SEGS:
        nt = p.PCB_TRACK(b)
        nt.SetStart(p.VECTOR2I(int(round(x1*MM)), int(round(y1*MM))))
        nt.SetEnd(p.VECTOR2I(int(round(x2*MM)), int(round(y2*MM))))
        nt.SetWidth(int(w*MM)); nt.SetLayer(p.B_Cu); nt.SetNet(b.FindNet('GND'))
        b.Add(nt)
    # remove the now-unneeded placed via at (85.0, 92.4)
    for t in list(b.GetTracks()):
        if t.Type() == p.PCB_VIA_T and str(t.GetNetname()) == 'GND':
            pos = t.GetPosition()
            if abs(pos.x/MM - 85.0) < 0.01 and abs(pos.y/MM - 92.4) < 0.01:
                b.Remove(t); print("removed placed via (85.0,92.4)")
    zf = p.ZONE_FILLER(b); zf.Fill(b.Zones())
    p.SaveBoard("work-gndl9.kicad_pcb", b)
    print("saved work-gndl9.kicad_pcb")
