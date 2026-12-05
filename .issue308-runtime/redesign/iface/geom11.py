#!/usr/bin/env python3
"""FINAL interface design (design.json v2):
pose = axis shift (gap+4.0) + slide 8.5 along edge; lap 3.94.
Pad rows: 14 x (0.8 x 4.6) @1.27, row centre u=9.25 from each Main edge run's
north end. Main outline unchanged; U1 stays; L MH_21_2 covered by a B.Cu
no-copper rule area (disc r1.60) instead of an outline notch."""
import json, math, os
import numpy as np
from shapely.geometry import Polygon, MultiPolygon, Point, box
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

R_W = rot(-11.0); R_Wi = np.linalg.inv(R_W)
anchor_b = np.array([40.80, 88.00]); anchor_a = np.array([34.092, 11.098])
T_W = anchor_a - R_W @ anchor_b
def wingr_asm(p): return tuple(R_W @ np.array(p) + T_W)
def wingl_asm(p):
    q = wingr_asm((200.0 - p[0], p[1])); return (-q[0], q[1])
def wingr_board(p): return tuple(R_Wi @ (np.array(p) - T_W))
def wingl_board(p):
    q = wingr_board((-p[0], p[1])); return (200.0 - q[0], q[1])
def main_asm(p): return (p[0] - 100.0, p[1] - 70.0)

main_poly = poly([main_asm(p) for p in E["main"]["outline"]])
wr_poly = poly([wingr_asm(p) for p in E["wing_r"]["outline"]])
wl_poly = poly([wingl_asm(p) for p in E["wing_l"]["outline"]])
j3_asm = np.array([13.98, 16.64]); j2_asm = np.array([-16.29, 16.19])
ax_r = j3_asm - anchor_a; ax_r /= np.linalg.norm(ax_r)
ax_l = j2_asm - np.array([-34.092, 11.098]); ax_l /= np.linalg.norm(ax_l)
ed_r = np.array([-0.1906, -0.9817]); ed_l = np.array([0.1906, -0.9817])
SLIDE = 8.5
shift_r = ax_r * (13.80 + 4.0) + ed_r * SLIDE
shift_l = ax_l * (11.45 + 4.0) + ed_l * SLIDE
wr_s = shp_translate(wr_poly, xoff=shift_r[0], yoff=shift_r[1])
wl_s = shp_translate(wl_poly, xoff=shift_l[0], yoff=shift_l[1])

LANES = ["GND", "MUX_OUT_C", "GND", "MUX_OUT_B", "GND", "MUX_OUT_A", "GND",
         "EN", "MUX_A2", "MUX_A1", "GND", "MUX_A0", "GND", "HALL_3V3"]
PITCH, PW, PL, UC = 1.27, 0.80, 4.60, 9.25
edges = {"R": (np.array([115.97, 81.16]), np.array([0.1906, 0.9817]), np.array([-0.9817, 0.1906])),
         "L": (np.array([81.72, 80.71]), np.array([-0.1906, 0.9817]), np.array([0.9817, 0.1906]))}
design = {"slide": SLIDE, "lap_nominal": 4.0, "shift_r": list(map(float, shift_r)), "shift_l": list(map(float, shift_l)),
          "lanes_k0_south_to_k13_north": LANES, "pitch": PITCH, "pad_w": PW, "pad_l": PL, "u_centre": UC, "sides": {}}
for side, (p0, dsouth, nin) in edges.items():
    wps = wr_s if side == "R" else wl_s
    to_board = wingr_board if side == "R" else wingl_board
    sh = shift_r if side == "R" else shift_l
    centre_edge = p0 + dsouth * UC
    pads = []
    for k in range(14):
        c_edge = centre_edge + dsouth * (6.5 - k) * PITCH
        c = c_edge + nin * (PL / 2)
        rect = Polygon([tuple(c + dsouth * sx * PW / 2 + nin * sy * PL / 2) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
        rect_asm = poly([main_asm(pt) for pt in rect.exterior.coords])
        cover = rect_asm.intersection(wps).area / PW
        a = main_asm(c)
        wb = to_board((a[0] - sh[0], a[1] - sh[1]))
        pads.append({"k": k, "net": LANES[k], "centre_main": [round(float(c[0]), 4), round(float(c[1]), 4)],
                     "centre_wing": [round(float(wb[0]), 4), round(float(wb[1]), 4)], "cover_mm": round(float(cover), 3)})
    design["sides"][side] = {"edge_p0": list(map(float, p0)), "dir_south": list(map(float, dsouth)),
                             "normal_in": list(map(float, nin)), "pads": pads}
    print(side, "covers:", [p["cover_mm"] for p in pads])
    print(side, "wing pad centres x range:", min(p["centre_wing"][0] for p in pads), max(p["centre_wing"][0] for p in pads),
          "y:", min(p["centre_wing"][1] for p in pads), max(p["centre_wing"][1] for p in pads))

# L MH_21_2 hole in Main board coords + R MH_21_1 outside check
for key, wasmf, sh in (("wing_r", wingr_asm, shift_r), ("wing_l", wingl_asm, shift_l)):
    for f in E[key]["fps"]:
        if f["ref"].startswith("MH_21"):
            c = np.array(wasmf(f["pos"])) + sh
            cb = (c[0] + 100.0, c[1] + 70.0)
            inside = main_poly.contains(Point(c))
            print(key, f["ref"], "asm", c.round(2), "main-board", tuple(round(v, 2) for v in cb), "inside Main:", inside)
            if key == "wing_l" and inside:
                design["l_mh21_keepout"] = {"centre_main_board": [round(float(cb[0]), 3), round(float(cb[1]), 3)], "rule_area_r": 1.60, "min_copper_dist": 1.35}

# assembly metrics
print("Wing-Wing distance:", round(wr_s.distance(wl_s), 2))
print("Wing north tips asm y:", round(wr_s.bounds[1], 2), round(wl_s.bounds[1], 2))
print("assembly bbox:", (round(min(wr_s.bounds[0], wl_s.bounds[0], main_poly.bounds[0]), 2), round(min(wr_s.bounds[1], wl_s.bounds[1], main_poly.bounds[1]), 2),
      round(max(wr_s.bounds[2], wl_s.bounds[2], main_poly.bounds[2]), 2), round(max(wr_s.bounds[3], wl_s.bounds[3], main_poly.bounds[3]), 2)))
bay = box(-24.25, -64.37, 24.25, -8.37)
print("Wing cap bay rect [-24.25..24.25]x[-64.37..-8.37]: R", round(wr_s.intersection(bay).area), "L", round(wl_s.intersection(bay).area))
json.dump(design, open(os.path.join(HERE, "design.json"), "w"), indent=1)
print("saved design.json v2")
