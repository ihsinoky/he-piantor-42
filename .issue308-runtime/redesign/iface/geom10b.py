#!/usr/bin/env python3
"""Geometry step 10b: list ALL Main/Wing intersection components at final pose
(area, centroid, u-range) and scan pad coverage over u_c in [18..38]."""
import json, os
import numpy as np
from shapely.geometry import Polygon, MultiPolygon, Point
from shapely.affinity import translate as shp_translate

HERE = os.path.dirname(os.path.abspath(__file__))
E = json.load(open(os.path.join(HERE, "extract4.json")))
D = json.load(open(os.path.join(HERE, "design.json")))

def poly(pts):
    p = Polygon(pts)
    return p if p.is_valid else p.buffer(0)

def rot(deg):
    a = math.radians(deg)
    return np.array([[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]])
import math  # noqa
R_W = rot(-11.0)
anchor_b = np.array([40.80, 88.00]); anchor_a = np.array([34.092, 11.098])
T_W = anchor_a - R_W @ anchor_b
def wingr_asm(p): return tuple(R_W @ np.array(p) + T_W)
def wingl_asm(p):
    q = wingr_asm((200.0 - p[0], p[1])); return (-q[0], q[1])
def main_asm(p): return (p[0] - 100.0, p[1] - 70.0)

main_poly = poly([main_asm(p) for p in E["main"]["outline"]])
wr_poly = poly([wingr_asm(p) for p in E["wing_r"]["outline"]])
wl_poly = poly([wingl_asm(p) for p in E["wing_l"]["outline"]])
shift_r = np.array(D["shift_r"]); shift_l = np.array(D["shift_l"])
wr_s = shp_translate(wr_poly, xoff=shift_r[0], yoff=shift_r[1])
wl_s = shp_translate(wl_poly, xoff=shift_l[0], yoff=shift_l[1])
org_r = np.array(main_asm([115.97, 81.16])); dir_r = np.array([0.1906, 0.9817])
org_l = np.array(main_asm([81.72, 80.71])); dir_l = np.array([-0.1906, 0.9817])
nin_r = np.array([-0.9817, 0.1906]); nin_l = np.array([0.9817, 0.1906])

for name, wps, org, d in (("R", wr_s, org_r, dir_r), ("L", wl_s, org_l, dir_l)):
    ov = main_poly.intersection(wps)
    polys = list(ov.geoms) if isinstance(ov, MultiPolygon) else [ov]
    print(name, "components:")
    for p in sorted(polys, key=lambda q: -q.area):
        us = [float((np.array(pt) - org) @ d) for pt in p.exterior.coords]
        print(f"  area {p.area:7.1f}  centroid asm ({p.centroid.x:6.2f},{p.centroid.y:6.2f})  u [{min(us):6.2f},{max(us):6.2f}]")

PITCH, PW, PL = 1.27, 0.80, 4.60
def cover(org, d, nin, wps, u_c):
    out = []
    for k in range(14):
        ce = org + d * (u_c + (6.5 - k) * PITCH)
        c = ce + nin * (PL / 2)
        rect = Polygon([tuple(c + d * sx * PW / 2 + nin * sy * PL / 2) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
        out.append(round(rect.intersection(wps).area / PW, 2))
    return out

print("\ncoverage scan (k=0 south .. k=13 north):")
for u_c in (24.0, 26.0, 28.0, 30.0, 31.0, 32.0, 33.0, 34.0):
    cr = cover(org_r, dir_r, nin_r, wr_s, u_c)
    cl = cover(org_l, dir_l, nin_l, wl_s, u_c)
    print(f"u_c={u_c:5.1f} R min {min(cr):.2f} {cr}")
    print(f"          L min {min(cl):.2f} {cl}")
