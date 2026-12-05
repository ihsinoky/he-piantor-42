#!/usr/bin/env python3
"""Geometry step 9: FINAL design numbers for the overlap interface.
Pose: shift = axis*(gap+4.0) + edge_dir*10.0 (slide), lap ~3.95.
Pad rows: 14 pads, pitch 1.27, size 0.8 x 4.6, edge-reaching, row centre at
u=21.5 from the north end of each Main edge run (clears Wing H1 hole).
Outputs design.json with pad centres (Main board coords, Wing board coords),
lane nets, and all verification numbers."""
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

R_W = rot(-11.0)
anchor_b = np.array([40.80, 88.00]); anchor_a = np.array([34.092, 11.098])
T_W = anchor_a - R_W @ anchor_b
R_Wi = np.linalg.inv(R_W)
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
SLIDE = 10.0
shift_r = ax_r * (13.80 + 4.0) + ed_r * SLIDE
shift_l = ax_l * (11.45 + 4.0) + ed_l * SLIDE
print("shift R:", shift_r.round(3), " L:", shift_l.round(3))

# --- all Wing NPTH holes inside Main at final pose?
for key, wp, sh, wasmf in (("wing_r", wr_poly, shift_r, wingr_asm), ("wing_l", wl_poly, shift_l, wingl_asm)):
    wps = shp_translate(wp, xoff=sh[0], yoff=sh[1])
    inside = []
    for fp in E[key]["fps"]:
        for p in fp["pads"]:
            if p["drill"] > 0:
                c = wasmf(p["c"]); cs = Point(c[0] + sh[0], c[1] + sh[1])
                if main_poly.contains(cs):
                    inside.append((fp["ref"], p["num"], (round(cs.x, 2), round(cs.y, 2)), p["drill"]))
    print(key, "drilled pads inside Main at final pose:", inside)

# --- pad rows on Main (board coords)
LANES = ["GND", "MUX_OUT_C", "GND", "MUX_OUT_B", "GND", "MUX_OUT_A", "GND",
         "EN", "MUX_A2", "MUX_A1", "GND", "MUX_A0", "GND", "HALL_3V3"]  # k=0 south .. k=13 north (asm)
PITCH, PW, PL, UC = 1.27, 0.80, 4.60, 21.5
edges = {  # board coords: north end point, southward dir, inward normal
    "R": (np.array([115.97, 81.16]), np.array([0.1906, 0.9817]), np.array([-0.9817, 0.1906])),
    "L": (np.array([81.72, 80.71]), np.array([-0.1906, 0.9817]), np.array([0.9817, 0.1906])),
}
design = {"slide": SLIDE, "shift_r": list(map(float, shift_r)), "shift_l": list(map(float, shift_l)),
          "lanes": LANES, "pitch": PITCH, "pad_w": PW, "pad_l": PL, "u_centre": UC, "sides": {}}
for side, (p0, dsouth, nin) in edges.items():
    centre_edge = p0 + dsouth * UC
    pads = []
    for k in range(14):
        c_edge = centre_edge + dsouth * (6.5 - k) * PITCH
        c = c_edge + nin * (PL / 2)
        pads.append({"k": k, "net": LANES[k], "centre_board": [round(float(c[0]), 4), round(float(c[1]), 4)],
                     "edge_pt_board": [round(float(c_edge[0]), 4), round(float(c_edge[1]), 4)]})
    design["sides"][side] = {"edge_p0": list(map(float, p0)), "dir_south": list(map(float, dsouth)),
                             "normal_in": list(map(float, nin)), "pads_main": pads}
    print(side, "row centre edge pt board:", centre_edge.round(3), "pad k0 centre:", pads[0]["centre_board"], "k13:", pads[13]["centre_board"])

# --- Wing pad centres (Wing board coords) via asm coincidence
for side, key, sh, to_board in (("R", "wing_r", shift_r, wingr_board), ("L", "wing_l", shift_l, wingl_board)):
    wpads = []
    for pd_ in design["sides"][side]["pads_main"]:
        a = main_asm(pd_["centre_board"])
        wb = to_board((a[0] - sh[0], a[1] - sh[1]))
        wpads.append({"k": pd_["k"], "net": pd_["net"], "centre_board": [round(float(wb[0]), 4), round(float(wb[1]), 4)]})
    design["sides"][side]["pads_wing"] = wpads
    print(side, "wing pad k0:", wpads[0]["centre_board"], "k13:", wpads[13]["centre_board"])

# --- verify coincidence in asm (should be ~0)
for side, sh in (("R", shift_r), ("L", shift_l)):
    wasmf = wingr_asm if side == "R" else wingl_asm
    errs = []
    for pm, pw_ in zip(design["sides"][side]["pads_main"], design["sides"][side]["pads_wing"]):
        a_m = np.array(main_asm(pm["centre_board"]))
        a_w = np.array(wasmf(pw_["centre_board"])) + sh
        errs.append(np.linalg.norm(a_m - a_w))
    print(side, "pad coincidence max err (mm):", round(max(errs), 5))

# --- lap per pad: distance from Wing edge line: use Wing outline west edge segment
# Wing west edge: Wing board x ~ const line; take outline points with x < 42 (R) and fit
for key, wasmf, sh in (("wing_r", wingr_asm, shift_r), ("wing_l", wingl_asm, shift_l)):
    pts = [p for p in E[key]["outline"] if (p[0] < 42 if key == "wing_r" else p[0] > 158)]
    asm_pts = [np.array(wasmf(p)) + sh for p in pts]
    # distance from each Main pad centre (asm) to the nearest west-edge outline point chain
    from shapely.geometry import LineString
    line = LineString(sorted(asm_pts, key=lambda q: q[1]))
    ds = []
    side = "R" if key == "wing_r" else "L"
    for pm in design["sides"][side]["pads_main"]:
        a = Point(main_asm(pm["centre_board"]))
        ds.append(round(line.distance(a), 3))
    print(key, "pad centre to Wing west edge line (should be ~PL/2 - (PL-lap) = lap-2.3+... ): min/max", min(ds), max(ds))

# --- Wing H1 hole vs pads (asm): distance from hole centre to nearest pad rect
for side, key, sh, wasmf in (("R", "wing_r", shift_r, wingr_asm), ("L", "wing_l", shift_l, wingl_asm)):
    holes = []
    for fp in E[key]["fps"]:
        if fp["ref"] in ("H1", "H2", "H3", "H4"):
            c = np.array(wasmf(fp["pos"])) + sh
            holes.append((fp["ref"], c))
    for ref, c in holes:
        if main_poly.contains(Point(c)):
            dmin = 9e9
            for pm in design["sides"][side]["pads_main"]:
                a = np.array(main_asm(pm["centre_board"]))
                dmin = min(dmin, np.linalg.norm(a - c))
            print(side, ref, "hole inside Main at asm", c.round(2), "nearest pad centre dist", round(dmin, 2))

json.dump(design, open(os.path.join(HERE, "design.json"), "w"), indent=1)
print("saved design.json")
