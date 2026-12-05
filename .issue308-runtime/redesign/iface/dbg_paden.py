import pcbnew as p
MM = 1e6
LAYN = {p.F_Cu: 'F', p.In1_Cu: 'In1', p.In2_Cu: 'In2', p.B_Cu: 'B'}
b = p.LoadBoard("work-g17.kicad_pcb")
seen = set()
for t in b.GetTracks():
    if str(t.GetNetname()) != 'PAD_EN': continue
    s = t.GetStart(); e = t.GetEnd()
    if t.Type() == p.PCB_VIA_T:
        if abs(s.x/MM - 89.1) < 0.3 and abs(s.y/MM - 132.6) < 0.3: print("VIA", (round(s.x/MM,2), round(s.y/MM,2)))
        continue
    if (abs(s.x/MM - 89.1) < 0.3 and abs(s.y/MM - 132.6) < 0.3) or (abs(e.x/MM - 89.1) < 0.3 and abs(e.y/MM - 132.6) < 0.3):
        key = (LAYN.get(t.GetLayer(), '?'), round(s.x/MM,2), round(s.y/MM,2), round(e.x/MM,2), round(e.y/MM,2))
        if key not in seen: seen.add(key); print(key, "w", round(t.GetWidth()/MM,2))
