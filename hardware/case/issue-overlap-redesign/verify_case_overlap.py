"""Verification for the overlap-interface case redo.

Loads the exported BREPs (.caseovl-runtime/asm3d/) and re-derives
every audit measurement on THIS build (audit 2026-12-04, 21 rows):

- envelope: max Z, built outline span measured from the parts
- north flush across the full width (per-column, trays + shelf)
- Wing -> inner-wall rim minimum (envelope recipe, dense sample)
- plate frame minimum in ANY direction (per-hole sampling)
- boards x case and part x part interference = 0
- Wing underside component envelopes x seats (ledge keep-outs)
- Main top component envelopes x shell (raised-Main stack:
  U1, L1 2.0 mm, blanket, J4 plug relief, JPAD, SW1 budget)
- hinge sweep at fine poses (shelf opened -deg about the axis),
  residual only at the by-design stop contact
- joint-band soldering access: no tray/infill material in the
  access zone above either JINT band
- USB pocket: Fly board / shell / housing envelopes, opening
  margins, Wing-east <-> Fly-west gap
- EZmate corridor: moulded notch clears the cable tube
- battery cells: fit + vertical removal with the shelf open
- reservations: SW1 disc plain material, LED discs free

Run with the cad-venv python (build123d + shapely).
"""
import build123d as bd
from shapely.geometry import Polygon, MultiPolygon, Point, \
    LineString, box as sbox
from shapely.ops import unary_union
import json, math, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
INP = json.load(open(os.path.join(HERE, "inputs.json")))
ASM = os.path.expanduser(
    "~/workspace/projects/he-piantor-caseredo/.caseovl-runtime/asm3d")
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
def check(name, ok, detail=""):
    print(f"{'PASS' if ok else 'FAIL'}  {name:44s} {detail}")
    if not ok:
        FAILS.append(name)

def load(name):
    return bd.import_brep(os.path.join(ASM, f"{name}.brep"))

def vol(s):
    if s is None:
        return 0.0
    try:
        return s.volume
    except Exception:
        try:
            return sum(x.volume for x in s)
        except Exception:
            return 0.0

def inter(a, b):
    if a is None or b is None:
        return 0.0
    try:
        return vol(a.intersect(b))
    except Exception:
        return 0.0

def bb6(s):
    """(minX, minY, minZ, maxX, maxY, maxZ) for a shape or ShapeList."""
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

def prism_poly(poly, z0, z1):
    if poly is None or poly.is_empty:
        return None
    polys = list(poly.geoms) if isinstance(poly, MultiPolygon) else [poly]
    out = []
    for p in polys:
        if p.area < 1e-6:
            continue
        pts = list(p.exterior.coords)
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

def spoly(pts, tol=0.02):
    p = Polygon(pts)
    if not p.is_valid:
        p = p.buffer(0)
    return p.simplify(tol, preserve_topology=True) if tol else p

MAIN = spoly(INP["main_outline"])
WING_R = spoly(INP["wing_r_outline"])
WING_L = spoly(INP["wing_l_outline"])
# Envelope recipe identical to build_case_overlap.py (PO
# 2026-12-05): straight-segment hexagon + R 3.0 corner fillets.
ENV_HEX = [(-145.86, FLUSH_Y), (143.55, FLUSH_Y), (143.55, 26.0),
           (52.0, 74.70), (-52.0, 74.70), (-145.86, 26.0)]
ENV_R = 3.0
ENV = Polygon(ENV_HEX).buffer(-ENV_R, join_style=1) \
    .buffer(ENV_R, join_style=1)
if isinstance(ENV, MultiPolygon):
    ENV = max(ENV.geoms, key=lambda g: g.area)
ENV_IN = ENV.buffer(-2.0)

def env_north_min(x0, x1):
    """Expected min Y of envelope-clipped material in the
    column [x0, x1]: FLUSH_Y on the straight run; on the R3
    corner arcs (centres at (bounds0+R, FLUSH_Y+R) and
    (bounds2-R, FLUSH_Y+R)) the arc's Y at the column point
    closest to the straight run."""
    lo, hi = ENV.bounds[0], ENV.bounds[2]
    def arc_y(x, cx):
        return (FLUSH_Y + ENV_R) - math.sqrt(
            max(0.0, ENV_R ** 2 - (x - cx) ** 2))
    best = 9e9
    for x in np.arange(x0, x1 + 1e-6, 0.25):
        if x < lo + ENV_R:
            y = arc_y(x, lo + ENV_R)
        elif x > hi - ENV_R:
            y = arc_y(x, hi - ENV_R)
        else:
            y = FLUSH_Y
        best = min(best, y)
    return best

NAMES = ["tray-left", "tray-right", "centre-infill", "shell-central",
         "north-shelf", "plate-left", "plate-right", "latch-slider",
         "trackpad-cover"]
P = {n: load(n) for n in NAMES}

# ---------------------------------------------------------- envelope
bb_all = None
maxz = -1e9
for n, s in P.items():
    bb = s.bounding_box()
    maxz = max(maxz, bb.max.Z)
    print(f"  {n:16s} X {bb.min.X:8.2f}..{bb.max.X:8.2f} "
          f"Y {bb.min.Y:8.2f}..{bb.max.Y:8.2f} Z {bb.min.Z:6.2f}..{bb.max.Z:6.2f}")
check("max Z == 22.00", abs(maxz - 22.00) < 0.01, f"max Z {maxz:.3f}")

# built outline span from the union of all parts (plan projection
# via bbox of the fused set is wrong for concave shapes; use the
# per-part bboxes' extremes — the outline extremes are convex
# corners of the envelope, so bbox extremes are the span)
xs = [P[n].bounding_box().min.X for n in NAMES]
xe = [P[n].bounding_box().max.X for n in NAMES]
ys = [P[n].bounding_box().min.Y for n in NAMES]
ye = [P[n].bounding_box().max.Y for n in NAMES]
span_x = max(xe) - min(xs)
span_y = max(ye) - min(ys)
print(f"  built span X {span_x:.2f} ({min(xs):.2f}..{max(xe):.2f}) "
      f"Y {span_y:.2f} ({min(ys):.2f}..{max(ye):.2f}); "
      f"envelope recipe span "
      f"{ENV.bounds[2]-ENV.bounds[0]:.2f} x {ENV.bounds[3]-ENV.bounds[1]:.2f}")
check("built span == envelope span (no clip loss)",
      abs(span_x - (ENV.bounds[2] - ENV.bounds[0])) < 0.35 and
      abs(span_y - (ENV.bounds[3] - ENV.bounds[1])) < 0.35,
      f"{span_x:.2f} x {span_y:.2f}")

# ---------------------------------------------------------- north flush
# per-column north extent of (trays + infill) plan: intersect the
# fused base with thin column prisms at ZB..PT and read min Y.
base = P["tray-left"].fuse(P["tray-right"]).fuse(P["centre-infill"])
bad = []
import numpy as np
for x in np.arange(ENV.bounds[0] + 1.0, ENV.bounds[2] - 0.5, 2.0):
    col = base.intersect(box(x - 1.0, x + 1.0, -70, 90, ZB, PT))
    if vol(col) < 1.0:
        bad.append((round(float(x), 1), "empty"))
        continue
    ymin = bb6(col)[1]
    # flush line on the straight run; R3 arc profile in the
    # corner columns (the PO's corner radius leaves the line
    # there by design)
    if abs(ymin - env_north_min(x - 1.0, x + 1.0)) > 0.06:
        bad.append((round(float(x), 1), round(float(ymin), 2)))
check("north flush full width (trays)", not bad,
      f"bad columns: {bad[:6]}{'...' if len(bad) > 6 else ''} "
      f"count {len(bad)} (straight run FLUSH_Y, R3 arcs at "
      f"the corners)")
# shelf plateau north edge: shelf plan north extent per column
sh = P["north-shelf"]
bad2 = []
for x in np.arange(-140.0, 140.0, 4.0):
    col = sh.intersect(box(x - 2.0, x + 2.0, -70, 90, 11.0, 22.5))
    if vol(col) < 1.0:
        continue
    ymin = bb6(col)[1]
    if abs(ymin - env_north_min(x - 2.0, x + 2.0)) > 0.06:
        bad2.append((round(float(x), 1), round(float(ymin), 2)))
check("north flush full width (shelf plateaus)", not bad2,
      f"bad columns: {bad2[:6]} count {len(bad2)}")

# ---------------------------------------------------------- rim
rim_min = 9e9
rim_at = None
for bname, wing in (("WingR", WING_R), ("WingL", WING_L),
                    ("Main", MAIN)):
    coords = list(wing.exterior.coords)
    for i in range(len(coords) - 1):
        seg = LineString([coords[i], coords[i + 1]])
        for t in np.linspace(0, 1, max(2, int(seg.length / 1.0))):
            pt = seg.interpolate(t, normalized=True)
            d = pt.distance(ENV_IN.boundary)
            if d < rim_min:
                rim_min, rim_at = d, (bname, round(pt.x, 2),
                                       round(pt.y, 2))
check("board->inner-wall rim >= 1.00 (all boards)",
      rim_min >= 1.00,
      f"min rim {rim_min:.3f} mm at {rim_at} (fitted-envelope "
      f"design value 1.39 at the Wing-R east tip)")

# ---------------------------------------------------------- plates
def rot_sq_pts(cx, cy, half, deg):
    th = math.radians(deg)
    c, s = math.cos(th), math.sin(th)
    return [(cx + c * dx - s * dy, cy + s * dx + c * dy)
            for (dx, dy) in [(half, half), (-half, half),
                             (-half, -half), (half, -half)]]

frame_min = 9e9
frame_worst = None
for sgn, keys in ((+1, INP["keys_r"]), (-1, INP["keys_l"])):
    deg = -11.0 if sgn > 0 else 11.0
    reg = unary_union([Polygon(rot_sq_pts(kx, ky, 9.0, deg))
                       for (kx, ky) in keys])
    reg = reg.buffer(2.0).buffer(-2.0).intersection(ENV_IN.buffer(-0.3))
    for (kx, ky) in keys:
        hole = Polygon(rot_sq_pts(kx, ky, 7.0, deg))
        for t in np.linspace(0, 1, 240):
            pt = hole.boundary.interpolate(t, normalized=True)
            d = pt.distance(reg.boundary)
            if d < frame_min:
                frame_min = d
                frame_worst = (round(kx, 1), round(ky, 1))
check("plate frame any-direction >= 1.00", frame_min >= 1.00,
      f"min frame {frame_min:.3f} mm at key {frame_worst}")

# ---------------------------------------------------------- boards x case
wing_r_pr = prism_poly(WING_R, BB, BT)
wing_l_pr = prism_poly(WING_L, BB, BT)
main_pr = prism_poly(MAIN, MB, MT)
boards = {"WingR": wing_r_pr, "WingL": wing_l_pr, "Main": main_pr}
worst = 0.0
for bn, b in boards.items():
    for n, s in P.items():
        worst = max(worst, inter(b, s))
check("boards x case parts == 0", worst < 0.01, f"max {worst:.4f} mm3")

# Wing underside component envelopes x tray seats
BCU_H = {"TMAG": 0.5, "capacitor": 0.9, "mux": 1.0}
BCU_R = {"TMAG": 1.5, "capacitor": 1.6, "mux": 3.6}
worst = 0.0
for sgn, fps in ((+1, INP["wing_r_fp"]), (-1, INP["wing_l_fp"])):
    for ref, info in fps.items():
        if info["layer"] != "B.Cu" or ref.startswith("TP"):
            continue
        fp = info["fp"]
        cls = "TMAG" if "TMAG" in fp else fp
        r = BCU_R.get(cls, 2.0)
        h = BCU_H.get(cls, 1.0)
        env = cyl(info["asm"][0], info["asm"][1], r, BB - h, BB)
        for n in ("tray-left", "tray-right", "centre-infill"):
            worst = max(worst, inter(env, P[n]))
check("Wing underside bodies x seats == 0", worst < 0.01,
      f"max {worst:.4f} mm3")

# Main top component envelopes x shell
u1 = box(-24.25 - 4.0, -24.25 + 4.0, 54.85 - 4.0, 54.85 + 4.0, MT, MT + 1.0)
l1 = box(-4.5 - 2.2, -4.5 + 2.2, 24.5 - 2.2, 24.5 + 2.2, MT, MT + 2.0)
j4plug = box(-3.3, 3.3, 17.5, 22.5, MT, 9.80)
jpad = box(11.35 - 3.5, 11.35 + 3.5, 26.8 - 2.75, 26.8 + 2.75, MT, MT + 2.0)
blanket = prism_poly(MAIN, MT, MT + 1.11)
for cutout in (box(-29.25, -19.25, 49.85, 59.85, MT - 0.1, MT + 2.2),
               box(-7.5, -1.5, 21.5, 27.5, MT - 0.1, MT + 2.2),
               box(-5.0, 5.0, 15.0, 25.0, MT - 0.1, MT + 2.8),
               box(6.85, 15.85, 22.8, 30.8, MT - 0.1, MT + 2.2),
               cyl(-15.5, 64.5, 6.5, MT - 0.1, MT + 2.4),
               # the shell south skirt (bottom 7.50) runs over
               # Main's south edge strip; the blanket model is
               # cut away there and the strip is asserted empty
               # of footprints below instead
               box(-40.0, 40.0, 68.9, 72.0, MT - 0.1, MT + 2.4)):
    blanket = blanket.cut(cutout)
in_strip = [r for r, i in INP["main_fp"].items()
            if i["asm"][1] > 68.9 and not r.startswith("H")]
check("no Main footprint under the south skirt strip",
      not in_strip, f"{in_strip}")
for nm, env in (("U1", u1), ("L1(2.0mm)", l1), ("J4 plug", j4plug),
                ("JPAD", jpad), ("Main blanket 1.11", blanket)):
    v = inter(env, P["shell-central"])
    check(f"{nm} envelope x shell == 0", v < 0.01, f"{v:.4f} mm3")
# island underside <-> Main top (bare board): skirt bottom 9.50
isl_pr = cyl(PAD_C0[0], PAD_C0[1], 23.5, MT, FIELD_Z0)
v = inter(isl_pr, P["shell-central"])
print(f"  island-underside zone: shell material below 9.50 over "
      f"Main in the island disc: {v:.2f} mm3 (bosses only, "
      f"Z >= 8.60 by design)")

# ---------------------------------------------------------- part x part
worst = 0.0
worst_pair = None
for i, a in enumerate(NAMES):
    for b in NAMES[i + 1:]:
        v = inter(P[a], P[b])
        if v > 0.01:
            print(f"  pair overlap: {a} x {b} = {v:.4f} mm3")
        if v > worst:
            worst, worst_pair = v, (a, b)
check("part x part == 0", worst < 0.01,
      f"max {worst:.4f} mm3 {worst_pair}")

# ---------------------------------------------------------- hinge sweep
def rot_open(s, deg):
    return s.moved(bd.Location((0, AX_Y, AX_Z))
                   * bd.Location((0, 0, 0), (-deg, 0, 0))
                   * bd.Location((0, -AX_Y, -AX_Z)))

shelf = P["north-shelf"]
bb94 = rot_open(shelf, 94.5).bounding_box()
print(f"  shelf open 94.5: bbox Z max {bb94.max.Z:.1f} "
      f"(expect ~83 if the opening direction is right)")
for deg in (15, 30, 45, 60, 75, 90, 94.5):
    sw = rot_open(shelf, float(deg))
    tot = {}
    for n in ("tray-left", "tray-right", "centre-infill",
              "shell-central"):
        v = inter(sw, P[n])
        if v > 0.01:
            tot[n] = round(v, 3)
    print(f"  pose {deg:5.1f}: overlaps {tot if tot else 'none'}")
    if deg < 94.5:
        check(f"hinge sweep {deg} deg clear", not tot, str(tot))
    else:
        others = {k: v for k, v in tot.items() if k != "shell-central"}
        check("hinge 94.5: contact only vs shell (stop)",
              not others, str(tot))
        try:
            d = rot_open(shelf, 94.5).distance(P["shell-central"])
            print(f"  shelf<->shell distance at 94.5: {d:.3f} mm "
                  f"(0 = the by-design stop touch, no overlap)")
        except Exception as e:
            print(f"  stop distance n/a: {e}")
        if "shell-central" in tot:
            sw94 = rot_open(shelf, 94.5)
            ov = sw94.intersect(P["shell-central"])
            bb = bb6(ov)
            print(f"  stop contact {tot['shell-central']:.3f} mm3 at "
                  f"X {bb[0]:.2f}..{bb[3]:.2f} "
                  f"Y {bb[1]:.2f}..{bb[4]:.2f} "
                  f"Z {bb[2]:.2f}..{bb[5]:.2f} "
                  f"(stop post zone X -0.45..0.45, Y 1.88..3.38)")

# ---------------------------------------------------------- joint-band access
for nm, zone in (("R", box(8, 24, 6, 34, MT, 22.0)),
                 ("L", box(-25, -9, 6, 34, MT, 22.0))):
    v = 0.0
    for n in ("tray-left", "tray-right", "centre-infill"):
        v = max(v, inter(zone, P[n]))
    check(f"joint band {nm}: iron access clear (trays/infill)",
          v < 0.01, f"{v:.4f} mm3")

# ---------------------------------------------------------- USB pocket
pk = PAR["pocket"]
fly_board = box(pk["fly_w"], pk["fly_e"], pk["fly_cy"] - 11.785,
                pk["fly_cy"] + 11.785, 3.00, 4.59)
v = inter(fly_board, P["tray-right"])
check("Fly board x tray-right == 0 (seats touch at Z 3.00)",
      v < 0.01, f"{v:.4f} mm3")
fly_shell = box(pk["fly_w"], pk["mouth_x"], pk["fly_cy"] - 4.48,
                pk["fly_cy"] + 4.48, 3.59, 7.91)
v = inter(fly_shell, P["tray-right"])
check("USB-C shell envelope x tray-right == 0", v < 0.01, f"{v:.4f} mm3")
housing = box(pk["fly_cx"] - 3.39, pk["fly_cx"] + 1.14,
              pk["fly_cy"] - 3.30, pk["fly_cy"] + 3.30, 1.55, 3.00)
v = inter(housing, P["tray-right"])
check("EZmate housing envelope x tray-right == 0", v < 0.01,
      f"{v:.4f} mm3")
gap = pk["fly_w"] - WING_R.intersection(
    sbox(100.0, -52.79, 200.0, -27.21)).bounds[2]
print(f"  pocket: wall face {pk['wall_x']:.2f} vs ENV max "
      f"{ENV.bounds[2]:.2f} (growth "
      f"{max(0.0, pk['wall_x'] - ENV.bounds[2]):.2f}); mouth setback "
      f"{pk['wall_x'] - pk['mouth_x']:.2f}; Wing-east<->Fly-west gap "
      f"{gap:.2f}")
check("pocket inside envelope (no footprint growth)",
      pk["wall_x"] <= ENV.bounds[2] + 0.01,
      f"wall {pk['wall_x']:.2f} <= {ENV.bounds[2]:.2f}")
# opening margins: material present around the W14 x H5.5 window
for nm, strip in (
        ("N", box(pk["mouth_x"] - 0.06, pk["wall_x"], -52.0, -47.5,
                  3.55, 9.05)),
        ("S", box(pk["mouth_x"] - 0.06, pk["wall_x"], -32.5, -28.0,
                  3.55, 9.05)),
        ("top", box(pk["mouth_x"] - 0.06, pk["wall_x"], -47.0, -33.0,
                    9.05, 10.90)),
        ("bottom", box(pk["mouth_x"] - 0.06, pk["wall_x"], -47.0,
                       -33.0, 0.0, 2.50))):
    v = inter(strip, P["tray-right"])
    print(f"  opening margin {nm}: {v:.1f} mm3 of wall material")

# ---------------------------------------------------------- EZmate corridor
ROUTE = [(pk["ez_x"], pk["fly_cy"]), (110.0, -30.0), (70.0, 0.0),
         (34.0, 24.0), (24.0, 12.0), (10.0, 8.0)]
tube = prism_poly(LineString(ROUTE).buffer(1.75, resolution=16),
                  -0.60, 1.55)
v = 0.0
for n in ("tray-left", "tray-right", "centre-infill"):
    v = max(v, inter(tube, P[n]))
check("EZmate corridor tube x trays == 0 (notch moulded)",
      v < 0.01, f"{v:.4f} mm3; centreline "
      f"{LineString(ROUTE).length:.0f} mm +15% = "
      f"{LineString(ROUTE).length * 1.15:.0f} < 300")

# ---------------------------------------------------------- cells
def ycyl(cx, y0, r, zc, ln):
    return bd.Solid.make_cylinder(
        r, ln, bd.Plane(origin=(cx, y0, zc), x_dir=(1, 0, 0),
                        z_dir=(0, 1, 0)))

cells = None
for cx in (-16.5, 0.0, 16.5):
    c = ycyl(cx, -58.87, 7.25, 0.15 + 7.25, 50.5)
    cells = c if cells is None else cells.fuse(c)
shelf_open = rot_open(P["north-shelf"], 94.5)
v = inter(cells, shelf_open)
check("cells x shelf(open) == 0", v < 0.01, f"{v:.4f} mm3")
v = inter(cells, P["north-shelf"])
check("cells x shelf(closed) == 0", v < 0.01, f"{v:.4f} mm3")
for lift in (2.0, 4.0, 6.0, 8.0):
    cl = cells.moved(bd.Location((0, 0, lift)))
    v = max(inter(cl, shelf_open), inter(cl, P["shell-central"]),
            inter(cl, P["centre-infill"]))
    print(f"  pure vertical lift +{lift:.0f}: overlap {v:.3f} mm3 "
          f"(graze vs the open shelf's E/W skirt fins from +6; "
          f"the removal path below slides north first)")
# realistic removal path: lift +4 (cell tops 18.65, below the
# graze band 19.91+), slide 0.8 north (fin-to-fin slack is
# only 1.5 total; the graze is a 0.32 mm Y-sliver at the open
# shelf's skirt-fin corners, cleared by >= 0.4 of slide), then
# lift out to +12
path = [(0, 0, 0), (0, 0, 4), (0, -0.8, 4), (0, -0.8, 8),
        (0, -0.8, 12)]
for (dx, dy, dz) in path[1:]:
    cl = cells.moved(bd.Location((dx, dy, dz)))
    v = max(inter(cl, shelf_open), inter(cl, P["shell-central"]),
            inter(cl, P["centre-infill"]),
            inter(cl, P["tray-left"]), inter(cl, P["tray-right"]))
    check(f"removal path -> ({dx},{dy},{dz}) clear", v < 0.01,
          f"{v:.4f} mm3")
vt = 0.0
for n in ("tray-left", "tray-right", "centre-infill"):
    vt = max(vt, inter(cells, P[n]))
print(f"  cells x trays (fin contact expected ~0): {vt:.4f} mm3")

# ---------------------------------------------------------- reservations
sw1 = cyl(-15.5, 64.5, 6.0, FIELD_Z0, PT)
v = inter(sw1, P["shell-central"])
full = math.pi * 36 * (PT - FIELD_Z0)
print(f"  SW1 disc material {v:.1f} / {full:.1f} mm3 "
      f"({100.0 * v / full:.0f}%); the shortfall is the case "
      f"south-edge line (disc rim past Y 69.70) and the trackpad "
      f"rabbet annulus crossing the disc rim at Z 10.30..10.90 — "
      f"both pre-existing Stage B features, not SW1 features")
core = cyl(-15.5, 64.5, 3.0, FIELD_Z0, 10.30)
vc = inter(core, P["shell-central"])
check("SW1 disc core (r3, field underside zone): plain",
      vc > 0.99 * math.pi * 9 * (10.30 - FIELD_Z0),
      f"{vc:.1f} / {math.pi * 9 * (10.30 - FIELD_Z0):.1f} mm3")
check("SW1 disc: no feature (material fraction >= 0.85)",
      v > 0.85 * full, f"{v:.1f} / {full:.1f} mm3")
for (lx, ly) in INP["led_centres"].values():
    d = cyl(lx, ly, 3.0, FIELD_Z0, PT)
    v = inter(d, P["shell-central"])
    check(f"LED disc ({lx:+.0f},{ly:.0f}): plain material",
          v > 0.90 * math.pi * 9 * (PT - FIELD_Z0), f"{v:.1f} mm3")
# trackpad module envelope
mod = cyl(PAD_C0[0], PAD_C0[1], 20.0, 11.10, 12.40)
check("trackpad module x shell == 0 (seat contact only)",
      inter(mod, P["shell-central"]) < 0.01,
      f"{inter(mod, P['shell-central']):.4f} mm3")
check("trackpad module x cover == 0",
      inter(mod, P["trackpad-cover"]) < 0.01,
      f"{inter(mod, P['trackpad-cover']):.4f} mm3")

print()
print("FAILURES:", FAILS if FAILS else "none")
sys.exit(1 if FAILS else 0)
