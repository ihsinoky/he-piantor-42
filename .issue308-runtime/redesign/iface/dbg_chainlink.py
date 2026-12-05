import pcbnew as p
MM = 1e6
LAYN = {p.F_Cu: 'F', p.In2_Cu: 'In2', p.B_Cu: 'B'}
b = p.LoadBoard("cleanup.kicad_pcb")
seen = set()
for t in b.GetTracks():
    if str(t.GetNetname()) != 'GND': continue
    s = t.GetStart(); e = t.GetEnd()
    if t.Type() == p.PCB_VIA_T: continue
    if (abs(s.x/MM-78.45) < 0.3 and abs(s.y/MM-123.9) < 0.6) or (abs(e.x/MM-78.45) < 0.3 and abs(e.y/MM-123.9) < 0.6):
        key = (LAYN.get(t.GetLayer(), '?'), round(s.x/MM,3), round(s.y/MM,3), round(e.x/MM,3), round(e.y/MM,3))
        if key not in seen: seen.add(key); print(key, "w", round(t.GetWidth()/MM,2))
