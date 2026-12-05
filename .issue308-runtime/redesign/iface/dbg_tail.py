import pcbnew as p
MM = 1e6
b = p.LoadBoard("work-g17.kicad_pcb")
seen = set()
for t in b.GetTracks():
    n = str(t.GetNetname())
    if n not in ('SWDCLK', 'PAD_EN') or t.Type() == p.PCB_VIA_T or t.GetLayer() != p.F_Cu: continue
    s = t.GetStart(); e = t.GetEnd()
    if 88.0 < s.x/MM < 92.0 and 131.5 < s.y/MM < 134.0:
        key = (n, round(s.x/MM,2), round(s.y/MM,2), round(e.x/MM,2), round(e.y/MM,2))
        if key not in seen: seen.add(key); print(key, "w", round(t.GetWidth()/MM,2))
