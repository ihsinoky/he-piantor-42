import pcbnew as p
from xcheck import XCheck
MM = 1e6
b = p.LoadBoard("work-g20.kicad_pcb")
xc = XCheck(b)
v = xc.check('GND', [], [(80.5, 125.25)], margin=0.001)
print("via:", v if v else "clean"); assert not v
v_ = p.PCB_VIA(b); v_.SetNet(b.FindNet('GND'))
v_.SetPosition(p.VECTOR2I(int(80.5*MM), int(125.25*MM)))
v_.SetWidth(int(0.6*MM)); v_.SetDrill(int(0.3*MM)); b.Add(v_)
b.Save("work-g21.kicad_pcb")
print("saved work-g21")
