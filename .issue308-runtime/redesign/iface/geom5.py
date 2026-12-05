#!/usr/bin/env python3
"""Geometry step 5: pad-accurate lobe conflicts vs lap (uses extract4 rects)."""
import json, math, os
import numpy as np
from shapely.geometry import Polygon, MultiPolygon, box
from shapely.ops import unary_union
from shapely.affinity import translate as shp_translate

HERE = os.path.dirname(os.path.abspath(__file__))
E = json.load(open(os.path.join(HERE, "extract4.json")))

def poly(pts):
    p = Polygon(pts)
    return p if p.is_valid else p.buffer(0)

def rot(deg):
    a = math.radians(deg)
    return np.array([[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]])

def padrect(p):
    cx, cy = p["c"]; w, h = p["size"]; a = math.radians(p["rot"])
    ca, sa = math.cos(a), math.sin(a)
    pts = []
    for dx, dy in ((-w/2, -h/2), (w/2, -h/2), (w/2, h/2), (-w/2, h/2)):
        pts.append((cx + dx * ca - dy * sa, cy + dx * sa + dy * ca))
    return Polygon(pts)

def main_asm(p): return (p[0] - 100.0, p[1] - 70.0)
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

fps = {}
for fp in E["main"]["fps"]:
    rects = [padrect(p) for p in fp["pads"]]
    fps[fp["ref"]] = (fp, unary_union(rects) if rects else None)

def parts(g):
    return sorted(list(g.geoms) if isinstance(g, MultiPolygon) else [g], key=lambda q: q.centroid.y)

for LAP in (3.0, 4.0):
    print(f"===== LAP {LAP}")
    for name, wp, ax, gap in (("R", wr_poly, ax_r, 13.80), ("L", wl_poly, ax_l, 11.45)):
        sh = ax * (gap + LAP)
        wps = shp_translate(wp, xoff=sh[0], yoff=sh[1])
        ov = main_poly.intersection(wps)
        ps = parts(ov)
        win, lobe_a = ps[0], ps[-1]
        lobe_b = poly([(p[0] + 100.0, p[1] + 70.0) for p in lobe_a.exterior.coords])
        cut = lobe_b.buffer(0.50)
        bad = []
        for ref, (fp, pr) in fps.items():
            if pr is None or ref in ("J2", "J3"):
                continue
            a = pr.intersection(cut).area
            if a > 1e-6:
                bad.append((ref, round(a, 3), round(pr.area, 2)))
        print(f" {name}: window {win.area:.1f} lobe {lobe_a.area:.1f}; pads∩(lobe+0.50) [ref, inter, padarea]: {bad}")
