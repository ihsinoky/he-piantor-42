import pcbnew as p
MM = 1e6
b = p.LoadBoard("work-g16.kicad_pcb")
for fp in b.GetFootprints():
    if str(fp.GetReference()) == 'U1':
        for pad in fp.Pads():
            pos = pad.GetPosition()
            if 77.4 < pos.x/MM < 80.2 and 121.8 < pos.y/MM < 124.2:
                print("U1." + pad.GetNumber(), str(pad.GetNetname()) or "(nonet)", round(pos.x/MM,3), round(pos.y/MM,3))
