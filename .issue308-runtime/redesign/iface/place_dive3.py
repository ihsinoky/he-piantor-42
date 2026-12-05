import pcbnew as p
from xcheck import XCheck
MM = 1e6
b = p.LoadBoard("work-g8.kicad_pcb")
xc = XCheck(b)
viol = xc.check('SWDIO', [], [(81.3, 124.15)], margin=0.001)
print("dive via:", viol[:2] if viol else "clean")
# what SWDCLK copper is near its via?
LAYN = {p.F_Cu: 'F', p.In2_Cu: 'In2', p.B_Cu: 'B'}
seen = set()
for t in b.GetTracks():
    if str(t.GetNetname()) != 'SWDCLK': continue
    s = t.GetStart(); e = t.GetEnd()
    if t.Type() == p.PCB_VIA_T:
        print("SWDCLK VIA", round(s.x/MM,3), round(s.y/MM,3)); continue
    if 79.2 < s.x/MM < 81.2 and 122 < s.y/MM < 125 and 79.2 < e.x/MM < 81.2 and 122 < e.y/MM < 125:
        key = (LAYN.get(t.GetLayer(), '?'), round(s.x/MM,3), round(s.y/MM,3), round(e.x/MM,3), round(e.y/MM,3))
        if key not in seen: seen.add(key); print(key, "w", round(t.GetWidth()/MM,2))
if not viol:
    v = p.PCB_VIA(b)
    v.SetPosition(p.VECTOR2I(int(81.3*MM), int(124.15*MM)))
    v.SetWidth(int(0.6*MM)); v.SetDrill(int(0.3*MM))
    v.SetLayerPair(p.F_Cu, p.B_Cu); v.SetNet(b.FindNet('SWDIO'))
    b.Add(v)
    zf = p.ZONE_FILLER(b); zf.Fill(b.Zones())
    p.SaveBoard("work-g9.kicad_pcb", b)
    print("saved work-g9.kicad_pcb")
