import pcbnew as p
MM = 1e6
b = p.LoadBoard("work-g16.kicad_pcb")
seen = set()
for t in b.GetTracks():
    if t.GetLayer() != p.In2_Cu: continue
    s = t.GetStart(); e = t.GetEnd()
    if t.Type() == p.PCB_VIA_T:
        if 77 < s.x/MM < 85 and 124.6 < s.y/MM < 125.7: print("VIA", str(t.GetNetname()), round(s.x/MM,3), round(s.y/MM,3))
        continue
    if 77 < s.x/MM < 85 and 124.6 < s.y/MM < 125.7 and 77 < e.x/MM < 85 and 124.6 < e.y/MM < 125.7:
        key = (str(t.GetNetname()), round(s.x/MM,3), round(s.y/MM,3), round(e.x/MM,3), round(e.y/MM,3))
        if key not in seen: seen.add(key); print(key, "w", round(t.GetWidth()/MM,2))
