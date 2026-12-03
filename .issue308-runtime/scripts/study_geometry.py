#!/usr/bin/env python3
"""Reconstruct the Round-3 study outline polygons from the study's own
construction code (wa3_design.py logic), because the polygons stored in
wa3_results.json do not match the recorded areas (Wing stored 8028 vs
recorded wingA_area 7827). Outputs board-frame polygons as JSON and
verifies area/bbox against the report (Wing 7827, bbox 36.8..160.54 x
48.4..133.54; Main 2538, asm bbox -36.19..36.19 x 4.97..71.12)."""
import json, sys
import numpy as np
from shapely.geometry import Polygon, Point, box as sbox
from shapely.ops import unary_union

RT = "/home/hatch/workspace/projects/he-piantor-wingangle/.issue296-runtime"
sys.path.insert(0, RT)
from wa_lib import chain_polygon, main_poly  # noqa

boards = json.load(open(RT + "/wa3_boards.json"))
pads = json.load(open(RT + "/wa3_pads.json"))

def disc(p, r):
    return Point(p).buffer(r, resolution=48)

# ---------------- Wing (board frame) ----------------
fps_w = {f["ref"]: f for f in boards["wing17r"]["fps"]}
key_pts = [tuple(f["pos"]) for f in boards["wing17r"]["fps"] if f["value"].startswith("TMAG")]
holes_rec = {r: tuple(fps_w[r]["pos"]) for r in ("H1", "H2", "H3", "H4")}

def envelope_of(claims, closing=5.0, margin=2.0):
    u = unary_union(claims)
    closed = u.buffer(closing, resolution=48).buffer(-closing, resolution=48)
    return closed.buffer(margin, resolution=48)

def make_wing(holes, zone_south=None):
    claims = [disc(p, 6.6) for p in key_pts] + [disc(p, 1.1) for p in holes.values()]
    env = envelope_of(claims)
    west_x, north_y, east_x = env.bounds[0], env.bounds[1], env.bounds[2]
    parts = [env, sbox(west_x, north_y, east_x, 63.0)]
    if zone_south is not None:
        parts.append(sbox(west_x, north_y, 58.34, zone_south))
    return unary_union(parts).simplify(0.25)

holes_A = dict(holes_rec); holes_A["H1"] = (44.0, 104.0)
wing = make_wing(holes_A, zone_south=110.0)
print("Wing: area %.1f (report 7827) bbox %s" % (wing.area, [round(v, 2) for v in wing.bounds]))

# ---------------- Main (asm frame) ----------------
def main_claim(ref):
    P = np.array(pads["main"][ref])
    (x0, y0), (x1, y1) = P.min(axis=0), P.max(axis=0)
    if ref.startswith("H"):
        fp = {f["ref"]: f for f in boards["main"]["fps"]}[ref]
        return disc((fp["pos"][0] - 100, fp["pos"][1] - 70), 3.1)
    if ref.startswith("J"): ax, ay = 3.5, 3.0
    elif ref.startswith("U"): ax, ay = 2.8, 2.8
    elif ref.startswith("SW"): ax, ay = 3.0, 3.0
    elif ref.startswith("TP"): ax, ay = 1.6, 1.6
    else: ax, ay = 2.2, 1.8
    return sbox(x0 - ax - 100, y0 - ay - 70, x1 + ax - 100, y1 + ay - 70)

mclaims = {ref: main_claim(ref) for ref in pads["main"]}
claims_m = [g for ref, g in mclaims.items() if ref not in ("J2", "J3")]
_u = unary_union(claims_m).buffer(1.2, resolution=48)
E = None
for r in (9.0, 12.0, 15.0, 20.0):
    Ec = _u.buffer(r, resolution=48).buffer(-r, resolution=48)
    if Ec.geom_type == "Polygon":
        E = Ec; break
assert E is not None

R11 = np.radians(11.0)
UE = np.array([np.sin(R11), np.cos(R11)]); NE = np.array([np.cos(R11), -np.sin(R11)])
UW = np.array([-np.sin(R11), np.cos(R11)]); NW = np.array([-np.cos(R11), -np.sin(R11)])

def banded_offset(poly, u, n, band=(14.0, 46.0)):
    pts = np.array(poly.exterior.coords)
    uu = pts @ u; ss = pts @ n
    sel = (uu >= band[0]) & (uu <= band[1])
    return float(np.max(ss[sel]))

o_e = banded_offset(E, UE, NE) + 0.15
o_w = banded_offset(E, UW, NW) + 0.15
print("Main edge offsets: o_e %.3f (report 13.544)  o_w %.3f (report 15.900)" % (o_e, o_w))

def edge_quad(o, u, n, band=(14.0, 46.0), depth=26.0):
    A = o * n + band[0] * u
    B = o * n + band[1] * u
    return Polygon([A, B, B - depth * n, A - depth * n])

main_new = unary_union([E, edge_quad(o_e, UE, NE), edge_quad(o_w, UW, NW)]).buffer(0)
print("Main: area %.1f (report 2538) bbox %s" % (main_new.area, [round(v, 2) for v in main_new.bounds]))

# cross-sections of Main outline at LED row (asm y) — board y = asm y + 70
from shapely.geometry import LineString
for ay in (10.0, 13.0, 16.0):
    line = LineString([(-60, ay), (60, ay)])
    inter = main_new.intersection(line)
    segs = []
    if inter.geom_type == "LineString":
        segs = [inter.bounds[0], inter.bounds[2]]
    elif inter.geom_type == "MultiLineString":
        for g in inter.geoms: segs.append((round(g.bounds[0], 2), round(g.bounds[2], 2)))
    print(f"Main outline at asm y={ay}: x extent {segs}")

wing_pts = [[round(x, 3), round(y, 3)] for x, y in wing.exterior.coords]
main_pts_asm = [[round(x, 3), round(y, 3)] for x, y in main_new.exterior.coords]
main_pts_board = [[round(x + 100, 3), round(y + 70, 3)] for x, y in main_new.exterior.coords]
json.dump({"wing_r_board": wing_pts, "main_asm": main_pts_asm, "main_board": main_pts_board,
           "o_e": o_e, "o_w": o_w},
          open("/home/hatch/workspace/projects/he-piantor-redesign308/.issue308-runtime/study_polygons.json", "w"))
print("saved study_polygons.json: wing %d pts, main %d pts" % (len(wing_pts), len(main_pts_board)))
