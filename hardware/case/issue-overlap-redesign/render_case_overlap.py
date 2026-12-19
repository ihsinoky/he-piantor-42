"""Bake-off round 3 v6 case renders:
- Top view of v6 case outline with ALL 4 fixed boards placed (Main, Wing R,
  Wing L, Power Board + 3 AA cells + Fins 1-4 + Fly NW pocket + routes)
- Section A: X = -102.50 through the relocated north-west Fly DB pocket
- Section B: X = 0.00 centre section (north battery row, vacated bay, hinge,
  raised Main, south seating, trackpad island, SW1)
- Section C: Y = -54.50 along the north battery row (3 AA cells, Fins 1-3,
  Keying Shrouds 2 & 3 with O6.5 apertures, East Fin 4, shelf ceiling 15.35)
"""
import build123d as bd
from shapely.geometry import Polygon, MultiPolygon, Point, box as sbox
from shapely.ops import unary_union
import json, math, os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Rectangle, Polygon as MplPoly

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
INP = json.load(open(os.path.join(HERE, "inputs.json")))
ASM = os.path.join(REPO, ".followup3-runtime", "asm3d")
PAR = json.load(open(os.path.join(ASM, "params.json")))
OUTD = os.path.join(HERE, "renders")
os.makedirs(OUTD, exist_ok=True)

PAD_C0 = (0.0, 48.0)

def load(n):
    return bd.import_brep(f"{ASM}/{n}.brep")

def spoly(pts, tol=0.01):
    p = Polygon(pts)
    if not p.is_valid:
        p = p.buffer(0)
    return p.simplify(tol, preserve_topology=True) if tol else p

MAIN = spoly(INP["main_outline"])
WING_R = spoly(INP["wing_r_outline"])
WING_L = spoly(INP["wing_l_outline"])
PWR = Polygon(INP["pwr_outline"], [sl for sl in INP["pwr_slots"]]).buffer(0)
ENV = Polygon(PAR["env_poly"]).buffer(0)
if isinstance(ENV, MultiPolygon):
    ENV = max(ENV.geoms, key=lambda g: g.area)
ENV_IN = ENV.buffer(-2.0)

def rot_sq(cx, cy, half, deg):
    th = math.radians(deg); c, s = math.cos(th), math.sin(th)
    return [(cx + c * dx - s * dy, cy + s * dx + c * dy)
            for (dx, dy) in [(half, half), (-half, half),
                             (-half, -half), (half, -half)]]

def plate_region(keys, deg):
    reg = unary_union([Polygon(rot_sq(kx, ky, 9.0, deg)) for (kx, ky) in keys])
    reg = reg.buffer(2.0).buffer(-2.0)
    return reg.intersection(ENV_IN.buffer(-0.3))

def draw_poly(ax, poly, fill_kw=None, **kw):
    if poly is None or poly.is_empty:
        return
    geoms = list(poly.geoms) if hasattr(poly, "geoms") else [poly]
    kw_nolab = {k: v for k, v in kw.items() if k != "label"}
    for idx, g in enumerate(geoms):
        xs, ys = g.exterior.xy
        if fill_kw:
            ax.fill(xs, ys, **fill_kw)
        ax.plot(xs, ys, **(kw if idx == 0 else kw_nolab))
        for ring in g.interiors:
            rx, ry = ring.xy
            ax.plot(rx, ry, **kw_nolab)

# ============================================================ 1. TOP VIEW (NORTH UP)
fig, ax = plt.subplots(figsize=(18, 10.2))

# Case v6 outline + inner wall
draw_poly(ax, ENV, fill_kw=dict(fc="#f7f7f7", alpha=1.0, zorder=1),
          color="black", lw=2.0, zorder=8, label="v6 Case outer outline (R3 corners)")
draw_poly(ax, ENV_IN, color="0.35", lw=0.8, ls="--", zorder=8, label="Inner wall (-2.0 mm)")

# Bottom split lines X = +/-19.50
for sx in (-PAR["split_x"], PAR["split_x"]):
    ax.plot([sx, sx], [-64.37, 74.5], color="0.65", lw=0.9, ls="-.", zorder=2)

# Power board (north row, 17800248c) + 3 AA cells + Fins 1-4 + Shrouds 2-3
draw_poly(ax, PWR, fill_kw=dict(fc="#d4f4dd", alpha=0.85, zorder=3),
          color="#1b7a3d", lw=1.5, zorder=5, label="Power board (17800248c, 176x15.4 mm)")
for cx in (-54.5, 0.0, 54.5):
    ax.add_patch(Rectangle((cx - 25.25, -61.75), 50.5, 14.5,
                           fc="#ffb74d", alpha=0.50, ec="#e65100", lw=1.4, zorder=6))
    ax.text(cx, -54.5, "AA", ha="center", va="center", fontsize=9,
            fontweight="bold", color="#7f2b00", zorder=7)
    ax.text(cx + 22.0, -54.5, "+", ha="center", va="center", fontsize=10,
            fontweight="bold", color="#7f2b00", zorder=7)
# Fins 1-4 & Keying Shrouds 2-3
for x0, x1 in [(-82.15, -80.50), (-27.65, -26.00), (26.85, 28.50), (80.10, 81.75)]:
    ax.add_patch(Rectangle((x0, -59.0), x1 - x0, 9.0,
                           fc="#424242", ec="black", lw=0.8, zorder=7))
for x0, x1 in [(-28.75, -27.95), (25.75, 26.55)]:
    ax.add_patch(Rectangle((x0, -62.2), x1 - x0, 15.4,
                           fc="#7b1fa2", alpha=0.75, ec="#4a148c", lw=0.7, zorder=7))

# Wing R / L (17800248c)
draw_poly(ax, WING_R, fill_kw=dict(fc="#fde2e2", alpha=0.45, zorder=3),
          color="#c62828", lw=1.3, zorder=5, label="Wing 17R / 17L (17800248c)")
draw_poly(ax, WING_L, fill_kw=dict(fc="#fde2e2", alpha=0.45, zorder=3),
          color="#c62828", lw=1.3, zorder=5)

# Main (17800248c)
draw_poly(ax, MAIN, fill_kw=dict(fc="#dceeff", alpha=0.65, zorder=4),
          color="#1565c0", lw=1.6, zorder=6, label="Main v6 (D-079)")

draw_poly(ax, Polygon(INP["main_slot"]), fill_kw=dict(fc="white", zorder=8), color="#1565c0", lw=1, zorder=9)
# Switch plates + 16.5 mm keycap outlines (faint)
for sgn, kk, deg in ((+1, "keys_r", -11.0), (-1, "keys_l", 11.0)):
    reg = plate_region(INP[kk], deg)
    draw_poly(ax, reg, color="#ef6c00", lw=1.0, zorder=6)
    for (kx, ky) in INP[kk]:
        pts = rot_sq(kx, ky, 8.25, deg)
        ax.add_patch(MplPoly(pts, closed=True, fc="none", ec="#d4a017",
                             lw=0.65, alpha=0.75, zorder=5))

# JINT overlap solder bands
for key in ("jint_wing_pads_r", "jint_wing_pads_l"):
    xs = [p[0] for p in INP[key]]; ys = [p[1] for p in INP[key]]
    ax.add_patch(Rectangle((min(xs) - 1.5, min(ys) - 2.0),
                           (max(xs) - min(xs)) + 3.0,
                           (max(ys) - min(ys)) + 4.0,
                           fill=False, color="#6d4c41", lw=1.6, zorder=7))

# D-079 populated envelope and SE cable opening (cover omitted here).
ax.add_patch(Circle(PAD_C0, 20, fc="#c2ebdf", ec="#00695c", zorder=8))
ax.add_patch(Circle((-10,24),4.5,fc="#f09e41",zorder=7,label="FFC opening 9 mm"))
ax.add_patch(Rectangle((-14.5,24),9,13,fc="#f09e41",zorder=7))
ax.plot(-14.5,18.95,marker="+",color="#a55000",zorder=9,label="NW candidate")
ax.text(0,48,"Cirque Ø40\n5.35 mm", ha="center", va="center", fontsize=8, zorder=10)
for xy in [(-15,48),(15,48),(-5,67)]:
    ax.add_patch(Circle(xy,3,fill=False,ls="--",ec="#305768",zorder=9))
ax.add_patch(Circle(PAD_C0, 23.5, fill=False, color="#00838f", lw=1.4, zorder=7))
ax.add_patch(Circle(PAD_C0, 27.55, fill=False, color="#00838f", lw=0.7, ls=":", zorder=7))
for a in PAR["boss_angles"]:
    t = math.radians(a)
    ax.add_patch(Circle((PAD_C0[0] + 26.7 * math.cos(t),
                         PAD_C0[1] + 26.7 * math.sin(t)), 2.0,
                        fc="none", ec="#00838f", lw=0.9, zorder=7))

for x, y, radius in [(-6.5, 1.9, 2), (6.5, 1.9, 2), (-36.1, 29, 2.25), (36.1, 29, 2.25)]:
    ax.add_patch(Circle((x, y), radius, fc="#edac39", ec="#754200", zorder=9))
# Mounting bosses: Main H1/H2/H3 + all 8 Wing holes (highlight restored tip bosses)
for h in ("H1", "H2", "H3"):
    hx, hy = INP["main_fp"][h]["asm"]
    ax.add_patch(Circle((hx, hy), 2.5, fc="#1565c0", alpha=0.35, ec="#0d47a1", lw=1.2, zorder=8))
for side, fps in (("R", INP["wing_r_fp"]), ("L", INP["wing_l_fp"])):
    for r, info in fps.items():
        if not r.startswith("H"):
            continue
        hx, hy = info["asm"]
        is_tip = (side == "R" and r == "H2") or (side == "L" and r == "H4")
        col = "#2e7d32" if is_tip else "#c62828"
        ax.add_patch(Circle((hx, hy), 2.5, fc=col, alpha=0.35 if is_tip else 0.15,
                            ec=col, lw=1.4 if is_tip else 0.9, zorder=8))

# Fly DB pocket (north-west relocated) + USB-C mouth
pk = PAR["pocket"]
ax.add_patch(Rectangle((pk["fly_w"], pk["fly_n"]), 23.57, 8.30,
                       fc="#e1bee7", alpha=0.75, ec="#6a1b9a", lw=1.6, zorder=8))
ax.plot([pk["fly_cx"] - 7.0, pk["fly_cx"] + 7.0], [pk["mouth_y"], pk["mouth_y"]],
        color="#4a148c", lw=3.0, zorder=9)

# Cable routes: EZmate 170 mm (magenta) & JBATT D-072 (teal)
ez_r = PAR["ez_route_full"]
ax.plot([p[0] for p in ez_r], [p[1] for p in ez_r],
        color="#d81b60", lw=2.0, ls="-", zorder=9,
        label=f"EZmate 170mm route ({PAR['ez_route_len']:.1f} mm, +15%={PAR['ez_route_len']*1.15:.1f} <= 170)")
bt_r = PAR["batt_route_full"]
ax.plot([p[0] for p in bt_r], [p[1] for p in bt_r],
        color="#00897b", lw=2.0, ls="--", zorder=9,
        label=f"J1->JBATT harness ({PAR['batt_route_len']:.1f} mm, straight 104.74)")

# Key Main features: SW1 (-5,70), JBATT (23.2,35.5), J4 (0,20), DLEDs, U1
sw1 = INP["main_fp"]["SW1"]["asm"]
ax.add_patch(Circle(sw1, 6.0, fill=False, ec="#aa00ff", lw=1.5, ls="--", zorder=9))
ax.plot(sw1[0], sw1[1], "x", ms=6, mew=1.8, color="#aa00ff", zorder=9)
for lnm, (lx, ly) in INP["led_centres"].items():
    ax.add_patch(Circle((lx, ly), 3.0, fill=False, ec="#aa00ff", lw=1.0, ls=":", zorder=8))
ax.add_patch(Rectangle((18.75, 32.625), 4.25, 5.75,
                       fc="#ffeb3b", ec="#f57f17", lw=1.4, zorder=9))

# Hinge line + vacated centre bay callout
ax.plot([-120, 120], [-0.57, -0.57], color="0.45", lw=0.8, ls=":", zorder=3)

# Crisp annotations (remember: Y axis inverted so north=-64 is UP, south=+78 is DOWN!)
ax.annotate("Fly DB (relocated NW, cx=-102.5)\n0 growth, 170mm EZmate fits",
            xy=(pk["fly_cx"], pk["wall_y"]), xytext=(-142, -73),
            fontsize=9.5, fontweight="bold", color="#6a1b9a",
            arrowprops=dict(arrowstyle="->", color="#6a1b9a", lw=1.2))
ax.annotate("North battery row: 3x AA (top Z 14.65 < shelf 15.35)\n"
            "pwr-row 176x15.4, Fins 1-3 + Shrouds 2/3 (O6.5) + East Fin 4",
            xy=(0, -61.8), xytext=(0, -74.5), ha="center",
            fontsize=10, fontweight="bold", color="#1b7a3d",
            arrowprops=dict(arrowstyle="->", color="#1b7a3d", lw=1.2))
ax.annotate("J1 (83.0,-50.5) & East Fin 4\n(F-07.3: +4.55mm Z clear)",
            xy=(83.0, -50.5), xytext=(88, -73.5),
            fontsize=9, fontweight="bold", color="#00695c",
            arrowprops=dict(arrowstyle="->", color="#00695c", lw=1.2))
ax.annotate("Vacated centre bay (Objection-02)\npower sw + TP adapter + restored\nWing tip bosses 17R H2 / 17L H4",
            xy=(9.8, -28.3), xytext=(-148, -32),
            fontsize=8.5, color="#2e7d32", fontweight="bold",
            bbox=dict(fc="white", ec="none", alpha=0.82, pad=2.0),
            arrowprops=dict(arrowstyle="->", color="#2e7d32", lw=1.1))
ax.annotate("Main H1/H2/H3\n(north strip; H2/H3\nlocator pins)",
            xy=(-13.5, 8.5), xytext=(-78, 22),
            fontsize=8.4, color="#0d47a1", fontweight="bold",
            bbox=dict(fc="white", ec="none", alpha=0.82, pad=1.8),
            arrowprops=dict(arrowstyle="->", color="#0d47a1", lw=1.1))
ax.annotate("JBATT (23.2,35.5)\nopen pocket",
            xy=(23.2, 35.5), xytext=(62, 54),
            fontsize=8.8, color="#e65100", fontweight="bold",
            bbox=dict(fc="white", ec="none", alpha=0.85, pad=1.8),
            arrowprops=dict(arrowstyle="->", color="#e65100", lw=1.2))
ax.annotate("SW1 reserve (-5.0, 70.0)\n(inside v6 R29.9 arc)",
            xy=(-5.0, 70.0), xytext=(-68, 84),
            fontsize=9.2, color="#aa00ff", fontweight="bold",
            arrowprops=dict(arrowstyle="->", color="#aa00ff", lw=1.2))
ax.annotate("v6 south arc R29.9 @ (0,48)\nP5 (+43.37, 53.34) -> E (+146.61, 16.29)",
            xy=(43.37, 53.34), xytext=(55, 75),
            fontsize=9.2, color="black", fontweight="bold",
            arrowprops=dict(arrowstyle="->", color="black", lw=1.2))
ax.annotate("Wing thumb tip\nlocal Z 4.4..6.2 relief",
            xy=(-37.5, 54.2), xytext=(-138, 52),
            fontsize=8.6, color="#b71c1c",
            bbox=dict(fc="white", ec="none", alpha=0.82, pad=1.8),
            arrowprops=dict(arrowstyle="->", color="#b71c1c", lw=1.1))

ax.set_aspect("equal")
ax.set_xlim(-156, 156)
ax.set_ylim(94, -82)   # North UP!
ax.set_xlabel("asm X (mm)")
ax.set_ylabel("asm Y (mm)  [North UP, +Y South]")
ax.set_title(
    f"he-piantor-42 Bake-off Round 3 (Neon) — v6 Case Top View with All 4 Fixed Boards Placed\n"
    f"v6 raw {PAR['v6_raw_area']:.0f} mm² (293.21 × 142.27 mm) | R3 built {PAR['env_area']:.0f} mm² "
    f"({PAR['env_span'][0]:.2f} × {PAR['env_span'][1]:.2f} mm) | Ha 11.00° | P3 = 0.000 mm³ | Max Z = 22.00 mm",
    fontsize=12.5, fontweight="bold")
ax.grid(alpha=0.22)
ax.legend(loc="lower left", fontsize=8.3, framealpha=0.94)
fig.savefig(f"{OUTD}/render-top-v6.png", dpi=160, bbox_inches="tight")
fig.savefig(f"{OUTD}/render-top.png", dpi=140, bbox_inches="tight")
plt.close(fig)
print("wrote render-top-v6.png & render-top.png")

# ============================================================ 2. TRUE BREP SECTIONS
def slab_section(part_names, axis, at, half, proj, xlim, ylim, title,
                 fname, extra=None):
    fig, ax = plt.subplots(figsize=(14, 5.0))
    lo = [-200, -200, -200]; hi = [200, 200, 200]
    lo[axis] = at - half; hi[axis] = at + half
    slab = bd.Solid.make_box(hi[0] - lo[0], hi[1] - lo[1], hi[2] - lo[2],
                             bd.Plane(origin=tuple(lo)))
    cols = {"tray-left": "#607d8b", "tray-right": "#607d8b",
            "centre-infill": "#546e7a", "shell-central": "#78909c",
            "north-shelf": "#455a64", "trackpad-cover": "#26a69a",
            "latch-slider": "#ab47bc", "plate-left": "#ff9800",
            "plate-right": "#ff9800"}
    for nm in part_names:
        try:
            inter_s = load(nm).intersect(slab)
        except Exception:
            inter_s = None
        if inter_s is None:
            continue
        solids = list(inter_s) if isinstance(inter_s, (list, bd.ShapeList)) else [inter_s]
        for s in solids:
            if not hasattr(s, "tessellate"):
                continue
            verts, tris = s.tessellate(0.05)
            for t in tris:
                pts = [proj((verts[i].X, verts[i].Y, verts[i].Z)) for i in t]
                ax.fill([p[0] for p in pts], [p[1] for p in pts],
                        color=cols.get(nm, "0.55"), alpha=0.65, lw=0)
    if extra:
        extra(ax)
    ax.set_aspect("equal"); ax.set_xlim(*xlim); ax.set_ylim(*ylim)
    ax.set_title(title, fontsize=11, fontweight="bold"); ax.grid(alpha=0.25)
    fig.savefig(f"{OUTD}/{fname}", dpi=130, bbox_inches="tight")
    plt.close(fig)
    print("wrote", fname)

# Section A: X = -102.50 through relocated north-west Fly DB pocket (Y vs Z)
def extra_usb(ax):
    ax.add_patch(Rectangle((pk["fly_n"], 3.00), 8.30, 1.59, fill=False, color="#6a1b9a", lw=1.6))
    ax.add_patch(Rectangle((pk["mouth_y"], 3.59), pk["fly_cy"] + 2.94 - pk["mouth_y"], 4.32,
                           fill=False, color="black", lw=1.2))
    ax.add_patch(Rectangle((pk["fly_cy"] - 1.14, 1.55), 4.53, 1.45,
                           fill=False, color="black", lw=1.0, ls=":"))
    ax.plot([pk["mouth_y"], pk["mouth_y"]], [3.55, 9.05], color="red", lw=2.2)
    ax.annotate("USB-C opening\nW14xH5.5 (Z 3.55..9.05)", (pk["mouth_y"] - 8.5, 6.0), fontsize=8.5, color="red")
    ax.annotate("Fly DB (seat 3.00)", (pk["fly_n"] + 1.0, 5.2), fontsize=8.5, color="#6a1b9a")
    ax.annotate("North-shelf plateau (Z 11.10..22.00)\n+2.05 mm over opening", (-63, 16.5), fontsize=8.5)

slab_section(["tray-left", "north-shelf"], 0, pk["fly_cx"], 0.6,
             lambda p: (p[1], p[2]), (-74, -42), (-3.5, 23.5),
             "Section A — X = -102.50 through relocated NW Fly DB pocket (Y horizontal, Z vertical)",
             "render-section-usb.png", extra_usb)

# Section B: X = 0.00 centre section (Y vs Z)
def extra_centre(ax):
    ax.add_patch(Rectangle((28,7.35),40,5.35,fc="#c2ebdf",ec="#00695c"))
    ax.text(48,10,"Cirque  7.35–12.70",ha="center",va="center",fontsize=8)
    ax.add_patch(Rectangle((-62.2, -0.65), 15.4, 0.80, fc="#a5d6a7", ec="#1b7a3d", lw=1.2))
    ax.add_patch(Circle((-54.5, 7.40), 7.25, fc="#ffe0b2", alpha=0.6, ec="#e65100", lw=1.4))
    ax.annotate("AA cell 2 (top 14.65)\n< shelf 15.35 (+0.70)", (-60, 16.4), fontsize=8.5, color="#e65100")
    ax.add_patch(Rectangle((4.734, 6.00), 67.964, 1.20, fc="#bbdefb", ec="#1565c0", lw=1.4))
    ax.annotate("Main v6 (6.00..7.20) • posts off section", (24, 3.8), fontsize=8.5, color="#1565c0")
    ax.plot([-0.57], [19.30], marker="+", color="purple", ms=12)
    ax.annotate("hinge axis Z19.30", (2.0, 20.3), fontsize=8.5, color="purple")
    ax.annotate("Vacated bay", (-36, 7.0), fontsize=8.5, color="#2e7d32")

slab_section(["centre-infill", "shell-central", "north-shelf", "trackpad-cover"],
             0, 0.0, 0.6, lambda p: (p[1], p[2]), (-68, 82), (-3.5, 23.5),
             "Section B — X = 0.00 centre section (north AA row, vacated bay, hinge, Main v6, trackpad)",
             "render-section-centre.png", extra_centre)

# Section C: Y = -54.50 along the north battery row (X vs Z)
def extra_pwr_row(ax):
    ax.add_patch(Rectangle((-88.0, -0.65), 176.0, 0.80, fc="#a5d6a7", ec="#1b7a3d", lw=1.2))
    for cx in (-54.5, 0.0, 54.5):
        ax.add_patch(Rectangle((cx - 25.25, 0.15), 50.5, 14.5,
                               fc="#ffe0b2", alpha=0.45, ec="#e65100", lw=1.2))
    ax.axhline(15.35, color="#1b7a3d", lw=0.9, ls="--")
    ax.annotate("Shelf ceiling Z = 15.35 (+0.70 over cell top 14.65)", (-86, 16.2), fontsize=8.5, color="#1b7a3d")
    ax.annotate("Fin 1", (-81.3, 11.2), ha="center", fontsize=8)
    ax.annotate("Fin 2 + Shroud (O6.5)", (-27.0, 11.2), ha="center", fontsize=8)
    ax.annotate("Fin 3 + Shroud (O6.5)", (27.0, 11.2), ha="center", fontsize=8)
    ax.annotate("East Fin 4\n(Z 0.25..10.5)", (81.0, 11.2), ha="center", fontsize=8)

slab_section(["tray-left", "centre-infill", "tray-right", "north-shelf"],
             1, -54.50, 0.6, lambda p: (p[0], p[2]), (-95, 95), (-3.5, 23.5),
             "Section C — Y = -54.50 north battery row (3x AA, pwr-row, Fins 1-3, Shrouds 2/3 O6.5, East Fin 4)",
             "render-section-pwr-row.png", extra_pwr_row)


# D-079 radial section. Project the tested ribbon solid on its symmetry plane.
from f10 import cable, loop, MOUTH
from matplotlib.collections import PolyCollection
from shapely.affinity import rotate, translate
from shapely.geometry import LineString

def section_f10():
    fig, ax = plt.subplots(figsize=(13,6))
    def rect(a,b,c,d,color,label=''):
        ax.add_patch(Rectangle((a,c),b-a,d-c,facecolor=color))
        if label:
            ax.text((a+b)/2,(c+d)/2,label,ha='center',va='center',color='white',fontsize=10)
    def prism(a,b,c,d,e,f):
        return bd.Solid.make_box(b-a,d-c,f-e,bd.Plane(origin=(a,c,e)))
    profile = MAIN.difference(Polygon(INP['main_slot']))
    profile = rotate(translate(profile,0,-48),-45,(0,0))
    for span in profile.intersection(LineString([(-11,0),(20,0)])).geoms:
        rect(span.bounds[0],span.bounds[2],6,7.2,'#176154','Main')
    rect(-11,20,-2.65,-.65,'#475569','Tray floor')
    rect(-11,20,11.45,12.7,'#334155','TM040040    /    surface Z12.70')
    rect(13.65,17.35,7.35,11.45,'#416189','J1')
    rect(MOUTH,11.5,4,6,'#416189','JPAD')
    rect(3.1,7,2,4,'#91603d','Latch')
    ribbon = cable(prism,7.35).moved(bd.Location((0,-48,0))).rotate(bd.Axis.Z,-45)
    verts,tris = ribbon.tessellate(.005)
    ax.add_collection(PolyCollection([[(verts[i].X,verts[i].Z) for i in t] for t in tris],
                                     facecolors='#dc4b1b',edgecolors='none',zorder=4))
    ax.annotate('R2 service loop',xy=(loop(7.35)-2,3.2),xytext=(-9,8.35),
                arrowprops=dict(arrowstyle='->',color='#334155'))
    ax.text(14.05,6.55,'5.5',ha='center',va='center',fontsize=9)
    ax.text(0,2.95,'44 mm free length',ha='center',color='#b4380b')
    ax.set(xlim=(-11,20),ylim=(-2.65,13.1),aspect='equal',xlabel='Signed radius along SE axis (mm)',ylabel='Z (mm)')
    ax.set_title('F-10   /   SE section at maximum stack   •   Qualification gauges only',loc='left',pad=12)
    ax.spines[['right','top']].set_visible(False)
    fig.savefig(f'{OUTD}/render-f10-section.png',dpi=160,bbox_inches='tight')
    plt.close(fig)
section_f10()
print("all renders complete")
