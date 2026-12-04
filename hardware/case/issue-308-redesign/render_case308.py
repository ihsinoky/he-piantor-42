"""Issue #308 case redesign — renders (top view + two sections).

Top view is a line drawing from inputs.json and the plate-region
construction; sections are true slab projections of the built
solids (STL tessellation projected onto the section plane).
"""
import build123d as bd
from shapely.geometry import Polygon
from shapely.ops import unary_union
import json, math, os, struct
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Rectangle

HERE = os.path.dirname(os.path.abspath(__file__))
INP = json.load(open(os.path.join(HERE, "inputs.json")))
ASM = os.path.expanduser(
    "~/workspace/projects/he-piantor-caseredesign/.case308-runtime/asm3d")
OUTD = os.path.join(HERE, "renders")
os.makedirs(OUTD, exist_ok=True)

def load(n):
    return bd.import_brep(f"{ASM}/{n}.brep")

def rot_sq(cx, cy, half, deg):
    th = math.radians(deg); c, s = math.cos(th), math.sin(th)
    return [(cx + c * dx - s * dy, cy + s * dx + c * dy)
            for (dx, dy) in [(half, half), (-half, half),
                             (-half, -half), (half, -half)]]

def plate_region_poly(wing_pts, keys, deg):
    wing = Polygon(wing_pts)
    reg = unary_union([Polygon(rot_sq(kx, ky, 9.0, deg))
                       for (kx, ky) in keys])
    reg = reg.buffer(1.6).buffer(-1.6)
    return reg.intersection(wing.buffer(-0.8))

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
ENV = Polygon(INP["env_outline"])
draw_poly(ax, ENV, color="black", lw=1.6)
draw_poly(ax, ENV.buffer(-2.0), color="black", lw=0.6, ls="--")
for nm, col in (("main_outline", "tab:blue"), ("wing_r_outline", "tab:red"),
                ("wing_l_outline", "tab:red")):
    draw_poly(ax, Polygon(INP[nm]), color=col, lw=1.1)
ax.add_patch(Rectangle((-30.25, -64.37), 60.5, 64.0, fill=False,
                       color="tab:green", lw=1.2))
ax.add_patch(Rectangle((-28.25, -62.37), 56.5, 60.0, fill=False,
                       color="tab:green", lw=0.6, ls=":"))
for sgn, wk, kk, deg in ((+1, "wing_r_outline", "keys_r", -11.0),
                         (-1, "wing_l_outline", "keys_l", 11.0)):
    reg = plate_region_poly(INP[wk], INP[kk], deg)
    draw_poly(ax, reg, color="tab:orange", lw=1.1)
    for (kx, ky) in INP[kk]:
        draw_poly(ax, Polygon(rot_sq(kx, ky, 7.0, deg)),
                  color="tab:orange", lw=0.5)
# shelf lid + hinge line
ax.add_patch(Rectangle((-30.25, -64.37), 60.5, 63.8, fill=False,
                       color="tab:purple", lw=1.0, ls="-"))
ax.plot([-158, 158], [-0.57, -0.57], color="tab:purple", lw=0.8, ls=":")
# trackpad
ax.add_patch(Circle((0, 44), 23.5, fill=False, color="tab:cyan", lw=1.2))
ax.add_patch(Circle((0, 44), 28.0, fill=False, color="tab:cyan", lw=0.6))
# FFC centrelines
j3 = INP["connectors_wa3"]["j3_pad"]; jw = INP["connectors_wa3"]["jwing_r_pad"]
ax.plot([j3[0], jw[0]], [j3[1], jw[1]], color="tab:brown", lw=1.6)
ax.plot([-j3[0], -jw[0]], [j3[1], jw[1]], color="tab:brown", lw=1.6)
# EZmate route S
route = [(152.72, -40.0), (152.72, 22.0), (30.0, 22.0), (0.0, 19.2)]
ax.plot([p[0] for p in route], [p[1] for p in route],
        color="tab:pink", lw=1.6)
# Fly + opening (plan)
ax.add_patch(Rectangle((149.69, -51.79), 8.30, 23.58, fill=False,
                       color="black", lw=1.4))
ax.add_patch(Rectangle((150.90, -44.48), 7.32, 8.96, fill=False,
                       color="black", lw=0.8))
ax.plot([158.22, 158.22], [-47, -33], color="black", lw=2.2)
# reservations
ax.add_patch(Circle((-15.5, 64.5), 6.0, fill=False, color="magenta",
                    lw=1.4, ls="--"))
for (lx, ly) in INP["led_centres"].values():
    ax.add_patch(Circle((lx, ly), 3.0, fill=False, color="magenta",
                        lw=1.2, ls="--"))
ax.annotate("SW1 reserve", (-15.5, 73), color="magenta", ha="center")
ax.annotate("LED reserves", (0, 6.5), color="magenta", ha="center")
ax.annotate("USB Fly pocket", (153.8, -55.5), ha="center", fontsize=9)
ax.annotate("battery bay / shelf lid", (0, -68), ha="center", fontsize=9)
ax.set_aspect("equal"); ax.set_xlim(-165, 165); ax.set_ylim(-74, 88)
ax.set_title("he-piantor-42 case, Issue #308 board set (+/-11 deg) — top view\n"
             "black: case envelope (+ dashed inner wall) | red: Wings | blue: Main | "
             "orange: plates | green: bay | brown: FFC | pink: EZmate route S")
ax.grid(alpha=0.25)
fig.savefig(f"{OUTD}/render-top.png", dpi=110, bbox_inches="tight")
plt.close(fig)
print("render-top.png")

# ------------------------------------------------------------ sections
def slab_section(part_names, axis, at, half, proj, xlim, ylim, title, fname,
                 extra=None):
    """True section: intersect each part with a thin slab at the
    section plane, tessellate, and project the slab's faces."""
    fig, ax = plt.subplots(figsize=(13, 5.2))
    lo = [ -200, -200, -200 ]; hi = [ 200, 200, 200 ]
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
                pts = [proj((verts[i].X, verts[i].Y, verts[i].Z)) for i in t]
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
    ax.add_patch(Rectangle((149.69, 3.00), 8.30, 1.59, fill=False,
                           color="black", lw=1.4))
    ax.add_patch(Rectangle((150.90, 3.59), 7.32, 4.32, fill=False,
                           color="black", lw=1.0))
    ax.add_patch(Rectangle((150.45, 1.55), 4.53, 1.45, fill=False,
                           color="black", lw=1.0, ls=":"))
    ax.plot([158.22, 158.22], [3.55, 9.05], color="red", lw=2.0)
    ax.annotate("opening W14xH5.5\n(mouth X 158.22)", (159, 6.3), fontsize=8)
    ax.annotate("Fly board", (149.0, 5.2), fontsize=8)
    ax.annotate("shell", (151.0, 8.3), fontsize=8)

slab_section(["tray-right"], 1, -40.0, 0.6,
             lambda p: (p[0], p[2]), (140, 165), (-3.5, 13),
             "Section A — Y = -40 through the USB right-wall pocket "
             "(tray-right slab; black = Fly envelopes)",
             "render-section-usb.png", extra_usb)

def extra_centre(ax):
    ax.add_patch(Circle((-34.37, -0.65 + 7.5), 7.3, fill=False,
                        color="tab:green", lw=1.0))
    for cx in (-15, 0, 15):
        ax.add_patch(Rectangle((cx - 7.3, -0.65), 14.6, 14.6, fill=False,
                               color="tab:green", lw=0.8))
    ax.plot([0], [19.30], marker="+", color="tab:purple", ms=14)
    ax.annotate("hinge axis Z19.30", (2, 20.2), fontsize=8,
                color="tab:purple")
    ax.annotate("cells NiMH AA x3 (top 14.65)", (-34, 16.5), fontsize=8,
                color="tab:green")

slab_section(["centre-infill", "shell-central", "north-shelf",
              "trackpad-cover"], 0, 0.0, 0.6,
             lambda p: (p[1], p[2]), (-70, 75), (-3.5, 23.5),
             "Section B — X = 0 centre section (bay, cells, hinge, "
             "trackpad island)",
             "render-section-centre.png", extra_centre)
print("done")
