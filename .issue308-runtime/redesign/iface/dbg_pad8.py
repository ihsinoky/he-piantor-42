import pcbnew as p
MM = 1e6
b = p.LoadBoard("work-gndl8.kicad_pcb")
for fp in b.GetFootprints():
    if str(fp.GetReference()) == 'JINT_L':
        for pad in fp.Pads():
            if pad.GetNumber() in ('7', '8'):
                pos = pad.GetPosition()
                print("pad", pad.GetNumber(), "centre", round(pos.x/MM,3), round(pos.y/MM,3), "orient", pad.GetOrientationDegrees(), "size", pad.GetSize().x/MM, pad.GetSize().y/MM)
