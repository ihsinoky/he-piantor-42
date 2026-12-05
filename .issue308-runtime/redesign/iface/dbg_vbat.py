import pcbnew as p
MM = 1e6
LAYN = {p.F_Cu: 'F', p.In2_Cu: 'In2', p.B_Cu: 'B'}
b = p.LoadBoard("work-g11.kicad_pcb")
for fp in b.GetFootprints():
    for pad in fp.Pads():
        if str(pad.GetNetname()) == 'VBAT_GATE_M':
            pos = pad.GetPosition()
            print("PAD", fp.GetReference() + "." + pad.GetNumber(), round(pos.x/MM,3), round(pos.y/MM,3))
seen = set()
for t in b.GetTracks():
    if str(t.GetNetname()) != 'VBAT_GATE_M': continue
    s = t.GetStart(); e = t.GetEnd()
    if t.Type() == p.PCB_VIA_T:
        print("VIA", round(s.x/MM,3), round(s.y/MM,3)); continue
    if 78.8 < s.x/MM < 83.2 and 122.6 < s.y/MM < 123.8 and 78.8 < e.x/MM < 83.2 and 122.6 < e.y/MM < 123.8:
        key = (LAYN.get(t.GetLayer(), '?'), round(s.x/MM,3), round(s.y/MM,3), round(e.x/MM,3), round(e.y/MM,3))
        if key not in seen: seen.add(key); print(key, "w", round(t.GetWidth()/MM,2))
