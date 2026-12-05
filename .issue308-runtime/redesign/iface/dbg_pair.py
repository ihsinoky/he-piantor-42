import pcbnew as p
MM = 1e6
b = p.LoadBoard("work-g17.kicad_pcb")
for t in b.GetTracks():
    n = str(t.GetNetname())
    if n not in ('SWDCLK', 'PAD_EN') or t.Type() == p.PCB_VIA_T: continue
    s = t.GetStart(); e = t.GetEnd()
    if t.GetLayer() != p.F_Cu: continue
    if (80 < s.x/MM < 90 and 124 < s.y/MM < 134) or (80 < e.x/MM < 90 and 124 < e.y/MM < 134):
        print(n, (round(s.x/MM,2), round(s.y/MM,2)), "->", (round(e.x/MM,2), round(e.y/MM,2)), "w", round(t.GetWidth()/MM,2))
