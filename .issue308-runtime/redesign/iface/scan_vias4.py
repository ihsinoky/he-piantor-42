import pcbnew as p
from xcheck import XCheck
MM = 1e6
b = p.LoadBoard("work-g5.kicad_pcb")
xc = XCheck(b)
for (x, y) in [(79.25, 124.8), (79.25, 124.7), (79.25, 124.9)]:
    viol = xc.check('GND', [], [(x, y)], margin=0.001)
    print((x, y), viol[:3] if viol else "clean")
LAYN = {p.F_Cu: 'F', p.In2_Cu: 'In2', p.B_Cu: 'B'}
b2 = p.LoadBoard("cleanup.kicad_pcb")
seen = set()
for t in b2.GetTracks():
    if str(t.GetNetname()) != 'GND': continue
    s = t.GetStart(); e = t.GetEnd()
    if t.Type() == p.PCB_VIA_T: continue
    if 77.4 < s.x/MM < 78.7 and 123.4 < s.y/MM < 124.2 and 77.4 < e.x/MM < 78.7 and 123.4 < e.y/MM < 124.2:
        key = (LAYN.get(t.GetLayer(), '?'), round(s.x/MM,3), round(s.y/MM,3), round(e.x/MM,3), round(e.y/MM,3))
        if key not in seen: seen.add(key); print(key, "w", round(t.GetWidth()/MM,2))
