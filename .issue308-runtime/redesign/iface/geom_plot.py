#!/usr/bin/env python3
"""Plot Main outline + overlap parts + footprint bboxes (board coords)."""
import json, math, os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as MplPoly, Rectangle
from shapely.geometry import Polygon, MultiPolygon
from shapely.affinity import translate as shp_translate

HERE = os.path.dirname(os.path.abspath(__file__))
E = json.load(open(os.path.join(HERE, "extract3.json")))

def poly(pts):
    p = Polygon(pts)
    return p if p.is_valid else p.buffer(0)

def rot(deg):
    a = math.radians(deg)
    return np.array([[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]])

def main_board(p): return (p[0] + 100.0, p[1] + 70.0)
R_W = rot(-11.0)
anchor_b = np.array([40.80, 88.00]); anchor_a = np.array([34.092, 11.098])
T_W = anchor_a - R_W @ anchor_b
def wingr_asm(p): return tuple(R_W @ np.array(p) + T_W)
def wingl_asm(p):
    q = wingr_asm((200.0 - p[0], p[1])); return (-q[0], q[1])

main_poly_a = poly([(p[0] - 100.0, p[1] - 70.0) for p in E["main"]["outline"]])
wr_poly = poly([wingr_asm(p) for p in E["wing_r"]["outline"]])
wl_poly = poly([wingl_asm(p) for p in E["wing_l"]["outline"]])
j3_asm = np.array([13.98, 16.64]); j2_asm = np.array([-16.29, 16.19])
ax_r = j3_asm - anchor_a; ax_r /= np.linalg.norm(ax_r)
ax_l = j2_asm - np.array([-34.092, 11.098]); ax_l /= np.linalg.norm(ax_l)
LAP = 4.0
wr_s = shp_translate(wr_poly, xoff=ax_r[0] * (13.80 + LAP), yoff=ax_r[1] * (13.80 + LAP))
wl_s = shp_translate(wl_poly, xoff=ax_l[0] * (11.45 + LAP), yoff=ax_l[1] * (11.45 + LAP))

fig, ax = plt.subplots(figsize=(14, 10))
def draw(g, **kw):
    if isinstance(g, MultiPolygon):
        for q in g.geoms: draw(q, **kw)
        return
    xs, ys = g.exterior.xy
    ax.add_patch(MplPoly(np.column_stack([xs, ys]), closed=True, **kw))
draw(main_poly_a, facecolor="none", edgecolor="black", lw=1.2)
draw(wr_s, facecolor="none", edgecolor="blue", lw=0.8, linestyle="--")
draw(wl_s, facecolor="none", edgecolor="green", lw=0.8, linestyle="--")
draw(main_poly_a.intersection(wr_s), facecolor="red", alpha=0.35, edgecolor="none")
draw(main_poly_a.intersection(wl_s), facecolor="orange", alpha=0.35, edgecolor="none")
for fp in E["main"]["footprints"]:
    bb = fp["bbox"]
    ax.add_patch(Rectangle((bb[0] - 100, bb[1] - 70), bb[2] - bb[0], bb[3] - bb[1],
                           facecolor="none", edgecolor="gray", lw=0.5))
    ax.text(bb[0] - 100, bb[1] - 70 - 0.7, fp["ref"], fontsize=5, color="gray")
ax.set_aspect("equal"); ax.invert_yaxis()
ax.set_xlim(-45, 45); ax.set_ylim(75, 0)
ax.set_title("Main (black) + shifted Wings (dashed) + overlap (red R / orange L), ASM coords")
fig.savefig(os.path.join(HERE, "geom_plot.png"), dpi=110)
print("saved geom_plot.png")
