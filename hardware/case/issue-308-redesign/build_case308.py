"""Issue #308 — case rebuild on the +/-11 deg board set (D-065).

Fresh parametric build (build123d, cad-venv). Frame: asm (X centred
on the case, +Y south), case Z (underside -2.65, keytop datum 22.00)
— the Stage B frame, unchanged.

Inputs: inputs.json (extract_boards.py — Main / Wing 17R / Wing 17L
outlines and placements from the Issue #308 board files, verified
against the SS R3 study and D-065).

Carried from Stage B (issue-296-stageb) unchanged, because the
centre bay did not move: the bay walls / fins / tongues, the shelf
(cover) geometry, the hinge zone construction (ZONE PARAMS, bosses,
knuckles, swept-envelope notches, stop post), the relocated latch
and slider, and the trackpad cover profile. Rebuilt on the new
geometry: trays + perimeter walls on the SS R3 envelope, Wing seats
(ledges + hole bosses), plates over the new key fields, the north
band plateaus over the new caps, and the USB right-wall pocket
(PO 2026-12-03, study usb-db-right-wall-study-2026-12-03).

Open inputs (NOT modelled, reservations only):
- SW1 case-side button form (PO decision pending): the shell field
  over SW1 (-15.5, +64.50) is left plain and feature-free in a
  r6.0 disc; no plunger, no hole, no cover notch.
- Centre light pipes (geometry not supplied): the three LED
  positions (asm (-8, 13), (0, 13), (+8, 13) per D-065) are kept
  free of bosses/holes in the shell field; no pipe is modelled.

Outputs: hardware/case/issue-308-redesign/ (STEP/STL per part) and
.case308-runtime/asm3d/ (BREP for verification).
"""
import build123d as bd
from shapely.geometry import Polygon, MultiPolygon, box as sbox
from shapely.ops import unary_union
import json, math, os

HERE = os.path.dirname(os.path.abspath(__file__))
INP = json.load(open(os.path.join(HERE, "inputs.json")))
OUT = HERE
ASM = os.path.expanduser(
    "~/workspace/projects/he-piantor-caseredesign/.case308-runtime/asm3d")
os.makedirs(ASM, exist_ok=True)

# ---------------------------------------------------------------- Z
ZB, FLOOR = -2.65, -0.65        # case underside / floor top
BB, BT = 4.70, 5.90             # board underside / top
PB, PT = 9.40, 10.90            # plate underside / top (= field top)
KT = 22.00                      # keytop datum
FLUSH_Y = -64.37                # north outline limit

# ---------------------------------------------------------------- 2D
def spoly(pts, tol=0.02):
    p = Polygon(pts)
    if not p.is_valid:
        p = p.buffer(0)
    return p.simplify(tol, preserve_topology=True) if tol else p

ENV = spoly(INP["env_outline"], 0.05)
ENV_IN = ENV.buffer(-2.0)
MAIN = spoly(INP["main_outline"])
WING_R = spoly(INP["wing_r_outline"])
WING_L = spoly(INP["wing_l_outline"])
BAY = dict(x=30.25, yn=-64.37, ys=-0.37)
CAV = dict(x=28.25, yn=-62.37, ys=-2.37)
PBAY = dict(x=26.25, yn=-62.37, ys=-4.37, top=0.15)   # power board

def prism2d(pts, z0, z1):
    area = 0.0
    for i in range(len(pts)):
        x0, y0 = pts[i]
        x1, y1 = pts[(i + 1) % len(pts)]
        area += x0 * y1 - x1 * y0
    if area < 0:
        pts = pts[::-1]
    w = bd.Wire.make_polygon([bd.Vector(x, y, 0) for (x, y) in pts] +
                             [bd.Vector(*pts[0], 0)])
    s = bd.extrude(bd.Face(w), z1 - z0)
    return s.moved(bd.Location((0, 0, z0)))

def prism_poly(poly, z0, z1):
    """Extrude a shapely (Multi)Polygon; holes become cuts."""
    if poly is None or poly.is_empty:
        return None
    polys = list(poly.geoms) if isinstance(poly, MultiPolygon) else [poly]
    solids = []
    for p in polys:
        if p.area < 1e-6:
            continue
        s = prism2d(list(p.exterior.coords), z0, z1)
        for ring in p.interiors:
            s = s.cut(prism2d(list(ring.coords), z0 - 0.1, z1 + 0.1))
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
    return s.volume if hasattr(s, "volume") else sum(x.volume for x in s)

def report(name, s):
    bb = s.bounding_box()
    print(f"{name:18s} vol {vol(s)/1000:9.2f}k  X {bb.min.X:8.2f}..{bb.max.X:8.2f}"
          f"  Y {bb.min.Y:8.2f}..{bb.max.Y:8.2f}  Z {bb.min.Z:6.2f}..{bb.max.Z:6.2f}")
    return s

def as_solid(sh):
    if isinstance(sh, (list, bd.ShapeList)):
        ss = [s for s in sh if s is not None and hasattr(s, "volume")
              and s.volume > 1e-6]
        return fuse(*ss) if ss else None
    return sh

# ================================================================ ZONE PARAMS
# (Stage B zone remodel, carried verbatim — the hinge zone depends
# only on the bay/shelf, which did not move.)
ZW_X = 21.4
WALL_IN_Y = CAV["ys"]           # -2.37
WALL_OUT_Y = BAY["ys"]          # -0.37
LID_EDGE_Y = -0.57
AX_Y, AX_Z = LID_EDGE_Y, 19.30  # hinge axis (PO plan 2: Z19.30)
WRAP_R = 2.70
RUN_CLR = 0.40
BOSS_SPANS = [(0.5, 4.0), (8.9, 10.9)]
KNUCKLE_SPANS = [(4.3, 8.6)]
AXIAL_CLR = 0.30
HINGE_END = 11.2
WALL_SPLIT_L = -HINGE_END
FIELD_Z0, FIELD_Z1 = 8.90, 10.90
PAD_C0 = (0.0, 48.0)
PAD_RABBET_R = 28.0
STOP_HALF = 0.45
STOP_Y0, STOP_Y1, STOP_TOP = 1.88, 3.38, 19.10   # ~94.5 deg contact

# ================================================================ SLICES
SLICES = {"right": (13.0, 200.0), "infill": (-6.0, 13.0),
          "left": (-200.0, -6.0)}

def slice_poly(name):
    x0, x1 = SLICES[name]
    return ENV.intersection(sbox(x0, -70, x1, 90))

# ================================================================ TRAYS
def wing_covers_band(wing, wx0, wx1, y):
    """Does the Wing outline cover the bay E/W wall band at Y=y?"""
    return wing.intersects(sbox(wx0, y - 1.0, wx1, y + 1.0))

def build_base(name):
    """Slab + perimeter ring + bay walls for one X slice."""
    sgn = 1 if name == "right" else (-1 if name == "left" else 0)
    sl = slice_poly(name)
    parts = [prism_poly(sl, ZB, FLOOR)]
    ring = sl.intersection(ENV.difference(ENV_IN))
    # generic ring, but the bay north span is rebuilt segmented below
    ring = ring.difference(sbox(-BAY["x"], BAY["yn"] - 0.1,
                                BAY["x"], CAV["yn"] + 0.1))
    parts.append(prism_poly(ring, FLOOR, PT))
    # bay north wall segments (Stage B tops: 15.15 / 7.80 middle)
    for (na, nb, ntop) in [(-30.25, -7.50, 15.15), (-7.50, 7.50, 7.80),
                           (7.50, 30.25, 15.15)]:
        q0, q1 = max(na, SLICES[name][0]), min(nb, SLICES[name][1])
        if q1 > q0:
            parts.append(box(q0, q1, BAY["yn"], CAV["yn"], ZB, ntop))
    # bay south wall (hinge span |X|<=10.90 at 15.15; sills 4.45).
    # On the left, the wall west of WALL_SPLIT_L belongs to infill.
    for (sa, sb, stop) in [(-30.25, -10.90, 4.45), (-10.90, 10.90, 15.15),
                           (10.90, 30.25, 4.45)]:
        lo = max(sa, SLICES[name][0])
        hi = min(sb, SLICES[name][1])
        if name == "left":
            hi = min(hi, WALL_SPLIT_L)
        if name == "infill":
            lo = max(lo, WALL_SPLIT_L)
        if hi > lo:
            parts.append(box(lo, hi, CAV["ys"], BAY["ys"], FLOOR, stop))
    # bay E/W walls (tray slices only): stepped sills; where the new
    # Wing covers the band the top is 2.45 (board underside 4.70,
    # underside bodies class 3.30), else Stage B caps.
    if sgn != 0:
        wing = WING_R if sgn > 0 else WING_L
        wx0, wx1 = (CAV["x"], BAY["x"]) if sgn > 0 else (-BAY["x"], -CAV["x"])
        y = CAV["yn"]
        while y < CAV["ys"]:
            y1 = min(y + 2.0, CAV["ys"])
            if wing_covers_band(wing, wx0, wx1, (y + y1) / 2):
                top = 2.45
            elif y < -59.62:
                top = 9.15
            elif y < -47.0:
                top = 7.40
            else:
                top = 4.45
            parts.append(box(wx0, wx1, y, y1, FLOOR, top))
            y = y1
        # fixing tongues on the E/W wall inner face
        tx0, tx1 = (25.75, CAV["x"]) if sgn > 0 else (-CAV["x"], -25.75)
        for ty in (-50.0, -20.0):
            parts.append(box(tx0, tx1, ty - 3.0, ty + 3.0,
                             PBAY["top"], 1.15))
    # 209 fins (sliced at part boundaries, Stage B layout)
    if name == "right":
        parts.append(box(13.0, 22.00, -8.37, -6.72, FLOOR, 10.5))
    elif name == "left":
        parts.append(box(-22.00, -13.0, -8.37, -6.72, FLOOR, 10.5))
        parts.append(box(-8.0, -6.0, -62.02, -60.37, FLOOR, 10.5))
    elif name == "infill":
        parts.append(box(-6.0, 8.0, -62.02, -60.37, FLOOR, 10.5))
        parts.append(box(7.0, 13.0, -8.37, -6.72, FLOOR, 10.5))
    return fuse(*[p for p in parts if p is not None])

def build_tray(name):
    sgn = 1 if name == "right" else -1
    wing = WING_R if sgn > 0 else WING_L
    t = build_base(name)
    sl = slice_poly(name)
    # Wing seat: ledge ring under the board edge (top = BB) + bosses
    ledge = wing.difference(wing.buffer(-3.5)).intersection(sl)
    t = fuse(t, prism_poly(ledge, FLOOR, BB))
    # J_WING keep-out in the ledge (connector body hangs below BB at
    # the west edge; the FFC dives there too)
    jw = INP["wing_r_fp"]["J_WING"]["asm"] if sgn > 0 else \
        INP["wing_l_fp"]["J_WING"]["asm"]
    t = cut(t, box(jw[0] - 10, jw[0] + 10, jw[1] - 12, jw[1] + 12, FLOOR, BB))
    fps = INP["wing_r_fp"] if sgn > 0 else INP["wing_l_fp"]
    for ref, info in fps.items():
        if ref.startswith("H"):
            cx, cy = info["asm"]
            if SLICES[name][0] <= cx <= SLICES[name][1]:
                t = fuse(t, cyl(cx, cy, 4.0, FLOOR, BB))
    # Main H boss in this slice (H2 left / H3 right)
    href = "H3" if sgn > 0 else "H2"
    hx, hy = INP["main_fp"][href]["asm"]
    t = fuse(t, cyl(hx, hy, 4.0, FLOOR, BB))
    # wing-lap band: tray-owned filler rib around the plate (built
    # with the plate region in build_plate; fused here by caller)
    return report(f"tray-{name}", t)

tray_r = build_tray("right")
tray_l = build_tray("left")

# ================================================================ INFILL
infill = build_base("infill")
hx, hy = INP["main_fp"]["H1"]["asm"]
infill = fuse(infill, cyl(hx, hy, 4.0, FLOOR, BB))
# slide-switch mounting pad on the bay south wall inner face
# (Stage B position; power switch is off-board, bay unchanged)
infill = fuse(infill, box(-4.5, 4.5, -3.37, -2.37, 2.2, 8.8))
infill = report("centre-infill", infill)

# ================================================================ USB POCKET (tray-right)
# PO 2026-12-03 + study: Fly centre asm (153.84, -40.00), board
# X 149.69..157.99 / Y -51.79..-28.21, seat (board bottom) Z 3.00,
# mouth plane X 158.22, wall outer face X 158.52, opening
# W14 x H5.5 centred (Y -40.00, Z 6.30). Pocket floor under the
# EZmate connector at Z 0.00 (the study's floor datum: 1.55 mm
# below the housing bottom at seat 3.00); general floor is -0.65,
# so the connector floor is a local 0.65 step inside the pocket.
FLY = dict(cx=153.84, cy=-40.00)
pk = [box(148.69, 158.53, -52.79, -27.21, ZB, FLOOR),          # floor slab
      box(149.69, 155.48, -43.80, -36.20, FLOOR, 0.00),       # connector floor
      box(156.52, 158.53, -52.79, -27.21, ZB, PT),             # east wall
      box(148.69, 158.53, -52.79, -51.79, ZB, PT),             # north wall
      box(148.69, 158.53, -28.21, -27.21, ZB, PT)]             # south wall
for hy in (-49.50, -30.50):                                    # seat ledges
    pk.append(box(150.84, 156.84, hy - 3.0, hy + 3.0, FLOOR, 3.00))
tray_r = fuse(tray_r, *pk)
tray_r = cut(tray_r,
             # board-edge slot in the east wall (clears shell legs
             # at board bottom -0.45 -> Z 2.55)
             box(156.40, 158.60, -52.29, -27.71, 2.50, 5.10),
             # USB-C opening W14 x H5.5 centred (Y -40, Z 6.30)
             box(156.40, 158.60, -47.00, -33.00, 3.55, 9.05),
             # remove the as-derived rim wall crossing the cavity
             box(148.50, 153.50, -52.79, -27.21, FLOOR, PT))
for hy in (-49.50, -30.50):                                    # screw pilots
    tray_r = cut(tray_r, cyl(FLY["cx"], hy, 1.1, 0.50, 3.05))
tray_r = report("tray-right+usb", tray_r)

# ================================================================ HINGE BOSSES (infill)
# Stage B zone-remodel construction, verbatim: post + south web +
# pin wrap per boss; clearance envelopes collected for the shelf
# notch cut.
def xcyl(x0, x1, r, cy=AX_Y, cz=AX_Z):
    return bd.Solid.make_cylinder(
        r, x1 - x0, bd.Plane(origin=(x0, cy, cz),
                             x_dir=(0, 1, 0), z_dir=(1, 0, 0)))

def rot_ax(s, deg):
    return s.moved(bd.Location((0, AX_Y, AX_Z))
                   * bd.Location((0, 0, 0), (deg, 0, 0))
                   * bd.Location((0, -AX_Y, -AX_Z)))

def swept_env(s):
    r = s
    for d in list(range(2, 96, 2)) + [95]:
        r = fuse(r, rot_ax(s, float(d)))
    return r

ENV_PIECES = []

def boss(part, xa, xb, hole_xa, hole_xb):
    post = box(xa, xb, WALL_IN_Y, WALL_OUT_Y, 4.0, AX_Z)
    web = box(xa, xb, WALL_OUT_Y, AX_Y + WRAP_R, FIELD_Z1, AX_Z)
    part = fuse(part, post, xcyl(xa, xb, WRAP_R), web)
    ENV_PIECES.append(xcyl(xa, xb, WRAP_R + RUN_CLR))
    ENV_PIECES.append(swept_env(box(
        xa, xb, WALL_IN_Y - RUN_CLR, WALL_OUT_Y + RUN_CLR,
        4.0 - RUN_CLR, AX_Z + RUN_CLR)))
    ENV_PIECES.append(swept_env(box(
        xa, xb, WALL_OUT_Y - RUN_CLR, AX_Y + WRAP_R + RUN_CLR,
        FIELD_Z1 - RUN_CLR, AX_Z + RUN_CLR)))
    return cut(part, xcyl(hole_xa, hole_xb, 1.05))

for (_xa, _xb, _ha, _hb) in [(0.5, 4.0, 0.2, 4.3), (-4.0, -0.5, -4.3, -0.2),
                             (8.9, 10.9, 8.6, 10.85), (-10.9, -8.9, -10.85, -8.6)]:
    infill = boss(infill, _xa, _xb, _ha, _hb)
ENV_PIECES.append(xcyl(-0.5, 0.5, 1.7 + RUN_CLR))
for (_xa, _xb) in [(4.0, 4.3), (8.6, 8.9), (-4.3, -4.0), (-8.9, -8.6)]:
    ENV_PIECES.append(xcyl(_xa, _xb, 1.0 + RUN_CLR))
infill = report("infill+hinge", infill)

# ================================================================ SHELL-CENTRAL
def _annulus(r0, r1, z0, z1):
    return cut(cyl(PAD_C0[0], PAD_C0[1], r1, z0, z1),
               cyl(PAD_C0[0], PAD_C0[1], r0, z0, z1))

def build_shell():
    parts = [box(-41.5, 41.5, -0.37, 69.70, FIELD_Z0, FIELD_Z1)]
    # edge skirts (bottom 6.20 = 0.30 over board tops 5.90);
    # X skirts only south of the FFC exits (Y >= 30)
    parts.append(box(-41.5, 41.5, 69.20, 69.70, 6.20, FIELD_Z0))
    parts.append(box(41.0, 41.5, 30.0, 69.70, 6.20, FIELD_Z0))
    parts.append(box(-41.5, -41.0, 30.0, 69.70, 6.20, FIELD_Z0))
    # trackpad island (D-053): disc r23.5, surface 12.70
    parts.append(cyl(PAD_C0[0], PAD_C0[1], 23.5, FIELD_Z0, 12.70))
    s = fuse(*parts)
    # seat: O44.6 recess, floor 11.10
    s = cut(s, cyl(PAD_C0[0], PAD_C0[1], 22.3, 11.10, 13.0))
    # levelling annulus r22.3..24.6 -> <= 10.90; rabbet r24.6..28.0
    # floor 10.30, clipped Y <= 69.0 (cover shiplap, Stage B values)
    s = cut(s, _annulus(22.3, 24.6, 10.90, 13.0))
    rab = as_solid(_annulus(24.6, 28.0, 10.30, 13.0).intersect(
        box(-40, 40, 0.0, 69.0, 0.0, 30.0)))
    s = cut(s, rab)
    # cover screw bosses + pilots (Stage B positions)
    for _a in (30, 150, 210, 330):
        _t = math.radians(_a)
        sx, sy = PAD_C0[0] + 26.7 * math.cos(_t), PAD_C0[1] + 26.7 * math.sin(_t)
        s = fuse(s, cyl(sx, sy, 3.0, 7.30, 9.60))
    for _a in (30, 150, 210, 330):
        _t = math.radians(_a)
        sx, sy = PAD_C0[0] + 26.7 * math.cos(_t), PAD_C0[1] + 26.7 * math.sin(_t)
        s = cut(s, cyl(sx, sy, 0.8, 7.0, 11.2))
    # opening stop post (hinge, ~94.5 deg contact)
    s = fuse(s, box(-STOP_HALF, STOP_HALF, STOP_Y0, STOP_Y1, 10.0, STOP_TOP))
    # the shell's south edge is one straight line at 69.70 (Stage B
    # unification); the island disc is clipped to it like the cover
    s = cut(s, box(-45, 45, 69.70, 95.0, 0.0, 30.0))
    # OPEN INPUTS: no SW1 hole / plunger (decision pending), no LED
    # holes (light-pipe geometry not supplied). The field over
    # SW1 (-15.5, 64.50) r6.0 and over the LED centres
    # (-8/0/+8, 13) r3.0 is plain by construction — no boss, hole
    # or rib intrudes (verified in verify_case308.py).
    return report("shell-central", s)

shell = build_shell()
# conform trim against the fixed base parts (Stage B idiom)
shell = report("shell-central+trim", cut(shell, tray_l, tray_r, infill))
# plate-passage notches in the field's E/W edges: with the
# field-following plate (below), the innermost strip key's
# plate corner reaches X +-40.9 at Y 37..55, inside the field
# slab's plan (X <= 41.5, Z 8.90..10.90). The field there
# overhangs only the FFC channel's south end (Main's east edge
# is at X 36.2), so the slab yields: two windows, and the wing
# band (cut by the shell) fills under the plate corner.
shell = cut(shell,
            box(37.5, 42.0, 35.0, 57.0, 8.85, 10.95),
            box(-42.0, -37.5, 35.0, 57.0, 8.85, 10.95))
shell = report("shell-central+platenotch", shell)

# ================================================================ PLATES + WING BANDS
def rot_sq(cx, cy, half, deg):
    th = math.radians(deg)
    c, s = math.cos(th), math.sin(th)
    pts = []
    for (dx, dy) in [(half, half), (-half, half), (-half, -half), (half, -half)]:
        pts.append((cx + c * dx - s * dy, cy + s * dx + c * dy))
    return pts

def plate_region(sgn):
    """Plate outline follows the KEY FIELD (Stage B idiom):
    union of 18x18 squares (14x14 hole + 2.0 frame) at the wa3
    key centres, closed (+1.6/-1.6) so the innermost strip key
    (board x 48.05, 3.0 mm gap) bridges to the field, clipped
    to Wing - 0.8 so the plate stays on the board. This
    replaces the first-pass region (Wing - 3.0, east of the
    board-x=62 strip line): measurement showed that region
    left 15 of 21 holes open-sided (hole coverage 0.65..0.96,
    key centres only ~5.4 mm inside its boundary) and excluded
    the strip key entirely (coverage 0.00). The strip is a PCB
    routing zone (D-066), not a plate keep-out -- J_WING is a
    bottom-side connector and the plate is top-side."""
    wing = WING_R if sgn > 0 else WING_L
    keys = INP["keys_r"] if sgn > 0 else INP["keys_l"]
    deg = -11.0 if sgn > 0 else 11.0
    from shapely.ops import unary_union
    reg = unary_union([Polygon(rot_sq(kx, ky, 9.0, deg))
                       for (kx, ky) in keys])
    reg = reg.buffer(1.6).buffer(-1.6)
    return reg.intersection(wing.buffer(-0.8))

def build_plate(sgn):
    reg = plate_region(sgn)
    p = prism_poly(reg, PB, PT)
    keys = INP["keys_r"] if sgn > 0 else INP["keys_l"]
    deg = -11.0 if sgn > 0 else 11.0
    for (kx, ky) in keys:
        p = cut(p, prism2d(rot_sq(kx, ky, 7.0, deg), PB - 0.1, PT + 0.1))
    return report(f"plate-{'right' if sgn>0 else 'left'}", p), reg

plate_r, plate_reg_r = build_plate(+1)
plate_l, plate_reg_l = build_plate(-1)

def build_wing_band(reg, wing, name):
    """Tray-owned filler rib around the plate (Stage B wing-lap
    idiom): top flush 10.90 ending 0.30 from the plate edge, plus
    a tongue Z 8.65..9.15 reaching 1.50 under the plate edge;
    limited to the board's own footprint + 1.2 so the FFC channel
    (above the boards' level) stays open."""
    band_reg = reg.buffer(10.5).difference(reg.buffer(0.30)) \
        .intersection(wing.buffer(1.2)).intersection(ENV_IN)
    band = prism_poly(band_reg, 8.65, PT)
    tongue_reg = reg.buffer(0.30).difference(reg.buffer(-1.50)) \
        .intersection(wing.buffer(1.2)).intersection(ENV_IN)
    tongue = prism_poly(tongue_reg, 8.65, 9.15)
    b = fuse(band, tongue)
    b = cut(b, shell, infill)
    return b

band_r = build_wing_band(plate_reg_r, WING_R, "right")
tray_r = report("tray-right+wingband", fuse(tray_r, band_r))
band_l = build_wing_band(plate_reg_l, WING_L, "left")
tray_l = report("tray-left+wingband", fuse(tray_l, band_l))
# the band fuse may have re-covered the pocket rim cut — re-apply
# the pocket cavity cut on the right (band is west of X 148.92 by
# construction; this is a no-op safeguard)
tray_r = cut(tray_r, box(148.50, 153.50, -52.79, -27.21, FLOOR, PT))
# EZmate cable route S (study SS3): from the Fly (152.72, -40)
# south in the rim channel, west under Wing-R at Y +22, then to
# J4 (0, +19.2). The Wing ledge ring crosses the Y +22 line at
# the Wing's east edge band — mould a cable notch (floor kept,
# channel top Z 1.60) along the route so the 300 mm cable
# (Molex 0369200403) can actually be laid.
tray_r = cut(tray_r,
             box(149.22, 156.22, -40.0, 25.5, FLOOR, 1.60),
             box(30.0, 152.72, 18.5, 25.5, FLOOR, 1.60),
             box(-2.0, 32.0, 15.0, 26.0, FLOOR, 1.60))
tray_r = report("tray-right final", tray_r)

# ================================================================ SHELF (cover + bands)
def build_cover():
    parts = []
    parts.append(box(-BAY["x"], BAY["x"], BAY["yn"], -0.57, 15.35, 22.00))
    for sgn in (+1, -1):
        wx0, wx1 = (CAV["x"], BAY["x"]) if sgn > 0 else (-BAY["x"], -CAV["x"])
        parts.append(box(wx0, wx1, CAV["yn"], -0.57, 11.15, 15.35))
        q0, q1 = (10.90, CAV["x"]) if sgn > 0 else (-CAV["x"], -10.90)
        parts.append(box(q0, q1, CAV["ys"], -0.57, 11.15, 15.35))
    parts.append(box(-7.50, 7.50, BAY["yn"], CAV["yn"], 8.00, 15.35))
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
    sgn = 1 if side > 0 else -1
    caps = cap_polys(sgn)
    # capline per 1 mm column = northernmost cap edge in the column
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
    while e < 158.0:
        xa, xb = (e, e + 1.0) if sgn > 0 else (-e - 1.0, -e)
        if abs((xa + xb) / 2) <= 116:
            yn = FLUSH_Y
        else:
            col = ENV.intersection(sbox(xa, -70, xb, 90))
            if col.is_empty:
                e += 1.0
                continue
            yn = col.bounds[1]
        ys = south_edge(xa, xb)
        if ys - yn >= 1.0:
            boxes.append(box(xa, xb, yn, ys, 11.10, 22.00))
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
    # never overhang the case envelope
    p = as_solid(p.intersect(prism_poly(ENV, 11.10, 22.00)))
    return p

CAP_EXTENT = max(max(abs(q[0]) for q in poly)
                 for sgn in (+1, -1) for poly in cap_polys(sgn))
SHELF_END = min(CAP_EXTENT + GAP, 158.53)
print(f"cap extent |X| max {CAP_EXTENT:.2f}; SHELF_END {SHELF_END:.2f}")

shelf = build_cover()
for sgn in (+1, -1):
    pl = build_plateau(sgn)
    if sgn > 0:
        pl = cut(pl, box(SHELF_END, 200.0, -70.0, 90.0, 0.0, 30.0))
    else:
        pl = cut(pl, box(-200.0, -SHELF_END, -70.0, 90.0, 0.0, 30.0))
    shelf = fuse(shelf, pl)
shelf = report("north-shelf", shelf)

# knuckles + pin slots (Stage B spans)
for sgn in (+1, -1):
    for (ka, kb) in KNUCKLE_SPANS:
        xa, xb = (ka, kb) if sgn > 0 else (-kb, -ka)
        shelf = fuse(shelf, xcyl(xa, xb, WRAP_R))
        shelf = cut(shelf, xcyl(xa, xb, 1.05, cy=AX_Y - 0.15),
                    xcyl(xa, xb, 1.05, cy=AX_Y + 0.15),
                    box(xa, xb, AX_Y - 0.15, AX_Y + 0.15,
                        AX_Z - 1.05, AX_Z + 1.05))
# swept-envelope notches from the infill bosses
_env = None
for _p in ENV_PIECES:
    _env = _p if _env is None else fuse(_env, _p)
_env = as_solid(_env.intersect(box(-12.5, 12.5, -8.0, 8.0, 8.0, 23.5)))
shelf = cut(shelf, _env)
# E/W skirt fin north-end trim (arc-sweep finding, Stage B)
for sgn in (+1, -1):
    xa, xb = (28.25, 30.25) if sgn > 0 else (-30.25, -28.25)
    shelf = cut(shelf, box(xa, xb, -62.37, -61.57, 11.0, 15.35))
# latch groove / stem slot (relocated latch, Stage B values)
shelf = cut(shelf,
            box(-2.3, 26.3, -63.35, -56.75, 19.8, 22.5),
            box(11.0, 13.0, -61.25, -59.35, 19.05, 19.8),
            box(5.8, 18.2, -63.80, -61.80, 12.90, 22.5))
shelf = report("north-shelf+hinge", shelf)
# latch receiver cuts in infill + tray-right (Stage B values)
for _host in ("infill", "tray_r"):
    _p = infill if _host == "infill" else tray_r
    _p = cut(_p,
             box(5.6, 18.4, -63.80, -61.40, 13.30, 14.15),
             box(5.8, 18.2, -63.25, -61.85, 14.15, 15.20),
             box(13.4, 18.2, -64.37, -61.40, 14.15, 15.20),
             box(5.8, 10.6, -64.37, -61.40, 14.15, 15.20))
    if _host == "infill":
        infill = report("infill+latch", _p)
    else:
        tray_r = report("tray-right+latch", _p)

# latch slider (Stage B part, verbatim values)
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
# Stage B revolved profile (shiplap), verbatim — except the SW1
# plunger notch, which is part of the OPEN button-form input and
# is not cut in this pass.
_prof = [(20.20, 11.25), (20.20, 12.38), (20.52, 12.70),
         (23.00, 12.70), (25.00, 11.31), (26.30, 10.90),
         (27.55, 10.90), (27.55, 10.55), (27.20, 10.30),
         (25.60, 10.30), (25.05, 10.90), (24.60, 11.35),
         (21.00, 11.35), (21.00, 11.25)]
_wire = bd.Wire.make_polygon(
    [bd.Vector(r, 0, z) for (r, z) in _prof] +
    [bd.Vector(_prof[0][0], 0, _prof[0][1])])
cover = bd.revolve(bd.Face(_wire), bd.Axis.Z, 360)
cover = cover.moved(bd.Location((PAD_C0[0], PAD_C0[1], 0)))
SCREW_PTS = []
for _a in (30, 150, 210, 330):
    _t = math.radians(_a)
    SCREW_PTS.append((PAD_C0[0] + 26.7 * math.cos(_t),
                      PAD_C0[1] + 26.7 * math.sin(_t)))
for _a in (30, 150, 210, 330):
    _t = math.radians(_a)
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
cover = cut(cover, box(-40, 40, 69.0, 95.0, 0.0, 30.0))
_wedge = bd.Face(bd.Wire.make_polygon(
    [bd.Vector(0, 67.90, 12.70), bd.Vector(0, 72.00, 8.60),
     bd.Vector(0, 72.00, 20.00), bd.Vector(0, 67.90, 20.00),
     bd.Vector(0, 67.90, 12.70)]))
_w = bd.extrude(_wedge, 34.0)
_wbb = _w.bounding_box()
_w = _w.moved(bd.Location((-(_wbb.min.X + _wbb.max.X) / 2.0, 0, 0)))
cover = cut(cover, _w)
_cap = bd.revolve(bd.Face(bd.Wire.make_polygon(
    [bd.Vector(r, 0, z) for (r, z) in
     [(0.0, 12.70), (23.00, 12.70), (25.00, 11.31),
      (26.30, 10.90), (30.00, 10.90), (30.00, 30.00),
      (0.0, 30.00), (0.0, 12.70)]])), bd.Axis.Z, 360)
_cap = _cap.moved(bd.Location((PAD_C0[0], PAD_C0[1], 0)))
_apron = cut(cyl(PAD_C0[0], PAD_C0[1], 27.55, 10.55, 11.60),
             cyl(PAD_C0[0], PAD_C0[1], 20.20, 10.55, 11.60))
_apron = as_solid(_apron.intersect(
    box(-17.8, 17.8, 68.55, 69.0, 10.0, 12.0)))
_apron = cut(_apron, _cap)
cover = fuse(cover, _apron)
cover = cut(cover, shell)   # conform to the finished shell
cover = report("trackpad-cover", cover)

# ================================================================ SHELF SWING TRIM
# NEW-GEOMETRY CONFLICT (this pass): at +/-11 deg the innermost
# Wing columns' northernmost caps sit at asm Y up to +28 near
# |X| 33..48 -- SOUTH of the hinge axis line. Their band plateaus
# (part of the one-piece shelf) sweep down through the shell
# field and the tray bases when the shelf opens (measured:
# 358 mm3 into each tray, 80 mm3 into the shell at 94.5 deg;
# 586 mm3 into the shell at 45 deg). At Stage B's +/-30 deg no
# plateau sat in the swing path. Resolution in the Stage B
# idiom (cf. the pin-head swept-envelope notches): trim the
# shelf by the swept envelope of the case parts over the
# 0..94.5 deg swing. The stop post zone (|X| < 2) is excluded
# from the shell source so the designed stop contact at
# 94.5 deg is preserved. The trim is computed on the shelf's
# at-risk piece only (small x small booleans), then applied
# to the full shelf with two operations.
_zone = box(-50, 50, -12, 40, -3, 22.5)
_srcs = [as_solid(infill.intersect(_zone)),
         as_solid(tray_l.intersect(_zone)),
         as_solid(tray_r.intersect(_zone)),
         as_solid(shell.intersect(box(-50, -2.0, -12, 40, -3, 22.5))),
         as_solid(shell.intersect(box(2.0, 50, -12, 40, -3, 22.5)))]
_piece = as_solid(shelf.intersect(_zone))
_trimmed = _piece
for _k in range(0, 32):
    _th = 3.0 * _k
    for _s in _srcs:
        _trimmed = cut(_trimmed, rot_ax(_s, _th))
for _s in _srcs:
    _trimmed = cut(_trimmed, rot_ax(_s, 94.5))
_removed = cut(_piece, _trimmed)
shelf = cut(shelf, _removed)
shelf = report("north-shelf+swingtrim", shelf)

# ================================================================ EXPORTS
parts = {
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
json.dump({"shelf_end": SHELF_END, "cap_extent": CAP_EXTENT},
          open(f"{ASM}/params.json", "w"))
