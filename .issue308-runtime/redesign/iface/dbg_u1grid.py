import pcbnew as p
MM = 1e6
b = p.LoadBoard("work-se8.kicad_pcb")
for fp in b.GetFootprints():
    if str(fp.GetReference()) == 'U1':
        for pad in fp.Pads():
            pos = pad.GetPosition()
            if pos.x/MM > 78.9 and pos.x/MM < 79.6:
                print("U1." + pad.GetNumber(), str(pad.GetNetname()), round(pos.x/MM,3), round(pos.y/MM,3))
