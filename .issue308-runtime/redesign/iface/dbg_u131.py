import pcbnew as p
from xcheck import XCheck
MM = 1e6
b = p.LoadBoard("work-g3.kicad_pcb")
LAYN = {p.F_Cu: 'F', p.In2_Cu: 'In2', p.B_Cu: 'B'}
for t in b.GetTracks():
    if str(t.GetNetname()) != 'GND': continue
    s = t.GetStart(); e = t.GetEnd()
    if t.Type() == p.PCB_VIA_T:
        if 78.3 < s.x/MM < 79.9 and 120.8 < s.y/MM < 122.3: print("VIA", round(s.x/MM,3), round(s.y/MM,3))
    elif 78.3 < s.x/MM < 79.9 and 120.8 < s.y/MM < 122.3 and 78.3 < e.x/MM < 79.9 and 120.8 < e.y/MM < 122.3:
        print(LAYN.get(t.GetLayer(), '?'), (round(s.x/MM,3), round(s.y/MM,3)), "->", (round(e.x/MM,3), round(e.y/MM,3)), "w", round(t.GetWidth()/MM,2))
xc = XCheck(b)
for (x, y) in [(77.0, 125.0), (77.4, 125.0), (77.7, 125.0)]:
    viol = xc.check('GND', [], [(x, y)], margin=0.001)
    print("via", (x, y), viol[:2] if viol else "clean")
