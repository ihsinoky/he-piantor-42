"""Overlap-interface case redo — renders (top view + two sections).

Top view is a line drawing from inputs.json, the envelope recipe
and the plate-region construction; sections are true slab
projections of the built solids (STL tessellation projected onto
the section plane). No FFC anywhere (D-069): the joint bands are
drawn instead.
"""
import build123d as bd
from shapely.geometry import Polygon, Point, box as sbox
from shapely.ops import unary_union
import json, math, os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Rectangle

HERE = os.path.dirname(os.path.abspath(__file__))
INP = json.load(open(os.path.join(HERE, "inputs.json")))
ASM = os.path.expanduser(
    "~/workspace/projects/he-piantor-caseredo/.caseovl-runtime/asm3d")
PAR = json.load(open(os.path.join(ASM, "params.json")))
OUTD = os.path.join(HERE, "renders")
os.makedirs(OUTD, exist_ok=True)
FLUSH_Y = -64.37
PAD_C0 = (0.0, 48.0)

def load(n):
    return bd.import_brep(f"{ASM}/{n}.brep")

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
from shapely.geometry import MultiPolygon
ENV_HEX = [(-145.86, FLUSH_Y), (143.55, FLUSH_Y), (143.55, 26.0),
           (52.0, 74.70), (-52.0, 74.70), (-145.86, 26.0)]
ENV_R = 3.0
ENV = Polygon(ENV_HEX).buffer(-ENV_R, join_style=1) \
    .buffer(ENV_R, join_style=1)
if isinstance(ENV, MultiPolygon):
    ENV = max(ENV.geoms, key=lambda g: g.area)
ENV_IN = ENV.buffer(-2.0)

def rot_sq(cx, cy, half, deg):
    th = math.radians(deg); c, s = math.cos(th), math.sin(th)
    return [(cx + c * dx - s * dy, cy + s * dx + c * dy)
            for (dx, dy) in [(half, half), (-half, half),
                             (-half, -half), (half, -half)]]

def plate_region(keys, deg):
    reg = unary_union([Polygon(rot_sq(kx, ky, 9.0, deg))
                       for (kx, ky) in keys])
    reg = reg.buffer(2.0).buffer(-2.0)
    return reg.intersection(ENV_IN.buffer(-0.3))

def draw_poly(ax, poly, **kw):
    if poly is None or poly.is_empty:
        return
    geoms = list(poly.geoms) if hasattr(poly, "geoms") else [poly]
    for g in geoms:
        xs, ys = g.exterior.xy
        ax.plot(xs, ys, **kw)
        for ring in g.interiors:
            xs, ys = ring.xy
            ax.plot(xs, ys, **kw)

# ------------------------------------------------------------ top view
fig, ax = plt.subplots(figsize=(16, 8.5))
draw_poly(ax, ENV, color="black", lw=1.6)
draw_poly(ax, ENV_IN, color="black", lw=0.6, ls="--")
for poly, col in ((MAIN, "tab:blue"), (WING_R, "tab:red"),
                  (WING_L, "tab:red")):
    draw_poly(ax, poly, color=col, lw=1.1)
ax.add_patch(Rectangle((-30.25, -64.37), 60.5, 64.0, fill=False,
                       color="tab:green", lw=1.2))
ax.add_patch(Rectangle((-28.25, -62.37), 56.5, 60.0, fill=False,
                       color="tab:green", lw=0.6, ls=":"))
for sgn, kk, deg in ((+1, "keys_r", -11.0), (-1, "keys_l", 11.0)):
    reg = plate_region(INP[kk], deg)
    draw_poly(ax, reg, color="tab:orange", lw=1.1)
    for (kx, ky) in INP[kk]:
        draw_poly(ax, Polygon(rot_sq(kx, ky, 7.0, deg)),
                  color="tab:orange", lw=0.5)
# shelf lid + hinge line
ax.add_patch(Rectangle((-30.25, -64.37), 60.5, 63.8, fill=False,
                       color="tab:purple", lw=1.0, ls="-"))
ax.plot([-150, 150], [-0.57, -0.57], color="tab:purple", lw=0.8, ls=":")
# trackpad island
ax.add_patch(Circle(PAD_C0, 23.5, fill=False, color="tab:cyan", lw=1.2))
ax.add_patch(Circle(PAD_C0, 28.0, fill=False, color="tab:cyan", lw=0.6))
# JINT joint bands (pad fields, Main over Wing)
for key in ("jint_wing_pads_r", "jint_wing_pads_l"):
    xs = [p[0] for p in INP[key]]; ys = [p[1] for p in INP[key]]
    ax.add_patch(Rectangle((min(xs) - 1.5, min(ys) - 2.5),
                           (max(xs) - min(xs)) + 3.0,
                           (max(ys) - min(ys)) + 5.0,
                           fill=False, color="tab:brown", lw=1.6))
ax.annotate("JINT band R", (26, 20), color="tab:brown", fontsize=9)
ax.annotate("JINT band L", (-38, 20), color="tab:brown", fontsize=9)
# EZmate route (floor corridor under Wing-R + rise to J4)
pk = PAR["pocket"]
route = [(pk["ez_x"], pk["fly_cy"]), (110.0, -30.0), (70.0, 0.0),
         (34.0, 24.0), (24.0, 12.0), (10.0, 8.0), (0.0, 19.2)]
ax.plot([p[0] for p in route], [p[1] for p in route],
        color="tab:pink", lw=1.6)
ax.annotate("EZmate route (under Wing-R)", (62, -12),
            color="tab:pink", fontsize=9)
# Fly + opening (plan)
ax.add_patch(Rectangle((pk["fly_w"], pk["fly_cy"] - 11.785), 8.30, 23.57,
                       fill=False, color="black", lw=1.4))
ax.add_patch(Rectangle((pk["fly_cx"] - 2.94, pk["fly_cy"] - 4.48),
                       (pk["mouth_x"] - (pk["fly_cx"] - 2.94)), 8.96,
                       fill=False, color="black", lw=0.8))
ax.plot([pk["mouth_x"], pk["mouth_x"]],
        [pk["fly_cy"] - 7, pk["fly_cy"] + 7], color="black", lw=2.2)
# reservations
ax.add_patch(Circle((-15.5, 64.5), 6.0, fill=False, color="magenta",
                    lw=1.4, ls="--"))
for (lx, ly) in INP["led_centres"].values():
    ax.add_patch(Circle((lx, ly), 3.0, fill=False, color="magenta",
                        lw=1.2, ls="--"))
ax.annotate("SW1 reserve", (-15.5, 73), color="magenta", ha="center")
ax.annotate("LED reserves", (0, 6.5), color="magenta", ha="center")
ax.annotate("USB Fly pocket", (pk["fly_cx"], -56), ha="center", fontsize=9)
ax.annotate("battery bay / shelf lid", (0, -68.5), ha="center", fontsize=9)
ax.annotate("north edge flush -64.37 (straight run, R3 corners)",
            (-100, -68.5), ha="center", fontsize=9)
ax.set_aspect("equal"); ax.set_xlim(-152, 152); ax.set_ylim(-74, 88)
ax.set_title("he-piantor-42 case, overlap board set (D-069) — top view\n"
             "black: case envelope (+ dashed inner wall) | red: Wings | "
             "blue: Main | orange: plates | green: bay | brown: JINT bands | "
             "pink: EZmate route")
ax.grid(alpha=0.25)
fig.savefig(f"{OUTD}/render-top.png", dpi=110, bbox_inches="tight")
plt.close(fig)
print("render-top.png")

# ------------------------------------------------------------ sections
def slab_section(part_names, axis, at, half, proj, xlim, ylim, title,
                 fname, extra=None):
    """True section: intersect each part with a thin slab at the
    section plane, tessellate, and project the slab's faces."""
    fig, ax = plt.subplots(figsize=(13, 5.2))
    lo = [-200, -200, -200]; hi = [200, 200, 200]
    lo[axis] = at - half; hi[axis] = at + half
    slab = bd.Solid.make_box(hi[0] - lo[0], hi[1] - lo[1], hi[2] - lo[2],
                             bd.Plane(origin=tuple(lo)))
    for nm in part_names:
        try:
            inter = load(nm).intersect(slab)
        except Exception:
            inter = None
        if inter is None:
            continue
        solids = list(inter) if isinstance(inter, (list, bd.ShapeList)) \
            else [inter]
        for s in solids:
            if not hasattr(s, "tessellate"):
                continue
            verts, tris = s.tessellate(0.05)
            for t in tris:
                pts = [proj((verts[i].X, verts[i].Y, verts[i].Z))
                       for i in t]
                ax.fill([p[0] for p in pts], [p[1] for p in pts],
                        color="0.55", alpha=0.55, lw=0)
    if extra:
        extra(ax)
    ax.set_aspect("equal"); ax.set_xlim(*xlim); ax.set_ylim(*ylim)
    ax.set_title(title); ax.grid(alpha=0.25)
    fig.savefig(f"{OUTD}/{fname}", dpi=110, bbox_inches="tight")
    plt.close(fig)
    print(fname)

def extra_usb(ax):
    # Fly envelopes in the Y=-40 section (X horizontal, Z vertical)
    fw, fe, mx = pk["fly_w"], pk["fly_e"], pk["mouth_x"]
    cx = pk["fly_cx"]
    ax.add_patch(Rectangle((fw, 3.00), 8.30, 1.59, fill=False,
                           color="black", lw=1.4))
    ax.add_patch(Rectangle((cx - 2.94, 3.59), mx - (cx - 2.94), 4.32,
                           fill=False, color="black", lw=1.0))
    ax.add_patch(Rectangle((cx - 3.39, 1.55), 4.53, 1.45, fill=False,
                           color="black", lw=1.0, ls=":"))
    ax.plot([mx, mx], [3.55, 9.05], color="red", lw=2.0)
    ax.annotate(f"opening W14xH5.5\n(mouth X {mx:.2f})", (mx + 1, 6.3),
                fontsize=8)
    ax.annotate("Fly board (seat 3.00)", (fw - 1, 5.4), fontsize=8)
    ax.annotate("USB-C shell", (cx - 2.5, 8.4), fontsize=8)
    ax.annotate("EZmate housing\n(floor pad top 0.00)", (cx - 3.4, -2.2),
                fontsize=8)

slab_section(["tray-right"], 1, pk["fly_cy"], 0.6,
             lambda p: (p[0], p[2]), (128, 147), (-3.5, 13),
             "Section A — Y = -40 through the USB right-wall pocket "
             "(tray-right slab; black = Fly envelopes)",
             "render-section-usb.png", extra_usb)

def extra_centre(ax):
    # middle cell profile (axis along Y, resting on power board
    # top 0.15), in the (Y, Z) projection
    ax.add_patch(Rectangle((-58.87, 0.15), 50.5, 14.5, fill=False,
                           color="tab:green", lw=1.1))
    ax.annotate("AA cell x3 (on power board, top 14.65)", (-58, 16.2),
                fontsize=8, color="tab:green")
    # Main board (raised: 6.00/7.20) at X=0
    ax.add_patch(Rectangle((4.99, 6.00), 66.12, 1.20, fill=False,
                           color="tab:blue", lw=1.2))
    ax.annotate("Main 6.00/7.20 (raised +1.30)", (30, 4.2), fontsize=8,
                color="tab:blue")
    ax.plot([-0.57], [19.30], marker="+", color="tab:purple", ms=14)
    ax.annotate("hinge axis Z19.30", (2, 20.2), fontsize=8,
                color="tab:purple")
    ax.annotate("J4 plug relief (field underside 10.00)", (16, 10.6),
                fontsize=8)

slab_section(["centre-infill", "shell-central", "north-shelf",
              "trackpad-cover"], 0, 0.0, 0.6,
             lambda p: (p[1], p[2]), (-70, 75), (-3.5, 23.5),
             "Section B — X = 0 centre section (bay, cells, hinge, "
             "raised Main, trackpad island)",
             "render-section-centre.png", extra_centre)
print("done")
