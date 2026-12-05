#!/usr/bin/env python3
"""Assembly geometry for the overlap joint, from extract_old.json (current files).
Replicates the study transforms; computes overlap at lap=4.0, lobe split,
U1 pad-field intersection, gap profiles along the connector edges."""
import json, math, os
import numpy as np
from shapely.geometry import Polygon, Point, LineString, MultiPolygon
from shapely.ops import unary_union
from shapely.affinity import translate as shp_translate

HERE = os.path.dirname(os.path.abspath(__file__))
PYLIBS = os.path.expanduser("~/workspace/goals/he-piantor-42-keyboard-pmo/hidden_files/overlap-solder-study/pylibs")
E = json.load(open(os.path.join(HERE, "extract_old.json")))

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
anchor_b = np.array([40.80, 88.00])
anchor_a = np.array([34.092, 11.098])
T_W = anchor_a - R_W @ anchor_b
def wingr_asm(p): return tuple(R_W @ np.array(p) + T_W)
def wingl_asm(p):
    q = wingr_asm((200.0 - p[0], p[1]))
    return (-q[0], q[1])
def wingr_board(p):  # asm -> wing R board
    return tuple(np.linalg.inv(R_W) @ (np.array(p) - T_W))
def wingl_board(p):
    q = wingr_board((-p[0], p[1]))
    return (200.0 - q[0], q[1])

main_poly = poly([main_asm(p) for p in E["main"]["outline"]])
wr_poly = poly([wingr_asm(p) for p in E["wing_r"]["outline"]])
wl_poly = poly([wingl_asm(p) for p in E["wing_l"]["outline"]])
print("areas main/wr/wl:", round(main_poly.area, 2), round(wr_poly.area, 2), round(wl_poly.area, 2))
print("min gap R/L (S3 pose):", round(main_poly.distance(wr_poly), 3), round(main_poly.distance(wl_poly), 3))

# FFC axes (asm): J_WING anchor -> J3/J2 asm
j3_asm = np.array([113.98 - 100.0, 86.64 - 70.0])
j2_asm = np.array([83.71 - 100.0, 86.19 - 70.0])
jw_r = anchor_a
jw_l = np.array([-34.092, 11.098])
ax_r = j3_asm - jw_r; ax_r = ax_r / np.linalg.norm(ax_r)
ax_l = j2_asm - jw_l; ax_l = ax_l / np.linalg.norm(ax_l)
print("axis R:", ax_r.round(4), "span:", round(np.linalg.norm(j3_asm - jw_r), 3))
print("axis L:", ax_l.round(4), "span:", round(np.linalg.norm(j2_asm - jw_l), 3))

LAP = 4.0
for name, wp, ax, gap in (("R", wr_poly, ax_r, 13.80), ("L", wl_poly, ax_l, 11.45)):
    sh = ax * (gap + LAP)
    wps = shp_translate(wp, xoff=sh[0], yoff=sh[1])
    ov = main_poly.intersection(wps)
    print(f"{name}: shift {sh.round(3)} overlap area {ov.area:.1f}")
    parts = list(ov.geoms) if isinstance(ov, MultiPolygon) else [ov]
    for i, g in enumerate(parts):
        b = g.bounds
        print(f"   part{i}: area {g.area:.1f} bounds asm x[{b[0]:.2f},{b[2]:.2f}] y[{b[1]:.2f},{b[3]:.2f}]")
    json.dump({"shift": list(map(float, sh)),
               "parts": [list(g.exterior.coords) for g in parts]},
              open(os.path.join(HERE, f"overlap_{name}.json"), "w"))

# U1 pad field vs L overlap
u1 = next(f for f in E["main"]["footprints"] if f["ref"] == "U1")
pads = [(p["pos"][0], p["pos"][1]) for p in u1["pads"]]
pf = unary_union([Point(main_asm(p)).buffer(0.001) for p in pads])
# pad-field rectangle from pad rects (use pad pos + size, rot 0 assumed -> verify)
xs = [p["pos"][0] for p in u1["pads"]]; ys = [p["pos"][1] for p in u1["pads"]]
print("U1 pos", u1["pos"], "rot", u1["rot"], "bbox", u1["bbox"], "npads", len(u1["pads"]))
print("U1 pad x range", min(xs), max(xs), "y range", min(ys), max(ys))
padrects = []
for p in u1["pads"]:
    w, h = p["size"]
    cx, cy = main_asm(p["pos"])
    padrects.append(Polygon([(cx - w / 2, cy - h / 2), (cx + w / 2, cy - h / 2),
                             (cx + w / 2, cy + h / 2), (cx - w / 2, cy + h / 2)]))
pfu = unary_union(padrects)
sh_l = ax_l * (11.45 + LAP)
wl_s = shp_translate(wl_poly, xoff=sh_l[0], yoff=sh_l[1])
ovl = main_poly.intersection(wl_s)
print("U1 padfield ∩ L-overlap:", round(pfu.intersection(ovl).area, 2), "mm2")
print("U1 padfield ∩ L-lobe-only check: overlap parts above")
# J2/J3 pad rows
for ref in ("J2", "J3"):
    fp = next(f for f in E["main"]["footprints"] if f["ref"] == ref)
    print(ref, "pos", fp["pos"], "rot", fp["rot"], "bbox", fp["bbox"])
    for p in fp["pads"]:
        print("   pad", p["num"], p["net"], [round(v, 2) for v in p["pos"]], p["size"], "F" if p["F"] else "", "B" if p["B"] else "")
for ref in ("J_WING",):
    for key in ("wing_r", "wing_l"):
        fp = next(f for f in E[key]["footprints"] if f["ref"] == ref)
        print(key, ref, "pos", fp["pos"], "rot", fp["rot"], "bbox", fp["bbox"], "npads", len(fp["pads"]))
