#!/usr/bin/env python3
"""Geometry step 10c: slide trade-off s in {8, 8.5, 9}: band extent, best row
centre + min pad cover, notch windows for MH_21 holes inside Main."""
import json, math, os
import numpy as np
from shapely.geometry import Polygon, MultiPolygon, Point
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
    return Polygon([(cx + dx * ca - dy * sa, cy + dx * sa + dy * ca)
                    for dx, dy in ((-w/2, -h/2), (w/2, -h/2), (w/2, h/2), (-w/2, h/2))])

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
j3_asm = np.array([13.98, 16.64]); j2_asm = np.array([-16.29, 16.19])
ax_r = j3_asm - anchor_a; ax_r /= np.linalg.norm(ax_r)
ax_l = j2_asm - np.array([-34.092, 11.098]); ax_l /= np.linalg.norm(ax_l)
ed_r = np.array([-0.1906, -0.9817]); ed_l = np.array([0.1906, -0.9817])
org_r = np.array(main_asm([115.97, 81.16])); dir_r = np.array([0.1906, 0.9817])
org_l = np.array(main_asm([81.72, 80.71])); dir_l = np.array([-0.1906, 0.9817])
nin_r = np.array([-0.9817, 0.1906]); nin_l = np.array([0.9817, 0.1906])
PITCH, PW, PL = 1.27, 0.80, 4.60

pad_by_ref = {}
for fp in E["main"]["fps"]:
    rs = [padrect(p) for p in fp["pads"]]
    if rs: pad_by_ref[fp["ref"]] = unary_union(rs)
pads_no_j = unary_union([u for r, u in pad_by_ref.items() if r not in ("J2", "J3")])

mh = {}
for key, wasmf in (("wing_r", wingr_asm), ("wing_l", wingl_asm)):
    mh[key] = [(f["ref"], np.array(wasmf(f["pos"]))) for f in E[key]["fps"] if f["ref"].startswith("MH_21")]

for s in (8.0, 8.5, 9.0):
    print(f"\n=== slide {s} ===")
    for name, wp, ax, gap, ed, org, d, nin, key in (
            ("R", wr_poly, ax_r, 13.80, ed_r, org_r, dir_r, nin_r, "wing_r"),
            ("L", wl_poly, ax_l, 11.45, ed_l, org_l, dir_l, nin_l, "wing_l")):
        sh = ax * (gap + 4.0) + ed * s
        wps = shp_translate(wp, xoff=sh[0], yoff=sh[1])
        ov = main_poly.intersection(wps)
        polys = list(ov.geoms) if isinstance(ov, MultiPolygon) else [ov]
        band = min(polys, key=lambda q: abs(q.centroid.y - 19.5))
        us = [float((np.array(pt) - org) @ d) for pt in band.exterior.coords]
        # best u_c: scan
        best = None
        for u_c in np.arange(7.0, 12.01, 0.25):
            mins = []
            for k in range(14):
                ce = org + d * (u_c + (6.5 - k) * PITCH)
                c = ce + nin * (PL / 2)
                rect = Polygon([tuple(c + d * sx * PW / 2 + nin * sy * PL / 2) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
                mins.append(rect.intersection(wps).area / PW)
            m = min(mins)
            if best is None or m > best[1]: best = (u_c, m, mins)
        print(f"{name}: band u [{min(us):.2f},{max(us):.2f}] len {max(us)-min(us):.2f} | best u_c {best[0]:.2f} min cover {best[1]:.2f} | covers {[round(x,2) for x in best[2]]}")
        for ref, c0 in mh[key]:
            c = c0 + sh
            if main_poly.contains(Point(c)):
                cb = Point(c[0] + 100.0, c[1] + 70.0)
                dpad = pads_no_j.distance(cb)
                print(f"   {ref} inside Main at board ({cb.x:.2f},{cb.y:.2f}); nearest pad {dpad:.2f} -> notch r in [1.10, {dpad - 0.50:.2f}]")
            else:
                print(f"   {ref} outside Main (edge dist {main_poly.exterior.distance(Point(c)):.2f})")
