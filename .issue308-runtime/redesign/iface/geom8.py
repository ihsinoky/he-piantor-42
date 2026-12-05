#!/usr/bin/env python3
"""Geometry step 8: fine slide scan with all decision metrics."""
import json, math, os
import numpy as np
from shapely.geometry import Polygon, MultiPolygon, Point, box
from shapely.ops import unary_union
from shapely.affinity import translate as shp_translate

HERE = os.path.dirname(os.path.abspath(__file__))
E = json.load(open(os.path.join(HERE, "extract4.json")))
CI = json.load(open(os.path.expanduser(
    "~/workspace/projects/he-piantor-caseredesign/hardware/case/issue-308-redesign/inputs.json")))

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
ed_r = np.array([-0.1906, -0.9817]); ed_l = np.array([0.1906, -0.9817])

pad_by_ref = {}
for fp in E["main"]["fps"]:
    rs = [padrect(p) for p in fp["pads"]]
    if rs: pad_by_ref[fp["ref"]] = unary_union(rs)
pads_no_j = unary_union([u for r, u in pad_by_ref.items() if r not in ("J2", "J3")])
pads_no_j_no_u1 = unary_union([u for r, u in pad_by_ref.items() if r not in ("J2", "J3", "U1")])

def feat(key, ref):
    return next(f for f in E[key]["fps"] if f["ref"] == ref)
mh = {}; hc6 = {}
for key, wasmf in (("wing_r", wingr_asm), ("wing_l", wingl_asm)):
    mh[key] = [(f["ref"], np.array(wasmf(f["pos"]))) for f in E[key]["fps"] if f["ref"].startswith("MH_21")]
    bb = feat(key, "U_HC6")["bbox"]
    hc6[key] = poly([wasmf((bb[0], bb[1])), wasmf((bb[2], bb[1])), wasmf((bb[2], bb[3])), wasmf((bb[0], bb[3]))])

keys_r = [np.array(k) for k in CI["keys_r"]]
keys_l = [np.array(k) for k in CI["keys_l"]]
disc_c = np.array([0.0, 48.0])
def key_disc(keys, sh):
    return min(np.linalg.norm(k + sh - disc_c) for k in keys) - 20.0
print("key-disc metric check s=0: R", round(key_disc(keys_r, ax_r * 17.8), 2), "L", round(key_disc(keys_l, ax_l * 15.45), 2), "(study d=4: 7.74/10.00)")

bay = box(-24.25, -64.37, 24.25, -8.37)
print("bay rect test: S3 pose R", round(wr_poly.intersection(bay).area), "d4 R", round(shp_translate(wr_poly, xoff=ax_r[0]*17.8, yoff=ax_r[1]*17.8).intersection(bay).area), "(study: 140/556)")

u1p = pad_by_ref["U1"]
print(f"\n{'s':>5} {'MH_R':>15} {'dPadR':>5} {'MH_L':>15} {'dPadL':>5} {'dPadL*':>6} {'HC6R':>4} {'HC6L':>4} {'U1∩lob':>6} {'dxU1':>4} {'keyR':>5} {'keyL':>5} {'W-W':>5} {'bayR':>4} {'tipN':>5}")
for s in (0, 4, 6, 7, 8, 9, 10, 11, 12):
    row = [f"{s:5.0f}"]
    wps_d = {}
    for name, wp, ax, gap, ed, key in (("R", wr_poly, ax_r, 13.80, ed_r, "wing_r"),
                                       ("L", wl_poly, ax_l, 11.45, ed_l, "wing_l")):
        sh = ax * (gap + 4.0) + ed * s
        wps = shp_translate(wp, xoff=sh[0], yoff=sh[1])
        wps_d[name] = (wps, sh)
        ov = main_poly.intersection(wps)
        ps = sorted(list(ov.geoms) if isinstance(ov, MultiPolygon) else [ov], key=lambda q: q.centroid.y)
        lobe_b = shp_translate(ps[-1], xoff=100.0, yoff=70.0) if len(ps) > 1 else None
        inside = []
        for ref, c0 in mh[key]:
            c = c0 + sh
            if main_poly.contains(Point(c)):
                cb = Point(c[0] + 100.0, c[1] + 70.0)
                d = pads_no_j.distance(cb)
                d2 = pads_no_j_no_u1.distance(cb) if name == "L" else d
                inside.append((cb, d, d2))
        if inside:
            cb, d, d2 = inside[0]
            row.append(f"({cb.x - 100:+.1f},{cb.y - 70:.1f})a")
            row.append(f"{d:5.2f}")
            if name == "L": row.append(f"{d2:6.2f}")
        else:
            row.append(f"{'outside':>15}")
            row.append(f"{'-':>5}")
            if name == "L": row.append(f"{'-':>6}")
        row.append(f"{shp_translate(hc6[key], xoff=sh[0], yoff=sh[1]).intersection(main_poly).area:4.1f}")
        if name == "L":
            inter = u1p.intersection(lobe_b).area if lobe_b is not None else 0.0
            row.append(f"{inter:6.2f}")
            dxu = None
            if lobe_b is not None:
                cut = lobe_b.buffer(0.50)
                for dx in np.arange(0, 6.01, 0.25):
                    if shp_translate(u1p, xoff=dx).intersection(cut).area < 1e-9:
                        dxu = dx; break
            row.append(f"{dxu if dxu is not None else -1:4.1f}")
    row.append(f"{key_disc(keys_r, wps_d['R'][1]):5.2f}")
    row.append(f"{key_disc(keys_l, wps_d['L'][1]):5.2f}")
    row.append(f"{wps_d['R'][0].distance(wps_d['L'][0]):5.2f}")
    row.append(f"{wps_d['R'][0].intersection(bay).area:4.0f}")
    row.append(f"{min(wps_d['R'][0].bounds[1], wps_d['L'][0].bounds[1]):5.1f}")
    print(" ".join(row))
print("\nMH cell shows hole centre asm + 'a' when inside Main; dPad = dist from hole centre to nearest pad rect (excl J2/J3); dPadL* also excl U1.")
print("dxU1 = min east shift for U1 pads to clear (lobe+0.50) at that slide; antenna strip east edge = 79.9+dxU1 must stay < 83.6 (SW1 pad).")
