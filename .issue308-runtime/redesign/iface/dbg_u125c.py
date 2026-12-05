import pcbnew as p
MM = 1e6
b = p.LoadBoard("work-g3.kicad_pcb")
LAYN = {p.F_Cu: 'F', p.In2_Cu: 'In2', p.B_Cu: 'B'}
seen = set()
for t in b.GetTracks():
    if str(t.GetNetname()) != 'GND': continue
    s = t.GetStart(); e = t.GetEnd()
    if t.Type() == p.PCB_VIA_T:
        if 78.5 < s.x/MM < 81.6 and 123.8 < s.y/MM < 126.3: print("VIA", round(s.x/MM,3), round(s.y/MM,3))
        continue
    if 78.5 < s.x/MM < 81.6 and 123.8 < s.y/MM < 126.3 and 78.5 < e.x/MM < 81.6 and 123.8 < e.y/MM < 126.3:
        key = (LAYN.get(t.GetLayer(), '?'), round(s.x/MM,3), round(s.y/MM,3), round(e.x/MM,3), round(e.y/MM,3))
        if key not in seen: seen.add(key); print(key, "w", round(t.GetWidth()/MM,2))
