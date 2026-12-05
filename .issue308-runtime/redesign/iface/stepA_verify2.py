import json, os, sys
import pcbnew as p
BOARD = os.path.expanduser("~/workspace/projects/he-piantor-interfacedesign/hardware/kicad/qualification/issue-292-wmain/wmain.kicad_pcb")
D = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "design.json")))
MM = 1e6
b = p.LoadBoard(BOARD)
ok = True
for fp in b.GetFootprints():
    ref = str(fp.GetReference())
    if ref not in ("JINT_R", "JINT_L"): continue
    side = "R" if ref == "JINT_R" else "L"
    en = "MUX_EN1" if side == "R" else "MUX_EN0"
    for pad in fp.Pads():
        n = int(pad.GetNumber())
        want = D["sides"][side]["pads"][n - 1]
        net = en if want["net"] == "EN" else want["net"]
        pos = pad.GetPosition()
        bb = pad.GetEffectiveShape(p.B_Cu).BBox()
        w = (bb.GetRight() - bb.GetLeft()) / MM; h = (bb.GetBottom() - bb.GetTop()) / MM
        cx = (bb.GetLeft() + bb.GetRight()) / 2 / MM; cy = (bb.GetTop() + bb.GetBottom()) / 2 / MM
        good = (abs(pos.x / MM - want["centre_main"][0]) < 0.01 and abs(pos.y / MM - want["centre_main"][1]) < 0.01
                and str(pad.GetNetname()) == net and abs(w - 4.668) < 0.02 and abs(h - 1.662) < 0.02
                and abs(cx - want["centre_main"][0]) < 0.01 and abs(cy - want["centre_main"][1]) < 0.01)
        if not good:
            ok = False
            print(f"{ref} pad {n}: pos ({pos.x/MM:.3f},{pos.y/MM:.3f}) want {want['centre_main']} bbox {w:.3f}x{h:.3f} centre ({cx:.3f},{cy:.3f}) net {pad.GetNetname()}")
    print(ref, "checked, orient", fp.GetOrientationDegrees())
print("PAD GEOMETRY+SHAPE OK" if ok else "MISMATCH")
if "--save" in sys.argv and ok:
    zf = p.ZONE_FILLER(b); zf.Fill(b.Zones()); b.Save(BOARD); print("refilled + saved")
