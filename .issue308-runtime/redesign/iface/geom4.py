#!/usr/bin/env python3
"""Geometry step 4: pad-level lobe conflicts vs lap depth; U1 move vs lap."""
import json, math, os
import numpy as np
from shapely.geometry import Polygon, Point, LineString, MultiPolygon, box
from shapely.ops import unary_union
from shapely.affinity import translate as shp_translate

HERE = os.path.dirname(os.path.abspath(__file__))
E = json.load(open(os.path.join(HERE, "extract3.json")))

def poly(pts):
    p = Polygon(pts)
    return p if p.is_valid else p.buffer(0)

def rot(deg):
    a = math.radians(deg)
    return np.array([[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]])

MAIN_T = np.array([-100.0, -70.0])
def main_asm(p): return (p[0] + MAIN_T[0], p[1] + MAIN_T[1])
def main_board(p): return (p[0] - MAIN_T[0], p[1] - MAIN_T[1])
R_W = rot(-11.0)
anchor_b = np.array([40.80, 88.00]); anchor_a = np.array([34.092, 11.098])
T_W = anchor_a - R_W @ anchor_b
def wingr_asm(p): return tuple(R_W @ np.array(p) + T_W)
def wingl_asm(p):
    q = wingr_asm((200.0 - p[0], p[1])); return (-q[0], q[1])

main_poly = poly([main_asm(p) for p in E["main"]["outline"]])
wr_poly = poly([wingr_asm(p) for p in E["wing_r"]["outline"]])
wl_poly = poly([wingl_asm(p) for p in E["wing_l"]["outline"]])
j3_asm = np.array([13.98, 16.64]); j2_asm = np.array([-16.29, 16.19])
ax_r = j3_asm - anchor_a; ax_r /= np.linalg.norm(ax_r)
ax_l = j2_asm - np.array([-34.092, 11.098]); ax_l /= np.linalg.norm(ax_l)

def parts(g):
    return sorted(list(g.geoms) if isinstance(g, MultiPolygon) else [g], key=lambda q: q.centroid.y)

# Main footprints pad rects (board coords)
fps = {}
for fp in E["main"]["footprints"]:
    rects = []
    for p in fp["pads"]:
        w, h = p["size"]; cx, cy = p["pos"]
        rects.append(box(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2))
    fps[fp["ref"]] = (fp, unary_union(rects) if rects else None)

for LAP in (3.0, 3.5, 4.0):
    print(f"===== LAP {LAP}")
    for name, wp, ax, gap in (("R", wr_poly, ax_r, 13.80), ("L", wl_poly, ax_l, 11.45)):
        sh = ax * (gap + LAP)
        wps = shp_translate(wp, xoff=sh[0], yoff=sh[1])
        ov = main_poly.intersection(wps)
        ps = parts(ov)
        win, lobe = ps[0], ps[-1]
        lobe_b = poly([main_board(p) for p in lobe.exterior.coords])
        cut = lobe_b.buffer(0.50)  # copper-to-edge rule
        bad = []
        for ref, (fp, pr) in fps.items():
            if pr is None or ref in ("J2", "J3"):
                continue
            a = pr.intersection(cut).area
            if a > 1e-6:
                bad.append((ref, round(a, 3)))
        print(f" {name}: overlap {ov.area:.1f} window {win.area:.1f} lobe {lobe.area:.1f}; pads∩(lobe+0.50): {bad}")
        if name == "L":
            fp_u1, pr_u1 = fps["U1"]
            body = box(*fp_u1["bbox"])
            for dx in np.arange(0, 12.01, 0.25):
                if shp_translate(pr_u1, xoff=dx).intersection(cut).area < 1e-9:
                    print(f"    U1 pads clear (lobe+0.50) at dx={dx:.2f}")
                    break
            cut25 = lobe_b.buffer(0.25)
            for dx in np.arange(0, 12.01, 0.25):
                if shp_translate(body, xoff=dx).intersection(cut25).area < 1e-9:
                    print(f"    U1 body clear (lobe+0.25) at dx={dx:.2f}")
                    break
