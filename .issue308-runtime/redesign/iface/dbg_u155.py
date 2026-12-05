import pcbnew as p
MM = 1e6
LAYN = {p.F_Cu: 'F', p.In1_Cu: 'In1', p.In2_Cu: 'In2', p.B_Cu: 'B'}
b = p.LoadBoard("work-g21.kicad_pcb")
for fp in b.GetFootprints():
    for pad in fp.Pads():
        pos = pad.GetPosition()
        if 73.0 < pos.x/MM < 77.0 and 119.5 < pos.y/MM < 124.0:
            print("PAD", fp.GetReference(), pad.GetNumber(), str(pad.GetNetname()), (round(pos.x/MM,3), round(pos.y/MM,3)), (round(pad.GetSize().x/MM,2), round(pad.GetSize().y/MM,2)))
seen = set()
for t in b.GetTracks():
    s = t.GetStart(); e = t.GetEnd()
    if t.Type() == p.PCB_VIA_T:
        if 73.0 < s.x/MM < 77.0 and 119.5 < s.y/MM < 124.0: print("VIA", str(t.GetNetname()), (round(s.x/MM,2), round(s.y/MM,2)))
        continue
    if (73.0 < s.x/MM < 77.0 and 119.5 < s.y/MM < 124.0) or (73.0 < e.x/MM < 77.0 and 119.5 < e.y/MM < 124.0):
        key = (str(t.GetNetname()), LAYN.get(t.GetLayer(), '?'), round(s.x/MM,2), round(s.y/MM,2), round(e.x/MM,2), round(e.y/MM,2))
        if key not in seen: seen.add(key); print("TRK", key, "w", round(t.GetWidth()/MM,2))
