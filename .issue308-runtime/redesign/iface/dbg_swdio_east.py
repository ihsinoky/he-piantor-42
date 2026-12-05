import pcbnew as p
MM = 1e6
LAYN = {p.F_Cu: 'F', p.In2_Cu: 'In2', p.B_Cu: 'B'}
for fn in ["work-g16.kicad_pcb", "cleanup.kicad_pcb"]:
    b = p.LoadBoard(fn)
    print("==", fn)
    seen = set()
    for t in b.GetTracks():
        if str(t.GetNetname()) != 'SWDIO': continue
        s = t.GetStart(); e = t.GetEnd()
        if t.Type() == p.PCB_VIA_T:
            if 81.5 < s.x/MM < 84: print("  VIA", round(s.x/MM,3), round(s.y/MM,3))
            continue
        if (81.5 < s.x/MM < 84 and 123 < s.y/MM < 126) or (81.5 < e.x/MM < 84 and 123 < e.y/MM < 126):
            key = (LAYN.get(t.GetLayer(), '?'), round(s.x/MM,3), round(s.y/MM,3), round(e.x/MM,3), round(e.y/MM,3))
            if key not in seen: seen.add(key); print("  ", key, "w", round(t.GetWidth()/MM,2))
