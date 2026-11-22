"""Freeze: record asm3d part volumes + bboxes (pre-remodel)."""
import build123d as bd
import json, os

ASM = "./asm3d"
PARTS = ("tray-left", "tray-right", "centre-infill", "shell-central",
         "north-shelf", "plate-left", "plate-right", "plunger-sw1",
         "light-pipe-dled", "latch-slider", "trackpad-cover")
out = {}
for n in PARTS:
    s = bd.import_brep(f"{ASM}/{n}.brep")
    bb = s.bounding_box()
    out[n] = dict(
        volume=round(s.volume, 3),
        solids=len(s.solids()),
        bbox=[round(bb.min.X, 3), round(bb.min.Y, 3), round(bb.min.Z, 3),
              round(bb.max.X, 3), round(bb.max.Y, 3), round(bb.max.Z, 3)])
    print(n, out[n])
json.dump(out, open("freeze-solids.json", "w"), indent=1)
print("wrote freeze-solids.json")
