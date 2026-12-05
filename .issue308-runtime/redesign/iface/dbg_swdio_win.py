import pcbnew as p
MM = 1e6
LAYN = {p.F_Cu: 'F', p.In2_Cu: 'In2', p.B_Cu: 'B'}
b = p.LoadBoard("work-g7.kicad_pcb")
seen = set()
for t in b.GetTracks():
    if str(t.GetNetname()) != 'SWDIO': continue
    s = t.GetStart(); e = t.GetEnd()
    if t.Type() == p.PCB_VIA_T:
        if 79 < s.x/MM < 82.4 and 122 < s.y/MM < 125.7: print("VIA", round(s.x/MM,3), round(s.y/MM,3))
        continue
    if 79 < s.x/MM < 82.4 and 122 < s.y/MM < 125.7 and 79 < e.x/MM < 82.4 and 122 < e.y/MM < 125.7:
        key = (LAYN.get(t.GetLayer(), '?'), round(s.x/MM,3), round(s.y/MM,3), round(e.x/MM,3), round(e.y/MM,3))
        if key not in seen: seen.add(key); print(key, "w", round(t.GetWidth()/MM,2))
