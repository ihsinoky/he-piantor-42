import pcbnew as p
MM = 1e6
b = p.LoadBoard("refanout.kicad_pcb")
LAYN = {p.F_Cu: 'F', p.In2_Cu: 'In2', p.B_Cu: 'B', p.In1_Cu: 'In1'}
for t in b.GetTracks():
    if str(t.GetNetname()) != 'SWDIO': continue
    s = t.GetStart(); e = t.GetEnd()
    if t.Type() == p.PCB_VIA_T:
        print("VIA", round(s.x/MM,3), round(s.y/MM,3))
    elif max(s.x/MM, e.x/MM) < 84.0 and max(s.y/MM, e.y/MM) < 126.0:
        print(LAYN.get(t.GetLayer(), '?'), (round(s.x/MM,3), round(s.y/MM,3)), "->", (round(e.x/MM,3), round(e.y/MM,3)), "w", round(t.GetWidth()/MM,2))
