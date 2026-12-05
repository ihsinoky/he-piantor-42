import pcbnew as p
MM = 1e6
LAYN = {p.F_Cu: 'F', p.In1_Cu: 'In1', p.In2_Cu: 'In2', p.B_Cu: 'B'}
for fn in ["work-ledl2.kicad_pcb"]:
    b = p.LoadBoard(fn)
    seen = set()
    for t in b.GetTracks():
        if str(t.GetNetname()) != 'LED_DRV_L': continue
        s = t.GetStart(); e = t.GetEnd()
        if t.Type() == p.PCB_VIA_T:
            key = ('VIA', round(s.x/MM,2), round(s.y/MM,2))
        else:
            key = (LAYN.get(t.GetLayer(), '?'), round(s.x/MM,2), round(s.y/MM,2), round(e.x/MM,2), round(e.y/MM,2))
        if key not in seen: seen.add(key); print(key, "w", round(t.GetWidth()/MM,2) if t.Type() != p.PCB_VIA_T else '')
    for fp in b.GetFootprints():
        if fp.GetReference() == 'RLED_L':
            for pad in fp.Pads():
                pos = pad.GetPosition()
                print("RLED_L pad", pad.GetNumber(), str(pad.GetNetname()), (round(pos.x/MM,3), round(pos.y/MM,3)), "size", (round(pad.GetSize().x/MM,2), round(pad.GetSize().y/MM,2)), "layers", [LAYN.get(l,'?') for l in (p.F_Cu, p.B_Cu) if pad.IsOnLayer(l)])
