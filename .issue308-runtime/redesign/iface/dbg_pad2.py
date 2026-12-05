import pcbnew as p
b = p.LoadBoard("/tmp/wmain-cleanup-backup.kicad_pcb")
MM = 1e6
for fp in b.GetFootprints():
    if str(fp.GetReference()) in ("J2", "U1"):
        print(str(fp.GetReference()), "orient", fp.GetOrientationDegrees(), "layer", fp.GetLayer())
        for pad in fp.Pads():
            if pad.GetNumber() in ("1", "2") or (str(fp.GetReference())=="U1" and pad.GetNumber() in ("1","46")):
                sh = pad.GetEffectiveShape(p.F_Cu)
                bb = sh.BBox()
                print("  pad", pad.GetNumber(), "pos", round(pad.GetPosition().x/MM,3), round(pad.GetPosition().y/MM,3),
                      "size", pad.GetSize().x/MM, pad.GetSize().y/MM,
                      "bbox", round(bb.GetLeft()/MM,3), round(bb.GetTop()/MM,3), round(bb.GetRight()/MM,3), round(bb.GetBottom()/MM,3),
                      "padorient", pad.GetOrientationDegrees())
        if str(fp.GetReference()) == "J2": break
