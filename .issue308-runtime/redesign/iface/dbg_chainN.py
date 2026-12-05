import pcbnew as p
MM = 1e6
LAYN = {p.F_Cu: 'F', p.In1_Cu: 'In1', p.In2_Cu: 'In2', p.B_Cu: 'B'}
b = p.LoadBoard("cleanup.kicad_pcb")
seen = set()
for t in b.GetTracks():
    if str(t.GetNetname()) != 'GND': continue
    s = t.GetStart(); e = t.GetEnd()
    if t.Type() == p.PCB_VIA_T:
        if abs(s.x/MM - 78.85) < 0.4 and abs(s.y/MM - 121.75) < 0.4: print("VIA", (round(s.x/MM,3), round(s.y/MM,3)))
        continue
    for (px, py) in [(s.x/MM, s.y/MM), (e.x/MM, e.y/MM)]:
        if abs(px - 78.85) < 0.06 and abs(py - 121.75) < 0.06:
            key = (LAYN.get(t.GetLayer(), '?'), round(s.x/MM,3), round(s.y/MM,3), round(e.x/MM,3), round(e.y/MM,3))
            if key not in seen: seen.add(key); print(key, "w", round(t.GetWidth()/MM,2))
            break
