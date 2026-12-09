"""v6 case outline construction of record (PO 2026-12-06, D-071) as an
importable module for the bake-off-3 case rebuild.

Extracted from render_north_battery_south_curve_v6.py (plot code and the
dependency on a previous build's params.json removed; the construction
itself is unchanged: south arc R 29.9 about (0, 48), Hermite blend to the
binding keycap corner P5, straight P5 -> E, ha sides at the Wing tilt).
Board/key inputs come from inputs.json (re-extracted from the fixed refs).
"""
import json, math, os
import numpy as np
from shapely.geometry import Polygon, LineString, Point
from shapely.affinity import rotate
from shapely.ops import nearest_points
from scipy.interpolate import PchipInterpolator, CubicHermiteSpline

HERE = os.path.dirname(os.path.abspath(__file__))
INP = json.load(open(os.path.join(HERE, "inputs.json")))


MAIN = INP["main_outline"]
WING_R = INP["wing_r_outline"]
WING_L = INP["wing_l_outline"]
FLUSH_Y_V6 = -64.37
ENV = [(0.0, FLUSH_Y_V6)]   # only the north line is read (NORTH_Y)
TC = (0.0, 48.0)          # trackpad centre, asm
OFF = 3.2                  # design offset: switch body to case INNER wall
WALL = 2.0                 # case wall thickness (outline = inner wall + 2.0)
TARGET = OFF + WALL        # required body-to-outline distance: 5.20


def spoly(pts):
    p = Polygon(pts)
    return p if p.is_valid else p.buffer(0)


def draw_poly(ax, pts, closed=True, **kw):
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    if closed:
        xs.append(xs[0])
        ys.append(ys[0])
    ax.plot(xs, ys, **kw)


# --- Wing R reference edges (vertices of record) ----------------------
def find_seg(outline, a, b):
    n = len(outline)
    for i in range(n):
        p, q = outline[i], outline[(i + 1) % n]
        if (math.dist(p, a) < 0.01 and math.dist(q, b) < 0.01) or \
           (math.dist(p, b) < 0.01 and math.dist(q, a) < 0.01):
            return tuple(p), tuple(q)
    raise ValueError("segment not found")


WR_POLY = spoly(WING_R)
LOW_A, LOW_B = find_seg(WING_R, (107.515, 20.629), (140.890, 14.142))
OUT_A, OUT_B = find_seg(WING_R, (142.470, 11.786), (132.743, -38.253))


def offset_line(p, q, poly, dist=OFF):
    """Line through segment pq shifted dist away from poly's interior."""
    d = np.array(q, float) - np.array(p, float)
    d = d / np.linalg.norm(d)
    mid = (np.array(p, float) + np.array(q, float)) / 2
    cen = np.array(poly.centroid.coords[0])
    n = np.array([d[1], -d[0]])
    for cand in (n, -n):
        pt = mid + cand * dist
        if not Point(pt).within(poly) and \
                np.linalg.norm(pt - cen) > np.linalg.norm(mid - cen):
            n = cand
            break
    a = np.array(p, float) + n * dist
    return a, d  # point + unit direction of the offset line


LOW_P, LOW_D = offset_line(LOW_A, LOW_B, WR_POLY)   # Wing lower edge + 3.2
SID_P, SID_D = offset_line(OUT_A, OUT_B, WR_POLY)   # Wing outer edge + 3.2


def line_intersect(p1, d1, p2, d2):
    A = np.column_stack([d1, -d2])
    t = np.linalg.solve(A, p2 - p1)
    return p1 + t[0] * d1


CORNER_E = line_intersect(SID_P, SID_D, LOW_P, LOW_D)   # curve end (east)
SLANT_DEG = math.degrees(math.atan2(abs(SID_D[0]), abs(SID_D[1])))
# lower-edge slope, west->east
_ld = np.array(LOW_B, float) - np.array(LOW_A, float)
LOW_SLOPE = _ld[1] / _ld[0]
# side line splice with the envelope north edge (y = env top)
NORTH_Y = min(p[1] for p in ENV)
s_north = (NORTH_Y - SID_P[1]) / SID_D[1]
SPLICE_E = SID_P + s_north * SID_D

# --- switch bodies (project model, as v2) -----------------------------
KEYNAME = {}
for side, fp in (("R", INP["wing_r_fp"]), ("L", INP["wing_l_fp"])):
    for name, d in fp.items():
        if name.startswith("U_H"):
            KEYNAME[tuple(np.round(d["asm"], 1))] = name


def sw_body(c, ang):
    p = Polygon([(c[0] - 7.5, c[1] - 7.5), (c[0] + 7.5, c[1] - 7.5),
                 (c[0] + 7.5, c[1] + 7.5), (c[0] - 7.5, c[1] + 7.5)])
    return rotate(p, ang, origin=(c[0], c[1]))


BODIES = []
for keys, ang in ((INP["keys_r"], -11.0), (INP["keys_l"], 11.0)):
    for c in keys:
        BODIES.append((KEYNAME.get(tuple(np.round(c, 1)), "?"), c,
                       sw_body(c, ang)))


# --- keycap footprints (keycap DESIGN.md: all 42 keys 1u, 16.5 sq) ----
def cap_poly(c, ang):
    h = 16.5 / 2
    p = Polygon([(c[0] - h, c[1] - h), (c[0] + h, c[1] - h),
                 (c[0] + h, c[1] + h), (c[0] - h, c[1] + h)])
    return rotate(p, ang, origin=(c[0], c[1]))


CAPS = []
for keys, ang in ((INP["keys_r"], -11.0), (INP["keys_l"], 11.0)):
    for c in keys:
        CAPS.append((KEYNAME.get(tuple(np.round(c, 1)), "?"), c,
                     cap_poly(c, ang)))

# --- v2 PCHIP: source of the gate / shoulder knots --------------------
V2_PASS = [(-142.86, 26.0), (-31.8, 54.81), (0.0, 74.70),
           (31.8, 54.81), (142.86, 26.0)]
_v2f = PchipInterpolator([p[0] for p in V2_PASS], [p[1] for p in V2_PASS])
_v2d = _v2f.derivative()
_v2line = LineString([(x, float(_v2f(x)))
                      for x in np.linspace(-142.86, 142.86, 2401)])
_hc6_r = [b for nm, c, b in BODIES
          if nm == "U_HC6" and c[0] > 0][0]
_gp, _ = nearest_points(_v2line, _hc6_r)
GATE = (float(_gp.x), float(_gp.y))          # v2 closest-approach point
M_X = 85.0
KNOT_M = (M_X, float(_v2f(M_X)))
T_X = 31.8
T_Y0 = 54.81

# --- south-curve builder (radius R, thumb-knot shift delta) -----------
TH_J = math.radians(55.0)                    # arc half-angle at junction


def build_curve(R, delta):
    J = (R * math.sin(TH_J), TC[1] + R * math.cos(TH_J))
    mJ = -math.tan(TH_J)                     # circle tangent dy/dx at J
    knots_x = [J[0], T_X, GATE[0], M_X, float(CORNER_E[0])]
    knots_y = [J[1], T_Y0 + delta, GATE[1] + delta, KNOT_M[1] + delta,
               float(CORNER_E[1])]
    slopes = [mJ, float(_v2d(T_X)), float(_v2d(GATE[0])),
              float(_v2d(M_X)), LOW_SLOPE]
    hs = CubicHermiteSpline(knots_x, knots_y, slopes)
    xb = np.linspace(J[0], CORNER_E[0], 500)
    blend_r = [(float(x), float(hs(x))) for x in xb]
    tha = np.linspace(-TH_J, TH_J, 241)
    arc = [(R * math.sin(t), TC[1] + R * math.cos(t)) for t in tha]
    blend_l = [(-x, y) for x, y in reversed(blend_r)]
    pts = [(-float(CORNER_E[0]), float(CORNER_E[1]))] + blend_l + arc \
        + blend_r + [(float(CORNER_E[0]), float(CORNER_E[1]))]
    # drop consecutive duplicates at the joins
    out = [pts[0]]
    for p in pts[1:]:
        if math.dist(p, out[-1]) > 1e-9:
            out.append(p)
    return out, J, arc, blend_r


def min_clearance(R, delta, items=None):
    pts, *_ = build_curve(R, delta)
    line = LineString(pts)
    return min((line.distance(b), nm) for nm, c, b in (items or BODIES))


def solve_delta(R, target=TARGET, items=None):
    lo, hi = -3.0, 5.0
    for _ in range(60):
        mid = (lo + hi) / 2
        if min_clearance(R, mid, items)[0] < target:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


# --- side segments (independent of the curve; shared by v4/v5) --------
side_e = [(float(SPLICE_E[0]), NORTH_Y),
          (float(CORNER_E[0]), float(CORNER_E[1]))]
side_w = [(-float(CORNER_E[0]), float(CORNER_E[1])),
          (-float(SPLICE_E[0]), NORTH_Y)]

# --- v4 baseline: cap audit on the v4 outline (R 26.7, body-solved) ---
DELTA_V4 = solve_delta(26.7)                       # bodies, target 5.20
CURVE_V4, _, ARC_V4, BLEND_V4 = build_curve(26.7, DELTA_V4)
V4_POLY = spoly([side_e[0], side_w[1], side_w[0]] + CURVE_V4)
_BLEND_L_V4 = [(-x, y) for x, y in reversed(BLEND_V4)]
REGIONS_V4 = {
    "central arc": [LineString(ARC_V4)],
    "south blend": [LineString(BLEND_V4), LineString(_BLEND_L_V4)],
    "side edges": [LineString(side_e), LineString(side_w)],
    "north edge": [LineString([side_w[1], side_e[0]])],
}
CAP_AUDIT_V4 = []          # (inner-wall clearance, name, centre, region)
for nm, c, cp in CAPS:
    d_full = V4_POLY.boundary.distance(cp)
    reg = min(REGIONS_V4,
              key=lambda r: min(g.distance(cp) for g in REGIONS_V4[r]))
    CAP_AUDIT_V4.append((d_full - WALL, nm, c, reg, V4_POLY.covers(cp)))
CAP_AUDIT_V4.sort()
REGION_MIN_V4 = {}
for a in CAP_AUDIT_V4:
    REGION_MIN_V4.setdefault(a[3], a)

# --- v5 baseline: larger radius, delta solved on the CAP footprints ---
R_MAIN = 29.9
DELTA = solve_delta(R_MAIN, items=CAPS)
CURVE_V5, JUNC, ARC_PTS_ALL, BLEND_R_PTS = build_curve(R_MAIN, DELTA)
T_PT_V5 = (T_X, T_Y0 + DELTA)

# --- v6: P5/P1 at the binding cap corner; P5 -> terminus straight -----
# The U_HC6 (R) cap corner that binds the v5 outline, and the v5
# curve's nearest point to it: that point is P5 in v6.
_HC6_CAP = [cp for nm, c, cp in CAPS if nm == "U_HC6" and c[0] > 0][0]
_V5LINE = LineString(CURVE_V5)
_CORNER_DISTS = sorted((_V5LINE.distance(Point(pt)), pt)
                       for pt in list(_HC6_CAP.exterior.coords)[:-1])
CAP_CORNER = _CORNER_DISTS[0][1]             # (41.48, 48.49), dist 5.200
_NP, _ = nearest_points(_V5LINE, Point(CAP_CORNER))
_DIR = np.array([_NP.x, _NP.y]) - np.array(CAP_CORNER, float)
_DIR = _DIR / np.linalg.norm(_DIR)
# P5: the corner offset by the housing margin along the v5 contact
# direction (+0.005 so the tangent-joined straight segment keeps
# the full 5.20 everywhere, not only at the point itself)
T_NEW = tuple(np.array(CAP_CORNER, float) + _DIR * (TARGET + 0.005))
LINE_SLOPE = (float(CORNER_E[1]) - T_NEW[1]) / (float(CORNER_E[0]) - T_NEW[0])


def build_curve_v6(R):
    J = (R * math.sin(TH_J), TC[1] + R * math.cos(TH_J))
    mJ = -math.tan(TH_J)                     # circle tangent at J
    hs = CubicHermiteSpline([J[0], T_NEW[0]], [J[1], T_NEW[1]],
                            [mJ, LINE_SLOPE])
    xb = np.linspace(J[0], T_NEW[0], 200)
    blend_r = [(float(x), float(hs(x))) for x in xb]
    xs_line = np.linspace(T_NEW[0], float(CORNER_E[0]), 80)
    seg_r = [(float(x), T_NEW[1] + LINE_SLOPE * (x - T_NEW[0]))
             for x in xs_line[1:]]
    right = blend_r + seg_r                  # J -> P5 -> E (straight)
    tha = np.linspace(-TH_J, TH_J, 241)
    arc = [(R * math.sin(t), TC[1] + R * math.cos(t)) for t in tha]
    left = [(-x, y) for x, y in reversed(right)]
    pts = left + arc + right
    out = [pts[0]]
    for p in pts[1:]:
        if math.dist(p, out[-1]) > 1e-9:
            out.append(p)
    return out, J, arc, blend_r


CURVE, JUNC, ARC_PTS_ALL, BLEND_R_PTS = build_curve_v6(R_MAIN)
_LINE6 = LineString(CURVE)
MIN_CAP = min((_LINE6.distance(b), nm) for nm, c, b in CAPS)
MIN_SW = min((_LINE6.distance(b), nm) for nm, c, b in BODIES)
T_PT = T_NEW

CURVE_LINE = LineString(CURVE)
_xs = np.array([p[0] for p in CURVE])
_ys = np.array([p[1] for p in CURVE])


def curve_y(x):
    return float(np.interp(x, _xs, _ys))


# --- new case outline (north chain + slanted sides + curve) -----------
side_e = [(float(SPLICE_E[0]), NORTH_Y),
          (float(CORNER_E[0]), float(CORNER_E[1]))]
side_w = [(-float(CORNER_E[0]), float(CORNER_E[1])),
          (-float(SPLICE_E[0]), NORTH_Y)]
NEW_OUTLINE = [side_e[0], side_w[1], side_w[0]] + CURVE
NEW_POLY = spoly(NEW_OUTLINE)
OLD_POLY = None


OUTLINE_RAW = NEW_OUTLINE
