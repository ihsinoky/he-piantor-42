import pcbnew as p
from xcheck import XCheck
MM = 1e6
b = p.LoadBoard("work-g19.kicad_pcb")
xc = XCheck(b)
SEG = [('F', 78.550, 122.050, 78.850, 121.750, 0.1)]
v = xc.check('GND', SEG, [], margin=0.001)
print("seg:", v if v else "clean"); assert not v
t = p.PCB_TRACK(b); t.SetNet(b.FindNet('GND')); t.SetLayer(p.F_Cu)
t.SetStart(p.VECTOR2I(int(78.55*MM), int(122.05*MM))); t.SetEnd(p.VECTOR2I(int(78.85*MM), int(121.75*MM)))
t.SetWidth(int(0.1*MM)); b.Add(t)
b.Save("work-g20.kicad_pcb")
print("saved work-g20")
