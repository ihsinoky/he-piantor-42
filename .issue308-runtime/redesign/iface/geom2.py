#!/usr/bin/env python3
"""Geometry step 2: lobe profiles, U1 move distance, key-21 holes, edge lines,
pad-row placement. Uses extract3.json + overlap polygons from geom1."""
import json, math, os
import numpy as np
from shapely.geometry import Polygon, Point, LineString, MultiPolygon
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
LAP = 4.0
sh_r = ax_r * (13.80 + LAP); sh_l = ax_l * (11.45 + LAP)
wr_s = shp_translate(wr_poly, xoff=sh_r[0], yoff=sh_r[1])
wl_s = shp_translate(wl_poly, xoff=sh_l[0], yoff=sh_l[1])
ov_r = main_poly.intersection(wr_s)
ov_l = main_poly.intersection(wl_s)

def parts(g):
    return list(g.geoms) if isinstance(g, MultiPolygon) else [g]
win_r = max(parts(ov_r), key=lambda g: abs(g.centroid.y - 24)) if False else None
# window = part whose centroid y is smallest (north); lobe = the other (south)
pr = sorted(parts(ov_r), key=lambda g: g.centroid.y)
pl = sorted(parts(ov_l), key=lambda g: g.centroid.y)
win_r, lobe_r = pr[0], pr[-1]
win_l, lobe_l = pl[0], pl[-1]
print("R window", round(win_r.area, 1), "lobe", round(lobe_r.area, 1))
print("L window", round(win_l.area, 1), "lobe", round(lobe_l.area, 1))

# --- L lobe east boundary profile in Main board coords, over U1 latitude
lobe_l_b = poly([main_board(p) for p in lobe_l.exterior.coords])
print("L lobe board bounds:", [round(v, 2) for v in lobe_l_b.bounds])
for y in range(118, 133, 2):
    xs = []
    line = LineString([(50, y), (110, y)])
    inter = lobe_l_b.intersection(line)
    if not inter.is_empty:
        geoms = list(inter.geoms) if hasattr(inter, "geoms") else [inter]
        xs = [(round(g.coords[0][0], 2), round(g.coords[-1][0], 2)) for g in geoms if isinstance(g, LineString)]
    print(f"  y={y}: lobe x spans {xs}")
lobe_r_b = poly([main_board(p) for p in lobe_r.exterior.coords])
print("R lobe board bounds:", [round(v, 2) for v in lobe_r_b.bounds])
for y in (115, 120, 125, 130):
    line = LineString([(90, y), (160, y)])
    inter = lobe_r_b.intersection(line)
    if not inter.is_empty:
        geoms = list(inter.geoms) if hasattr(inter, "geoms") else [inter]
        xs = [(round(g.coords[0][0], 2), round(g.coords[-1][0], 2)) for g in geoms if isinstance(g, LineString)]
        print(f"  R y={y}: lobe x spans {xs}")

# --- key21 holes + U_HC6 in shifted pose
for key, wpoly_s, wasmf in (("wing_r", wr_s, wingr_asm), ("wing_l", wl_s, wingl_asm)):
    for fp in E[key]["footprints"]:
        if fp["ref"] in ("MH_21_1", "MH_21_2") or fp["ref"].startswith("MH_21"):
            c = wasmf(fp["pos"])
            cs = (c[0] + (sh_r[0] if key == "wing_r" else sh_l[0]), c[1] + (sh_r[1] if key == "wing_r" else sh_l[1]))
            print(key, fp["ref"], "board", fp["pos"], "shifted asm", [round(v, 2) for v in cs],
                  "inside Main?", main_poly.contains(Point(cs)), "dist to Main edge", round(main_poly.exterior.distance(Point(cs)), 2))
        if fp["ref"] == "U_HC6":
            bb = fp["bbox"]
            corners = [wasmf((bb[0], bb[1])), wasmf((bb[2], bb[1])), wasmf((bb[2], bb[3])), wasfm((bb[0], bb[3]))] if False else [wasmf((bb[0], bb[1])), wasmf((bb[2], bb[1])), wasmf((bb[2], bb[3])), wasmf((bb[0], bb[3]))]
            sh = sh_r if key == "wing_r" else sh_l
            corners = [(c[0] + sh[0], c[1] + sh[1]) for c in corners]
            cp = poly(corners)
            print(key, "U_HC6 shifted bbox-poly area", round(cp.area, 2), "∩Main", round(cp.intersection(main_poly).area, 2))

# --- edge lines: Main NE/NW edge straight runs from outline points near J3/J2 rows
def edge_line(fpads):
    # fit line through connector pad centres (row direction), offset outward to outline:
    pts = np.array([p["pos"] for p in fpads if p["num"].isdigit()])
    c = pts.mean(axis=0)
    u, s, vt = np.linalg.svd(pts - c, full_matrices=False)
    d = vt[0]
    return c, d
for ref in ("J3", "J2"):
    fp = next(f for f in E["main"]["footprints"] if f["ref"] == ref)
    c, d = edge_line(fp["pads"])
    print(ref, "row centre board", c.round(3), "row dir", d.round(4))
    # distance from row centre to outline along the normal (away from board centre)
    n = np.array([-d[1], d[0]])
    bc = np.array([100.0, 105.0])
    if np.dot(n, c - bc) < 0: n = -n
    ray = LineString([tuple(c), tuple(c + n * 12)])
    inter = ray.intersection(main_poly.exterior)
    print("   normal", n.round(4), "outline hit:", [tuple(round(v, 2) for v in p) for p in (inter.coords if hasattr(inter, "coords") else [])])
    print("   centre-to-edge dist:", round(np.linalg.norm(np.array(inter.coords[-1]) - c), 3) if hasattr(inter, "coords") and len(inter.coords) else None)

json.dump({"lobe_l_board": list(lobe_l_b.exterior.coords), "lobe_r_board": list(lobe_r_b.exterior.coords),
           "win_l_asm": list(win_l.exterior.coords), "win_r_asm": list(win_r.exterior.coords),
           "shift_r": list(map(float, sh_r)), "shift_l": list(map(float, sh_l))},
          open(os.path.join(HERE, "geom2.json"), "w"))
print("saved geom2.json")
