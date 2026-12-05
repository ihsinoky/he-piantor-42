import pcbnew as p
MM = 1e6
b = p.LoadBoard("cleanup.kicad_pcb")
for fp in b.GetFootprints():
    if str(fp.GetReference()) == 'U1':
        for pad in fp.Pads():
            if pad.GetNumber() in ('24', '25', '31'):
                pos = pad.GetPosition()
                print("U1." + pad.GetNumber(), str(pad.GetNetname()), round(pos.x/MM,3), round(pos.y/MM,3), "layers F/B:", pad.IsOnLayer(p.F_Cu), pad.IsOnLayer(p.B_Cu), "type", pad.GetPadType() if hasattr(pad, 'GetPadType') else pad.GetAttribute())
