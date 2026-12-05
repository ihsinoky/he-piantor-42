#!/usr/bin/env python3
"""Geometry step 7: along-row slide landscape.
Wing shift = FFC-axis shift (lap 4.0) + s * edge_dir (s>0 = Wing slides north).
For each s: MH21 hole positions on Main, pad clearance for a notch disc,
U_HC6 coverage, U1/CVCC lobe intersections, bay coverage, wing-wing gap."""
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
# edge dirs (asm, pointing north = decreasing y): from outline segments
ed_r = np.array([15.97 - 22.07, 11.16 - 42.57]); ed_r /= np.linalg.norm(ed_r)
ed_l = np.array([-ed_r[0], ed_r[1]])
print("edge dir R:", ed_r.round(4), "L:", ed_l.round(4))

# Main pad union by ref (board coords), excluding J2/J3
pad_by_ref = {}
all_pads = []
for fp in E["main"]["fps"]:
    rs = [padrect(p) for p in fp["pads"]]
    if rs:
        u = unary_union(rs)
        pad_by_ref[fp["ref"]] = u
        if fp["ref"] not in ("J2", "J3"):
            all_pads.append(u)
all_pads_u = unary_union(all_pads)

def wing_feat(key, ref):
    return next(f for f in E[key]["fps"] if f["ref"] == ref)

mh21 = {}
hc6 = {}
for key, wasmf in (("wing_r", wingr_asm), ("wing_l", wingl_asm)):
    mh = [f for f in E[key]["fps"] if f["ref"].startswith("MH_21")]
    mh21[key] = [(f["ref"], wasmf(f["pos"])) for f in mh]
    f6 = wing_feat(key, "U_HC6")
    bb = f6["bbox"]
    hc6[key] = poly([wasmf((bb[0], bb[1])), wasmf((bb[2], bb[1])), wasmf((bb[2], bb[3])), wasmf((bb[0], bb[3]))])

bay = box(-30.25, -64.37, 30.25, -10.0)  # approx bay rect asm (refined later if binding)
u1 = pad_by_ref["U1"]
cvcc = unary_union([pad_by_ref["CVCC1"], pad_by_ref["CVCC2"]])

print(f"{'s':>6} | {'MH21R board':>18} {'notchR':>6} | {'MH21L board':>18} {'notchL':>6} | {'HC6R':>5} {'HC6L':>5} | {'U1inLobe':>8} {'CVCC':>5} | {'bayR':>5} {'W-W':>5}")
for s in np.arange(-2.0, 20.01, 2.0):
    out = []
    for name, wp, ax, gap, ed, key in (("R", wr_poly, ax_r, 13.80, ed_r, "wing_r"),
                                       ("L", wl_poly, ax_l, 11.45, ed_l, "wing_l")):
        sh = ax * (gap + 4.0) + ed * s
        wps = shp_translate(wp, xoff=sh[0], yoff=sh[1])
        ov = main_poly.intersection(wps)
        ps = sorted(list(ov.geoms) if isinstance(ov, MultiPolygon) else [ov], key=lambda q: q.centroid.y)
        lobe_b = shp_translate(ps[-1], xoff=100.0, yoff=70.0) if len(ps) > 1 else None
        # MH21 holes: the one inside Main
        res = {}
        for ref, c0 in mh21[key]:
            c = (c0[0] + sh[0], c0[1] + sh[1])
            cb = (c[0] + 100.0, c[1] + 70.0)
            if main_poly.contains(Point(c)):
                disc = Point(cb).buffer(2.2)
                clr = all_pads_u.distance(disc)
                res[ref] = (cb, clr)
        hc = shp_translate(hc6[key], xoff=sh[0], yoff=sh[1]).intersection(main_poly).area
        bay_a = wps.intersection(bay).area
        extra = {}
        if name == "L" and lobe_b is not None:
            extra["u1"] = u1.intersection(lobe_b).area
            extra["cvcc"] = cvcc.intersection(lobe_b).area
        out.append((name, res, hc, bay_a, wps, extra))
    ww = out[0][4].distance(out[1][4])
    def fmt(res):
        if not res: return ("-", "-")
        (ref, (cb, clr)), = res.items() if len(res) == 1 else (None, (None, None))
        if cb is None: return ("multi", "")
        return (f"({cb[0]:.1f},{cb[1]:.1f})", f"{clr:.2f}")
    r_b, r_c = fmt(out[0][1]); l_b, l_c = fmt(out[1][1])
    print(f"{s:6.1f} | {r_b:>18} {r_c:>6} | {l_b:>18} {l_c:>6} | {out[0][2]:5.2f} {out[1][2]:5.2f} | "
          f"{out[1][5].get('u1', 0):8.2f} {out[1][5].get('cvcc', 0):5.2f} | {out[0][3]:5.0f} {ww:5.2f}")
