import pcbnew as p
MM = 1e6
b = p.LoadBoard("work-en0m3.kicad_pcb")
for fp in b.GetFootprints():
    if str(fp.GetReference()) == 'U1':
        for pad in fp.Pads():
            if pad.GetNumber() in ('16', '17', '18', '19'):
                pos = pad.GetPosition(); sz = pad.GetSize()
                print("U1." + pad.GetNumber(), str(pad.GetNetname()), round(pos.x/MM,3), round(pos.y/MM,3), "size", round(sz.x/MM,2), round(sz.y/MM,2), "orient", pad.GetOrientationDegrees())
print("-- GND F tracks near (75.5-77, 123.8-125.6):")
for t in b.GetTracks():
    if str(t.GetNetname()) != 'GND' or t.Type() == p.PCB_VIA_T: continue
    s = t.GetStart(); e = t.GetEnd()
    if t.GetLayer() == p.F_Cu and 75.5 < s.x/MM < 77.0 and 123.8 < s.y/MM < 125.6:
        print("  seg", (round(s.x/MM,2), round(s.y/MM,2)), "->", (round(e.x/MM,2), round(e.y/MM,2)), "w", round(t.GetWidth()/MM,2))
print("-- GND vias near:")
for t in b.GetTracks():
    if str(t.GetNetname()) != 'GND' or t.Type() != p.PCB_VIA_T: continue
    pos = t.GetPosition()
    if 75.0 < pos.x/MM < 78.0 and 123.0 < pos.y/MM < 126.5:
        print("  via", round(pos.x/MM,3), round(pos.y/MM,3))
