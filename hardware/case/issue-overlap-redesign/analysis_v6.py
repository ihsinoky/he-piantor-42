"""Plan-level measurements for REPORT-bakeoff3-case-sonnet.md (items 1,4,6,8,10)."""
import json, math, os, sys
from shapely.geometry import Polygon, Point, box as sbox, LineString
from shapely.affinity import rotate
from shapely.ops import unary_union
H = os.path.dirname(os.path.abspath(__file__))
INP = json.load(open(H + "/inputs.json"))
PAR = json.load(open(H + "/../../../.bakeoff3-runtime/asm3d/params.json"))
ENV = Polygon(PAR["env_poly"]); EIN = ENV.buffer(-2.0)
M = Polygon(INP["main_outline"]).buffer(0)
WR = Polygon(INP["wing_r_outline"]).buffer(0); WL = Polygon(INP["wing_l_outline"]).buffer(0)
def cap(c, a): return rotate(sbox(c[0]-8.25, c[1]-8.25, c[0]+8.25, c[1]+8.25), a, origin=tuple(c))
caps = [cap(c, -11) for c in INP["keys_r"]] + [cap(c, 11) for c in INP["keys_l"]]
print("1. env raw area %.1f built %.1f span raw 293.21 x 142.27, built %.2f x %.2f" % (
    PAR["env_raw_area"], PAR["env_area"], ENV.bounds[2]-ENV.bounds[0], ENV.bounds[3]-ENV.bounds[1]))
d = sorted((EIN.exterior.distance(c), i) for i, c in enumerate(caps))
print("1. min cap->inner wall %.3f (target 3.2); cap->outline min %.3f; all caps inside inner wall: %s" % (
    d[0][0], ENV.exterior.distance(caps[d[0][1]]), all(EIN.contains(c) for c in caps)))
print("1. Main->inner wall min %.3f; Wing R %.3f; Wing L %.3f" % (
    EIN.exterior.distance(M), EIN.exterior.distance(WR), EIN.exterior.distance(WL)))
# 4/10c Main support
H123 = {k: INP["main_fp"][k]["asm"] for k in ("H1", "H2", "H3")}
lap = unary_union([M.intersection(WR), M.intersection(WL)])
print("4. Main∩Wing lap area %.1f mm2 (R %.1f, L %.1f)" % (lap.area, M.intersection(WR).area, M.intersection(WL).area))
for k, p in H123.items():
    print("4.", k, p, "dist to Wing R %.3f, Wing L %.3f, to Main edge %.3f" % (
        Point(p).distance(WR), Point(p).distance(WL), M.exterior.distance(Point(p))))
seat = EIN.intersection(M.buffer(3.5)).difference(M.buffer(-1.5)).intersection(sbox(-60, 26, 60, 95)).difference(unary_union([WR, WL]).buffer(0.2))
print("4/10c. south seat ledge plan area %.1f mm2, length of Main edge supported ~%.1f mm" % (seat.area, seat.area / 4.7))
sup = unary_union([Point(*p).buffer(4) for p in H123.values()] + [lap, seat.buffer(0.0)])
# farthest Main point from any support
import numpy as np
mx = 0; at = None
for x in np.arange(-37, 37, 0.5):
    for y in np.arange(4, 73, 0.5):
        p = Point(x, y)
        if M.contains(p):
            dd = p.distance(sup)
            if dd > mx: mx, at = dd, (x, y)
print("10c. farthest Main point from any support (H bosses, Wing laps, south seat): %.1f mm at %s" % (mx, at))
sup_nos = unary_union([Point(*p).buffer(4) for p in H123.values()] + [lap])
mx2 = 0; at2 = None
for x in np.arange(-37, 37, 0.5):
    for y in np.arange(4, 73, 0.5):
        p = Point(x, y)
        if M.contains(p):
            dd = p.distance(sup_nos)
            if dd > mx2: mx2, at2 = dd, (x, y)
print("10c. same WITHOUT the south seat: %.1f mm at %s; Main y-extent from H row %.1f..%.1f => cantilever %.1f" % (
    mx2, at2, 8.5, M.bounds[3], M.bounds[3]-8.5))
# 6 Wing holes
for nm, fp in (("R", INP["wing_r_fp"]), ("L", INP["wing_l_fp"])):
    for k, i in fp.items():
        if k.startswith("H"):
            p = Point(i["asm"])
            print("6. Wing", nm, k, [round(v, 2) for v in i["asm"]], "edge dist %.2f" % (WR if nm == "R" else WL).exterior.distance(p),
                  "PB plan dist %.1f" % sbox(-88, -62.2, 88, -46.8).distance(p))
# 8 Fly alt
print("8. north-wall depth between PB north edge (-62.2) and outer wall (-64.37): %.2f mm vs Fly depth 8.30 + wall 0.59 = 8.89 -> short by %.2f" % (2.17, 8.89-2.17))
fly = sbox(92.0, -62.37, 115.57, -54.07)
print("8. alt A (NE north strip, board 23.57 along X x 8.30 along Y, mouth north) plan: inside inner wall %s; dist to Wing R %.2f; to PB end (x 88) %.2f; to H4 R boss %.2f" % (
    EIN.contains(fly), fly.distance(WR), 92.0-88.0, fly.distance(Point(*INP["wing_r_fp"]["H4"]["asm"]))))
route = LineString([(103.8, -58.2), (16, 1), (0, 19.2)])
print("8. alt A cable centreline %.1f mm (+15%% = %.1f) vs bundled 170" % (route.length, route.length*1.15))
# J1/JBATT
print("3. J1->JBATT straight %.2f" % math.dist((83.03, -50.475), INP["main_fp"]["JBATT"]["asm"]))
hr = PAR["harness"]; L = LineString(hr).length
print("3. harness modelled leg %.1f + (16,1)->JBATT %.1f = %.1f mm vs 125 mm stock" % (L, math.dist((16, 1), INP["main_fp"]["JBATT"]["asm"]), L + math.dist((16, 1), INP["main_fp"]["JBATT"]["asm"])))
# seams
for x in (-6.0, 13.0):
    print("10a. seam x=%.0f length inside envelope %.1f mm" % (x, ENV.intersection(LineString([(x, -70), (x, 90)])).length))
