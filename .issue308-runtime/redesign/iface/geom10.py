#!/usr/bin/env python3
"""Geometry step 10: window along-extents at final pose; row placement inside
both windows; per-pad lap verification. Pad rect must reach its own board edge
and be covered by the other board for >= 3.0 mm of its length."""
import json, math, os
import numpy as np
from shapely.geometry import Polygon, MultiPolygon, Point
from shapely.ops import unary_union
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

# edge axes in asm: R edge dir (southward) and origin = Main NE edge north end (asm)
org_r = np.array(main_asm([115.97, 81.16])); dir_r = np.array([0.1906, 0.9817])
org_l = np.array(main_asm([81.72, 80.71])); dir_l = np.array([-0.1906, 0.9817])

for name, wps, org, d in (("R", wr_s, org_r, dir_r), ("L", wl_s, org_l, dir_l)):
    ov = main_poly.intersection(wps)
    polys = sorted(list(ov.geoms) if isinstance(ov, MultiPolygon) else [ov], key=lambda q: -q.area)
    win = polys[0]
    us = [float((np.array(p) - org) @ d) for p in win.exterior.coords]
    print(name, "window area", round(win.area, 1), "along-extent u in [%.2f, %.2f] (len %.2f)" % (min(us), max(us), max(us) - min(us)))

# per-pad lap as a function of row centre u_c: pad rect in asm, covered length
PITCH, PW, PL = 1.27, 0.80, 4.60
def pad_rect_asm(org, d, nin, u_ck, k):
    ce = org + d * (u_ck + (6.5 - k) * PITCH)   # edge point
    c = ce + nin * (PL / 2)
    return Polygon([tuple(c + d * sx * PW / 2 + nin * sy * PL / 2) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]), c

nin_r = np.array([-0.9817, 0.1906]); nin_l = np.array([0.9817, 0.1906])
print("\nu_c scan: min covered length over 14 pads (Main pad covered by Wing / Wing pad covered by Main)")
for u_c in (10.0, 12.0, 13.0, 14.0, 15.0, 16.0, 18.0):
    out = []
    for org, d, nin, wps in ((org_r, dir_r, nin_r, wr_s), (org_l, dir_l, nin_l, wl_s)):
        mins = []
        for k in range(14):
            rect, c = pad_rect_asm(org, d, nin, u_c, k)
            cov = rect.intersection(wps).area / PW
            mins.append(cov)
        out.append(min(mins))
    print(f"u_c={u_c:5.1f}  R min cover {out[0]:.2f}   L min cover {out[1]:.2f}")

# detailed per-pad at candidate u_c values
for u_c in (13.0, 14.0):
    print(f"\nper-pad covered length at u_c={u_c}:")
    for nm, org, d, nin, wps in (("R", org_r, dir_r, nin_r, wr_s), ("L", org_l, dir_l, nin_l, wl_s)):
        covs = []
        for k in range(14):
            rect, c = pad_rect_asm(org, d, nin, u_c, k)
            covs.append(round(rect.intersection(wps).area / PW, 2))
        print(nm, covs)
