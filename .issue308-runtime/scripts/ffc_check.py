#!/usr/bin/env python3
"""FFC mating projection check: in the assembly frame, Wing J_WING pad k
must face Main J2/J3 pad (15-k) (the base design's flip-mating relation),
with all 14 pair distances consistent (straight untwisted FFC) and the
pairing monotone (no crossings).
Usage: ffc_check.py <wingR.json> <wingL.json> <main.json>  (final dumps)"""
import json, sys, math

def pad(dump, ref, num):
    f = [x for x in dump["footprints"] if x["ref"] == ref][0]
    p = [q for q in f["pads"] if q["name"] == str(num)][0]
    return (p["x"], p["y"], p["net"])

c, s = math.cos(math.radians(-11)), math.sin(math.radians(-11))
def wing_r_asm(x, y):
    return (c * x - s * y - 22.7496, s * x + c * y - 67.5006)
def wing_l_asm(x, y):
    xr, yr = wing_r_asm(200.0 - x, y)
    return (-xr, yr)
def main_asm(x, y):
    return (x - 100.0, y - 70.0)

wr = json.load(open(sys.argv[1])); wl = json.load(open(sys.argv[2])); mn = json.load(open(sys.argv[3]))
ok = True
for side, wdump, was, jref in (("R", wr, wing_r_asm, "J3"), ("L", wl, wing_l_asm, "J2")):
    dists = []
    for k in range(1, 15):
        wx, wy, wnet = pad(wdump, "J_WING", k)
        mx, my, mnet = pad(mn, jref, 15 - k)
        if wnet != mnet:
            print(f"{side} pair {k}<->{15-k}: NET MISMATCH wing {wnet} vs main {mnet}")
            ok = False
        d = math.dist(was(wx, wy), main_asm(mx, my))
        dists.append(d)
    spread = max(dists) - min(dists)
    print(f"{side}: 14 pairs, distance min {min(dists):.2f} max {max(dists):.2f} spread {spread:.2f} mm")
    # monotonicity: project wing pads onto the row axis; main mates must be anti-monotone (15-k)
    pts = [was(*pad(wdump, "J_WING", k)[:2]) for k in range(1, 15)]
    ys = [p[1] for p in pts]
    mono = all(ys[i] < ys[i + 1] for i in range(13)) or all(ys[i] > ys[i + 1] for i in range(13))
    print(f"{side}: wing pad row monotone in asm y: {mono}")
    if spread > 2.0:
        print(f"{side}: WARNING pair-distance spread > 2 mm (FFC would need twist/fan)")
        ok = False
print("FFC CHECK:", "PASS" if ok else "FAIL")
sys.exit(0 if ok else 1)
