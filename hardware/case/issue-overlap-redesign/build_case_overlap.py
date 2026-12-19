"""Case rebuild for bake-off round 3: v6 outline + north battery row
+ power-board row interface (D-073/D-071/D-072).

Fresh parametric build (build123d, cad-venv). Frame: asm (X centred
on the case, +Y south), case Z (underside -2.65, keytop datum 22.00).

Boards of record (inputs.json, extracted read-only via git show):
- Main (17800248c): v6 south outline, H2/H3 at asm (+/-13.5, 8.5),
  SW1 at asm (-5.0, 69.65), JBATT at asm (+23.2, 35.5), DLEDs symmetric.
- Wing 17R / 17L (17800248c): F-05 wiring complete, D-070 V1 pose.
- Power board (17800248c): 176.0 x 15.4 x 0.8 mm north-row floor board
  at asm X [-88, +88], Y [-62.2, -46.8], top Z 0.15; cells at asm
  X = -54.5 / 0 / +54.5, Y = -54.5, Z = 0.15..14.65.

Key design updates vs case-redesign-overlap (baa56b42f):
1. v6 outline construction of record: south arc R 29.9 about (0, 48),
   Hermite blends to P5/P1 (+/-43.37, 53.34), straight shoulders to
   termini (+/-146.61, 16.29), ha-splayed sides at 11.00 deg to north
   flush Y = -64.37, R 3.0 corner fillets. Local board-plane inner-wall
   relief pockets (Z 4.40..6.20) at the Wing thumb tips (+/-37.51, 54.21)
   eliminate board interference while preserving the v6 outer outline.
2. North-row battery package: shelf underside raised to Z = 15.35 across
   X [-88.8, +88.8], Y [-64.37, -46.30] (+0.70 mm over cell top 14.65);
   old centre-bay E/W walls, old bay 209 fins, old E/W shelf skirt fins
   and old bay snap tongues retired.
3. Power-board seating per e834bde68 Case Interface Spec: Fins 1-3
   through Slots 1-3 (t=1.65, Z -0.65..10.50); 0.80 mm PETG keying
   shrouds with O6.5 mm circular apertures at Fins 2 & 3 (Y -54.5,
   Z 7.35); side-wall-bridged East Fin 4 (X 80.10..81.75, Y -59..-50,
   Z 0.25..10.50, NO 4th PCB slot, TP1 probe-accessible); end stops at
   X +/-88.0; discrete snap tongues on pad-free edge strips; clear
   outer-end jumper envelopes & J1 vertical/southward harness exit
   corridor to Main JBATT (23.2, 35.5).
4. Main retention: H1 pilot and H2/H3 locator seats (Z 6.00) + continuous south
   perimeter seating ledge + SW1/trackpad underside support posts
   (no new south holes, per D-071).
5. SW1 reservation moved to asm (-5.0, 69.65); shell-central and
   trackpad-cover extended into the v6 R 29.9 south arc; cover bosses
   at (45, 145, 225, 315) deg (315 shortened for JPAD).
6. Wing tip bosses restored: 17R H2 (+9.83, -28.33) and 17L H4
   (-9.83, -28.36) now clear of the relocated power board (4/4 bosses
   per Wing, upper land r=2.50 inside O5.0 keepout).
7. Fly DB relocated from eliminated right-wall pocket to north outer
   wall west of power board (cx=-102.50, Y=-64.37, zero footprint
   growth, bundled 170 mm Pico-EZmate cable fits in moulded floor
   corridor to J4). Centre-bay north wall blocker priced in report.
8. Carbon F-11: symmetric 3-piece bottom splits at X = +/-19.50
   (centre-infill becomes 1 single solid) with 6x M2 vertical lap-joint
   fasteners (F-11a); outer hinge-pin bores opened through to +/-11.2
   (F-11b); Main cantilever supported by perimeter tray ledge + posts
   (F-11c); shell-central fixing left as PO decision point (F-11d).
"""
import build123d as bd
from shapely.geometry import Polygon, MultiPolygon, Point, \
    LineString, box as sbox
from shapely.affinity import rotate as _srot
from shapely.ops import unary_union, nearest_points
from scipy.interpolate import PchipInterpolator, CubicHermiteSpline
import numpy as np
import json, math, os

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
INP = json.load(open(os.path.join(HERE, "inputs.json")))
OUT = HERE
ASM = os.path.join(REPO, ".followup3-runtime", "asm3d")
os.makedirs(ASM, exist_ok=True)

# ---------------------------------------------------------------- Z
ZB, FLOOR = -2.65, -0.65        # case underside / floor top
BB, BT = 4.70, 5.90             # Wing underside / top
MB, MT = 6.00, 7.20             # Main underside / top (BB+1.30 step)
PB, PT = 9.40, 10.90            # plate underside / top (= field top)
FIELD_Z0 = 9.50                 # shell field underside
KT = 22.00                      # keytop datum
FLUSH_Y = -64.37                # north outline limit
PWR_TOP = 0.15                  # power-board top (0.8 mm on FLOOR -0.65)
SHELF_ROW_Z0 = 15.35            # shelf underside over north battery row

# ---------------------------------------------------------------- 2D
def spoly(pts, tol=0.02):
    p = Polygon(pts)
    if not p.is_valid:
        p = p.buffer(0)
    return p.simplify(tol, preserve_topology=True) if tol else p

MAIN = spoly(INP["main_outline"], tol=0.01)
WING_R = spoly(INP["wing_r_outline"], tol=0.01)
WING_L = spoly(INP["wing_l_outline"], tol=0.01)
PWR = spoly(INP["pwr_outline"], tol=0.0)
PAD_C0 = (0.0, 48.0)

# ================================================================ V6 OUTLINE
# Exact reproduction of render_north_battery_south_curve_v6.py
OFF = 3.2
WALL = 2.0
TARGET = OFF + WALL
ENV_R = 3.0
R_MAIN = 29.9
TH_J = math.radians(55.0)

def _find_seg(outline, a, b):
    n = len(outline)
    for i in range(n):
        p, q = outline[i], outline[(i + 1) % n]
        if (math.dist(p, a) < 0.05 and math.dist(q, b) < 0.05) or \
           (math.dist(p, b) < 0.05 and math.dist(q, a) < 0.05):
            return tuple(p), tuple(q)
    raise ValueError(f"Wing segment {a}->{b} not found")

def _offset_line(p, q, poly, dist=OFF):
    d = np.array(q, float) - np.array(p, float)
    d = d / np.linalg.norm(d)
    mid = (np.array(p, float) + np.array(q, float)) / 2.0
    cen = np.array(poly.centroid.coords[0])
    n = np.array([d[1], -d[0]])
    for cand in (n, -n):
        pt = mid + cand * dist
        if not Point(pt).within(poly) and \
                np.linalg.norm(pt - cen) > np.linalg.norm(mid - cen):
            n = cand
            break
    return np.array(p, float) + n * dist, d

_WR_RAW = INP["wing_r_outline"]
_LOW_A, _LOW_B = _find_seg(_WR_RAW, (107.515, 20.629), (140.890, 14.142))
_OUT_A, _OUT_B = _find_seg(_WR_RAW, (142.470, 11.786), (132.743, -38.253))
_LOW_P, _LOW_D = _offset_line(_LOW_A, _LOW_B, WING_R)
_SID_P, _SID_D = _offset_line(_OUT_A, _OUT_B, WING_R)
_t_ce = np.linalg.solve(np.column_stack([_SID_D, -_LOW_D]), _LOW_P - _SID_P)[0]
CORNER_E = _SID_P + _t_ce * _SID_D
_LOW_SLOPE = (_LOW_B[1] - _LOW_A[1]) / (_LOW_B[0] - _LOW_A[0])
SPLICE_E = _SID_P + ((FLUSH_Y - _SID_P[1]) / _SID_D[1]) * _SID_D
SLANT_DEG = math.degrees(math.atan2(abs(_SID_D[0]), abs(_SID_D[1])))

def _rot_sq_poly(c, sz, ang):
    h = sz / 2.0
    p = sbox(c[0] - h, c[1] - h, c[0] + h, c[1] + h)
    return _srot(p, ang, origin=(c[0], c[1]))

_KEYNAME = {}
for _fp in (INP["wing_r_fp"], INP["wing_l_fp"]):
    for _nm, _d in _fp.items():
        if _nm.startswith("U_H"):
            _KEYNAME[tuple(np.round(_d["asm"], 1))] = _nm

_CAPS = []
_BODIES = []
for _keys, _ang in ((INP["keys_r"], -11.0), (INP["keys_l"], 11.0)):
    for _c in _keys:
        _nm = _KEYNAME.get(tuple(np.round(_c, 1)), "?")
        _CAPS.append((_nm, _c, _rot_sq_poly(_c, 16.5, _ang)))
        _BODIES.append((_nm, _c, _rot_sq_poly(_c, 15.0, _ang)))

_V2_PASS = [(-142.86, 26.0), (-31.8, 54.81), (0.0, 74.70),
            (31.8, 54.81), (142.86, 26.0)]
_v2f = PchipInterpolator([p[0] for p in _V2_PASS], [p[1] for p in _V2_PASS])
_v2d = _v2f.derivative()
_v2line = LineString([(x, float(_v2f(x)))
                      for x in np.linspace(-142.86, 142.86, 2401)])
_hc6_r_body = [b for nm, c, b in _BODIES if nm == "U_HC6" and c[0] > 0][0]
_gp, _ = nearest_points(_v2line, _hc6_r_body)
_GATE = (float(_gp.x), float(_gp.y))
_M_X, _T_X, _T_Y0 = 85.0, 31.8, 54.81
_KNOT_M = (_M_X, float(_v2f(_M_X)))

def _build_curve_v5(R, delta):
    J = (R * math.sin(TH_J), PAD_C0[1] + R * math.cos(TH_J))
    mJ = -math.tan(TH_J)
    hs = CubicHermiteSpline(
        [J[0], _T_X, _GATE[0], _M_X, float(CORNER_E[0])],
        [J[1], _T_Y0 + delta, _GATE[1] + delta, _KNOT_M[1] + delta, float(CORNER_E[1])],
        [mJ, float(_v2d(_T_X)), float(_v2d(_GATE[0])), float(_v2d(_M_X)), _LOW_SLOPE])
    xb = np.linspace(J[0], CORNER_E[0], 300)
    blend_r = [(float(x), float(hs(x))) for x in xb]
    tha = np.linspace(-TH_J, TH_J, 121)
    arc = [(R * math.sin(t), PAD_C0[1] + R * math.cos(t)) for t in tha]
    blend_l = [(-x, y) for x, y in reversed(blend_r)]
    return [(-float(CORNER_E[0]), float(CORNER_E[1]))] + blend_l + arc \
        + blend_r + [(float(CORNER_E[0]), float(CORNER_E[1]))]

_lo, _hi = -3.0, 5.0
for _ in range(60):
    _mid = (_lo + _hi) / 2.0
    _ln = LineString(_build_curve_v5(R_MAIN, _mid))
    if min(_ln.distance(b) for _, _, b in _CAPS) < TARGET:
        _lo = _mid
    else:
        _hi = _mid
_DELTA_V5 = (_lo + _hi) / 2.0
_CURVE_V5 = _build_curve_v5(R_MAIN, _DELTA_V5)
_HC6_CAP = [cp for nm, c, cp in _CAPS if nm == "U_HC6" and c[0] > 0][0]
_V5LINE = LineString(_CURVE_V5)
_CAP_CORNER = sorted((_V5LINE.distance(Point(pt)), pt)
                     for pt in list(_HC6_CAP.exterior.coords)[:-1])[0][1]
_NP, _ = nearest_points(_V5LINE, Point(_CAP_CORNER))
_DIR = np.array([_NP.x, _NP.y]) - np.array(_CAP_CORNER, float)
_DIR = _DIR / np.linalg.norm(_DIR)
P5_PT = tuple(np.array(_CAP_CORNER, float) + _DIR * (TARGET + 0.005))
_LINE_SLOPE = (float(CORNER_E[1]) - P5_PT[1]) / (float(CORNER_E[0]) - P5_PT[0])

_J_PT = (R_MAIN * math.sin(TH_J), PAD_C0[1] + R_MAIN * math.cos(TH_J))
_hs6 = CubicHermiteSpline([_J_PT[0], P5_PT[0]], [_J_PT[1], P5_PT[1]],
                          [-math.tan(TH_J), _LINE_SLOPE])
_blend_r = [(float(x), float(_hs6(x))) for x in np.linspace(_J_PT[0], P5_PT[0], 60)]
_seg_r = [(float(CORNER_E[0]), float(CORNER_E[1]))]
_right_v6 = _blend_r + _seg_r
_arc_v6 = [(R_MAIN * math.sin(t), PAD_C0[1] + R_MAIN * math.cos(t))
           for t in np.linspace(-TH_J, TH_J, 97)]
_left_v6 = [(-x, y) for x, y in reversed(_right_v6)]
_curve_pts = _left_v6 + _arc_v6 + _right_v6
_curve_clean = [_curve_pts[0]]
for _p in _curve_pts[1:]:
    if math.dist(_p, _curve_clean[-1]) > 1e-6:
        _curve_clean.append(_p)

V6_RAW = Polygon([
    (float(SPLICE_E[0]), FLUSH_Y),
    (-float(SPLICE_E[0]), FLUSH_Y),
    (-float(CORNER_E[0]), float(CORNER_E[1])),
] + _curve_clean).buffer(0)

# Apply R 3.0 corner fillets at the 4 sharp corners (NW, NE, SE, SW)
ENV = V6_RAW.buffer(-ENV_R, join_style=1, quad_segs=16) \
            .buffer(ENV_R, join_style=1, quad_segs=16)
if isinstance(ENV, MultiPolygon):
    ENV = max(ENV.geoms, key=lambda g: g.area)
ENV = ENV.simplify(0.025, preserve_topology=True)
ENV_IN = ENV.buffer(-WALL, join_style=1, quad_segs=16) \
            .simplify(0.025, preserve_topology=True)

print(f"V6_RAW area {V6_RAW.area:.2f} mm2  span "
      f"{V6_RAW.bounds[2]-V6_RAW.bounds[0]:.2f} x {V6_RAW.bounds[3]-V6_RAW.bounds[1]:.2f}  "
      f"CORNER_E ({CORNER_E[0]:.2f}, {CORNER_E[1]:.2f})  P5 ({P5_PT[0]:.2f}, {P5_PT[1]:.2f})")
print(f"ENV(R3) area {ENV.area:.2f} mm2  span "
      f"{ENV.bounds[2]-ENV.bounds[0]:.2f} x {ENV.bounds[3]-ENV.bounds[1]:.2f}  "
      f"bbox {[round(v, 2) for v in ENV.bounds]}")

# Power-board row envelope (asm X [-88, +88], Y [-62.2, -46.8], top Z 0.15)
PWR_PLAN = PWR.buffer(0.30)

# ================================================================ CAD HELPERS
def prism2d(pts, z0, z1):
    # drop closing duplicate if present and tiny segments
    clean = []
    for p in pts:
        if not clean or math.hypot(p[0] - clean[-1][0], p[1] - clean[-1][1]) > 1e-4:
            clean.append((float(p[0]), float(p[1])))
    if len(clean) > 1 and math.hypot(clean[0][0] - clean[-1][0],
                                     clean[0][1] - clean[-1][1]) < 1e-4:
        clean.pop()
    if len(clean) < 3:
        return None
    area = 0.0
    for i in range(len(clean)):
        x0, y0 = clean[i]
        x1, y1 = clean[(i + 1) % len(clean)]
        area += x0 * y1 - x1 * y0
    if abs(area) < 1e-6:
        return None
    if area < 0:
        clean = clean[::-1]
    w = bd.Wire.make_polygon([bd.Vector(x, y, 0) for (x, y) in clean] +
                             [bd.Vector(*clean[0], 0)])
    s = bd.extrude(bd.Face(w), z1 - z0)
    return s.moved(bd.Location((0, 0, z0)))

def prism_poly(poly, z0, z1):
    if poly is None or poly.is_empty:
        return None
    polys = list(poly.geoms) if isinstance(poly, MultiPolygon) else [poly]
    solids = []
    for p in polys:
        if p.area < 1e-5:
            continue
        s = prism2d(list(p.exterior.coords), z0, z1)
        if s is None:
            continue
        for ring in p.interiors:
            h = prism2d(list(ring.coords), z0 - 0.1, z1 + 0.1)
            if h is not None:
                s = s.cut(h)
        solids.append(s)
    if not solids:
        return None
    r = solids[0]
    for s in solids[1:]:
        r = r.fuse(s)
    return r

def box(x0, x1, y0, y1, z0, z1):
    return bd.Solid.make_box(x1 - x0, y1 - y0, z1 - z0,
                             bd.Plane(origin=(x0, y0, z0)))

def cyl(cx, cy, r, z0, z1):
    return bd.Solid.make_cylinder(r, z1 - z0, bd.Plane(origin=(cx, cy, z0)))

def xcyl(x0, x1, r, cy, cz):
    return bd.Solid.make_cylinder(
        r, x1 - x0, bd.Plane(origin=(x0, cy, cz),
                             x_dir=(0, 1, 0), z_dir=(1, 0, 0)))

def fuse(*ss):
    ss = [s for s in ss if s is not None]
    r = ss[0]
    for s in ss[1:]:
        r = r.fuse(s)
    return r

def cut(s, *cs):
    for c in cs:
        if c is not None:
            s = s.cut(c)
    return s

def vol(s):
    if s is None:
        return 0.0
    return s.volume if hasattr(s, "volume") else sum(x.volume for x in s)

def report(name, s):
    bb = s.bounding_box()
    ns = len(s.solids()) if hasattr(s, "solids") else 1
    print(f"{name:22s} solids={ns} vol {vol(s)/1000:8.2f}k  "
          f"X {bb.min.X:8.2f}..{bb.max.X:8.2f}  "
          f"Y {bb.min.Y:7.2f}..{bb.max.Y:7.2f}  "
          f"Z {bb.min.Z:6.2f}..{bb.max.Z:6.2f}", flush=True)
    return s

def as_solid(sh):
    if isinstance(sh, (list, bd.ShapeList)):
        ss = [s for s in sh if s is not None and hasattr(s, "volume")
              and s.volume > 1e-6]
        return fuse(*ss) if ss else None
    return sh

# ================================================================ ZONE PARAMS
BAY = dict(x=30.25, yn=-64.37, ys=-0.37)
CAV = dict(x=28.25, yn=-62.37, ys=-2.37)
WALL_IN_Y = CAV["ys"]           # -2.37
WALL_OUT_Y = BAY["ys"]          # -0.37
LID_EDGE_Y = -0.57
AX_Y, AX_Z = LID_EDGE_Y, 19.30  # hinge axis
WRAP_R = 2.70
RUN_CLR = 0.40
BOSS_SPANS = [(0.5, 4.0), (8.9, 10.9)]
KNUCKLE_SPANS = [(4.3, 8.6)]
FIELD_Z1 = 10.90
DROP_GAP = 0.15
STOP_HALF = BOSS_SPANS[0][0] - DROP_GAP
STOP_Y0, STOP_Y1, STOP_TOP = 1.88, 3.38, 19.10

# Symmetric 3-piece bottom slices (Item 4 / F-11a):
# centre-infill [-19.5, +19.5] is a SINGLE connected solid holding:
#   - all 3 Main bosses (H1 0, H2 -13.5, H3 +13.5)
#   - both Wing tip bosses (17R H2 +9.83, 17L H4 -9.83)
#   - all 4 hinge bosses (+/-0.5..4.0, +/-8.9..10.9)
#   - the entire latch receiver (X 5.6..18.4)
SPLIT_X = 19.50
SLICES = {
    "left": (-200.0, -SPLIT_X),
    "infill": (-SPLIT_X, SPLIT_X),
    "right": (SPLIT_X, 200.0),
}

def slice_poly(name):
    x0, x1 = SLICES[name]
    return ENV.intersection(sbox(x0, -70, x1, 90))

# ================================================================ BASE TRAYS
# Local Wing thumb-tip inner-wall relief pocket (Item 1):
# Wing R (37.514, 54.212) and Wing L (-37.507, 54.182) breach ENV_IN by
# 1.012 / 0.982 mm (bare FR4, 8.27 mm from nearest copper). Relieve the
# inner perimeter wall locally at board plane Z 4.40..6.20 (+0.30 plan
# clearance) so 3D board x case == 0 while keeping the v6 outer outline.
_WING_RELIEF_2D = unary_union([
    WING_R.difference(ENV_IN),
    WING_L.difference(ENV_IN),
]).buffer(0.30, join_style=2)
WING_RELIEF_3D = prism_poly(_WING_RELIEF_2D, 4.40, 6.20)

# North-row power board channel parameters (e834bde68 Case Interface Spec):
#   Board: asm X [-88.00, +88.00], Y [-62.20, -46.80], Z [-0.65, +0.15]
#   Slots: [-82.65,-80.00], [-28.15,-25.50], [+26.35,+29.00] x Y [-59,-50]
#   Fins 1-3 (t=1.65): [-82.15,-80.50], [-27.65,-26.00], [+26.85,+28.50]
#   Keying shrouds (0.80 PETG, O6.5 @ Y=-54.5, Z=7.35):
#     Fin 2: [-28.75,-27.95]; Fin 3: [+25.75,+26.55], Z [0.25, 10.50]
#   East Fin 4 (no 4th slot): [+80.10,+81.75], Y [-59,-50], Z [0.25, 10.50]
#   South channel rail: Y [-46.80, -45.30], Z [FLOOR, 3.00], X [-86.0, +79.5]
#   Snap tongues: local Y [0,0.5] / [14.9,15.4] -> asm [-62.2,-61.7] / [-47.3,-46.8]
#     at X spans [-68,-60], [-10,-2], [+42,+50], Z [0.15, 0.95]

def build_base(name):
    x0, x1 = SLICES[name]
    sl = slice_poly(name)
    parts = [prism_poly(sl, ZB, FLOOR)]
    ring = sl.intersection(ENV.difference(ENV_IN))
    # Bay north span |X| <= 30.25 rebuilt with Stage B heights (15.15 / 7.80)
    ring = ring.difference(sbox(-BAY["x"], BAY["yn"] - 0.1,
                                BAY["x"], CAV["yn"] + 0.1))
    parts.append(prism_poly(ring, FLOOR, PT))
    for (na, nb, ntop) in [(-30.25, -7.50, 15.15), (-7.50, 7.50, 7.80),
                           (7.50, 30.25, 15.15)]:
        q0, q1 = max(na, x0), min(nb, x1)
        if q1 > q0:
            parts.append(box(q0, q1, BAY["yn"], CAV["yn"], ZB, ntop))
    # Bay south wall (hinge span |X| <= 10.90 at 15.15; flanking sills at 4.45
    # retired beyond |X| = 10.90 except short support shoulder to |X| = 12.50,
    # keeping vacated bay open and clearing Wings at X = +/-11.7)
    for (sa, sb, stop) in [(-10.90, 10.90, 15.15)]:
        lo, hi = max(sa, x0), min(sb, x1)
        if hi > lo:
            parts.append(box(lo, hi, CAV["ys"], BAY["ys"], FLOOR, stop))

    # --- North-row power board channel features (Item 3) ---
    # South channel rail (backing pwr-row south edge, clear of J1 exit X>=79.5)
    rlo, rhi = max(-86.0, x0), min(79.5, x1)
    if rhi > rlo:
        parts.append(box(rlo, rhi, -46.80, -45.30, FLOOR, 3.00))
    # Snap tongues on pad/via-free strips (0.50 mm overhang, Z 0.15..0.95)
    for (ta, tb) in [(-68.0, -60.0), (-10.0, -2.0), (42.0, 50.0)]:
        lo, hi = max(ta, x0), min(tb, x1)
        if hi > lo:
            # North strip Y [-62.20, -61.70] backed into north wall -62.37
            parts.append(box(lo, hi, -62.45, -61.70, PWR_TOP, 0.95))
            # South strip Y [-47.30, -46.80] backed into south rail -46.80
            parts.append(box(lo, hi, -47.30, -46.70, PWR_TOP, 0.95))
    # End stops at X = +/-88.0 (Z FLOOR..3.00, clear of Wings at Z=4.70)
    if name == "left":
        parts.append(box(-89.50, -88.00, -62.37, -46.80, FLOOR, 3.00))
        # Fin 1 (through Slot 1) & Fin 2 (through Slot 2)
        parts.append(box(-82.15, -80.50, -59.00, -50.00, FLOOR, 10.50))
        parts.append(box(-27.65, -26.00, -59.00, -50.00, FLOOR, 10.50))
    elif name == "right":
        parts.append(box(88.00, 89.50, -62.37, -46.80, FLOOR, 3.00))
        # Fin 3 (through Slot 3)
        parts.append(box(26.85, 28.50, -59.00, -50.00, FLOOR, 10.50))
        # East Fin 4 (Case Interface Spec 1 — NO 4th PCB slot, Z 0.25..10.50)
        parts.append(box(80.10, 81.75, -59.00, -50.00, 0.25, 10.50))
        # North bridge arm into north wall (clears F1 X>=82.00 & PCB Z=0.15)
        parts.append(box(80.10, 81.75, -62.60, -59.00, 0.25, 10.50))
        # South offset tie stepping east around TP1 (80.95,-48.50) to south floor
        # (clears TP1 probe zone, clears J1 X>=83.23, clears Wing R Z=4.70)
        parts.append(box(80.10, 82.85, -50.80, -49.60, 0.25, 4.40))
        parts.append(box(81.75, 82.85, -50.00, -45.30, 0.25, 4.40))
        parts.append(box(81.75, 82.85, -46.80, -45.30, FLOOR, 0.30))

    base = fuse(*[p for p in parts if p is not None])

    # Keying shrouds on Fins 2 & 3 (Case Interface Spec 2: 0.80 mm PETG,
    # O6.5 mm circular aperture at asm Y=-54.50, Z=7.35; top Z=11.50 gives
    # a solid 0.90 mm closed top arch over the O6.5 circle while staying
    # +3.85 mm below the 15.35 shelf ceiling)
    if name == "left":
        sh2 = fuse(
            box(-28.75, -27.95, -62.60, -45.30, 0.25, 11.50),
            box(-28.75, -27.95, -46.80, -45.30, FLOOR, 0.30),
        )
        sh2 = cut(sh2, xcyl(-29.0, -27.7, 3.25, -54.50, 7.35))
        base = fuse(base, sh2)
    elif name == "right":
        sh3 = fuse(
            box(25.75, 26.55, -62.60, -45.30, 0.25, 11.50),
            box(25.75, 26.55, -46.80, -45.30, FLOOR, 0.30),
        )
        sh3 = cut(sh3, xcyl(25.5, 26.8, 3.25, -54.50, 7.35))
        base = fuse(base, sh3)

    # Apply local Wing thumb-tip inner-wall relief pocket (Z 4.40..6.20)
    if WING_RELIEF_3D is not None:
        base = cut(base, WING_RELIEF_3D)
    return base

# Wing underside (B.Cu) body classes
BCU_R = {"TMAG": 1.5, "capacitor": 1.6, "mux": 3.6}
BCU_H = {"TMAG": 0.5, "capacitor": 0.9, "mux": 1.0}

def add_seats(t, name):
    """Wing ledges + 4/4 Wing H bosses + Main H1/H2/H3 bosses + Main south seat."""
    sl = slice_poly(name)
    x0, x1 = SLICES[name]
    for sgn, wing, fps in ((+1, WING_R, INP["wing_r_fp"]),
                           (-1, WING_L, INP["wing_l_fp"])):
        # Trim Wing ledge over PWR_PLAN (Carbon F-07.3 plan-only overlap
        # 0.188 / 0.219 mm at X=+/-87..88) and inside ENV_IN
        ledge = wing.difference(wing.buffer(-3.5)).intersection(sl)
        ledge = ledge.difference(PWR_PLAN).intersection(ENV_IN)
        lp = prism_poly(ledge, FLOOR, BB)
        if lp is not None:
            for ref, info in fps.items():
                if info["layer"] != "B.Cu" or ref.startswith("TP"):
                    continue
                fp = info["fp"]
                cls = "TMAG" if "TMAG" in fp else (
                    "capacitor" if "capacitor" in fp else (
                        "mux" if "mux" in fp else fp))
                r = BCU_R.get(cls, 2.0)
                cx, cy = info["asm"]
                if Point(cx, cy).buffer(r + 0.3).intersects(ledge):
                    lp = cut(lp, cyl(cx, cy, r + 0.3, FLOOR - 0.1, BB + 0.1))
            t = fuse(t, lp)
        # All 4/4 Wing mounting bosses (Item 6: 17R H2 & 17L H4 restored!)
        for ref, info in fps.items():
            if not ref.startswith("H"):
                continue
            cx, cy = info["asm"]
            if not (x0 <= cx <= x1):
                continue
            # Tip holes (17R H2, 17L H4) use r=2.50 upper land matching O5.0
            # PCB keepout, stepped from r=3.50 base below Z 3.70 for stiffness.
            is_tip = (sgn > 0 and ref == "H2") or (sgn < 0 and ref == "H4")
            if is_tip:
                boss_s = fuse(cyl(cx, cy, 3.5, FLOOR, 3.70),
                              cyl(cx, cy, 2.5, 3.70, BB))
                boss_s = cut(boss_s, cyl(cx, cy, 1.0, 0.50, BB + 0.1))
                print(f"  Wing tip boss restored: {name} {ref} at ({cx:.2f}, {cy:.2f})")
            else:
                # Outer bosses: r=3.5 keeps clean margin to split X=+/-19.5
                r_b = 3.5 if abs(abs(cx) - SPLIT_X) < 5.0 else 4.0
                boss_s = cut(cyl(cx, cy, r_b, FLOOR, BB),
                             cyl(cx, cy, 1.0, 0.50, BB + 0.1))
            t = fuse(t, boss_s)

    # Crescent bearing lands stop at Main underside. Only the pin
    # overhangs the Wing edge, starting 0.10 above the Wing top.
    if name == "infill":
        for ref, wing in (("H1", None), ("H2", WING_L), ("H3", WING_R)):
            cx, cy = INP["main_fp"][ref]["asm"]
            seat = cyl(cx, cy, 3.5, FLOOR, MB)
            if wing is None:
                seat = cut(seat, cyl(cx, cy, 1.0, 1.0, MB + 0.1))
            else:
                seat = cut(seat, prism_poly(wing.buffer(0.25), BB, MB + 0.1))
                seat = fuse(seat, cyl(cx, cy, 0.98, MB, MT - 0.2))
            t = fuse(t, seat)

    # Main south tray seating ledge + SW1/trackpad support posts (Item 4 / F-11c):
    # Main's south half is held in compression by a 2.5 mm perimeter seating
    # ledge along the unlapped south boundary (Y >= 52.8) plus three underside
    # support posts under the side lands and switch (Main B.Cu has ZERO
    # components outside JINT_L/R).
    main_unlap = MAIN.difference(unary_union([WING_R, WING_L]).buffer(0.8))
    main_south_rim = main_unlap.difference(MAIN.buffer(-2.5)) \
                               .intersection(sbox(-40.0, 53.0, 40.0, 75.0)) \
                               .intersection(sl)
    ms_solid = prism_poly(main_south_rim, FLOOR, MB)
    if ms_solid is not None:
        t = fuse(t, ms_solid)
    if name == "infill":
        for (px, py) in [(-15., 48.), (15., 48.), (-5., 67.)]:
            t = fuse(t, cyl(px, py, 3.0, FLOOR, MB))
    return t

def bcu_keepouts(t, name):
    x0, x1 = SLICES[name]
    for sgn, fps in ((+1, INP["wing_r_fp"]), (-1, INP["wing_l_fp"])):
        for ref, info in fps.items():
            if info["layer"] != "B.Cu" or ref.startswith("TP"):
                continue
            fp = info["fp"]
            cls = "TMAG" if "TMAG" in fp else (
                "capacitor" if "capacitor" in fp else (
                    "mux" if "mux" in fp else fp))
            r = BCU_R.get(cls, 2.0)
            h = BCU_H.get(cls, 1.0)
            cx, cy = info["asm"]
            if not (x0 - 5.0 <= cx <= x1 + 5.0):
                continue
            t = cut(t, cyl(cx, cy, r + 0.3, BB - h - 0.3, BB + 0.05))
    return t

tray_r = bcu_keepouts(add_seats(build_base("right"), "right"), "right")
tray_l = bcu_keepouts(add_seats(build_base("left"), "left"), "left")
infill = bcu_keepouts(add_seats(build_base("infill"), "infill"), "infill")

# Slide-switch mounting pad on the bay south wall inner face (異議-02)
infill = fuse(infill, box(-4.5, 4.5, -3.37, -2.37, 2.2, 8.8))

# ================================================================ F-11(a) 3-PIECE SEAM FASTENERS
# 6x M2 vertical lap-joint fasteners across the two symmetric seams X = +/-19.50
# at clear stations Y = -40.0, -20.0, +58.0 (all verified clear of PWR, Wings,
# Main, B.Cu bodies and cable corridors).
# Geometry: infill carries a 4.0 mm tab extending outward across X = +/-19.50
# at Z = -1.65..+3.20 with M2 pilot r=0.85; outer tray retains its continuous
# bottom lap floor Z = ZB..-1.65 under the tab with M2 countersunk hole
# (r=1.1 through, r=2.0 csk) and a matching pocket (+0.15 clearance) above.
SEAM_YS = (-40.0, -20.0, 58.0)
for sgn, tname in ((-1, "left"), (+1, "right")):
    sx = sgn * SPLIT_X
    for sy in SEAM_YS:
        tx0, tx1 = (sx, sx + 4.0) if sgn > 0 else (sx - 4.0, sx)
        px0, px1 = (sx - 0.05, sx + 4.15) if sgn > 0 else (sx - 4.15, sx + 0.05)
        hx = sx + sgn * 2.0
        # Tab fused to infill (with 0.15 mm clearance above tray's -1.65 lap)
        tab = box(tx0, tx1, sy - 3.5, sy + 3.5, -1.50, 3.20)
        tab = cut(tab, cyl(hx, sy, 0.85, -1.55, 2.80))
        infill = fuse(infill, tab)
        # Pocket + bottom M2 through/countersunk hole in outer tray
        pocket = box(px0, px1, sy - 3.65, sy + 3.65, -1.65, 3.35)
        hole = fuse(cyl(hx, sy, 1.1, ZB - 0.1, -1.55),
                    cyl(hx, sy, 2.0, ZB - 0.1, ZB + 0.70))
        if sgn > 0:
            tray_r = cut(tray_r, pocket, hole)
        else:
            tray_l = cut(tray_l, pocket, hole)

tray_r = report("tray-right", tray_r)
tray_l = report("tray-left", tray_l)
infill = report("centre-infill", infill)

# ================================================================ FLY DB POCKET (tray-left, north outer wall)
# Item 8 (Carbon F-04): v6 ha-splayed east wall eliminated the old right-wall
# pocket, and the north battery row (X [-88,+88], Y [-62.2,-46.8], Z [-0.65,14.65])
# hard-blocks the centre-bay north wall. Implemented priced Alternative D:
# north outer wall, west of the power board (cx = -102.50, Y = -64.37,
# facing NORTH) — zero footprint growth, +3.34 mm clear of Wing L, +2.72 mm
# clear of pwr-row, zero east-end harness crowding, and bundled 170 mm
# Pico-EZmate cable fits cleanly to Main J4 (0, 20.0)!
FLY_CX = -102.50
FLY_W = FLY_CX - 11.785       # -114.285
FLY_E = FLY_CX + 11.785       #  -90.715
WALL_Y = FLUSH_Y              #  -64.370
MOUTH_Y = WALL_Y + 0.300      #  -64.070
FLY_N = MOUTH_Y + 0.235       #  -63.835
FLY_S = FLY_N + 8.300         #  -55.535
FLY_CY = FLY_N + 4.150        #  -59.685
EZ_X = FLY_CX                 # -102.500
EZ_Y = FLY_CY + 1.120         #  -58.565
print(f"Fly north-west pocket: X {FLY_W:.2f}..{FLY_E:.2f}, Y {FLY_N:.2f}..{FLY_S:.2f}, "
      f"mouth Y {MOUTH_Y:.2f}, wall Y {WALL_Y:.2f}")

pk = [
    # connector floor pad under EZmate housing (top Z 0.00)
    box(FLY_CX - 3.8, FLY_CX + 3.8, FLY_CY - 1.64, FLY_S, FLOOR, 0.00),
    # west & east pocket containment walls
    box(FLY_W - 1.0, FLY_W, WALL_Y, FLY_S + 1.0, ZB, PT),
    box(FLY_E, FLY_E + 1.0, WALL_Y, FLY_S + 1.0, ZB, PT),
]
# two M2 seat ledges at Z = 3.00 under Fly holes (cx +/- 9.50)
for hx in (FLY_CX - 9.50, FLY_CX + 9.50):
    pk.append(box(hx - 2.2, hx + 2.2, FLY_N + 1.15, FLY_S - 1.15, FLOOR, 3.00))
tray_l = fuse(tray_l, *pk)
tray_l = cut(
    tray_l,
    # board-edge slot through north wall (clears shell legs to Z 2.55)
    box(FLY_W - 0.5, FLY_E + 0.5, WALL_Y - 0.05, FLY_N + 1.50, 2.50, 5.10),
    # USB-C opening W14 x H5.5 centred at (X = FLY_CX, Z = 6.30)
    box(FLY_CX - 7.0, FLY_CX + 7.0, WALL_Y - 0.05, FLY_N + 1.50, 3.55, 9.05),
)
for hx in (FLY_CX - 9.50, FLY_CX + 9.50):
    tray_l = cut(tray_l, cyl(hx, FLY_CY, 1.1, 0.50, 3.05))
tray_l = report("tray-left+usb", tray_l)

# ================================================================ CABLE CORRIDORS
# 1. EZmate corridor (Fly north-west -> under Wing L -> bay south wall gap
#    X=-2.25 -> rise over Main north edge -> J4 (0, 20.0)):
#    2D centreline ~139 mm (+8 mm Z rise = ~147 mm; *1.15 = ~160 <= 170 mm stock!)
EZ_ROUTE_FLOOR = [
    (EZ_X, EZ_Y), (-96.0, -44.0), (-50.0, -24.0),
    (-15.0, -6.0), (-2.25, -3.5), (-2.25, 2.0),
]
EZ_ROUTE_FULL = EZ_ROUTE_FLOOR + [(0.0, 20.0)]
_ez_corr = LineString(EZ_ROUTE_FLOOR[:-2]).buffer(3.2, resolution=4)
# Leave 1.20 mm between the passes (4.50 pitch minus two 1.65 radii).
_ez_pass = LineString(EZ_ROUTE_FLOOR[-3:]).buffer(1.65, resolution=4)
_ez_notch = fuse(prism_poly(_ez_corr, FLOOR, 1.60),
                 prism_poly(_ez_pass, FLOOR, 1.60))
tray_l = cut(tray_l, _ez_notch)
infill = cut(infill, _ez_notch)

# 2. Battery harness corridor (Item 3 / D-072):
#    Power board J1 (+83.03, -50.475) exits southward along board Y ->
#    drops under Wing R -> bay south wall gap X=+2.25 -> rises over Main
#    north edge between H1 and H3 -> Main JBATT (+23.20, +35.50).
BATT_ROUTE_FLOOR = [
    (83.03, -47.60), (83.03, -44.0), (50.0, -22.0),
    (16.0, -6.0), (2.25, -3.5), (2.25, 2.0),
]
BATT_ROUTE_FULL = [(83.03, -50.475)] + BATT_ROUTE_FLOOR + [(23.20, 35.50)]
_bt_corr = LineString(BATT_ROUTE_FLOOR[:-2]).buffer(2.6, resolution=4)
_bt_pass = LineString(BATT_ROUTE_FLOOR[-3:]).buffer(1.65, resolution=4)
_bt_notch = fuse(prism_poly(_bt_corr, FLOOR, 1.80),
                 prism_poly(_bt_pass, FLOOR, 1.80))
tray_r = cut(tray_r, _bt_notch)
infill = cut(infill, _bt_notch)

print(f"EZmate route 2D len: {LineString(EZ_ROUTE_FULL).length:.1f} mm "
      f"(+15% = {LineString(EZ_ROUTE_FULL).length * 1.15:.1f} <= 170.0 mm)")
print(f"JBATT  route 2D len: {LineString(BATT_ROUTE_FULL).length:.1f} mm "
      f"(straight-line 104.74 mm)")

# ================================================================ HINGE BOSSES (infill)
def rot_ax(s, deg):
    return s.moved(bd.Location((0, AX_Y, AX_Z))
                   * bd.Location((0, 0, 0), (deg, 0, 0))
                   * bd.Location((0, -AX_Y, -AX_Z)))

def swept_box_x(xa, xb, y0, y1, z0, z1):
    """Exact 2D (Y,Z) sweep of a box rotated 0..95 deg about (AX_Y, AX_Z),
    extruded along X in [xa, xb] (100x faster & cleaner BRep than 96 3D fuses)."""
    rect = sbox(y0, z0, y1, z1)
    poly = unary_union([_srot(rect, float(d), origin=(AX_Y, AX_Z))
                        for d in range(0, 96)]).simplify(0.01, preserve_topology=True)
    pts = list(poly.exterior.coords)[:-1]
    area = sum(pts[i][0] * pts[(i + 1) % len(pts)][1]
               - pts[(i + 1) % len(pts)][0] * pts[i][1]
               for i in range(len(pts)))
    if area < 0:
        pts = pts[::-1]
    pl = bd.Plane(origin=(xa, 0, 0), x_dir=(0, 1, 0), z_dir=(1, 0, 0))
    w = bd.Wire.make_polygon([pl.from_local_coords((y, z, 0)) for (y, z) in pts] +
                             [pl.from_local_coords((pts[0][0], pts[0][1], 0))])
    return bd.extrude(bd.Face(w), xb - xa, dir=(1, 0, 0))

ENV_PIECES = []

def boss(part, xa, xb, hole_xa, hole_xb):
    post = box(xa, xb, WALL_IN_Y, WALL_OUT_Y, 4.0, AX_Z)
    web = box(xa, xb, WALL_OUT_Y, AX_Y + WRAP_R, FIELD_Z1, AX_Z)
    part = fuse(part, post, xcyl(xa, xb, WRAP_R, AX_Y, AX_Z), web)
    ENV_PIECES.append(xcyl(xa, xb, WRAP_R + RUN_CLR, AX_Y, AX_Z))
    ENV_PIECES.append(swept_box_x(
        xa, xb, WALL_IN_Y - RUN_CLR, WALL_OUT_Y + RUN_CLR,
        4.0 - RUN_CLR, AX_Z + RUN_CLR))
    ENV_PIECES.append(swept_box_x(
        xa, xb, WALL_OUT_Y - RUN_CLR, AX_Y + WRAP_R + RUN_CLR,
        FIELD_Z1 - RUN_CLR, AX_Z + RUN_CLR))
    return cut(part, xcyl(hole_xa, hole_xb, 1.05, AX_Y, AX_Z))

# Carbon F-11(b) FIX: outer hinge-pin bores opened THROUGH to +/-11.20
# (previously stopped at +/-10.85, leaving a 0.05 mm blind cap that blocked
# pin insertion). X = +/-11.2 is open air (+9.8 mm clear of plates).
for (_xa, _xb, _ha, _hb) in [(0.5, 4.0, 0.2, 4.3), (-4.0, -0.5, -4.3, -0.2),
                             (8.9, 10.9, 8.6, 11.2), (-10.9, -8.9, -11.2, -8.6)]:
    infill = boss(infill, _xa, _xb, _ha, _hb)
ENV_PIECES.append(xcyl(-0.5, 0.5, 1.7 + RUN_CLR, AX_Y, AX_Z))
for (_xa, _xb) in [(4.0, 4.3), (8.6, 8.9), (-4.3, -4.0), (-8.9, -8.6)]:
    ENV_PIECES.append(xcyl(_xa, _xb, 1.0 + RUN_CLR, AX_Y, AX_Z))
infill = report("infill+hinge", infill)

# ================================================================ PLATES
def rot_sq(cx, cy, half, deg):
    th = math.radians(deg)
    c, s = math.cos(th), math.sin(th)
    return [(cx + c * dx - s * dy, cy + s * dx + c * dy)
            for (dx, dy) in [(half, half), (-half, half),
                             (-half, -half), (half, -half)]]

def plate_region(sgn):
    keys = INP["keys_r"] if sgn > 0 else INP["keys_l"]
    deg = -11.0 if sgn > 0 else 11.0
    reg = unary_union([Polygon(rot_sq(kx, ky, 9.0, deg))
                       for (kx, ky) in keys])
    reg = reg.buffer(2.0).buffer(-2.0)
    return reg.intersection(ENV_IN.buffer(-0.3))

PLATE_REG_R = plate_region(+1)
PLATE_REG_L = plate_region(-1)
PLATES_EXP = unary_union([PLATE_REG_R, PLATE_REG_L]).buffer(0.3)

def build_plate(sgn):
    reg = PLATE_REG_R if sgn > 0 else PLATE_REG_L
    p = prism_poly(reg, PB, PT)
    keys = INP["keys_r"] if sgn > 0 else INP["keys_l"]
    deg = -11.0 if sgn > 0 else 11.0
    for (kx, ky) in keys:
        p = cut(p, prism2d(rot_sq(kx, ky, 7.0, deg), PB - 0.1, PT + 0.1))
    return report(f"plate-{'right' if sgn>0 else 'left'}", p)

# JBATT needs a vertical approach. Open the corner into the HC6 aperture
# instead of leaving a sub-0.30 mm strip alongside the switch cutout.
plate_r = cut(build_plate(+1), box(18, 25.5, 32.325, 39.5, 7, 24))
plate_l = build_plate(-1)

# ================================================================ SHELL-CENTRAL
def _annulus(r0, r1, z0, z1):
    return cut(cyl(PAD_C0[0], PAD_C0[1], r1, z0, z1),
               cyl(PAD_C0[0], PAD_C0[1], r0, z0, z1))

# Cover screw bosses updated for D-072 JBATT (23.2, 35.5) and v6 south arc:
# 315 deg (+18.88, +29.12) replaces 320 deg (which hit JBATT); 315 starts at
# Z 9.45 over the revised JPAD courtyard. 45/145/225/315 is
# mirror-symmetric and clears SW1 (-5.0, 69.65) by >= 9.15 mm.
BOSS_ANGLES = (45, 145, 225, 315)

def build_shell():
    # Extended into the v6 R 29.9 south arc (retiring old Y=69.70 flat chop
    # so Main south arc to Y=72.70 and SW1 (-5.0, 69.65) are fully housed).
    plan = sbox(-46.0, WALL_OUT_Y + DROP_GAP, 46.0, 80.0).difference(PLATES_EXP)
    # Carry each web footprint through the field, open to the north.
    web_end = AX_Y + WRAP_R + DROP_GAP
    for a, b in BOSS_SPANS:
        for side in (-1, 1):
            lo, hi = sorted((side*a, side*b))
            plan = plan.difference(sbox(lo-DROP_GAP, WALL_OUT_Y,
                                        hi+DROP_GAP, web_end))
    parts = [prism_poly(plan, FIELD_Z0, FIELD_Z1)]
    # South skirt lies outside Main in plan. Do not credit it for uplift.
    sk_band = ENV_IN.difference(ENV_IN.buffer(-2.5)) \
                    .intersection(sbox(-46.0, 68.0, 46.0, 80.0)) \
                    .difference(PLATES_EXP)
    sk_s = prism_poly(sk_band, 7.50, FIELD_Z0)
    if sk_s is not None:
        parts.append(sk_s)
    # Trackpad island (D-053): disc r23.5, surface 12.70
    disc = Point(*PAD_C0).buffer(23.5, resolution=96)
    parts.append(cyl(PAD_C0[0], PAD_C0[1], 23.5, 11.10, 12.70))
    low = disc.difference(PLATES_EXP)
    parts.append(prism_poly(low, FIELD_Z0, 11.10))
    s = fuse(*parts)
    # Seat recess O44.6, floor 11.10
    s = cut(s, cyl(PAD_C0[0], PAD_C0[1], 22.3, 11.10, 13.0))
    # D-078. Side bond to the cylindrical wall, flush fixture at Z12.70.
    # Round the reentrant transitions on the cutter before opening the web.
    bore = cyl(0, 48, 20.25, 7, 14)
    channel = fuse(box(-14.5, -5.5, 24, 37, 7, 14),
                   cyl(-10, 24, 4.5, 7, 14))
    tool = fuse(bore, channel)
    corners = [e for e in tool.edges().filter_by(bd.Axis.Z)
               if 26 < e.center().Y < 36]
    assert len(corners) == 2
    s = cut(s, bd.fillet(corners, 1.5))
    # Levelling annulus r22.3..24.6 -> <= 10.90; full 360 deg rabbet
    # r24.6..28.0 floor 10.30 (fits cleanly inside v6 ENV_IN R=27.9!)
    s = cut(s, _annulus(22.3, 24.6, 10.90, 13.0))
    s = cut(s, _annulus(24.6, 28.0, 10.30, 13.0))
    # J4 mated-plug relief in field underside (floor 10.00)
    s = cut(s, box(-5.0, 5.0, 16.5, 24.0, FIELD_Z0 - 0.05, 10.00))
    # Cover screw bosses + pilots (bottom 8.60 clears Main blanket 8.31)
    for _a in BOSS_ANGLES:
        _t = math.radians(_a)
        sx, sy = PAD_C0[0] + 26.7 * math.cos(_t), \
            PAD_C0[1] + 26.7 * math.sin(_t)
        s = fuse(s, cyl(sx, sy, 3.0, 9.45 if _a == 315 else 8.60, 9.60))
    for _a in BOSS_ANGLES:
        _t = math.radians(_a)
        sx, sy = PAD_C0[0] + 26.7 * math.cos(_t), \
            PAD_C0[1] + 26.7 * math.sin(_t)
        s = cut(s, cyl(sx, sy, 0.8, 8.30, 11.20))
    # Opening stop post (hinge ~94.5 deg contact)
    s = fuse(s, box(-STOP_HALF, STOP_HALF, STOP_Y0, STOP_Y1, 10.0, STOP_TOP))
    # Widen the stop behind the webs, keeping its contact face at Y=1.88.
    s = fuse(s, box(-0.55, 0.55, web_end, STOP_Y1, 10.0, STOP_TOP))
    # Leave a running gap along the inside of the case rim.
    s = as_solid(s.intersect(prism_poly(ENV_IN.buffer(-DROP_GAP), -3.0, 23.0)))
    return report("shell-central", s)

# Extend east through the plate boundary to avoid a detached field sliver.
shell = cut(build_shell(), box(18.45, 26, 32.325, 38.675, 7, 24))
shell = report("shell-central+trim", cut(shell, tray_l, tray_r, infill))

# Option 1A. Split each column below the boards. Countersunk M2x10 from
# underneath through the tray, tapping into a blind shell extension.
def fix_shell(tray, field, x, y, radius):
    joint = 3.35
    tray = fuse(tray, cyl(x, y, radius, FLOOR, joint))
    sink = bd.Solid.make_cone(2.10, 1.10, 1.0, bd.Plane(origin=(x, y, ZB)))
    tray = cut(tray, sink, cyl(x, y, 1.10, ZB-.1, joint+.1))
    field = fuse(field, cyl(x, y, radius, joint, FIELD_Z0))
    field = cut(field, cyl(x, y, .85, joint-.1, 9.75))
    return tray, field

for x in (-6.5, 6.5):
    infill, shell = fix_shell(infill, shell, x, 1.9, 2.0)
tray_l, shell = fix_shell(tray_l, shell, -36.1, 29, 2.25)
tray_r, shell = fix_shell(tray_r, shell, 36.1, 29, 2.25)

# ================================================================ NORTH SHELF
# Item 2 (Carbon F-07.2): shelf underside over the ENTIRE north battery row
# X [-88.80, +88.80], Y [FLUSH_Y, -46.30] is Z = 15.35 (+0.70 mm above AA
# cell top 14.65; +2.85 mm above jumpers 12.50; +7.90 mm above J1 7.45).
# Old E/W skirt fins inside the battery row are retired.
def build_cover():
    parts = [
        # Continuous roof over the full north battery row (Z 15.35..22.00;
        # spans +/-89.50 so it fuses seamlessly with outer plateaus at +/-89.25)
        box(-89.50, 89.50, FLUSH_Y, -46.30, SHELF_ROW_Z0, KT),
        # Centre-bay roof slab (Z 15.35..22.00)
        box(-BAY["x"], BAY["x"], -46.30, -0.57, SHELF_ROW_Z0, KT),
        # North centre tongue into bay north wall dip (Y -64.37..-62.37,
        # strictly north of pwr-row Y=-62.20 and Cell 2 Y=-61.75)
        box(-7.50, 7.50, BAY["yn"], CAV["yn"], 8.00, SHELF_ROW_Z0),
    ]
    return fuse(*parts)

GAP = 1.30

def cap_polys(sgn):
    keys = INP["keys_r"] if sgn > 0 else INP["keys_l"]
    deg = -11.0 if sgn > 0 else 11.0
    return [rot_sq(kx, ky, 8.25, deg) for (kx, ky) in keys]

def cap_keepout(poly, g, z0, z1):
    pts = [(p[0], p[1]) for p in poly]
    n = len(pts)
    cen = (sum(p[0] for p in pts) / n, sum(p[1] for p in pts) / n)
    solids = [prism2d(pts, z0, z1)]
    for i in range(n):
        ax, ay = pts[i]
        bx, by = pts[(i + 1) % n]
        ex, ey = bx - ax, by - ay
        ln = (ex * ex + ey * ey) ** 0.5
        nx, ny = ey / ln, -ex / ln
        mx, my = (ax + bx) / 2 + nx, (ay + by) / 2 + ny
        if (mx - cen[0]) ** 2 + (my - cen[1]) ** 2 < \
           ((ax + bx) / 2 - cen[0]) ** 2 + ((ay + by) / 2 - cen[1]) ** 2:
            nx, ny = -nx, -ny
        quad = [(ax, ay), (bx, by), (bx + g * nx, by + g * ny),
                (ax + g * nx, ay + g * ny)]
        solids.append(prism2d(quad, z0, z1))
        solids.append(cyl(ax, ay, g, z0, z1))
    return fuse(*solids)

def build_plateau(side):
    """North-band plateaus over the key fields, cut back to Z=15.35 over the
    north battery row (|X| <= 88.80, Y <= -46.30) and staying at Z=11.10..22.00
    south of -46.30 and outside |X| > 88.80 (above plates 10.90 & Fly 9.05)."""
    sgn = 1 if side > 0 else -1
    caps = cap_polys(sgn)
    capline = {}
    for poly in caps:
        xs = [p[0] for p in poly]; ys = [p[1] for p in poly]
        for cx in range(int(min(xs)), int(max(xs)) + 1):
            capline[cx] = min(capline.get(cx, 1e9), min(ys))
    cols = sorted(capline)
    def south_edge(xa, xb):
        ks = [k for k in range(int(xa), int(xb) + 1) if k in capline]
        if ks:
            return min(capline[k] for k in ks) - 0.05
        near = min(cols, key=lambda cc: abs(cc - (xa + xb) / 2))
        return capline[near] - 0.05
    boxes = []
    e = 30.25
    lim = ENV.bounds[2] if sgn > 0 else -ENV.bounds[0]
    while e < lim:
        xa, xb = (e, e + 1.0) if sgn > 0 else (-e - 1.0, -e)
        col = ENV.intersection(sbox(xa, -70, xb, 90))
        if col.is_empty:
            e += 1.0
            continue
        ys = south_edge(xa, xb)
        if e < 88.80:
            # Battery-row span: roof is already in build_cover (Z 15.35..22.00);
            # add lower plateau Z 11.10..22.00 only SOUTH of Y = -46.30.
            yn = -46.30
        else:
            # Outer wing & Fly pocket span: full Z 11.10..22.00 from FLUSH_Y
            yn = FLUSH_Y
        if ys - yn >= 1.0:
            boxes.append(box(xa, xb, yn, ys, 11.10, KT))
        e += 1.0
    p = fuse(*boxes)
    pbb = p.bounding_box()
    for poly in caps:
        xs = [q[0] for q in poly]; ys = [q[1] for q in poly]
        if max(xs) + GAP < pbb.min.X or min(xs) - GAP > pbb.max.X:
            continue
        if max(ys) + GAP < pbb.min.Y or min(ys) - GAP > pbb.max.Y:
            continue
        p = cut(p, cap_keepout(poly, GAP, 10.5, 22.5))
    p = as_solid(p.intersect(prism_poly(ENV, 11.10, KT)))
    return p

CAP_EXTENT = max(max(abs(q[0]) for q in poly)
                 for sgn in (+1, -1) for poly in cap_polys(sgn))
shelf = build_cover()
for sgn in (+1, -1):
    shelf = fuse(shelf, build_plateau(sgn))
shelf = as_solid(shelf.intersect(prism_poly(ENV, 7.50, KT)))
shelf = report("north-shelf", shelf)

# Knuckles + pin slots (Stage B spans)
for sgn in (+1, -1):
    for (ka, kb) in KNUCKLE_SPANS:
        xa, xb = (ka, kb) if sgn > 0 else (-kb, -ka)
        shelf = fuse(shelf, xcyl(xa, xb, WRAP_R, AX_Y, AX_Z))
        shelf = cut(shelf, xcyl(xa, xb, 1.05, AX_Y - 0.15, AX_Z),
                    xcyl(xa, xb, 1.05, AX_Y + 0.15, AX_Z),
                    box(xa, xb, AX_Y - 0.15, AX_Y + 0.15,
                        AX_Z - 1.05, AX_Z + 1.05))
# Swept-envelope notches from infill bosses
_env = None
for _p in ENV_PIECES:
    _env = _p if _env is None else fuse(_env, _p)
_env = as_solid(_env.intersect(box(-12.5, 12.5, -8.0, 8.0, 8.0, 23.5)))
shelf = cut(shelf, _env)

# Latch groove / stem slot (Stage B values; verified clear of Cell 2)
shelf = cut(shelf,
            box(-2.3, 26.3, -63.35, -56.75, 19.8, 22.5),
            box(11.0, 13.0, -61.25, -59.35, 19.05, 19.8),
            box(5.8, 18.2, -63.80, -61.80, 12.90, 22.5))
shelf = report("north-shelf+hinge", shelf)

# Latch receiver cuts — now ENTIRELY inside centre-infill (X 5.6..18.4 < 19.5)!
infill = cut(infill,
             box(5.6, 18.4, -63.80, -61.40, 13.30, 14.15),
             box(5.8, 18.2, -63.25, -61.85, 14.15, 15.20),
             box(13.4, 18.2, -64.37, -61.40, 14.15, 15.20),
             box(5.8, 10.6, -64.37, -61.40, 14.15, 15.20))
infill = report("infill+latch", infill)

# Latch slider (Stage B part, verbatim)
sl = box(2.0, 22.0, -62.85, -57.25, 19.8, 22.0)
for gx in (5.5, 10.5, 15.5):
    sl = cut(sl, box(gx, gx + 1.2, -62.85, -57.25, 21.5, 22.5))
sl = cut(sl, box(11.5, 21.0, -61.05, -59.55, 19.8, 20.7))
sl = fuse(sl,
          box(19.5, 22.0, -61.05, -59.55, 19.85, 20.55),
          box(12.3, 19.5, -61.05, -59.55, 19.90, 20.50),
          box(11.9, 12.9, -61.05, -59.55, 19.05, 20.00),
          box(11.0, 13.0, -63.15, -61.95, 14.10, 20.2),
          box(9.8, 14.2, -63.65, -61.45, 13.35, 14.10))
slider = report("latch-slider", sl)

# ================================================================ TRACKPAD COVER
# Full 360 deg revolved profile fits cleanly inside v6 ENV_IN (R 27.55 < 27.90),
# retiring the old Y=69.00 flat chop & apron! Ear/screw angles follow BOSS_ANGLES.
_prof = [(20.20, 11.25), (20.20, 12.38), (20.52, 12.70),
         (23.00, 12.70), (25.00, 11.31), (26.30, 10.90),
         (27.55, 10.90), (27.55, 10.55), (27.20, 10.30),
         (25.60, 10.30), (25.05, 10.90), (24.60, 11.35),
         (21.00, 11.35), (21.00, 11.25)]
def ring_profile(points):
    wire = bd.Wire.make_polygon([bd.Vector(r, 0, z) for r, z in points])
    ring = bd.revolve(bd.Face(wire), bd.Axis.Z, 360)
    return ring.moved(bd.Location((*PAD_C0, 0)))

cover = ring_profile(_prof)
# The original bevel is only 0.238 thick at r24.6. Raise the local
# shoulder at the two exposed ends, keeping the same seating surface.
# Start south of the 315 degree countersink (south limit Y30.82).
reinforced = ring_profile(_prof[:4] + [(27.55, 12.70)] + _prof[7:])
cover = fuse(cover, as_solid(reinforced.intersect(box(10, 30, 31.2, 54, 9, 14))))
# At HC6, end the lip inside the key's nearest plan radius (24.124).
lip = _annulus(23.5, 31, 9, 14)
cover = cut(cover, as_solid(lip.intersect(box(10, 32, 38, 53, 9, 14))))
SCREW_PTS = []
for _a in BOSS_ANGLES:
    _t = math.radians(_a)
    SCREW_PTS.append((PAD_C0[0] + 26.7 * math.cos(_t),
                      PAD_C0[1] + 26.7 * math.sin(_t)))
    _u = bd.Vector(math.cos(_t), math.sin(_t), 0)
    _v = bd.Vector(-math.sin(_t), math.cos(_t), 0)
    _org = (bd.Vector(PAD_C0[0], PAD_C0[1], 10.90)
            + _u * 24.8 + _v * (-4.5))
    _pl = bd.Plane(origin=_org, x_dir=_u, z_dir=(0, 0, 1))
    cover = fuse(cover, bd.Solid.make_box(3.8, 9.0, 1.0, _pl))
for (sx, sy) in SCREW_PTS:
    cover = cut(cover, cyl(sx, sy, 1.1, 10.20, 11.95),
                bd.Solid.make_cone(1.1, 1.7, 0.7,
                                   bd.Plane(origin=(sx, sy, 11.20))))
cover = as_solid(cover.intersect(prism_poly(ENV_IN, 9.0, 15.0)))
cover = cut(cover, shell)
cover = cut(cover, prism_poly(PLATES_EXP, 9.0, 11.10))
# Break completely through the annulus to its bore. No roof or thin
# inner web over the plug. Keep the original screw ear north of the slot.
cover = cut(cover, box(10, 30, 32.325, 38.675, 7, 24))
cover = report("trackpad-cover", cover)

# ================================================================ SHELF SWING TRIM
_zone = box(-55, 55, -12, 40, -3, 22.5)
_srcs = [as_solid(infill.intersect(_zone)),
         as_solid(tray_l.intersect(_zone)),
         as_solid(tray_r.intersect(_zone)),
         as_solid(shell.intersect(box(-55, -2.0, -12, 40, -3, 22.5))),
         as_solid(shell.intersect(box(2.0, 55, -12, 40, -3, 22.5)))]
_piece = as_solid(shelf.intersect(_zone))
_trimmed = _piece
for _k in range(0, 95):
    _th = 1.0 * _k
    for _s in _srcs:
        if _s is not None:
            _trimmed = cut(_trimmed, rot_ax(_s, _th))
for _s in _srcs:
    if _s is not None:
        _trimmed = cut(_trimmed, rot_ax(_s, 94.5))
_removed = cut(_piece, _trimmed)
shelf = cut(shelf, _removed)
# Axial access from both sides for two 2 x 10.2 mm hinge pins.
for lo, hi in ((-21.30, -10.90), (10.90, 21.30)):
    shelf = cut(shelf, xcyl(lo, hi, 1.05, AX_Y, AX_Z))
shelf = report("north-shelf+swingtrim", shelf)

# South button. The rear shoulders of the skirt limit inward travel.
# Flange spans 75.45..75.95 at rest. Assemble from inside before shell drop.
shell = cut(shell, box(-6.9, -3.1, 71, 76, 6.8, 9.2),
            box(-7.7, -2.3, 74.95, 76, 6.8, 9.2))
infill = cut(infill, box(-6.9, -3.1, 74, 79, 7.0, 9.2),
             box(-7.7, -2.3, 74, 75.95, 7.0, 9.2))
face = box(-6.6, -3.4, 75.8, 78, 7.3, 8.9).intersect(
    cyl(0, 48, R_MAIN - 0.12, 7, 9))
plunger = fuse(box(-6.5, -3.5, 72.0, 75.55, 7.35, 8.65),
               box(-7.4, -2.6, 75.45, 75.95, 7.3, 8.9), as_solid(face))
# ================================================================ EXPORTS
parts = {
    "sw1-plunger": plunger,
    "tray-left": tray_l, "tray-right": tray_r, "centre-infill": infill,
    "shell-central": shell, "north-shelf": shelf,
    "plate-left": plate_l, "plate-right": plate_r,
    "latch-slider": slider, "trackpad-cover": cover,
}
for name, s in parts.items():
    bd.export_step(s, f"{OUT}/{name}.step")
    bd.export_stl(s, f"{OUT}/{name}.stl")
    bd.export_brep(s, f"{ASM}/{name}.brep")
print("exported", len(parts), "parts to", OUT)

json.dump({
    "v6_raw_area": round(V6_RAW.area, 2),
    "v6_raw_bounds": [round(v, 3) for v in V6_RAW.bounds],
    "v6_raw_poly": [[round(x, 3), round(y, 3)] for x, y in V6_RAW.exterior.coords],
    "env_area": round(ENV.area, 2),
    "env_bounds": [round(v, 3) for v in ENV.bounds],
    "env_poly": [[round(x, 3), round(y, 3)] for x, y in ENV.exterior.coords],
    "env_span": [round(ENV.bounds[2] - ENV.bounds[0], 3),
                 round(ENV.bounds[3] - ENV.bounds[1], 3)],
    "corner_e": [round(float(CORNER_E[0]), 3), round(float(CORNER_E[1]), 3)],
    "splice_e": [round(float(SPLICE_E[0]), 3), round(float(SPLICE_E[1]), 3)],
    "p5": [round(float(P5_PT[0]), 3), round(float(P5_PT[1]), 3)],
    "slant_deg": round(SLANT_DEG, 4),
    "cap_extent": round(CAP_EXTENT, 3),
    "split_x": SPLIT_X,
    "seam_ys": list(SEAM_YS),
    "boss_angles": list(BOSS_ANGLES),
    "pocket": {
        "side": "north-west",
        "fly_cx": FLY_CX, "fly_cy": FLY_CY,
        "fly_w": FLY_W, "fly_e": FLY_E,
        "fly_n": FLY_N, "fly_s": FLY_S,
        "mouth_y": MOUTH_Y, "wall_y": WALL_Y,
        "ez_x": EZ_X, "ez_y": EZ_Y,
    },
    "ez_route_floor": EZ_ROUTE_FLOOR,
    "ez_route_full": EZ_ROUTE_FULL,
    "ez_route_len": round(LineString(EZ_ROUTE_FULL).length, 2),
    "batt_route_floor": BATT_ROUTE_FLOOR,
    "batt_route_full": BATT_ROUTE_FULL,
    "batt_route_len": round(LineString(BATT_ROUTE_FULL).length, 2),
}, open(f"{ASM}/params.json", "w"), indent=1)
print("wrote", f"{ASM}/params.json")
