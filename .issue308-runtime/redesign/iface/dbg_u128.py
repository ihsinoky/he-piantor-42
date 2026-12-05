import pcbnew as p
MM = 1e6
b = p.LoadBoard("work-west.kicad_pcb")
for fp in b.GetFootprints():
    if str(fp.GetReference()) == 'U1':
        for pad in fp.Pads():
            pos = pad.GetPosition()
            if 78.6 < pos.x/MM < 80.4 and 121.8 < pos.y/MM < 124.0:
                print("U1." + pad.GetNumber(), str(pad.GetNetname()), round(pos.x/MM,3), round(pos.y/MM,3))
print("-- F tracks in (78.6-81.5, 121.8-124.2):")
seen = set()
for t in b.GetTracks():
    if t.Type() == p.PCB_VIA_T or t.GetLayer() != p.F_Cu: continue
    s = t.GetStart(); e = t.GetEnd()
    if 78.6 < s.x/MM < 81.5 and 121.8 < s.y/MM < 124.2:
        key = (str(t.GetNetname()), round(s.x/MM,2), round(s.y/MM,2), round(e.x/MM,2), round(e.y/MM,2))
        if key not in seen: seen.add(key); print("  ", key, "w", round(t.GetWidth()/MM,2))
