#!/usr/bin/env python3
"""Outline + assembly-frame geometry verification.
 - Per board: produced Edge.Cuts outline vs study polygon (area, bbox,
   symmetric Hausdorff-style deviation via sampled distances).
 - Assembly frame at +/-11 deg: Main<->Wing clearances, Wing L<->R channel,
   FFC spans from REAL connector pad-row centroids.
Usage: verify_outline.py <wingR.json> <wingL.json> <main.json>
(dump_board.py JSONs of the FINISHED boards; study polygons from
.issue308-runtime/study_polygons.json)"""
import json, sys, math, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "pylib"))
from shapely.geometry import Polygon, Point
from shapely.ops import unary_union

RT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
study = json.load(open(os.path.join(RT, "study_polygons.json")))

def board_poly(dump):
    # dump['outline'] = raw Edge.Cuts drawings; produced boards are
    # segment-only by construction -> chain endpoints into the loop.
    segs = []
    for e in dump["outline"]:
        assert e["type"] == 0, f"non-segment outline element: {e}"
        segs.append((tuple(e["a"]), tuple(e["b"])))
    def key(p):
        return (round(p[0], 4), round(p[1], 4))
    adj = {}
    for a, b in segs:
        adj.setdefault(key(a), []).append(b)
        adj.setdefault(key(b), []).append(a)
    start = segs[0][0]
    pts = [start]
    prev, cur = None, start
    for _ in range(len(segs) + 2):
        cands = [p for p in adj[key(cur)] if prev is None or key(p) != key(prev)]
        assert cands, f"chaining stuck at {cur}"
        nb = cands[0]
        if key(nb) == key(start):
            break
        pts.append(nb)
        prev, cur = cur, nb
    assert len(pts) == len(segs), f"chaining failed: {len(pts)} pts from {len(segs)} segs"
    return Polygon(pts)

def report(name, poly, ref_pts):
    ref = Polygon(ref_pts)
    print(f"{name}: area {poly.area:.1f} (study {ref.area:.1f}, delta {poly.area - ref.area:+.1f})")
    print(f"   bbox {poly.bounds} vs study {ref.bounds}")
    # deviation: sample ref vertices -> distance to produced polygon boundary & vice versa
    rb = ref.boundary; pb = poly.boundary
    d1 = max(rb.interpolate(0) .distance(pb), 0)
    devs = []
    for i in range(0, len(ref_pts)):
        devs.append(Point(ref_pts[i]).distance(pb))
    coords = list(pb.coords)
    devs2 = [Point(c).distance(rb) for c in coords[::7]]
    print(f"   max vertex deviation study->board {max(devs):.3f} mm, board->study {max(devs2):.3f} mm")
    inter = poly.intersection(ref).area
    print(f"   symmetric difference area {poly.area + ref.area - 2 * inter:.2f} mm^2")
    return poly

wr = json.load(open(sys.argv[1])); wl = json.load(open(sys.argv[2])); mn = json.load(open(sys.argv[3]))
p_wr = report("Wing R", board_poly(wr), study["wing_r_board"])
p_wl = report("Wing L", board_poly(wl), study["wing_l_board"])
p_mn = report("Main", board_poly(mn), study["main_board"])

# assembly transforms
c, s = math.cos(math.radians(-11)), math.sin(math.radians(-11))
def wing_r_asm(x, y):
    return (c * x - s * y - 22.7496, s * x + c * y - 67.5006)
def wing_l_asm(x, y):
    xr, yr = wing_r_asm(200.0 - x, y)
    return (-xr, yr)
def main_asm(x, y):
    return (x - 100.0, y - 70.0)

def xform(poly, f):
    return Polygon([f(x, y) for x, y in poly.exterior.coords])

a_wr, a_wl, a_mn = xform(p_wr, wing_r_asm), xform(p_wl, wing_l_asm), xform(p_mn, main_asm)
print(f"ASM clearance Main<->Wing R: {a_mn.distance(a_wr):.2f} mm (study 8.14)")
print(f"ASM clearance Main<->Wing L: {a_mn.distance(a_wl):.2f} mm (study 7.43)")
print(f"ASM Wing L<->Wing R min distance: {a_wl.distance(a_wr):.2f} mm")

def pad_centroid(dump, ref, nums):
    f = [x for x in dump["footprints"] if x["ref"] == ref][0]
    ps = [p for p in f["pads"] if p["name"] in nums]
    return (sum(p["x"] for p in ps) / len(ps), sum(p["y"] for p in ps) / len(ps))

nums = {str(i) for i in range(1, 15)}
wr_c = wing_r_asm(*pad_centroid(wr, "J_WING", nums))
wl_c = wing_l_asm(*pad_centroid(wl, "J_WING", nums))
j3_c = main_asm(*pad_centroid(mn, "J3", nums))
j2_c = main_asm(*pad_centroid(mn, "J2", nums))
print(f"FFC span R: Wing pad centre {tuple(round(v,2) for v in wr_c)} -> J3 {tuple(round(v,2) for v in j3_c)} = {math.dist(wr_c, j3_c):.2f} mm (study 20.87)")
print(f"FFC span L: Wing pad centre {tuple(round(v,2) for v in wl_c)} -> J2 {tuple(round(v,2) for v in j2_c)} = {math.dist(wl_c, j2_c):.2f} mm (study 18.52)")
env = unary_union([a_wr, a_wl, a_mn])
print(f"ASM envelope bbox: {env.bounds} (study outline 317.62 x 146.07)")
