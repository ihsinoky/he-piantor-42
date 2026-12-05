import pcbnew as p
MM = 1e6
b = p.LoadBoard("work-g16.kicad_pcb")
for t in b.GetTracks():
    if t.Type() == p.PCB_VIA_T:
        pos = t.GetPosition()
        if abs(pos.x/MM - 77.35) < 0.2 and abs(pos.y/MM - 122.55) < 0.2:
            print("VIA", str(t.GetNetname()), round(pos.x/MM,3), round(pos.y/MM,3))
for fp in b.GetFootprints():
    for pad in fp.Pads():
        pos = pad.GetPosition()
        if abs(pos.x/MM - 77.35) < 0.3 and abs(pos.y/MM - 122.55) < 0.3 and pad.GetDrillSize().x > 0:
            print("PAD-DRILL", fp.GetReference() + "." + pad.GetNumber(), str(pad.GetNetname()), round(pos.x/MM,3), round(pos.y/MM,3))
