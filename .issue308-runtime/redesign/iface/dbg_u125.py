import pcbnew as p
MM = 1e6
b = p.LoadBoard("cleanup.kicad_pcb")
LAYN = {p.F_Cu: 'F', p.In2_Cu: 'In2', p.B_Cu: 'B'}
for t in b.GetTracks():
    if str(t.GetNetname()) != 'GND': continue
    s = t.GetStart(); e = t.GetEnd()
    if t.Type() == p.PCB_VIA_T:
        if 78.4 < s.x/MM < 80.2 and 123.6 < s.y/MM < 125.4: print("VIA", round(s.x/MM,3), round(s.y/MM,3))
    elif (abs(s.x/MM-79.25) < 0.35 and abs(s.y/MM-124.45) < 0.35) or (abs(e.x/MM-79.25) < 0.35 and abs(e.y/MM-124.45) < 0.35):
        print(LAYN.get(t.GetLayer(), '?'), (round(s.x/MM,3), round(s.y/MM,3)), "->", (round(e.x/MM,3), round(e.y/MM,3)), "w", round(t.GetWidth()/MM,2))
