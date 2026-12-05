import pcbnew as p
from xcheck import XCheck
MM = 1e6
b = p.LoadBoard("work-g16.kicad_pcb")
xc = XCheck(b)
GNDSEG = [('F', 78.550, 122.050, 78.550, 122.200, 0.1),
          ('F', 78.450, 122.300, 78.550, 122.200, 0.1),
          ('F', 78.450, 123.500, 78.450, 122.300, 0.1),
          ('F', 78.900, 123.950, 78.450, 123.500, 0.1),
          ('F', 78.900, 123.950, 79.150, 124.200, 0.1)]
v = xc.check('GND', GNDSEG, [(78.25, 125.05)], margin=0.001)
bad = [x for x in v if not (x['kind'] == 'hole-copper' and x['d'] >= 0.25)]
print("GND set:", "OK" if not bad else bad); assert not bad
def addseg(net, s):
    lay, x1, y1, x2, y2, w = s
    t = p.PCB_TRACK(b); t.SetNet(b.FindNet(net))
    t.SetLayer({'F': p.F_Cu, 'B': p.B_Cu, 'In1': p.In1_Cu, 'In2': p.In2_Cu}[lay])
    t.SetStart(p.VECTOR2I(int(x1*MM), int(y1*MM))); t.SetEnd(p.VECTOR2I(int(x2*MM), int(y2*MM)))
    t.SetWidth(int(w*MM)); b.Add(t)
for s in GNDSEG: addseg('GND', s)
v_ = p.PCB_VIA(b); v_.SetNet(b.FindNet('GND'))
v_.SetPosition(p.VECTOR2I(int(78.25*MM), int(125.05*MM)))
v_.SetWidth(int(0.6*MM)); v_.SetDrill(int(0.3*MM)); b.Add(v_)
b.Save("work-g17.kicad_pcb")
print("saved work-g17")
