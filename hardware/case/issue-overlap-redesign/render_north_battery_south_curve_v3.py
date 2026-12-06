"""North battery row + south curve — plan-view study figure, v3.

PO feedback surface for the 2026-12-06 direction. Draws the current
design of record (inputs.json board outlines, envelope from the
built case params) faint, and the study elements bold. Assembly
coordinates, north up (asm +Y = south, axis inverted on the page).
No geometry is modified.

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
     circle at the junction J. T and G are shifted together by a
     solved delta so the measured minimum switch-body clearance
     is exactly the floor 3.20 mm (rim 1.2 + wall 2.0), set by
     U_HC6 as in v2.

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
OUT = os.path.join(HERE, "renders", "render-north-battery-south-curve-v3.png")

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
OFF = 3.2                  # case offset (rim 1.2 + wall 2.0)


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
    knots_y = [J[1], T_Y0 + delta, GATE[1] + delta, KNOT_M[1],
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
    return out, J


def min_clearance(R, delta):
    pts, _ = build_curve(R, delta)
    line = LineString(pts)
    return min((line.distance(b), nm) for nm, c, b in BODIES)


def solve_delta(R):
    lo, hi = -3.0, 3.0
    for _ in range(60):
        mid = (lo + hi) / 2
        if min_clearance(R, mid)[0] < OFF:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


R_MAIN = 26.7
DELTA = solve_delta(R_MAIN)
CURVE, JUNC = build_curve(R_MAIN, DELTA)
MIN_SW = min_clearance(R_MAIN, DELTA)
T_PT = (T_X, T_Y0 + DELTA)
# alternative radius feasibility (same construction)
DELTA_ALT = solve_delta(29.9)
MIN_ALT = min_clearance(29.9, DELTA_ALT)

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

print("corner E      :", [round(v, 2) for v in CORNER_E])
print("splice E      :", [round(v, 2) for v in SPLICE_E], "north y", NORTH_Y)
print("slant deg     : %.2f from vertical" % SLANT_DEG)
print("R 26.7: delta = %+.3f  T = (%.2f, %.2f)  min clearance %.3f (%s)"
      % (DELTA, T_PT[0], T_PT[1], MIN_SW[0], MIN_SW[1]))
print("R 29.9: delta = %+.3f  min clearance %.3f  centre depth %.1f"
      % (DELTA_ALT, MIN_ALT[0], TC[1] + 29.9))
print("gate knot     :", [round(v, 2) for v in GATE],
      " shoulder knot:", [round(v, 2) for v in KNOT_M])
print("Main protrusion: %.2f mm at %s" % (MAIN_PROT[0],
      [round(v, 1) for v in MAIN_PROT[1]]))
print("Wing protrusion: R %.2f at %s / L %.2f at %s"
      % (WING_PROT_R[0], [round(v, 1) for v in WING_PROT_R[1]],
         WING_PROT_L[0], [round(v, 1) for v in WING_PROT_L[1]]))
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

# --- southern switch bodies -------------------------------------------
for nm, c, b in BODIES:
    if c[1] > 20:
        xs, ys = b.exterior.xy
        ax.add_patch(MplPoly(list(zip(xs, ys)), closed=True,
                             facecolor="gold", alpha=0.45,
                             edgecolor="darkgoldenrod", lw=1.2, zorder=4))
        ax.plot(c[0], c[1], "+", ms=9, mew=1.6, color="darkgoldenrod",
                zorder=5)
ax.annotate("サムスイッチ本体（15×15）— 曲線はこの南側をかすめる",
            xy=(49.9, 38), xytext=(86, 62),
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
ax.annotate("Wing のサム側先端も %.1f mm はみ出す" % WING_PROT_R[0],
            xy=(-37.5, 54.2), xytext=(-152, 74),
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
ax.annotate("南中央はトラックパッドと同心の円弧 R %.1f（島ディスク R 23.5 + 3.2）\n"
            "＝ トラックパッドの曲線に合わせた半円。通過点3つ（P2–P4）を円弧上に置く\n"
            "中心の深さ %.2f は現行ケースと同じ（R 29.9 案では深さ 77.9）"
            % (R_MAIN, TC[1] + R_MAIN),
            xy=(0, 76.5), xytext=(-152, 90),
            fontsize=11.5, color="darkmagenta", fontweight="bold")
ax.annotate("通過点は最南のサムスイッチ本体の南端 ＋ 3.2（リム1.2＋壁2.0）\n"
            f"実測の最小クリアランス {MIN_SW[0]:.2f} mm — {MIN_SW[1]} の本体が決める",
            xy=(-31.8, 55.6), xytext=(-150, 57),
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
ax.set_title("he-piantor-42 北辺電池一列 ＋ 南辺曲線 — 配置検討図 v3（組立座標・北が上）\n"
             "細線＝現行の基板外形とケース外形／南中央はトラックパッド同心の半円、側辺は Wing の傾きに合わせたハの字（PO指示 2026-12-06）",
             fontsize=14.5)
fig.tight_layout()
fig.savefig(OUT, dpi=160)
print("wrote", OUT)
