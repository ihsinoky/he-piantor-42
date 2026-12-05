import os
import pcbnew as p
BOARD = os.path.expanduser("~/workspace/projects/he-piantor-interfacedesign/hardware/kicad/qualification/issue-292-wmain/wmain.kicad_pcb")
b = p.LoadBoard(BOARD)
MM = 1e6
for fp in b.GetFootprints():
    if str(fp.GetReference()) == "JINT_L":
        for pad in fp.Pads():
            if pad.GetNumber() in ("1", "2"):
                sh = pad.GetEffectiveShape(p.B_Cu)
                bb = sh.BBox()
                print("pad", pad.GetNumber(), "pos", pad.GetPosition().x/MM, pad.GetPosition().y/MM,
                      "size", pad.GetSize().x/MM, pad.GetSize().y/MM,
                      "shape bbox", bb.GetLeft()/MM, bb.GetTop()/MM, bb.GetRight()/MM, bb.GetBottom()/MM,
                      "orient", pad.GetOrientationDegrees())
