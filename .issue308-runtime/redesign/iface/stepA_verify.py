#!/usr/bin/env python3
"""Step A verify: JINT pad world positions vs design.json; then refill + save."""
import json, os, sys
import pcbnew as p

BOARD = os.path.expanduser("~/workspace/projects/he-piantor-interfacedesign/hardware/kicad/qualification/issue-292-wmain/wmain.kicad_pcb")
HERE = os.path.dirname(os.path.abspath(__file__))
D = json.load(open(os.path.join(HERE, "design.json")))
MM = 1e6
b = p.LoadBoard(BOARD)
refs = {str(fp.GetReference()): fp for fp in b.GetFootprints()}
print("J2/J3 present:", "J2" in refs, "J3" in refs, "| JINT_R/L:", "JINT_R" in refs, "JINT_L" in refs)
ok = True
for ref, side, en in (("JINT_R", "R", "MUX_EN1"), ("JINT_L", "L", "MUX_EN0")):
    fp = refs[ref]
    print(ref, "pos", fp.GetPosition().x / MM, fp.GetPosition().y / MM, "orient", fp.GetOrientationDegrees())
    for pad in fp.Pads():
        n = int(pad.GetNumber())
        want = D["sides"][side]["pads"][n - 1]
        net = en if want["net"] == "EN" else want["net"]
        pos = pad.GetPosition()
        dx = pos.x / MM - want["centre_main"][0]; dy = pos.y / MM - want["centre_main"][1]
        sz = pad.GetSize()
        good = abs(dx) < 0.01 and abs(dy) < 0.01 and str(pad.GetNetname()) == net and abs(sz.x / MM - 0.8) < 0.01 and abs(sz.y / MM - 4.6) < 0.01
        if not good:
            ok = False
            print(f"  pad {n}: at ({pos.x/MM:.3f},{pos.y/MM:.3f}) want {want['centre_main']} net {pad.GetNetname()} want {net} size ({sz.x/MM},{sz.y/MM})")
    print(ref, "pads checked")
print("PAD GEOMETRY OK" if ok else "PAD GEOMETRY MISMATCH")
if "--save" in sys.argv and ok:
    zf = p.ZONE_FILLER(b)
    zf.Fill(b.Zones())
    b.Save(BOARD)
    print("refilled + saved")
