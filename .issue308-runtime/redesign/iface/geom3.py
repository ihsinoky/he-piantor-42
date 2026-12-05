#!/usr/bin/env python3
"""Geometry step 3: edge lines, U1 minimum move, lobe contents, antenna strip."""
import json, math, os
import numpy as np
from shapely.geometry import Polygon, Point, LineString, MultiPolygon, box
from shapely.ops import unary_union
from shapely.affinity import translate as shp_translate

HERE = os.path.dirname(os.path.abspath(__file__))
E = json.load(open(os.path.join(HERE, "extract3.json")))
G2 = json.load(open(os.path.join(HERE, "geom2.json")))

def poly(pts):
    p = Polygon(pts)
    return p if p.is_valid else p.buffer(0)

main_poly_b = poly(E["main"]["outline"])  # board coords
lobe_l = poly(G2["lobe_l_board"]); lobe_r = poly(G2["lobe_r_board"])

# --- long straight outline segments (board coords)
pts = E["main"]["outline"]
segs = []
for i in range(len(pts)):
    a = np.array(pts[i]); b = np.array(pts[(i + 1) % len(pts)])
    L = np.linalg.norm(b - a)
    if L > 8:
        segs.append((round(L, 2), tuple(a.round(2)), tuple(b.round(2))))
segs.sort(reverse=True)
print("long outline segments (len, a, b):")
for s in segs[:14]:
    print("  ", s)

# --- lobe contents: footprints intersecting lobes
for name, lobe in (("L", lobe_l), ("R", lobe_r)):
    print(f"--- footprints intersecting {name} lobe:")
    for fp in E["main"]["footprints"]:
        bb = fp["bbox"]
        r = box(bb[0], bb[1], bb[2], bb[3])
        inter = r.intersection(lobe).area
        if inter > 0.01:
            print(f"   {fp['ref']:8s} {fp['value'][:18]:18s} bbox∩lobe {inter:7.2f}  bbox {bb}")

# --- U1 minimum east shift: pads and body vs lobe dilated by 0.25
u1 = next(f for f in E["main"]["footprints"] if f["ref"] == "U1")
padrects = []
for p in u1["pads"]:
    w, h = p["size"]; cx, cy = p["pos"]
    padrects.append(box(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2))
pfu = unary_union(padrects)
body = box(*u1["bbox"])
cut = lobe_l.buffer(0.25)
for dx in np.arange(0, 12.01, 0.25):
    if shp_translate(pfu, xoff=dx).intersection(cut).area < 1e-9:
        print(f"U1 pads clear lobe+0.25 at dx={dx:.2f}")
        break
for dx in np.arange(0, 12.01, 0.25):
    if shp_translate(body, xoff=dx).intersection(cut).area < 1e-9:
        print(f"U1 body clear lobe+0.25 at dx={dx:.2f}")
        break
# also with dy options (north = -y)
for dy in (-3.0, -2.0, -1.0, 0.0, 1.0, 2.0):
    for dx in np.arange(0, 12.01, 0.25):
        if shp_translate(pfu, xoff=dx, yoff=dy).intersection(cut).area < 1e-9:
            print(f"U1 pads clear at dx={dx:.2f} dy={dy:+.1f}")
            break

# --- antenna strip current content check is for later; strip at dx:
for dx in (5.0, 6.0, 7.0, 8.0):
    strip = box(70.3 + dx, 128.9, 79.9 + dx, 137.9)
    inside = strip.intersection(main_poly_b).area
    print(f"antenna strip dx={dx}: in-board area {inside:.1f} of {strip.area:.1f}")
# south outline y at x range
for x in (72, 76, 80, 84, 88):
    col = LineString([(x, 100), (x, 145)]).intersection(main_poly_b)
    if not col.is_empty:
        ys = [c[1] for c in col.coords]
        print(f"  board x={x}: outline y span {min(ys):.2f}..{max(ys):.2f}")
