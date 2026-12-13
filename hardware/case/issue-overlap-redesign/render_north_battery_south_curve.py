"""North battery row + south curve — plan-view study figure, v2.

PO feedback surface for the 2026-12-06 direction (paper mockup):
batteries in a row along the north, south edge as a smooth curve
through 5 passing points. Draws the current design of record
(inputs.json board outlines, envelope from the built case params)
faint, and the study elements bold. Assembly coordinates, north up
(asm +Y = south, so the axis is inverted on the page). No geometry
is modified.

v2 (PO correction, 2026-12-06): the v1 curve hugged the boards'
offset chain and treated the Wing front slope steps as constraint
points — both wrong per the PO. The curve is now anchored as the PO
specified: ends at the Wing tips, intermediate points JUST SOUTH of
the southernmost key switches (the thumb cluster), centre following
the sweep south of Main. Switch bodies are the project's own model
(15 x 15 mm at each key centre, rotated with the Wing, as in
REPORT-case-south-margin). P2/P4 height was solved so the measured
minimum switch-body clearance is exactly the construction floor
3.20 mm (rim 1.2 + wall 2.0), set by the innermost thumb switch
U_HC6. Consequence, drawn on the figure: Main's south corners
protrude up to 18.2 mm beyond this curve (the cut the PO's red
marks call for; the cut region contains mounting holes H2/H3), and
the Wing thumb-end vertices protrude 1.7 mm.

Run with the cad-venv python (needs shapely + scipy).
"""
import json, math, os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Polygon as MplPoly, Rectangle
from matplotlib import font_manager
from shapely.geometry import Polygon, LineString
from shapely.affinity import rotate
from scipy.interpolate import PchipInterpolator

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


# --- the PO's curve: 5 passing points, PCHIP sweep --------------------
PASS = [(-142.86, 26.0), (-31.8, 54.81), (0.0, 74.70),
        (31.8, 54.81), (142.86, 26.0)]
_f = PchipInterpolator([p[0] for p in PASS], [p[1] for p in PASS])
_gx = np.linspace(-142.86, 142.86, 1201)
CURVE = [(x, float(_f(x))) for x in _gx]
CURVE_LINE = LineString(CURVE)
SOUTH_OF_CURVE = Polygon(CURVE + [(142.86, 300.0), (-142.86, 300.0)])

# --- switch bodies (15x15, Wing angle) --------------------------------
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
MIN_SW = min((CURVE_LINE.distance(b), nm) for nm, c, b in BODIES)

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

# --- southern switch bodies (what the curve hugs) ---------------------
for nm, c, b in BODIES:
    if c[1] > 20:  # thumb cluster only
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

# --- board material the curve cuts (protrusion shading) ---------------
for outline in (MAIN, WING_R, WING_L):
    cut = spoly(outline).intersection(SOUTH_OF_CURVE)
    geoms = list(cut.geoms) if cut.geom_type == "MultiPolygon" else [cut]
    for g in geoms:
        if g.area < 0.5:
            continue
        xs, ys = g.exterior.xy
        ax.add_patch(MplPoly(list(zip(xs, ys)), closed=True,
                             facecolor="crimson", alpha=0.20,
                             edgecolor="none", hatch="//", zorder=4))
for hx in (-31.893, 31.893):
    ax.add_patch(Circle((hx, 64.4), 1.6, fill=False, color="crimson",
                        lw=1.8, zorder=6))
ax.annotate("Main 両角は曲線から最大 18.2 mm はみ出す（赤ハッチ＝要カット）\n"
            "カット範囲に取り付け穴 H2/H3 が入る（中心が曲線の 9.6 mm 南）",
            xy=(37.5, 70.8), xytext=(58, 92),
            fontsize=12, color="crimson", fontweight="bold",
            arrowprops=dict(arrowstyle="->", color="crimson", lw=1.4))
ax.annotate("Wing のサム側先端も 1.7 mm はみ出す",
            xy=(-37.5, 54.2), xytext=(-148, 84),
            fontsize=11, color="crimson",
            arrowprops=dict(arrowstyle="->", color="crimson", lw=1.2))

# --- south curve through 5 passing points ----------------------------
draw_poly(ax, CURVE, closed=False, color="darkmagenta", lw=3.0, zorder=7)
for i, (px, py) in enumerate(PASS, 1):
    ax.plot(px, py, "o", ms=10, mfc="white", mec="darkmagenta", mew=2.2,
            zorder=8)
    ax.annotate(f"P{i}\n({px:+.1f}, {py:.1f})", (px, py),
                textcoords="offset points",
                xytext=(0, 8 if py > 40 else -26),
                fontsize=10.5, ha="center", color="darkmagenta",
                fontweight="bold",
                bbox=dict(fc="white", ec="none", alpha=0.8, pad=1.2))
ax.annotate("南辺曲線：通過点は最南のサムスイッチ本体の南端 ＋ 3.2（リム1.2＋壁2.0）\n"
            f"実測の最小クリアランス {MIN_SW[0]:.2f} mm — {MIN_SW[1]} の本体が決める",
            xy=(-31.8, 55.6), xytext=(-150, 64),
            fontsize=12, color="darkmagenta", fontweight="bold",
            arrowprops=dict(arrowstyle="->", color="darkmagenta", lw=1.4))
ax.text(-150, 97,
        "ケース外形：面積 31,767 → 31,270 mm²（−497）／ span 291.72 × 139.07 は不変",
        fontsize=11.5, color="0.3")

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
ax.set_title("he-piantor-42 北辺電池一列 ＋ 南辺曲線 — 配置検討図 v2（組立座標・北が上）\n"
             "細線＝現行の基板外形とケース外形／曲線はスイッチ南側をかすめる案（PO修正 2026-12-06）",
             fontsize=14.5)
fig.tight_layout()
fig.savefig(OUT, dpi=160)
print("wrote", OUT, "| min switch clearance", MIN_SW)
