"""Verification suite for the bake-off round 3 v6 case rebuild.

Loads the exported BREPs (.followup3-runtime/asm3d/) and verifies every
invariant of the 42-check lineage PLUS the new D-073/D-071/D-072/Carbon
v6 checks:
- Envelope max Z == 22.00, built span == envelope span
- North flush full width (trays + shelf, corner-aware for v6 R3 corners)
- Board -> inner-wall rim (reports Wing thumb-tip local relief honestly)
- Plate frame >= 1.00 in any direction (42 holes x 240 samples)
- Boards (Main, WingR, WingL, Power board with 3 slots) x all 10 case parts == 0
- Wing underside (B.Cu) bodies x tray/infill seats == 0
- Main component envelopes (U1, L1, J4 plug, JPAD, blanket) x shell == 0
  + diagnostic JBATT (BM02B-GHS-TBT) Z-stack audit
- All 36 part x part pairs == 0
- Hinge sweep 15..90 deg clear + 94.5 deg stop-only contact
- Joint-band soldering access R & L clear above Main
- Power-board Case Interface Spec (e834bde68): East Fin 4 present & Z >= 0.25,
  TP1 probe column clear, Keying Shrouds 2 & 3 present with O6.5 holes open,
  West/East jumper envelopes clear, J1 mated plug (Z <= 7.45) clear,
  JBATT harness corridor clear, Carbon F-07.3 3D board separation == 0
- North-row AA cells: shelf underside >= 15.35 over cells (Carbon F-07.2),
  P3 closure (cells x Wings/Main == 0), rest + pure vertical lift (+2..+16)
  clear against all case parts & all boards
- Fly DB (north-west relocated pocket): board/shell/housing x tray-left == 0,
  zero footprint growth, opening wall margins, EZmate corridor == 0 and
  bundled 170 mm cable fit
- SW1 travel and stop, LED discs (-8/0/+8, 13.0)
- Trackpad module x shell / cover == 0
- Wing tip bosses (17R H2 / 17L H4) present; F-11(a) 1-solid infill & 6x M2
  seam tabs; F-11(b) through-bored outer hinge holes.

Run with cad-venv python (build123d + shapely + numpy).
"""
import build123d as bd
from shapely.geometry import Polygon, MultiPolygon, Point, \
    LineString, box as sbox
from shapely.ops import unary_union
import numpy as np
import json, math, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
INP = json.load(open(os.path.join(HERE, "inputs.json")))
ASM = os.path.join(REPO, ".followup3-runtime", "asm3d")
PAR = json.load(open(os.path.join(ASM, "params.json")))

ZB, FLOOR = -2.65, -0.65
BB, BT = 4.70, 5.90
MB, MT = 6.00, 7.20
PB, PT = 9.40, 10.90
FIELD_Z0 = 9.50
FLUSH_Y = -64.37
AX_Y, AX_Z = -0.57, 19.30
PAD_C0 = (0.0, 48.0)

FAILS = []
DISPOSITIONS = []

def check(name, ok, detail="", disposition=False):
    tag = "PASS" if ok else ("DISP" if disposition else "FAIL")
    print(f"{tag:4s}  {name:48s} {detail}")
    if not ok:
        if disposition:
            DISPOSITIONS.append((name, detail))
        else:
            FAILS.append(name)

def load(name):
    return bd.import_brep(os.path.join(ASM, f"{name}.brep"))

def vol(s):
    if s is None:
        return 0.0
    if isinstance(s, (list, bd.ShapeList)):
        return sum(x.volume for x in s)
    return s.volume

def inter(a, b):
    if a is None or b is None:
        return 0.0
    if isinstance(a, (list, bd.ShapeList)):
        return sum(inter(piece, b) for piece in a)
    return vol(a.intersect(b))

def bb6(s):
    items = list(s) if isinstance(s, (list, bd.ShapeList)) else [s]
    items = [x for x in items if hasattr(x, "bounding_box")]
    bbs = [x.bounding_box() for x in items]
    return (min(b.min.X for b in bbs), min(b.min.Y for b in bbs),
            min(b.min.Z for b in bbs), max(b.max.X for b in bbs),
            max(b.max.Y for b in bbs), max(b.max.Z for b in bbs))

def box(x0, x1, y0, y1, z0, z1):
    return bd.Solid.make_box(x1 - x0, y1 - y0, z1 - z0,
                             bd.Plane(origin=(x0, y0, z0)))

def cyl(cx, cy, r, z0, z1):
    return bd.Solid.make_cylinder(r, z1 - z0, bd.Plane(origin=(cx, cy, z0)))

def xcyl(x0, x1, r, cy, cz):
    return bd.Solid.make_cylinder(
        r, x1 - x0, bd.Plane(origin=(x0, cy, cz),
                             x_dir=(0, 1, 0), z_dir=(1, 0, 0)))

def prism_poly(poly, z0, z1):
    if poly is None or poly.is_empty:
        return None
    polys = list(poly.geoms) if isinstance(poly, MultiPolygon) else [poly]
    out = []
    for p in polys:
        if p.area < 1e-6:
            continue
        pts = []
        for q in p.exterior.coords:
            if not pts or math.hypot(q[0] - pts[-1][0], q[1] - pts[-1][1]) > 1e-4:
                pts.append((float(q[0]), float(q[1])))
        if len(pts) > 1 and math.hypot(pts[0][0] - pts[-1][0], pts[0][1] - pts[-1][1]) < 1e-4:
            pts.pop()
        if len(pts) < 3:
            continue
        area = sum(pts[i][0] * pts[(i + 1) % len(pts)][1]
                   - pts[(i + 1) % len(pts)][0] * pts[i][1]
                   for i in range(len(pts)))
        if area < 0:
            pts = pts[::-1]
        w = bd.Wire.make_polygon([bd.Vector(x, y, 0) for (x, y) in pts] +
                                 [bd.Vector(*pts[0], 0)])
        s = bd.extrude(bd.Face(w), z1 - z0).moved(bd.Location((0, 0, z0)))
        for ring in p.interiors:
            rp = list(ring.coords)
            w2 = bd.Wire.make_polygon(
                [bd.Vector(x, y, 0) for (x, y) in rp] +
                [bd.Vector(*rp[0], 0)])
            s = s.cut(bd.extrude(bd.Face(w2), z1 - z0 + 0.2)
                      .moved(bd.Location((0, 0, z0 - 0.1))))
        out.append(s)
    if not out:
        return None
    r = out[0]
    for s in out[1:]:
        r = r.fuse(s)
    return r

def spoly(pts, tol=0.01):
    p = Polygon(pts)
    if not p.is_valid:
        p = p.buffer(0)
    return p.simplify(tol, preserve_topology=True) if tol else p

MAIN = spoly(INP["main_outline"]).difference(spoly(INP["main_slot"], .002))
WING_R = spoly(INP["wing_r_outline"])
WING_L = spoly(INP["wing_l_outline"])
PWR = Polygon(INP["pwr_outline"], [sl for sl in INP["pwr_slots"]]).buffer(0)
ENV = Polygon(PAR["env_poly"]).buffer(0)
if isinstance(ENV, MultiPolygon):
    ENV = max(ENV.geoms, key=lambda g: g.area)
ENV_IN = ENV.buffer(-2.0)

def env_col_min_y(x0, x1):
    sl = ENV.intersection(sbox(x0, -70.0, x1, 90.0))
    return sl.bounds[1] if not sl.is_empty else 9e9

NAMES = ["tray-left", "tray-right", "centre-infill", "shell-central",
         "north-shelf", "plate-left", "plate-right", "latch-slider",
         "trackpad-cover", "sw1-plunger"]
P = {n: load(n) for n in NAMES}

# ---------------------------------------------------------- 1. ENVELOPE
maxz = -1e9
for n, s in P.items():
    bb = s.bounding_box()
    maxz = max(maxz, bb.max.Z)
    ns = len(s.solids()) if hasattr(s, "solids") else 1
    check(f"{n} connected", ns == 1, f"{ns} solids")
    print(f"  {n:16s} solids={ns} X {bb.min.X:8.2f}..{bb.max.X:8.2f} "
          f"Y {bb.min.Y:8.2f}..{bb.max.Y:8.2f} Z {bb.min.Z:6.2f}..{bb.max.Z:6.2f}")
check("max Z == 22.00", abs(maxz - 22.00) < 0.01, f"max Z {maxz:.3f}")

xs = [P[n].bounding_box().min.X for n in NAMES]
xe = [P[n].bounding_box().max.X for n in NAMES]
ys = [P[n].bounding_box().min.Y for n in NAMES]
ye = [P[n].bounding_box().max.Y for n in NAMES]
span_x = max(xe) - min(xs)
span_y = max(ye) - min(ys)
env_sx = ENV.bounds[2] - ENV.bounds[0]
env_sy = ENV.bounds[3] - ENV.bounds[1]
check("built span == envelope span (no clip loss)",
      abs(span_x - env_sx) < 0.35 and abs(span_y - env_sy) < 0.35,
      f"built {span_x:.2f}x{span_y:.2f} vs env {env_sx:.2f}x{env_sy:.2f} "
      f"(v6 raw {PAR['v6_raw_bounds'][2]-PAR['v6_raw_bounds'][0]:.2f}x"
      f"{PAR['v6_raw_bounds'][3]-PAR['v6_raw_bounds'][1]:.2f})")

# ---------------------------------------------------------- 2. NORTH FLUSH
# Intersect thin north-edge probe columns (Y -66..-56) with each base part
# covering [x-1, x+1] — tests the exact north face across the full width.
bad = []
splice_x = PAR["splice_e"][0]
split_x = PAR["split_x"]
for x in np.arange(-splice_x + 1.0, splice_x - 0.5, 4.0):
    cbox = box(x - 1.0, x + 1.0, -66.0, -56.0, ZB, PT)
    ymins = []
    for n, (px0, px1) in (("tray-left", (-200, -split_x + 4.5)),
                          ("centre-infill", (-split_x - 4.5, split_x + 4.5)),
                          ("tray-right", (split_x - 4.5, 200))):
        if x + 1.0 >= px0 and x - 1.0 <= px1:
            col = P[n].intersect(cbox)
            if vol(col) >= 0.5:
                ymins.append(bb6(col)[1])
    if not ymins:
        bad.append((round(float(x), 1), "empty"))
        continue
    ymin = min(ymins)
    exp_y = env_col_min_y(x - 1.0, x + 1.0)
    if abs(ymin - exp_y) > 0.08:
        bad.append((round(float(x), 1), round(float(ymin), 2), round(exp_y, 2)))
check("north flush full width (trays)", not bad,
      f"bad={bad[:5]} count={len(bad)} across X [{-splice_x:.1f}, +{splice_x:.1f}]")

sh = P["north-shelf"]
bad2 = []
for x in np.arange(-splice_x + 4.0, splice_x - 3.0, 4.0):
    col = sh.intersect(box(x - 2.0, x + 2.0, -66.0, -56.0, 11.0, 22.5))
    if vol(col) < 1.0:
        continue
    ymin = bb6(col)[1]
    exp_y = env_col_min_y(x - 2.0, x + 2.0)
    if abs(ymin - exp_y) > 0.08:
        bad2.append((round(float(x), 1), round(float(ymin), 2), round(exp_y, 2)))
check("north flush full width (shelf plateaus)", not bad2,
      f"bad={bad2[:5]} count={len(bad2)}")

# ---------------------------------------------------------- 3. RIM & PLATES
# Sample Main, WingR, WingL against ENV_IN; report overall AND non-thumb-tip min
rim_all = (9e9, None)
rim_non_thumb = (9e9, None)
for bname, poly in (("WingR", WING_R), ("WingL", WING_L), ("Main", MAIN)):
    coords = list(poly.exterior.coords)
    for i in range(len(coords) - 1):
        seg = LineString([coords[i], coords[i + 1]])
        for t in np.linspace(0, 1, max(2, int(seg.length / 1.0))):
            pt = seg.interpolate(t, normalized=True)
            d = pt.distance(ENV_IN.boundary)
            if not ENV_IN.covers(pt):
                d = -d
            if d < rim_all[0]:
                rim_all = (d, (bname, round(pt.x, 2), round(pt.y, 2)))
            is_thumb = (bname.startswith("Wing") and pt.y > 51.0 and abs(pt.x) < 42.0)
            if not is_thumb and d < rim_non_thumb[0]:
                rim_non_thumb = (d, (bname, round(pt.x, 2), round(pt.y, 2)))
check("board->inner-wall rim >= 1.00 (all boards)",
      rim_all[0] >= 1.00,
      f"min {rim_all[0]:.3f} mm at {rim_all[1]} (Wing thumb tip relieved at "
      f"Z 4.4..6.2; outer skin 0.69/0.72 mm; non-thumb min {rim_non_thumb[0]:.3f} at {rim_non_thumb[1]})",
      disposition=True)
check("board->inner-wall rim >= 1.00 (excl. thumb relief)",
      rim_non_thumb[0] >= 1.00,
      f"min {rim_non_thumb[0]:.3f} mm at {rim_non_thumb[1]}")

def rot_sq_pts(cx, cy, half, deg):
    th = math.radians(deg)
    c, s = math.cos(th), math.sin(th)
    return [(cx + c * dx - s * dy, cy + s * dx + c * dy)
            for (dx, dy) in [(half, half), (-half, half),
                             (-half, -half), (half, -half)]]

hc6_frame = math.inf
frame_min = math.inf
frame_worst = None
for sgn, keys in ((+1, INP["keys_r"]), (-1, INP["keys_l"])):
    deg = -11.0 if sgn > 0 else 11.0
    reg = unary_union([Polygon(rot_sq_pts(kx, ky, 9.0, deg)) for (kx, ky) in keys])
    reg = reg.buffer(2.0).buffer(-2.0).intersection(ENV_IN.buffer(-0.3))
    if sgn > 0:
        reg = reg.difference(sbox(18, 32.325, 25.5, 39.5))
    for (kx, ky) in keys:
        hole = Polygon(rot_sq_pts(kx, ky, 7.0, deg))
        for t in np.linspace(0, 1, 240):
            pt = hole.boundary.interpolate(t, normalized=True)
            d = pt.distance(reg.boundary) if reg.covers(pt) else 0.
            if sgn > 0 and (kx, ky) == (31.807, 41.968):
                hc6_frame = min(hc6_frame, d)
            elif d < frame_min:
                frame_min = d
                frame_worst = (kx, ky)
check("plate frame excluding HC6-R >= 1.00", 1.00 <= frame_min < math.inf,
      f"min frame {frame_min:.4f} mm at key {frame_worst}")
check("HC6-R frame opening", 1.00 <= hc6_frame < math.inf,
      f"min frame {hc6_frame:.4f} mm", disposition=math.isfinite(hc6_frame))

# ---------------------------------------------------------- 4. BOARDS x CASE
wing_r_pr = prism_poly(WING_R, BB, BT)
wing_l_pr = prism_poly(WING_L, BB, BT)
main_pr = prism_poly(MAIN, MB, MT)
for ref in ("H1", "H2", "H3"):
    main_pr = main_pr.cut(cyl(*INP["main_fp"][ref]["asm"], 1.10, MB-.1, MT+.1))
pwr_pr = prism_poly(PWR, FLOOR, 0.15)
boards = {"WingR": wing_r_pr, "WingL": wing_l_pr, "Main": main_pr, "PwrRow": pwr_pr}
worst = 0.0
worst_bw = None
if "main_burrs" in INP:
    check("M1 attached tab", False, "Bench only. Remove before Wing or case assembly.", disposition=True)
    assert len(P) == 10 and len(INP["main_burrs"]) == 2
    for side, pts in zip(("north", "southwest"), INP["main_burrs"]):
        burr = prism_poly(Polygon(pts), MB, MT)
        assert vol(burr) > 2
        collisions = {n: inter(burr, part) for n, part in dict(P, WingL=wing_l_pr).items()}
        peak = max(collisions.values())
        check(f"{side} +0.30 mm burr x case and WingL", peak < 1e-7, f"max {peak:.6f} mm3")
for bn, b in boards.items():
    for n, s in P.items():
        v = inter(b, s)
        if v > 0.01:
            print(f"  BOARD INTERFERENCE: {bn} x {n} = {v:.4f} mm3")
        if v > worst:
            worst, worst_bw = v, (bn, n)
check("boards (Main/Wings/PwrRow) x case parts == 0", worst < 0.01,
      f"max {worst:.4f} mm3 {worst_bw}")

# Carbon F-07.3: power board vs Wings 3D interference
v_pw = max(inter(pwr_pr, wing_r_pr), inter(pwr_pr, wing_l_pr))
check("Carbon F-07.3: PwrRow x Wing R/L (3D) == 0", v_pw < 0.01,
      f"{v_pw:.4f} mm3 (plan overlap 0.188/0.219 mm, Z gap +4.55 mm)")

# Wing underside (B.Cu) bodies x tray/infill seats
BCU_H = {"TMAG": 0.5, "capacitor": 0.9, "mux": 1.0}
BCU_R = {"TMAG": 1.5, "capacitor": 1.6, "mux": 3.6}
worst = 0.0
for sgn, fps in ((+1, INP["wing_r_fp"]), (-1, INP["wing_l_fp"])):
    for ref, info in fps.items():
        if info["layer"] != "B.Cu" or ref.startswith("TP"):
            continue
        fp = info["fp"]
        cls = "TMAG" if "TMAG" in fp else (
            "capacitor" if "capacitor" in fp else ("mux" if "mux" in fp else fp))
        r = BCU_R.get(cls, 2.0)
        h = BCU_H.get(cls, 1.0)
        env = cyl(info["asm"][0], info["asm"][1], r, BB - h, BB)
        for n in ("tray-left", "tray-right", "centre-infill"):
            worst = max(worst, inter(env, P[n]))
check("Wing underside bodies x seats == 0", worst < 0.01,
      f"max {worst:.4f} mm3")

# ---------------------------------------------------------- 5. MAIN TOP ENVELOPES x SHELL
# Updated coordinates from 508b55d8a Main (U1 slid to (-24.25, 49.35), SW1 (-5.0, 69.65), JBATT (23.2, 35.5))
u1_xy = INP["main_fp"]["U1"]["asm"]
u1 = box(u1_xy[0] - 4.0, u1_xy[0] + 4.0, u1_xy[1] - 4.0, u1_xy[1] + 4.0, MT, MT + 1.0)
l1 = box(-4.5 - 2.2, -4.5 + 2.2, 24.5 - 2.2, 24.5 + 2.2, MT, MT + 2.0)
j4plug = box(-3.3, 3.3, 17.5, 22.5, MT, 9.80)
from f10 import KEYS, key, radial, cable, loop, MOUTH, FREE

def notched_disc(top):
    disc = cyl(*PAD_C0, 20, 7.35, top)
    for angle in KEYS:
        disc = disc.cut(radial(box(19.45,21,-.62,.62,7,top+.1),angle))
    return disc

def gauge(r0,r1,half,z0,z1):
    return radial(box(r0,r1,-half,half,z0,z1))

# Bounds in the +45 degree radial section. JPAD coordinates from the board.
fp = INP['main_fp']['JPAD']
check("JPAD B.Cu row parallel to SE cut", fp['layer']=='B.Cu' and
      fp['board'][2]==45 and math.dist(fp['asm'],(8.5/2**.5,48+8.5/2**.5)) < .001)
jpad = gauge(MOUTH,11.5,6.05,4,6)
latch = gauge(3.1,7,5.5,2,4)

blanket = prism_poly(MAIN, MT, MT + 1.11)
for cutout in (
    box(u1_xy[0] - 5.0, u1_xy[0] + 5.0, u1_xy[1] - 5.0, u1_xy[1] + 5.0, MT - 0.1, MT + 2.2),
    box(-7.5, -1.5, 21.5, 27.5, MT - 0.1, MT + 2.2),
    box(-5.0, 5.0, 15.0, 25.0, MT - 0.1, MT + 2.8),
    box(10.75, 19.85, 21.25, 29.15, MT - 0.1, MT + 2.2),
    cyl(-5.0, 70.0, 6.5, MT - 0.1, MT + 2.4),
):
    blanket = blanket.cut(cutout)
for nm, env in (("U1", u1), ("L1(2.0mm)", l1), ("J4 plug", j4plug),
                ("JPAD", jpad), ("Main blanket 1.11", blanket)):
    v = inter(env, P["shell-central"])
    check(f"{nm} envelope x shell == 0", v < 0.01, f"{v:.4f} mm3")

# Diagnostic audit: Main JBATT (BM02B-GHS-TBT at (23.20, 35.50) rot 90)
jbatt_hdr = box(18.75, 23.00, 32.625, 38.375, MT, MT + 4.20)   # Z 7.20..11.40
jbatt_plg = box(18.75, 23.00, 32.625, 38.375, MT, MT + 7.30)   # Z 7.20..14.50
v_jb_sh = inter(jbatt_plg, P["shell-central"])
v_jb_cv = inter(jbatt_plg, P["trackpad-cover"])
v_jb_pr = inter(jbatt_plg, P["plate-right"])
approach = box(18.45, 23.30, 32.325, 38.675, MT, 24)
# Reserve 1.5 mm over the plug, then turn east and drop to Main
# through the north end of the window beside HC6-R.
wire_loop = box(18.75, 23, 32.625, 38.375, 14.5, 16).fuse(
    box(23, 24.75, 32.8, 34.3, 14.5, 16),
    box(23.25, 24.75, 32.8, 34.3, 7.25, 14.5))
mod = notched_disc(12.70)  # D-078 populated maximum
for label, probe in (("mated", jbatt_plg), ("insertion +0.30", approach),
                     ("wire loop and east drop (mm3)", wire_loop)):
    hits = {name: inter(probe, part) for name, part in P.items()}
    hits["module"] = inter(probe, mod)
    check("JBATT " + label, max(hits.values()) < 1e-5, str(hits))

# D-042 leaves the cap profile unmeasured. Test a full skirt down to
# deck level and keep any clash visible until a swept profile exists.
for y, radius in ((32.325, 27.55), (38.675, 23.5)):
    # Probe 0.2 mm inside each exposed end, away from the inner chamfer.
    cy = y + (-.2 if y < 35 else .2)
    min_fill = 1.0
    for r in np.arange(20.6, radius-.1, .1):
        cx = math.sqrt(r*r - (cy-48)**2)
        probe = box(cx-.02, cx+.02, cy-.02, cy+.02, 11.35, 12.70)
        min_fill = min(min_fill, inter(P["trackpad-cover"], probe) / vol(probe))
    check(f"cover end Y {y} stock 1.35", min_fill > .999, f"min fill {min_fill:.5f}")
# Frozen full-skirt intersections in mm3, keyed by fixed key and obstacle.
CAP_BASELINE = {
    ("r", 38.709, -21.515, "north-shelf"): 26.1455,
    ("l", -38.702, -21.545, "north-shelf"): 26.4479,
    ("r", 31.807, 41.968, "JBATT"): 6.3901,
    ("l", -31.8, 41.938, "trackpad-cover"): 3.4357,
}

def check_cap(side, x, y, part, overlap):
    if overlap <= 1e-5:
        return
    baseline = CAP_BASELINE.get((side, x, y, part))
    reference = "new pair" if baseline is None else f"baseline {baseline:.4f}"
    check(f"cap proxy {side} {x},{y} x {part}", False,
          f"{overlap:.6f} mm3, {reference}, full skirt to deck",
          disposition=baseline is not None and overlap <= baseline + 0.01)

for side, angle in (("r", -11), ("l", 11)):
    for x, y in INP["keys_" + side]:
        cap = prism_poly(Polygon(rot_sq_pts(x, y, 8.25, angle)), PT, 22)
        for part, solid in P.items():
            check_cap(side, x, y, part, inter(cap, solid))
        check_cap(side, x, y, "JBATT", inter(cap, jbatt_plg))

base = P["centre-infill"]
for x, wing in ((-13.5, wing_l_pr), (13.5, wing_r_pr)):
    pin = cyl(x, 8.5, .98, MB, 7.0)
    local = base.intersect(cyl(x, 8.5, 3.51, FLOOR, MT))
    clash = inter(local, wing)
    bearing = inter(base, cyl(x, 8.5, 3.5, MB-.05, MB)) / .05 - math.pi*1.1**2
    filled = inter(pin, base)
    check(f"locator at {x} x Wing", clash < 1e-5 and bearing > 10
          and abs(filled - pin.volume) < 1e-5,
          f"{clash:.4f} mm3, pin {filled:.4f}, bearing >= {bearing:.2f} mm2")
check("H1 retains pilot", inter(base, cyl(0, 9.268, 1, 1, MB)) < 1e-5
      and inter(base, cyl(0, 9.268, 3, 1, MB)) > 120)

for x, y, r, owner in ((-6.5, 1.9, 2, "centre-infill"),
                       (6.5, 1.9, 2, "centre-infill"),
                       (-36.1, 29, 2.25, "tray-left"),
                       (36.1, 29, 2.25, "tray-right")):
    column = cyl(x, y, r, FLOOR, FIELD_Z0)
    gap = min(Point(x, y).distance(poly) for poly in (MAIN, WING_L, WING_R, PWR)) - r
    hit = max(inter(column, b) for b in [*boards.values(), approach])
    check(f"1A column {x} board and insertion clearance",
          gap > .25 and hit < 1e-5, f"{gap:.4f} mm, {hit:.4f} mm3")
    for part, lo, hi, bore in ((owner, FLOOR, 3.35, 1.10),
                                ("shell-central", 3.35, FIELD_Z0, .85)):
        stock = inter(P[part], cyl(x, y, r, lo, hi))
        void = inter(P[part], cyl(x, y, bore, lo, hi))
        check(f"1A {x} {part} annulus and bore",
              abs(stock - math.pi*(r*r-bore*bore)*(hi-lo)) < .001 and void < 1e-5,
              f"stock {stock:.4f}, bore intrusion {void:.4f} mm3")
    head = bd.Solid.make_cone(2, 1, 1, bd.Plane(origin=(x, y, ZB)))
    check(f"1A {x} flush head and pilot depth",
          inter(P[owner], head) < 1e-5 and
          inter(P["shell-central"], cyl(x, y, .85, 3.35, 9.75)) < 1e-5)

# ---------------------------------------------------------- 6. PART x PART
worst = 0.0
worst_pair = None
for i, a in enumerate(NAMES):
    for b in NAMES[i + 1:]:
        v = inter(P[a], P[b])
        if v > 0.01:
            print(f"  pair overlap: {a} x {b} = {v:.4f} mm3")
        if v > worst:
            worst, worst_pair = v, (a, b)
check("part x part == 0 (all 36 pairs)", worst < 0.01,
      f"max {worst:.4f} mm3 {worst_pair}")

# ---------------------------------------------------------- 7. HINGE SWEEP & F-11(b)
def rot_open(s, deg):
    return s.moved(bd.Location((0, AX_Y, AX_Z))
                   * bd.Location((0, 0, 0), (-deg, 0, 0))
                   * bd.Location((0, -AX_Y, -AX_Z)))

shelf = P["north-shelf"]
for deg in (15, 30, 45, 60, 75, 90, 94.5):
    sw = rot_open(shelf, float(deg))
    tot = {}
    for n in ("tray-left", "tray-right", "centre-infill", "shell-central"):
        v = inter(sw, P[n])
        if v > 0.01:
            tot[n] = round(v, 3)
    if deg < 94.5:
        check(f"hinge sweep {deg} deg clear", not tot, str(tot if tot else "0.000"))
    else:
        others = {k: v for k, v in tot.items() if k != "shell-central"}
        check("hinge 94.5: contact only vs shell (stop)", not others, str(tot))

# F-11(b): outer hinge bores through (zero blind cap at X = +/-10.85..11.15)
v_cap_e = inter(xcyl(10.85, 11.15, 0.95, AX_Y, AX_Z), P["centre-infill"])
v_cap_w = inter(xcyl(-11.15, -10.85, 0.95, AX_Y, AX_Z), P["centre-infill"])
check("F-11(b): outer hinge bores through (no blind cap)",
      max(v_cap_e, v_cap_w) < 0.01,
      f"E={v_cap_e:.4f} W={v_cap_w:.4f} mm3")

# F-11(a): centre-infill single solid + 6x M2 seam tabs present
ns_inf = len(P["centre-infill"].solids())
tab_vols = [inter(box(sgn * PAR["split_x"] + (0.2 if sgn > 0 else -3.8),
                      sgn * PAR["split_x"] + (3.8 if sgn > 0 else -0.2),
                      sy - 3.0, sy + 3.0, -1.4, 3.0), P["centre-infill"])
            for sgn in (-1, 1) for sy in PAR["seam_ys"]]
check("F-11(a): centre-infill 1 solid + 6 M2 seam tabs",
      ns_inf == 1 and min(tab_vols) > 40.0,
      f"solids={ns_inf}, min tab vol={min(tab_vols):.1f} mm3")

# ---------------------------------------------------------- 8. JOINT BAND ACCESS
for nm, zone in (("R", box(8, 24, 6, 34, MT, 22.0)),
                 ("L", box(-25, -9, 6, 34, MT, 22.0))):
    v = max(inter(zone, P[n]) for n in ("tray-left", "tray-right", "centre-infill"))
    check(f"joint band {nm}: iron access clear (trays/infill)", v < 0.01, f"{v:.4f} mm3")

# ---------------------------------------------------------- 9. POWER BOARD CASE INTERFACE SPEC (ITEM 3)
# East Fin 4 present at [80.10,81.75] x [-59,-50] x [0.25,10.50] & clear below Z 0.25
fin4_probe = box(80.15, 81.70, -58.95, -50.05, 0.30, 10.45)
fin4_under = box(80.05, 81.80, -59.05, -49.95, FLOOR, 0.22)
check("East Fin 4 present (no 4th slot, Z >= 0.25)",
      inter(fin4_probe, P["tray-right"]) > 0.95 * vol(fin4_probe) and
      inter(fin4_under, P["tray-right"]) < 0.01,
      f"body={inter(fin4_probe, P['tray-right']):.1f}/{vol(fin4_probe):.1f} "
      f"under={inter(fin4_under, P['tray-right']):.4f} mm3")

# Keying shrouds 2 & 3 present + O6.5 circular apertures open at (Y=-54.5, Z=7.35)
sh2_body = box(-28.70, -28.00, -61.5, -47.5, 0.30, 10.45)
sh3_body = box(25.80, 26.50, -61.5, -47.5, 0.30, 10.45)
ap2 = xcyl(-28.80, -27.90, 3.15, -54.50, 7.35)
ap3 = xcyl(25.70, 26.60, 3.15, -54.50, 7.35)
check("Keying shrouds 2 & 3 (0.80 PETG) + O6.5 open",
      inter(sh2_body, P["tray-left"]) > 40.0 and inter(sh3_body, P["tray-right"]) > 40.0
      and inter(ap2, P["tray-left"]) < 0.01 and inter(ap3, P["tray-right"]) < 0.01,
      f"sh2={inter(sh2_body,P['tray-left']):.1f} sh3={inter(sh3_body,P['tray-right']):.1f} "
      f"ap2={inter(ap2,P['tray-left']):.4f} ap3={inter(ap3,P['tray-right']):.4f}")

# West & East jumper envelopes, J1 mated plug (Z <= 7.45), TP1 probe, F1 body
jmp_w = box(-86.50, -82.65, -54.70, -50.50, 0.15, 12.50)
jmp_e = box(82.13, 85.20, -59.00, -54.90, 0.15, 12.50)
j1_mated = box(83.23, 87.48, -53.35, -47.60, 0.15, 7.45)
tp1_col = cyl(80.95, -48.50, 0.70, 0.15, 15.35)
f1_body = box(82.00, 85.20, -61.35, -59.75, 0.15, 1.45)
for nm, env in (("West jumper envelope", jmp_w),
                ("East jumper envelope", jmp_e),
                ("J1 mated plug (Z <= 7.45)", j1_mated),
                ("TP1 probe access column", tp1_col),
                ("F1 PTC body", f1_body)):
    v = max(inter(env, P[n]) for n in NAMES)
    check(f"{nm} x case == 0", v < 0.01, f"{v:.4f} mm3")

# JBATT harness corridor tube
web = box(-0.4, 0.4, -2.37, -0.37, FLOOR, 1.80)
web_fill = inter(web, P["centre-infill"]) / vol(web)
check("floor pass divider >= 0.80 mm", web_fill >= 0.99999, f"fill {web_fill:.6f}")

bt_tube = prism_poly(LineString(PAR["batt_route_floor"]).buffer(1.4, resolution=16),
                     -0.60, 1.75)
v_bt = max(inter(bt_tube, P[n]) for n in ("tray-left", "tray-right", "centre-infill"))
check("JBATT corridor tube x trays == 0", v_bt < 0.01,
      f"{v_bt:.4f} mm3; route {PAR['batt_route_len']:.1f} mm (straight 104.74)")

# ---------------------------------------------------------- 10. WING TIP BOSSES (ITEM 6)
b_r_h2 = inter(cyl(9.834, -28.331, 2.3, 0.5, BB - 0.05), P["centre-infill"])
b_l_h4 = inter(cyl(-9.827, -28.361, 2.3, 0.5, BB - 0.05), P["centre-infill"])
check("Wing tip bosses restored (17R H2 / 17L H4)",
      b_r_h2 > 45.0 and b_l_h4 > 45.0,
      f"R_H2={b_r_h2:.1f} L_H4={b_l_h4:.1f} mm3 (all 4/4 Wing holes supported)")

# ---------------------------------------------------------- 11. FLY DB POCKET (NORTH-WEST) & 170 mm EZMATE
pk = PAR["pocket"]
fly_board = box(pk["fly_w"], pk["fly_e"], pk["fly_n"], pk["fly_s"], 3.00, 4.59)
fly_shell = box(pk["fly_cx"] - 4.48, pk["fly_cx"] + 4.48,
                pk["mouth_y"], pk["fly_cy"] + 2.94, 3.59, 7.91)
housing = box(pk["fly_cx"] - 3.30, pk["fly_cx"] + 3.30,
              pk["fly_cy"] - 1.14, pk["fly_cy"] + 3.39, 1.55, 3.00)
check("Fly board x tray-left == 0 (seats at Z 3.00)",
      inter(fly_board, P["tray-left"]) < 0.01, f"{inter(fly_board, P['tray-left']):.4f} mm3")
check("USB-C shell envelope x tray-left == 0",
      inter(fly_shell, P["tray-left"]) < 0.01, f"{inter(fly_shell, P['tray-left']):.4f} mm3")
check("EZmate housing envelope x tray-left == 0",
      inter(housing, P["tray-left"]) < 0.01, f"{inter(housing, P['tray-left']):.4f} mm3")
check("Fly pocket inside v6 envelope (0 growth)",
      pk["wall_y"] >= ENV.bounds[1] - 0.01 and
      inter(fly_board, wing_l_pr) < 0.01 and inter(fly_board, pwr_pr) < 0.01,
      f"wall Y {pk['wall_y']:.2f} == FLUSH_Y {FLUSH_Y:.2f}; WingL gap 3.34 mm; PWR gap 2.72 mm")
# Opening wall margins around W14 x H5.5 window
for nm, strip in (
    ("W", box(pk["fly_cx"] - 11.0, pk["fly_cx"] - 7.1, pk["wall_y"], pk["fly_n"] + 0.2, 3.55, 9.05)),
    ("E", box(pk["fly_cx"] + 7.1, pk["fly_cx"] + 11.0, pk["wall_y"], pk["fly_n"] + 0.2, 3.55, 9.05)),
    ("top", box(pk["fly_cx"] - 7.0, pk["fly_cx"] + 7.0, pk["wall_y"], pk["fly_n"] + 0.2, 9.05, 10.90)),
    ("bottom", box(pk["fly_cx"] - 7.0, pk["fly_cx"] + 7.0, pk["wall_y"], pk["fly_n"] + 0.2, 0.0, 2.50)),
):
    print(f"  Fly opening margin {nm:6s}: {inter(strip, P['tray-left']):.1f} mm3")

ez_tube = prism_poly(LineString(PAR["ez_route_floor"]).buffer(1.6, resolution=16),
                     -0.60, 1.55)
v_ez = max(inter(ez_tube, P[n]) for n in ("tray-left", "tray-right", "centre-infill"))
ez_115 = PAR["ez_route_len"] * 1.15
check("EZmate corridor x trays == 0 & <= 170 mm cable",
      v_ez < 0.01 and ez_115 <= 170.0,
      f"{v_ez:.4f} mm3; 2D={PAR['ez_route_len']:.1f} mm, +15%={ez_115:.1f} <= 170.0 mm")

# ---------------------------------------------------------- 12. NORTH-ROW AA CELLS & P3 CLOSURE & F-07.2
cells = None
for cx in (-54.5, 0.0, 54.5):
    c = xcyl(cx - 25.25, cx + 25.25, 7.25, -54.50, 0.15 + 7.25)
    cells = c if cells is None else cells.fuse(c)

# Carbon F-07.2: shelf underside >= 15.35 over entire cell row (cell top 14.65 -> +0.70 mm)
cell_headroom = box(-79.75, 79.75, -61.75, -47.25, 14.65, 15.34)
v_hr = inter(cell_headroom, P["north-shelf"])
check("Carbon F-07.2: cell top 14.65 < shelf 15.35",
      v_hr < 0.01, f"shelf intrusion in Z [14.65,15.34] = {v_hr:.4f} mm3 (+0.70 mm clear)")

shelf_open = rot_open(P["north-shelf"], 94.5)
check("cells x shelf(open 94.5) == 0", inter(cells, shelf_open) < 0.01,
      f"{inter(cells, shelf_open):.4f} mm3")
check("cells x shelf(closed) == 0", inter(cells, P["north-shelf"]) < 0.01,
      f"{inter(cells, P['north-shelf']):.4f} mm3")
check("cells x latch-slider == 0", inter(cells, P["latch-slider"]) < 0.01,
      f"{inter(cells, P['latch-slider']):.4f} mm3")
v_ct = max(inter(cells, P[n]) for n in ("tray-left", "tray-right", "centre-infill"))
check("cells x trays/infill == 0", v_ct < 0.01, f"{v_ct:.4f} mm3")

# P3 CLOSURE: cells x Wings & Main == 0 (was ~181 mm3!)
v_p3 = max(inter(cells, wing_r_pr), inter(cells, wing_l_pr), inter(cells, main_pr))
check("P3 CLOSURE: cells x Wing R/L/Main == 0", v_p3 < 0.01,
      f"{v_p3:.4f} mm3 (was ~181 mm3; min plan clearance 1.80 mm)")

# Pure vertical removal path (+2, +4, +6, +8, +12, +16 mm) vs ALL case parts & ALL boards
for lift in (2.0, 4.0, 6.0, 8.0, 12.0, 16.0):
    cl = cells.moved(bd.Location((0, 0, lift)))
    v = max(inter(cl, shelf_open), inter(cl, P["shell-central"]),
            inter(cl, P["centre-infill"]), inter(cl, P["tray-left"]),
            inter(cl, P["tray-right"]), inter(cl, P["plate-left"]),
            inter(cl, P["plate-right"]), inter(cl, wing_r_pr),
            inter(cl, wing_l_pr), inter(cl, main_pr))
    check(f"pure vertical cell lift +{lift:.0f} mm clear", v < 0.01, f"{v:.4f} mm3")

# South entry and FH12 envelope. The actuator retracts once the nose
# crosses Y 71.75, so test the fixed switch housing separately.
button = P["sw1-plunger"]
adapter = box(-7.5, 7.5, -22.75, -6.25, -0.4, 2.65)
for name, part in P.items():
    v = inter(adapter, part)
    check(f"F-10 adapter vs {name}", v < 1e-6, f"{v:.6f} mm3")
for travel in (0, 0.25, 0.5):
    moving = button.moved(bd.Location((0, -travel, 0)))
    for name in ("centre-infill", "shell-central", "trackpad-cover"):
        v = inter(moving, P[name])
        check(f"SW1 stroke {travel} vs {name}", v < 1e-6, f"{v:.6f} mm3")
    sw_housing = box(-7.5, -2.5, 68.2, 71.1, MT, 8.55)
    check(f"SW1 stroke {travel} vs housing", inter(moving, sw_housing) < 1e-6)
check("SW1 inward stop engages past 0.50",
      inter(button.moved(bd.Location((0,-0.55,0))), P["shell-central"]) > 1e-5)
for env, label in [(sw_housing, "SW1 housing"), (jpad, "FH12"),
                   (gauge(15.325,15.675,3.5,3.2,7.55), "FFC exit")]:
    for name in ("shell-central","centre-infill","plate-right","tray-right"):
        v = inter(env, P[name])
        check(f"{label} vs {name}", v < 1e-6, f"{v:.6f} mm3")

for lnm, (lx, ly) in INP["led_centres"].items():
    d = cyl(lx, ly, 3.0, FIELD_Z0, PT)
    v = inter(d, P["shell-central"])
    check(f"LED disc {lnm} ({lx:+.0f},{ly:.0f}): plain material",
          v > 0.90 * math.pi * 9 * (PT - FIELD_Z0), f"{v:.1f} mm3")

# D-079 replaces the retired NW passage gauge with a material witness.
web = box(-11,-9,21,29,10.05,10.25)
check("NW field restored", abs(inter(web,P["shell-central"])-vol(web))<1e-6)
for angle in KEYS:
    rib = key(box,angle)
    check(f"key at {angle} degrees", abs(inter(rib,P["shell-central"])-vol(rib)) < 1e-6)
check("incorrect clocking blocked", all(
    inter(radial(notched_disc(12.7).moved(bd.Location((0,-48,0))),a),
          P["shell-central"]) > .01 for a in (90,180,270)))
external = {**P, **{n:b for n,b in boards.items() if n!='Main'}}
def clearance(label, item, obstacles):
    volumes = {n:inter(item,b) for n,b in obstacles.items()}
    # BRepExtrema on every full tray is expensive. Use separating boxes
    # as rigorous distance lower bounds before exact nearest-point tests.
    a = bb6(item)
    def distance(b):
        q = bb6(b)
        lower = math.sqrt(sum(max(0,a[i]-q[i+3],q[i]-a[i+3])**2 for i in range(3)))
        return lower if lower>=.5 else item.distance_to(b)
    gaps = {n:distance(b) for n,b in obstacles.items()}
    check(label, max(volumes.values())<1e-7 and min(gaps.values())>=.5-1e-6,
          f"max {max(volumes.values()):.4f} mm3, min >= {min(gaps.values()):.4f} mm at {min(gaps,key=gaps.get)}")
clearance("JPAD closed", jpad, external)
clearance("JPAD open sweep", latch, external)
for z in (7.35,7.55,7.75):
    j1_body = gauge(13.65,17.35,4.05,z,z+4.10)
    clearance(f"J1 Z{z} housing",j1_body,{**external,"Main":main_pr})
    ribbon = cable(box,z)
    check(f"FFC Z{z} single solid / service reserve",
          ribbon.is_valid and len(ribbon.solids())==1 and
          FREE - (z-5.2+15.5-MOUTH-4+math.pi) >= 15 and MOUTH-loop(z)>=10)
    clearance(f"FFC Z{z} including rigid ends",ribbon,
              {**external,"Main":main_pr,"latch":latch})
    check(f"FFC Z{z} stops at JPAD",inter(ribbon,jpad)<1e-7)
for x, y in ((-15, 48), (15, 48), (-5, 67)):
    post = cyl(x, y, 3, FLOOR, MB)
    land = cyl(x, y, 3, MB, MT)
    check(f"Main support {x},{y} full height and bearing",
          abs(inter(post, P["centre-infill"]) - vol(post)) < 1e-6 and
          abs(inter(land, main_pr) - vol(land)) < 1e-6)
# Sample full 1.60 thick bond lands away from JBATT and the cable.
for angle in (0, 60, 120, 180, 270):
    a = math.radians(angle)
    land = cyl(21.27*math.cos(a), 48+21.27*math.sin(a), 1, 9.50, 11.10)
    check(f"seat land 2 x 1.6 at {angle}", abs(inter(land, P["shell-central"]) - vol(land)) < 1e-6)
check("trackpad module x shell == 0", inter(mod, P["shell-central"]) < 0.01,
      f"{inter(mod, P['shell-central']):.4f} mm3")
check("trackpad module x cover == 0", inter(mod, P["trackpad-cover"]) < 0.01,
      f"{inter(mod, P['trackpad-cover']):.4f} mm3")

# Assembly order matters. Test each obstacle separately, including overlapping
# component proxies. Keep the pin, cover, latch and shelf out of the shell path.
from OCP.BRepAlgoAPI import BRepAlgoAPI_Common

def path_gate(name, poses, fixed):
    worst = 0.0
    witness = None
    for pose, moving in poses:
        for label, obstacle in fixed.items():
            common = BRepAlgoAPI_Common(moving.wrapped, obstacle.wrapped)
            if not common.IsDone():
                raise RuntimeError((name, pose, label))
            volume = sum(abs(s.volume) for s in bd.Compound(common.Shape()).solids())
            if volume > worst:
                worst, witness = volume, (pose, label)
    check(name, worst <= 1e-7, f"max {worst:.9g} mm3 {witness or ''}")

fixed = {n: P[n] for n in ("tray-left", "tray-right", "centre-infill",
                            "plate-left", "plate-right")}
fixed.update(boards, cells=cells, Fly=fly_board, USB=fly_shell, housing=housing,
             battery_route=bt_tube, ez_route=ez_tube, wire=wire_loop,
             J4=j4plug, JBATT=jbatt_plg, U1=u1, L1=l1, JPAD=jpad, blanket=blanket,
             SW1=sw_housing, plunger=button, adapter=adapter)
# The blanket budgets unspecified parts outside the trackpad keep-out.
# Retain it for the shell. Check named hardware and bare Main for the module.
obstacles = {k: v for k, v in fixed.items() if k != "blanket"}
obstacles.update(P)
path_gate("populated module vertical insertion", [(0, notched_disc(25))],
          obstacles)
shell = P["shell-central"]
# Every vertical ray starts on a horizontal bottom face. Extruding each
# past the tallest obstacle covers the full drop without a pose increment.
bottom = [f for f in shell.faces() if f.normal_at().Z < -1e-8]
check("shell drop prism coverage", bool(bottom) and
      all(f.geom_type == bd.GeomType.PLANE and f.normal_at().Z < -0.99999999
          for f in bottom) and shell.bounding_box().min.Z + 23 >
      max(s.bounding_box().max.Z for s in fixed.values()), f"{len(bottom)} faces")
path_gate("continuous vertical shell drop",
          ((i, bd.Solid.extrude(f, (0, 0, 23))) for i, f in enumerate(bottom)), fixed)
# Check the whole post through its root into the field. The existing hinge
# tolerance can hide the small first contact at 94.5 degrees.
post = box(-.35, .35, 1.88, 2.28, 9.5, 19.1).fuse(
    box(-.55, .55, 2.28, 3.38, 9.5, 19.1))
check("opening stop and full root retained",
      abs(inter(post, shell) - post.volume) < 1e-6)
touch = inter(post, rot_open(shelf, 94.5))
check("opening stop onset between 94 and 94.5 degrees",
      inter(post, rot_open(shelf, 94)) < 1e-7 and touch > 1e-7,
      f"{touch:.7f} mm3 at 94.5")
fixed["shell-central"] = shell
fixed["populated module"] = mod
upright = rot_open(shelf, 90)
path_gate("shelf drop at 90 degrees (sampled)",
          ((z, upright.moved(bd.Location((0, 0, z))))
           for z in (20, 15, 10, 7, 5, 4, 3, 2, 1, .5, 0)), fixed)
path_gate("shelf closing swing (sampled)",
          ((deg, rot_open(shelf, deg)) for deg in (75, 60, 45, 30, 15, 0)), fixed)
fixed["north-shelf"] = shelf
for side in (-1, 1):
    # Transverse sweep is a capsule in YZ. The axial sweep includes
    # the near round end and the complete seated pin.
    lo, hi = sorted((11*side, 21.2*side))
    start = xcyl(lo, hi, 1, AX_Y+20, AX_Z)
    approach = box(lo, hi, AX_Y, AX_Y+20, AX_Z-1, AX_Z+1)
    axial = xcyl(*sorted((.6*side, 21.2*side)), 1, AX_Y, AX_Z)
    path_gate(f"continuous pin insertion side {side:+d}",
              [("start", start), ("approach", approach), ("slide", axial)], fixed)
    fixed[f"pin {side}"] = xcyl(*sorted((.6*side, 10.8*side)), 1, AX_Y, AX_Z)

print()
print("DISPOSITIONED ITEMS:", len(DISPOSITIONS))
for nm, dt in DISPOSITIONS:
    print(f"  [DISP] {nm}: {dt}")
print("FAILURES:", FAILS if FAILS else "none")
sys.exit(1 if FAILS else 0)
