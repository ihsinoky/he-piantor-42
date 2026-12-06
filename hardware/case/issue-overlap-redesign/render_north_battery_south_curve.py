"""North battery row + south curve — plan-view study figure.

PO feedback surface for the 2026-12-06 direction (paper mockup):
batteries in a row along the north, Main south corners chamfered,
south edge as a smooth curve through 5 passing points. Draws the
current design of record (inputs.json board outlines, envelope from
the built case params) faint, and the study elements bold.
Assembly coordinates, north up (asm +Y = south, so the axis is
inverted on the page). No geometry is modified.
"""
import json, math, os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, FancyArrowPatch, Polygon as MplPoly, Rectangle
from matplotlib import font_manager

HERE = os.path.dirname(os.path.abspath(__file__))
INP = json.load(open(os.path.join(HERE, "inputs.json")))
ASM = os.path.expanduser(
    "~/workspace/projects/he-piantor-caseredo/.caseovl-runtime/asm3d")
PAR = json.load(open(os.path.join(ASM, "params.json")))
OUT = os.path.join(HERE, "renders", "render-north-battery-south-curve.png")

for f in ("/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
          "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"):
    if os.path.exists(f):
        font_manager.fontManager.addfont(f)
plt.rcParams["font.family"] = "Noto Sans CJK JP"

MAIN = INP["main_outline"]
WING_R = INP["wing_r_outline"]
WING_L = INP["wing_l_outline"]
ENV = PAR["env_poly"]


def draw_poly(ax, pts, closed=True, **kw):
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    if closed:
        xs.append(xs[0])
        ys.append(ys[0])
    ax.plot(xs, ys, **kw)


def south_curve(pts, n=400):
    """Smooth monotone (PCHIP) curve through the passing points —
    no overshoot beyond the front point, unlike a plain spline."""
    try:
        from scipy.interpolate import PchipInterpolator
        xs = [p[0] for p in pts]
        ys = [p[1] for p in pts]
        f = PchipInterpolator(xs, ys)
        gx = [xs[0] + (xs[-1] - xs[0]) * i / n for i in range(n + 1)]
        return [(x, float(f(x))) for x in gx]
    except ImportError:
        return catmull_rom(pts)
def catmull_rom(pts, n_per=60):
    """Uniform Catmull-Rom spline through pts (endpoints duplicated).
    Fallback only, if scipy is unavailable."""
    p = [pts[0]] + list(pts) + [pts[-1]]
    out = []
    for i in range(len(p) - 3):
        p0, p1, p2, p3 = p[i], p[i + 1], p[i + 2], p[i + 3]
        for j in range(n_per):
            t = j / n_per
            t2, t3 = t * t, t * t * t
            out.append(tuple(
                0.5 * ((2 * p1[k]) + (-p0[k] + p2[k]) * t
                       + (2 * p0[k] - 5 * p1[k] + 4 * p2[k] - p3[k]) * t2
                       + (-p0[k] + 3 * p1[k] - 3 * p2[k] + p3[k]) * t3)
                for k in (0, 1)))
    out.append(pts[-1])
    return out


def chamfer_pts(corner, nb_a, nb_b, d):
    """Points d mm from corner along the two edges meeting there."""
    res = []
    for nb in (nb_a, nb_b):
        vx, vy = nb[0] - corner[0], nb[1] - corner[1]
        L = math.hypot(vx, vy)
        res.append((corner[0] + vx / L * d, corner[1] + vy / L * d))
    return res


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
ax.add_patch(Circle((0, 48), 23.5, fill=False, color="0.5", lw=0.9,
                    ls="--"))
ax.text(0, 48, "トラックパッド島", fontsize=10, color="0.4",
        ha="center", va="center")
ax.text(100, -30, "Wing R", fontsize=11, color="tab:red")
ax.text(-118, -30, "Wing L", fontsize=11, color="tab:red")
ax.text(-8, 30, "Main", fontsize=11, color="tab:blue")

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

# --- Main south-corner chamfers, d = 8 -------------------------------
for corner, na, nb in (((37.5, 70.8), (13.0, 71.11), (36.5, 48.0)),
                       ((-37.5, 70.8), (-36.5, 48.0), (-13.0, 71.11))):
    q1, q2 = chamfer_pts(corner, na, nb, 8.0)
    tri = MplPoly([corner, q1, q2], closed=True, facecolor="crimson",
                  alpha=0.20, edgecolor="none", hatch="//", zorder=4)
    ax.add_patch(tri)
    ax.plot([q1[0], q2[0]], [q1[1], q2[1]], color="crimson", lw=3.0,
            zorder=6)
ax.annotate("Main 南角 面取り d=8\n最近接アイテム（H2/H3）まで +1.627",
            xy=(36.6, 66.5), xytext=(62, 88),
            fontsize=12, color="crimson", fontweight="bold",
            arrowprops=dict(arrowstyle="->", color="crimson", lw=1.4))

# --- south curve through 5 passing points ----------------------------
PASS = [(-142.86, 26.0), (-40.7, 71.5), (0.0, 74.70),
        (40.7, 71.5), (142.86, 26.0)]
curve = south_curve(PASS)
draw_poly(ax, curve, closed=False, color="darkmagenta", lw=3.0, zorder=7)
for i, (px, py) in enumerate(PASS, 1):
    ax.plot(px, py, "o", ms=10, mfc="white", mec="darkmagenta", mew=2.2,
            zorder=8)
    dy = 6.5 if py > 40 else -8.5
    ax.annotate(f"P{i}\n({px:+.1f}, {py:.1f})", (px, py),
                textcoords="offset points", xytext=(0, dy if py <= 40 else 8),
                fontsize=10.5, ha="center", color="darkmagenta",
                fontweight="bold",
                bbox=dict(fc="white", ec="none", alpha=0.8, pad=1.2))
ax.annotate("南辺曲線：基板までの最悪距離 2.76（面取り併用時の検討実測値／設計オフセット 3.2）",
            xy=(0, 74.9), xytext=(-118, 92),
            fontsize=12, color="darkmagenta", fontweight="bold",
            arrowprops=dict(arrowstyle="->", color="darkmagenta", lw=1.4))

# --- Wing front slope steps (the curve's other binding spots) --------
for sx in (83.6, -83.6):
    ax.plot(sx, 34.7, "x", ms=13, mew=2.6, color="darkmagenta", zorder=8)
ax.annotate("Wing 前面斜辺の段差（曲線の拘束点） (±83.6, 34.7)",
            xy=(-83.6, 34.7), xytext=(-140, 52),
            fontsize=11.5, color="darkmagenta",
            arrowprops=dict(arrowstyle="->", color="darkmagenta", lw=1.3))

# --- frame ------------------------------------------------------------
ax.annotate("", xy=(-152, -58), xytext=(-152, -38),
            arrowprops=dict(arrowstyle="->", color="black", lw=2))
ax.text(-152, -61.5, "北", fontsize=15, ha="center", fontweight="bold")
ax.set_xlim(-160, 160)
ax.set_ylim(100, -78)  # inverted: asm -Y (north) up
ax.set_aspect("equal")
ax.grid(True, color="0.9", lw=0.6)
ax.set_xlabel("asm X (mm)")
ax.set_ylabel("asm Y (mm)（+Y = 南）")
ax.set_title("he-piantor-42 北辺電池一列 ＋ 南辺曲線 — 配置検討図（組立座標・北が上）\n"
             "細線＝現行の基板外形とケース外形／太線＝検討要素（PO紙モック方針 2026-12-06）",
             fontsize=14.5)
fig.tight_layout()
fig.savefig(OUT, dpi=160)
print("wrote", OUT)
