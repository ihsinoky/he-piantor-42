"""North battery row + south curve — plan-view study figure, v6.

PO feedback surface for the 2026-12-06 direction. Draws the current
design of record (inputs.json board outlines, envelope from the
built case params) faint, and the study elements bold. Assembly
coordinates, north up (asm +Y = south, axis inverted on the page).
No geometry is modified.

v6 (PO instruction, 2026-12-06, over v5): "move P5 to the position
of the keycap corner, and make it a straight line from there to
the terminus (same on the symmetric side)". P5 (and P1 mirrored)
therefore sits at the point the BINDING KEYCAP CORNER pins on the
v5 outline: the corner of the U_HC6 cap nearest the v5 curve is
(41.48, 48.49) (the cap's south-east corner; v5 min distance
exactly 5.200), and P5 is the v5 curve's nearest point to that
corner, (43.37, 53.34) — i.e. the corner offset by the housing
margin (5.20 = wall 2.0 + inner-wall 3.2) exactly as solved in v5.
From P5 to the terminus E the smooth blend is replaced by ONE
STRAIGHT SEGMENT (same mirrored P1 -> west terminus). The
arc -> P5 connection stays a smooth Hermite blend: tangent to the
arc at the junction J, and meeting P5 with the straight segment's
slope so the join is tangent-continuous. The central arc keeps
R 29.9 about (0, 48) (centre depth 77.9), the ends stay
Wing-matched and the sides stay ha-splayed, as in v5. The cap and
body housing audits are re-run in full on the v6 outline.

v5 (PO instructions, 2026-12-06, over v4): (1) "including the
keycaps, do they fit within the outline?" — the housing audit is
re-run on the CAP footprints (16.5 x 16.5 squares at each key's own
angle; keycap DESIGN.md, branch issue-296-keycaps: all 42 keys are
1u, W = 17 pitch - 0.50 gap = 16.50; the 16.5 width itself is the
MT165-class assumed value, +-0.25, physical measurement an open
print gate). (2) "a larger radius matches my image better; reduce
the pointed feel at the south centre" — the central arc grows from
R 26.7 to R 29.9 (same centre (0, 48), the variant already solved
in the v3/v4 studies; centre depth 74.70 -> 77.9). The blend shift
delta is re-solved on the CAPS so the minimum cap-to-outline
distance is 5.20 mm = wall 2.0 + inner-wall clearance 3.2, the same
housing standard v4 applied to the switch bodies. The script also
prints the cap audit of the v4 outline (R 26.7, body-solved delta)
per region, as the baseline for the PO's question.

v4 (PO instruction, 2026-12-06): "adjust so the key
switches fit inside the enclosure; the arc does not need to hug
the trackpad's circumference exactly — as long as the centre
matches, the radius may be somewhat larger."

Housing audit of v3 (all 42 switch bodies, 15x15 project model,
measured against the FULL case outline): every body was inside
the outline, but against the case INNER WALL (outline shifted
inward by the 2.0 wall) four bodies fell below the 3.2 design
offset — U_HC6 R/L at 1.200 / 1.230 mm and U_HA6 R/L at
2.909 / 2.940 mm. (v2/v3 had solved the blend on the
body-to-outline basis, 3.20 mm, which leaves only the 1.2 rim
to the inner wall at the thumb switches.)

v4 therefore re-solves the blend shift delta so the minimum
body-to-OUTLINE distance is 5.20 mm = wall 2.0 + inner-wall
clearance 3.2, i.e. every switch is housed with the full design
offset from the inner wall. The binding switch is reported by
the audit printed at run time. The central arc keeps R 26.7
(concentric with the trackpad centre (0, 48)): the unhoused
switches sit in the blend region, so the fit is governed by the
blend, not the arc radius; the R 29.9 variant (centre depth
77.9) was re-solved on the same basis and also passes, but is
not needed. Ends stay Wing-matched, side edges stay ha-splayed
at the Wing tilt (see v3 notes below).

v3 (PO instructions, 2026-12-06, three additions over v2):
1. The south CENTRE is a circular arc concentric with the trackpad
   centre (0, 48) — "matched to the trackpad's curve" — carrying 3
   of the 5 passing points. Radius R 26.7 = island disc R 23.5 +
   3.2, so the front reach (0, 74.70) is unchanged from the current
   case. (The R 29.9 variant would put the centre at depth 77.9;
   it also satisfies the thumb graze — checked below — but 26.7 is
   the trackpad's own curve, so it is drawn.)
2. The curve's ends terminate where the Wing-matched lower edge
   ends: at the intersection of the Wing board's lower edge line
   + 3.2 offset with the case side edge — NOT at the old envelope
   points (+-142.86, 26.0) used in v2.
3. The case side edges follow the Wings' tilt: each side edge is
   parallel to the Wing board's outer (east/west end) edge + 3.2
   offset, splayed outward toward the south like the character ha
   (11.0 deg from vertical). The south curve's ends land on these
   slanted side edges; the south end is the widest part.

Construction of the south curve (right half, mirrored):
  arc (centre (0,48), R 26.7, |theta| <= 55 deg from south)
  -> Hermite blend through the thumb anchor T just south of
     U_HC6, a gate knot G and a shoulder knot M (both taken from
     the v2 PCHIP's verified shape), ending at the corner E with
     the Wing lower edge's slope. The blend is tangent to the
     circle at the junction J. T, G and the shoulder knot M are
     shifted together by a solved delta so the measured minimum
     switch-body clearance meets the housing target (v4: 5.20 mm
     to the outline = 3.20 mm to the inner wall; v3 shifted
     T and G only and solved 3.20 mm to the outline — with M
     fixed, U_HA6's nearest point sits on the G->M segment where
     a T/G-only shift barely reaches, so v4 shifts M as well),
     set by the innermost thumb switch as in v2.

Run with the cad-venv python (needs shapely + scipy).
"""
import json, math, os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Polygon as MplPoly, Rectangle
from matplotlib import font_manager
from shapely.geometry import Polygon, LineString, Point
from shapely.affinity import rotate
from shapely.ops import nearest_points
from scipy.interpolate import PchipInterpolator, CubicHermiteSpline

HERE = os.path.dirname(os.path.abspath(__file__))
INP = json.load(open(os.path.join(HERE, "inputs.json")))
ASM = os.path.expanduser(
    "~/workspace/projects/he-piantor-caseredo/.caseovl-runtime/asm3d")
PAR = json.load(open(os.path.join(ASM, "params.json")))
OUT = os.path.join(HERE, "renders", "render-north-battery-south-curve-v6.png")

for f in ("/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
          "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"):
    if os.path.exists(f):
        font_manager.fontManager.addfont(f)
plt.rcParams["font.family"] = "Noto Sans CJK JP"

MAIN = INP["main_outline"]
WING_R = INP["wing_r_outline"]
WING_L = INP["wing_l_outline"]
ENV = PAR["env_poly"]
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
OLD_POLY = spoly(ENV)

# --- consequence measurements (v2 basis) -------------------------------
def max_protrusion(outline):
    best = (0.0, None)
    n = len(outline)
    for i in range(n):
        p, q = outline[i], outline[(i + 1) % n]
        for t in np.linspace(0, 1, 60):
            x = p[0] + (q[0] - p[0]) * t
            y = p[1] + (q[1] - p[1]) * t
            if CURVE[0][0] - 0.01 <= x <= CURVE[-1][0] + 0.01:
                pr = y - curve_y(x)
                if pr > best[0]:
                    best = (pr, (x, y))
    return best


MAIN_PROT = max_protrusion(MAIN)
WING_PROT_R = max_protrusion(WING_R)
WING_PROT_L = max_protrusion(WING_L)
H2 = INP["main_fp"]["H2"]["asm"]
H3 = INP["main_fp"]["H3"]["asm"]
HOLE_S = H3[1] - curve_y(H3[0])              # hole centre south of curve
CUT_AREAS = {}
for nm, o in (("Main", MAIN), ("Wing R", WING_R), ("Wing L", WING_L)):
    CUT_AREAS[nm] = spoly(o).difference(NEW_POLY).area

# --- keycap housing audit (v6 acceptance: every cap, full outline) ----
BOUND = NEW_POLY.boundary
AUDIT = []
for nm, c, b in CAPS:
    d_out = BOUND.distance(b)               # cap to case outline
    AUDIT.append((d_out - WALL, nm, c, NEW_POLY.covers(b), d_out))
AUDIT.sort()
BINDING = AUDIT[0]                          # min inner-wall clearance
assert all(a[3] for a in AUDIT), "a keycap is outside the outline"
assert BINDING[0] >= OFF - 0.01, "cap housing target not met"
BODY_AUDIT = sorted((BOUND.distance(b) - WALL, nm) for nm, c, b in BODIES)
assert all(NEW_POLY.covers(b) for nm, c, b in BODIES)

# inner-wall line along the south curve (outline shifted 2.0 inward)
_cands = []
for _d in (WALL, -WALL):
    _oc = CURVE_LINE.offset_curve(_d)
    _geoms = list(_oc.geoms) if _oc.geom_type == "MultiLineString" else [_oc]
    for _g in _geoms:
        _mp = _g.interpolate(0.5, normalized=True)
        if NEW_POLY.covers(_mp):
            _cands.append(_g)
INNER_LINE = max(_cands, key=lambda g: g.length)

print("corner E      :", [round(v, 2) for v in CORNER_E])
print("splice E      :", [round(v, 2) for v in SPLICE_E], "north y", NORTH_Y)
print("slant deg     : %.2f from vertical" % SLANT_DEG)
print("v4 cap audit  : %d caps on the v4 outline (R 26.7, body-solved "
      "delta %+.3f); min inner-wall clearance %.3f mm at %s (%s); "
      "all inside: %s"
      % (len(CAP_AUDIT_V4), DELTA_V4, CAP_AUDIT_V4[0][0],
         CAP_AUDIT_V4[0][1], CAP_AUDIT_V4[0][3],
         all(a[4] for a in CAP_AUDIT_V4)))
for r in ("central arc", "south blend", "side edges", "north edge"):
    a = REGION_MIN_V4.get(r)
    if a:
        print("   v4 region %-11s: min %.3f mm at %s" % (r, a[0], a[1]))
print("v6 P5         : binding cap corner (%.2f, %.2f) of U_HC6 (R), "
      "v5 distance %.3f -> P5 = (%.2f, %.2f); v5 thumb anchor was "
      "(%.2f, %.2f); straight P5->E slope %.4f"
      % (CAP_CORNER[0], CAP_CORNER[1], _CORNER_DISTS[0][0],
         T_PT[0], T_PT[1], T_PT_V5[0], T_PT_V5[1], LINE_SLOPE))
print("R 29.9 (v6)   : min cap-to-outline %.3f (%s); min body-to-outline "
      "%.3f (%s); centre depth %.1f"
      % (MIN_CAP[0], MIN_CAP[1], MIN_SW[0], MIN_SW[1], TC[1] + R_MAIN))
print("cap audit v6  : %d caps, all inside; min inner-wall clearance "
      "%.3f mm at %s (centre %s); next: %s"
      % (len(AUDIT), BINDING[0], BINDING[1],
         [round(v, 1) for v in BINDING[2]],
         ", ".join("%s %.2f" % (a[1], a[0]) for a in AUDIT[1:4])))
print("body audit v6 : min inner-wall clearance %.3f mm at %s"
      % (BODY_AUDIT[0][0], BODY_AUDIT[0][1]))
print("gate knot     :", [round(v, 2) for v in GATE],
      " shoulder knot:", [round(v, 2) for v in KNOT_M])
print("Main protrusion: %.2f mm at %s" % (MAIN_PROT[0],
      [round(v, 1) for v in MAIN_PROT[1]]))
print("Wing protrusion: R %.2f at %s / L %.2f at %s"
      % (WING_PROT_R[0],
         [round(v, 1) for v in WING_PROT_R[1]] if WING_PROT_R[1] else None,
         WING_PROT_L[0],
         [round(v, 1) for v in WING_PROT_L[1]] if WING_PROT_L[1] else None))
print("H3 centre south of curve: %.2f mm (hole r 1.1)" % HOLE_S)
print("cut areas:", {k: round(v, 1) for k, v in CUT_AREAS.items()})
print("envelope: %.0f -> %.0f mm2 ; span %s -> %s"
      % (OLD_POLY.area, NEW_POLY.area,
         [round(v, 2) for v in OLD_POLY.bounds],
         [round(v, 2) for v in NEW_POLY.bounds]))

# ============================== figure =================================
fig, ax = plt.subplots(figsize=(16, 9.5))

# --- current design of record (faint) -------------------------------
draw_poly(ax, ENV, color="0.45", lw=1.3)
ax.add_patch(Rectangle((-30.25, -64.37), 60.5, 64.0, fill=False,
                       color="tab:green", lw=1.0, alpha=0.55))
ax.text(-27.0, -20.0, "現行電池ベイ", fontsize=10.5, color="tab:green",
        alpha=0.8)
draw_poly(ax, MAIN, color="tab:blue", lw=1.2)
draw_poly(ax, WING_R, color="tab:red", lw=1.1)
draw_poly(ax, WING_L, color="tab:red", lw=1.1)
ax.add_patch(Circle(TC, 23.5, fill=False, color="0.5", lw=0.9, ls="--"))
ax.add_patch(Circle(TC, R_MAIN, fill=False, color="darkmagenta", lw=0.8,
                    ls=":", alpha=0.65))
ax.plot(*TC, "+", ms=11, mew=1.8, color="0.35")
ax.text(2.5, 44.5, "トラックパッド中心 (0, 48)", fontsize=10, color="0.35")
ax.text(100, -30, "Wing R", fontsize=11, color="tab:red")
ax.text(-118, -30, "Wing L", fontsize=11, color="tab:red")
ax.text(-8, 30, "Main", fontsize=11, color="tab:blue")
# Wing reference edges highlighted
draw_poly(ax, [LOW_A, LOW_B], closed=False, color="tab:red", lw=3.0,
          alpha=0.55)
draw_poly(ax, [(-LOW_A[0], LOW_A[1]), (-LOW_B[0], LOW_B[1])], closed=False,
          color="tab:red", lw=3.0, alpha=0.55)
draw_poly(ax, [OUT_A, OUT_B], closed=False, color="tab:red", lw=3.0,
          alpha=0.55)
draw_poly(ax, [(-OUT_A[0], OUT_A[1]), (-OUT_B[0], OUT_B[1])], closed=False,
          color="tab:red", lw=3.0, alpha=0.55)

# --- battery row along the north ------------------------------------
Y0 = -54.5
CELL_L, CELL_D = 50.5, 14.5
ax.add_patch(Rectangle((-79, -62.4), 158, 15.7, fill=False,
                       color="darkorange", lw=1.4, ls="--"))
for cx in (-50.5, 0.0, 50.5):
    ax.add_patch(Rectangle((cx - CELL_L / 2, Y0 - CELL_D / 2), CELL_L,
                           CELL_D, facecolor="orange", alpha=0.55,
                           edgecolor="darkorange", lw=1.6, zorder=5))
    ax.add_patch(Rectangle((cx + CELL_L / 2, Y0 - 2.2), 2.2, 4.4,
                           facecolor="darkorange", edgecolor="darkorange",
                           zorder=5))
    ax.text(cx + CELL_L / 2 - 4.5, Y0, "+", fontsize=13, ha="center",
            va="center", color="black", zorder=6, fontweight="bold")
ax.annotate("", xy=(-79, -68.5), xytext=(79, -68.5),
            arrowprops=dict(arrowstyle="<->", color="darkorange", lw=1.6))
ax.text(0, -71.5, "電池列（北辺一列）全幅 ±79 mm ＝ AA×3 直列 151.5 ＋ ホルダ",
        fontsize=12.5, ha="center", color="darkorange", fontweight="bold")
ax.text(88, Y0 - 3, "中心 y0 = −54.5\n北内壁まで 0.62", fontsize=11,
        color="darkorange")

# --- southern keycaps (audit objects, v5) ------------------------------
for nm, c, b in CAPS:
    xs, ys = b.exterior.xy
    if c[1] > 20:
        ax.add_patch(MplPoly(list(zip(xs, ys)), closed=True,
                             facecolor="gold", alpha=0.45,
                             edgecolor="darkgoldenrod", lw=1.2, zorder=4))
        ax.plot(c[0], c[1], "+", ms=9, mew=1.6, color="darkgoldenrod",
                zorder=5)
    else:
        ax.add_patch(MplPoly(list(zip(xs, ys)), closed=True,
                             facecolor="gold", alpha=0.13,
                             edgecolor="darkgoldenrod", lw=0.6, zorder=3))
ax.annotate("キーキャップ（16.5×16.5、全42個 1u）— 内壁まで 3.2 以上で収納",
            xy=(49.9, 38), xytext=(66, 64),
            fontsize=11.5, color="darkgoldenrod", fontweight="bold",
            arrowprops=dict(arrowstyle="->", color="darkgoldenrod", lw=1.3))

# --- board material outside the new outline (cut shading) -------------
for outline in (MAIN, WING_R, WING_L):
    cut = spoly(outline).difference(NEW_POLY)
    geoms = list(cut.geoms) if cut.geom_type == "MultiPolygon" else [cut]
    for g in geoms:
        if g.area < 0.5:
            continue
        xs, ys = g.exterior.xy
        ax.add_patch(MplPoly(list(zip(xs, ys)), closed=True,
                             facecolor="crimson", alpha=0.20,
                             edgecolor="none", hatch="//", zorder=4))
for hx in (H2[0], H3[0]):
    ax.add_patch(Circle((hx, H3[1]), 1.6, fill=False, color="crimson",
                        lw=1.8, zorder=6))
ax.annotate("Main 両角は曲線から最大 %.1f mm はみ出す（赤ハッチ＝要カット）\n"
            "カット範囲に取り付け穴 H2/H3 が入る（中心が曲線の %.1f mm 南）"
            % (MAIN_PROT[0], HOLE_S),
            xy=(37.5, 70.8), xytext=(58, 92),
            fontsize=12, color="crimson", fontweight="bold",
            arrowprops=dict(arrowstyle="->", color="crimson", lw=1.4))
if WING_PROT_R[0] > 0.05:
    ax.annotate("Wing のサム側先端も %.1f mm はみ出す" % WING_PROT_R[0],
                xy=(-37.5, 54.2), xytext=(-152, 74),
                fontsize=11, color="crimson",
                arrowprops=dict(arrowstyle="->", color="crimson", lw=1.2))
else:
    ax.annotate("Wing のサム側先端はこの曲線の内側に収まった（はみ出し 0）",
                xy=(-37.5, 54.2), xytext=(-152, 68),
                fontsize=11, color="crimson",
                arrowprops=dict(arrowstyle="->", color="crimson", lw=1.2))

# --- Wing lower-edge +3.2 dashed lines (end reference) -----------------
for sgn in (1, -1):
    ax.plot([sgn * LOW_P[0], sgn * float(CORNER_E[0])],
            [LOW_P[1], float(CORNER_E[1])],
            color="tab:red", lw=1.1, ls="--", alpha=0.8)
ax.annotate("Wing 下エッジ（赤太線）+ 3.2 の線（破線）",
            xy=(120, 20.5), xytext=(88, 34),
            fontsize=10.5, color="tab:red",
            arrowprops=dict(arrowstyle="->", color="tab:red", lw=1.1))

# --- new case outline: slanted sides + south curve ---------------------
draw_poly(ax, [side_e[0], side_e[1]], closed=False, color="darkmagenta",
          lw=2.6, zorder=7)
draw_poly(ax, [side_w[0], side_w[1]], closed=False, color="darkmagenta",
          lw=2.6, zorder=7)
draw_poly(ax, CURVE, closed=False, color="darkmagenta", lw=3.0, zorder=7)
_ix, _iy = INNER_LINE.xy
ax.plot(_ix, _iy, color="darkmagenta", lw=1.2, ls=(0, (5, 3)), alpha=0.75,
        zorder=6)
ax.annotate("破線＝ケース内壁（外形から壁 2.0 の内側）— キーキャップはこの内側に 3.2 以上あけて収まる",
            xy=(-60, 66), xytext=(-152, 40),
            fontsize=11, color="darkmagenta",
            arrowprops=dict(arrowstyle="->", color="darkmagenta", lw=1.1))
ax.annotate("側辺：Wing 外縁に平行 + 3.2（鉛直から %.1f°、南で開くハの字）"
            % SLANT_DEG,
            xy=(140, -18), xytext=(52, -34),
            fontsize=11.5, color="darkmagenta", fontweight="bold",
            arrowprops=dict(arrowstyle="->", color="darkmagenta", lw=1.3))
for sgn, lab in ((1, "終端 (+%.1f, %.1f)" % (CORNER_E[0], CORNER_E[1])),
                 (-1, "終端 (−%.1f, %.1f)" % (CORNER_E[0], CORNER_E[1]))):
    ax.plot(sgn * CORNER_E[0], CORNER_E[1], "s", ms=9, mfc="white",
            mec="darkmagenta", mew=2.0, zorder=8)
ax.annotate("終端 (±%.1f, %.1f)：Wing 下エッジ +3.2 の線と側辺の交点\n"
            "（ケース下辺の終わりは Wing に合わせた位置）"
            % (CORNER_E[0], CORNER_E[1]),
            xy=(float(CORNER_E[0]), float(CORNER_E[1])),
            xytext=(58, 8),
            fontsize=11, color="darkmagenta", fontweight="bold",
            arrowprops=dict(arrowstyle="->", color="darkmagenta", lw=1.3))

# --- passing points -----------------------------------------------------
ARC_PTS = [(R_MAIN * math.sin(math.radians(a)),
            TC[1] + R_MAIN * math.cos(math.radians(a)))
           for a in (-40.0, 0.0, 40.0)]
PASS5 = [(-T_PT[0], T_PT[1]), ARC_PTS[0], ARC_PTS[1], ARC_PTS[2],
         (T_PT[0], T_PT[1])]
for i, (px, py) in enumerate(PASS5, 1):
    ax.plot(px, py, "o", ms=10, mfc="white", mec="darkmagenta", mew=2.2,
            zorder=8)
    off, ha = {1: ((-8, -18), "right"), 2: ((10, 12), "center"),
               3: ((0, 12), "center"), 4: ((-10, 12), "center"),
               5: ((8, -18), "left")}[i]
    ax.annotate(f"P{i} ({px:+.1f}, {py:.1f})", (px, py),
                textcoords="offset points", xytext=off, ha=ha,
                fontsize=10, color="darkmagenta", fontweight="bold",
                bbox=dict(fc="white", ec="none", alpha=0.8, pad=1.2))
ax.annotate("南中央はトラックパッドと同心の円弧 R %.1f（v5 で拡大した半径のまま）。通過点3つ（P2–P4）を円弧上に置く\n"
            "中心の深さ %.2f"
            % (R_MAIN, TC[1] + R_MAIN),
            xy=(0, 79.0), xytext=(-152, 90),
            fontsize=11.5, color="darkmagenta", fontweight="bold")
# binding keycap corners and their margin points (P5 / P1)
for sgn in (1, -1):
    cx, cy = sgn * CAP_CORNER[0], CAP_CORNER[1]
    ax.plot(cx, cy, "D", ms=8, mfc="gold", mec="darkgoldenrod", mew=1.8,
            zorder=9)
    ax.plot([cx, sgn * T_PT[0]], [cy, T_PT[1]], color="darkgoldenrod",
            lw=1.4, ls=(0, (4, 2)), zorder=8)
ax.annotate("キーキャップ角（U_HC6 の南東角）から収納マージン 5.20 の点が P5／P1\n"
            "P5・P1 から終端までは直線（対称側も同様）",
            xy=(CAP_CORNER[0], CAP_CORNER[1]), xytext=(58, 40),
            fontsize=11.5, color="darkgoldenrod", fontweight="bold",
            arrowprops=dict(arrowstyle="->", color="darkgoldenrod", lw=1.3))
ax.annotate("v6：P5／P1 を、拘束するキーキャップ角の位置（角から 5.20 の点）へ移し、\n"
            "そこから終端までは直線にした（円弧→P5／P1 は滑らかなつなぎのまま）\n"
            f"全42個の監査：最小の内壁クリアランス {BINDING[0]:.2f} mm — {BINDING[1]} のキャップが決める",
            xy=(-T_PT[0], T_PT[1]), xytext=(-150, 57),
            fontsize=12, color="darkmagenta", fontweight="bold",
            arrowprops=dict(arrowstyle="->", color="darkmagenta", lw=1.4))
_nb = NEW_POLY.bounds
_ob = OLD_POLY.bounds
ax.text(-152, 97,
        "ケース外形：面積 %.0f → %.0f mm²／ span %.2f × %.2f → %.2f × %.2f"
        "（南端の終端間が最幅）"
        % (OLD_POLY.area, NEW_POLY.area,
           _ob[2] - _ob[0], _ob[3] - _ob[1],
           _nb[2] - _nb[0], _nb[3] - _nb[1]),
        fontsize=11.5, color="0.3")

# --- frame ------------------------------------------------------------
ax.annotate("", xy=(-152, -58), xytext=(-152, -38),
            arrowprops=dict(arrowstyle="->", color="black", lw=2))
ax.text(-152, -61.5, "北", fontsize=15, ha="center", fontweight="bold")
ax.set_xlim(-160, 160)
ax.set_ylim(100, -78)
ax.set_aspect("equal")
ax.grid(True, color="0.9", lw=0.6)
ax.set_xlabel("asm X (mm)")
ax.set_ylabel("asm Y (mm)（+Y = 南）")
ax.set_title("he-piantor-42 北辺電池一列 ＋ 南辺曲線 — 配置検討図 v6（組立座標・北が上）\n"
             "細線＝現行の基板外形とケース外形／P5・P1 をキーキャップ角の位置へ移し、終端まで直線に（PO指示 2026-12-06）",
             fontsize=14.5)
fig.tight_layout()
fig.savefig(OUT, dpi=160)
print("wrote", OUT)
