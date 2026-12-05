import pcbnew as p
MM = 1e6
LAYN = {p.F_Cu: 'F', p.In2_Cu: 'In2', p.B_Cu: 'B'}
b = p.LoadBoard("cleanup.kicad_pcb")
seen = set()
for t in b.GetTracks():
    if str(t.GetNetname()) != 'SWDCLK': continue
    s = t.GetStart(); e = t.GetEnd()
    if t.Type() == p.PCB_VIA_T:
        if 79 < s.x/MM < 81 and 121.8 < s.y/MM < 123: print("VIA", round(s.x/MM,3), round(s.y/MM,3))
        continue
    if 79 < s.x/MM < 81 and 121.8 < s.y/MM < 123 and 79 < e.x/MM < 81 and 121.8 < e.y/MM < 123:
        key = (LAYN.get(t.GetLayer(), '?'), round(s.x/MM,3), round(s.y/MM,3), round(e.x/MM,3), round(e.y/MM,3))
        if key not in seen: seen.add(key); print(key, "w", round(t.GetWidth()/MM,2))
