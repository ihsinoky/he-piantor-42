import pcbnew as p
MM = 1e6
b = p.LoadBoard("work-se.kicad_pcb")
LAYN = {p.F_Cu: 'F', p.In2_Cu: 'In2', p.B_Cu: 'B'}
pts = set()
for t in b.GetTracks():
    if str(t.GetNetname()) != 'GND': continue
    s = t.GetStart(); e = t.GetEnd()
    if t.Type() == p.PCB_VIA_T:
        if 76 < s.x/MM < 84 and 119 < s.y/MM < 128: print("VIA", round(s.x/MM,3), round(s.y/MM,3))
        continue
    for (x, y) in [(s.x/MM, s.y/MM), (e.x/MM, e.y/MM)]:
        if (77.8 < x < 78.2 or 82.4 < x < 82.8 or 121.6 < y < 122.0 or 125.8 < y < 126.2) and 76 < x < 84 and 119 < y < 128:
            pts.add((round(x,3), round(y,3), LAYN.get(t.GetLayer(), '?')))
print("edge endpoints:", sorted(pts))
