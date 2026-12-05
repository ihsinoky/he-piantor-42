import pcbnew as p
MM = 1e6
b = p.LoadBoard("work-west.kicad_pcb")
LAYN = {p.F_Cu: 'F', p.In2_Cu: 'In2', p.B_Cu: 'B', p.In1_Cu: 'In1'}
seen = set()
for t in b.GetTracks():
    lay = LAYN.get(t.GetLayer(), '?')
    s = t.GetStart(); e = t.GetEnd()
    if t.Type() == p.PCB_VIA_T:
        if 78.3 < s.x/MM < 82.0 and 120.0 < s.y/MM < 122.7:
            key = (str(t.GetNetname()), 'VIA', round(s.x/MM,2), round(s.y/MM,2))
            if key not in seen: seen.add(key); print(key)
    elif 78.3 < s.x/MM < 82.0 and 120.0 < s.y/MM < 122.7 and 78.3 < e.x/MM < 82.0 and 120.0 < e.y/MM < 122.7:
        key = (str(t.GetNetname()), lay, round(s.x/MM,2), round(s.y/MM,2), round(e.x/MM,2), round(e.y/MM,2), round(t.GetWidth()/MM,2))
        if key not in seen: seen.add(key); print(key)
