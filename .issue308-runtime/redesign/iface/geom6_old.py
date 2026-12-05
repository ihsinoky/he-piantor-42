#!/usr/bin/env python3
"""Geometry step 6: correct retreat tests.
removed region = lobe (Main material over Wing, outside window).
new edge = lobe boundary arcs lying on the shifted Wing's boundary.
Tests per footprint: (a) pad area inside lobe; (b) pad distance to new edge < 0.50."""
import json, math, os
import numpy as np
from shapely.geometry import Polygon, MultiPolygon, LineString
from shapely.ops import unary_union
from shapely.affinity import translate as shp_translate

HERE = os.path.dirname(os.path.abspath(__file__))
E = json.load(open(os.path.join(HERE, "extract_old4.json")))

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

def main_asm(p): return (p[0] - 100.0, p[1] - 70.0)
def to_board(g):
    return shp_translate(g, xoff=100.0, yoff=70.0)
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
        win, lobe = ps[0], ps[-1]
        # new edge: lobe boundary within 0.01 of the shifted wing boundary
        lb = lobe.boundary
        wb = wps.boundary
        new_edge = lb.intersection(wb.buffer(0.01))
        ne_b = to_board(new_edge)
        lobe_b = to_board(lobe)
        print(f" {name}: lobe {lobe.area:.1f}  new-edge length {new_edge.length:.1f}")
        for ref, (fp, pr) in fps.items():
            if pr is None or ref in ("J2", "J3"):
                continue
            inside = pr.intersection(lobe_b).area
            d = pr.distance(ne_b) if not ne_b.is_empty else 9.9
            if inside > 1e-6 or d < 0.50:
                print(f"    {ref:8s} pad-in-lobe {inside:6.3f}  pad-to-newedge {d:5.2f}")
