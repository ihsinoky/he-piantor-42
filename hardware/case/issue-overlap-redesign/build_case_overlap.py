"""BAKE-OFF 3 (2026-12-09) — case rebuilt on the v6 outline construction
(D-071) against the fixed board set (interface-overlap-solder 0f3d69f45
Main/Wings, power-board-row-redesign e834bde68 row power board). The
v6 outline, north cell row, row power board seating (Fins 1-4, keying
apertures, jumper envelopes, J1 envelope), Main bosses H1-H3, SW1 at
(-5, 70), Wing tip bosses and the retirement of the old centre-bay /
USB-pocket features are described in
REPORT-bakeoff3-case-sonnet.md. Docstring below is the earlier
(pre-v6) record and is kept for provenance only.

Case redo for the final board set (overlap-solder interface,
D-069) — successor to the audited issue-308 build.

Fresh parametric build (build123d, cad-venv). Frame: asm (X
centred on the case, +Y south), case Z (underside -2.65, keytop
datum 22.00) — the Stage B frame, unchanged.

Boards of record (inputs.json, extract_boards.py): Main +
Wing 17R / 17L on branch interface-overlap-solder. The Wings sit
INBOARD of the 308 pose (~19 mm) and lap UNDER Main at the two
JINT bands; Main rides 1.30 mm above the Wing plane (Main-over
step), absorbed by raised Main seats (bosses to 6.00; Wing seats
stay at 4.70).

Case outline (PO instruction 2026-12-05, superseding the
tracing recipe of the first overlap build): a simple closed
shape of straight segments with ONE corner radius (R 3.0) at
every corner, fitted around the board set instead of tracing
the boards' steps. The north edge is the single flush line
FLUSH_Y -64.37 across the full width (audit row 4 intent
unchanged: the flush line is the envelope's own north edge,
so no later clip can eat it); the east/west sides are
verticals at the tracing build's X extremes; the south edge
was originally one straight line at the island disc's offset
reach (shallow trapezoid front) — superseded 2026-12-06
(P4): the south portion now follows the board/key outlines
at a +3.2 mitre offset (stepped polygon) with a 3-facet
tangent front at the island; see REPORT-case-south-margin.md.
Inner wall = envelope - 2.0. Measured on the
board set: board->envelope >= 3.39, board->inner-wall rim
>= 1.39 (REPORT-case-outline-straight.md; superseded for the
south by the south-margin report). The tracing build
(uniform +3.2 mitre offset of boards + island, unioned with
the north fill) is recorded in REPORT-case-redesign-overlap.md.

Carried from Stage B / the 308 build unchanged, because the
centre bay did not move: bay walls / fins / tongues, the shelf
cover slab, the hinge zone construction (bosses, knuckles,
swept-envelope notches, stop post), the relocated latch and
slider, the trackpad cover profile. Rebuilt on the new
geometry: trays + Wing seats on the new envelope, plates from
the final key fields (clip = envelope-2.3, NOT Wing-0.8 — the
308 clip opened 13 of 21 cutout corners; audit row 6), the
shell field re-derived around the raised Main and the inboard
plates, the USB right-wall pocket re-derived from the CURRENT
assembly (the 308 coordinates do not carry over; the assembly
is ~29 mm narrower), the EZmate route re-derived (no rim
channel exists at the new rim width — the cable runs under
Wing-R in a moulded floor corridor).

Dropped vs 308, with reasons:
- Wing-lap filler bands around the plates (Stage B idiom for
  the FFC-channel lap): the overlap joint removes the channel
  they baffled; the shell field now follows the plate edges
  directly (0.30 gap), so the bands have no function left.
- FFC provisions of every kind (D-069): no FFC channels, no
  J_WING keep-outs, no field windows for FFC exits.

Open inputs (NOT modelled, reservations only):
- SW1 case-side button form (PO decision pending): the shell
  field over SW1 (-15.5, +64.50) is left plain and
  feature-free in a r6.0 disc; no plunger, no hole, no notch.
  Field underside there is 9.50, i.e. a 2.30 mm height budget
  over Main top (7.20) for whatever switch is chosen.
- Centre light pipes (geometry not supplied): the three LED
  positions (asm (-8, 13), (0, 13), (+8, 13)) are kept free
  of bosses/holes in the shell field; no pipe is modelled.

Outputs: hardware/case/issue-overlap-redesign/ (STEP/STL per
part) and .caseovl-runtime/asm3d/ (BREP for verification).
"""
import build123d as bd
from shapely.geometry import Polygon, MultiPolygon, Point, \
    LineString, box as sbox
from shapely.ops import unary_union
import json, math, os

HERE = os.path.dirname(os.path.abspath(__file__))
INP = json.load(open(os.path.join(HERE, "inputs.json")))
OUT = HERE
ASM = os.path.abspath(os.path.join(
    HERE, "..", "..", "..", ".bakeoff3-runtime", "asm3d"))
os.makedirs(ASM, exist_ok=True)

# ---------------------------------------------------------------- Z
ZB, FLOOR = -2.65, -0.65        # case underside / floor top
BB, BT = 4.70, 5.90             # Wing underside / top
MB, MT = 6.00, 7.20             # Main underside / top (BB+1.30 step)
PB, PT = 9.40, 10.90            # plate underside / top (= field top)
FIELD_Z0 = 9.50                 # shell field underside (raised:
                                # L1 top = MT+2.00 = 9.20, +0.30)
KT = 22.00                      # keytop datum
FLUSH_Y = -64.37                # north outline limit

# ---------------------------------------------------------------- 2D
def spoly(pts, tol=0.02):
    p = Polygon(pts)
    if not p.is_valid:
        p = p.buffer(0)
    return p.simplify(tol, preserve_topology=True) if tol else p

MAIN = spoly(INP["main_outline"])
WING_R = spoly(INP["wing_r_outline"])
WING_L = spoly(INP["wing_l_outline"])
PAD_C0 = (0.0, 48.0)

# Envelope (v6 outline construction of record, D-071; PO 2026-12-06):
# south arc R 29.9 about asm (0, 48); straights (+-43.37, 53.34) ->
# (+-146.61, 16.29); sides at ha 11.00 deg; north edge the single
# flush line FLUSH_Y; R 3.0 at the convex corners only (outline_v6.py
# is the importable form of render_north_battery_south_curve_v6.py).
# Inner wall = envelope - 2.0.
import sys as _sys
_sys.path.insert(0, HERE)
import io as _io, contextlib as _ctx
with _ctx.redirect_stdout(_io.StringIO()):
    import outline_v6 as _V6
ENV_RAW = _V6.NEW_POLY
ENV_R = 3.0
ENV = ENV_RAW.buffer(-ENV_R, join_style=1).buffer(ENV_R, join_style=1)
if isinstance(ENV, MultiPolygon):
    ENV = max(ENV.geoms, key=lambda g: g.area)
ENV = ENV.simplify(0.02, preserve_topology=True)   # keeps booleans fast
ENV_IN = ENV.buffer(-2.0).simplify(0.02, preserve_topology=True)
print(f"ENV raw area {ENV_RAW.area:.1f} span "
      f"{ENV_RAW.bounds[2]-ENV_RAW.bounds[0]:.2f} x "
      f"{ENV_RAW.bounds[3]-ENV_RAW.bounds[1]:.2f}; built (R3 corners) "
      f"area {ENV.area:.1f} bbox {[round(v, 2) for v in ENV.bounds]}")

BAY = dict(x=30.25, yn=-64.37, ys=-0.37)
CAV = dict(x=28.25, yn=-62.37, ys=-2.37)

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
FIELD_Z1 = 10.90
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
# North battery row (D-071): three AA cells along X at Y -54.5 on the row
# power board (asm x +-88, y -62.2..-46.8, Z -0.65..0.15, lying on the
# case floor). The old centre bay (bay walls, fins, tongues, PB bay,
# cell-stop fins) is retired; what stays of it is the hinge/latch/switch
# zone at the bay's former south and north walls (hinge span only).
CELL_Y, CELL_CXS, CELL_LEN, CELL_R = -54.5, (-54.5, 0.0, 54.5), 50.5, 7.25
CELL_ZC = 0.15 + CELL_R                # axis height 7.40
CH_N, CH_S = -62.37, -46.63            # channel faces (PB +-0.17)
FIN_T = 1.65
FIN_Y = (-59.0, -50.0)
FIN_EAST = {1: -80.50, 2: -26.00, 3: 28.50}     # east faces, Fins 1-3
FIN4_X = (80.10, 81.75)
FIN_TOP, FIN_BOT = 10.50, 0.25                  # fin top / bottom over PCB
SHROUD_T, LEG_T = 0.80, 0.30
KEY_AP_R, KEY_AP_Z = 3.25, 7.35                 # O6.5 aperture
JUMP_W = (-86.5, -82.65, -54.7, -50.5)          # asm x0,x1,y0,y1 (Z .15-12.5)
JUMP_E = (82.13, 85.2, -59.0, -54.9)
J1_BODY = (83.23, 87.48, -53.35, -47.60)        # housing envelope (Z to 7.45)
PB_ROW = (-88.0, -62.2, 88.0, -46.8)
PB_PLAN = sbox(*PB_ROW).buffer(0.3)
NORTH_TONGUES = (-72.0, -40.0, -12.0, 12.0, 40.0, 72.0)
SOUTH_TONGUES = (-72.0, -40.0, -12.0, 12.0)

def slice_ranges(name):
    return SLICES[name]

def in_slice(name, x):
    x0, x1 = SLICES[name]
    return x0 <= x < x1

def row_features(name):
    """Fins, keying shrouds, snap tongues owned by this slice."""
    out = []
    x0, x1 = SLICES[name]
    def clip(b):
        return b
    # Fins 1-3 (through the PCB slots, standing on the floor slab)
    for k, e in FIN_EAST.items():
        xa, xb = e - FIN_T, e
        if x0 <= (xa + xb) / 2 < x1:
            out.append(box(xa, xb, FIN_Y[0], FIN_Y[1], FLOOR - 0.05, FIN_TOP))
            if k in (2, 3):
                # keying shroud west of the 209 back leg + 2 posts that
                # tie it to the fin's end faces (over the PCB, 0.10 up)
                sx1 = xa - LEG_T
                sx0 = sx1 - SHROUD_T
                sh = box(sx0, sx1, FIN_Y[0], FIN_Y[1], FIN_BOT, FIN_TOP)
                hole = bd.Solid.make_cylinder(
                    KEY_AP_R, 3.0, bd.Plane(origin=(sx0 - 1.0, -54.5, KEY_AP_Z),
                                            x_dir=(0, 1, 0), z_dir=(1, 0, 0)))
                sh = cut(sh, hole)
                out.append(sh)
                for (ya, yb) in ((FIN_Y[0] - 0.8, FIN_Y[0] + 0.01),
                                 (FIN_Y[1] - 0.01, FIN_Y[1] + 0.8)):
                    out.append(box(sx0, xb, ya, yb, FIN_BOT, FIN_TOP))
    # East Fin 4: side-wall bridge from the north wall (no PCB slot).
    # The south bridge is omitted: it would cover TP1 (80.95, -48.5).
    if x0 <= 80.9 < x1:
        out.append(box(FIN4_X[0], FIN4_X[1], CH_N - 0.2, FIN_Y[1],
                       FIN_BOT, FIN_TOP))
    # snap tongues: 0.50 overhang on the PCB N / S edge strips
    for tx in NORTH_TONGUES:
        if x0 <= tx < x1:
            out.append(box(tx - 5.0, tx + 5.0, CH_N - 0.2, -61.70,
                           FIN_BOT, 1.25))
    for tx in SOUTH_TONGUES:
        if x0 <= tx < x1:
            # 2 mm foot on the floor behind the PCB edge + 0.50 overhang
            out.append(box(tx - 5.0, tx + 5.0, CH_S, CH_S + 2.0,
                           FLOOR - 0.05, 1.25))
            out.append(box(tx - 5.0, tx + 5.0, -47.30, CH_S + 0.01,
                           FIN_BOT, 1.25))
    return out

# Main south seat (D-071: "south held by tray seating + JINT laps, no new
# south holes"): a floor-standing ledge from the inner wall to 1.5 mm
# under Main's outline, Z up to MB (6.00), south of Y 26, clear of the
# Wing plan (+0.20). No Main footprint lies within 1.5 mm of the south
# edge and the only bottom-side pads are the JINT laps (checked).
MAIN_SEAT = ENV_IN.intersection(MAIN.buffer(3.5)) \
    .difference(MAIN.buffer(-1.5)) \
    .intersection(sbox(-60.0, 26.0, 60.0, 95.0)) \
    .difference(unary_union([WING_R, WING_L]).buffer(0.20))

def build_base(name):
    """Slab + perimeter ring + north-wall latch segments + row features."""
    sl = slice_poly(name)
    parts = [prism_poly(sl, ZB, FLOOR)]
    ring = sl.intersection(ENV.difference(ENV_IN))
    ring = ring.difference(sbox(-BAY["x"], BAY["yn"] - 0.1,
                                BAY["x"], CAV["yn"] + 0.1))
    parts.append(prism_poly(ring, FLOOR, PT))
    # north wall: raised latch-receiver segments (Stage B tops)
    for (na, nb, ntop) in [(-30.25, -7.50, 15.15), (-7.50, 7.50, 7.80),
                           (7.50, 30.25, 15.15)]:
        q0, q1 = max(na, SLICES[name][0]), min(nb, SLICES[name][1])
        if q1 > q0:
            parts.append(box(q0, q1, BAY["yn"], CAV["yn"], ZB, ntop))
    if name == "infill":
        # hinge-span wall only (the bay's sills / E-W walls are retired)
        parts.append(box(-10.90, 10.90, CAV["ys"], BAY["ys"], FLOOR, 15.15))
    parts.extend(row_features(name))
    seat = MAIN_SEAT.intersection(sl)
    if not seat.is_empty:
        parts.append(prism_poly(seat, FLOOR, MB))
    return fuse(*[p for p in parts if p is not None])

# Wing underside (B.Cu) body classes: keep-out radius around the
# footprint centre (ledge must not touch a hanging body).
BCU_R = {"TMAG": 1.5, "capacitor": 1.6, "mux": 3.6}

def disc_in_slice(name, cx, cy, r, avoid, clr=0.10):
    """Boss footprint: r-disc minus the given board outlines (+clr),
    clipped to this slice (None when empty)."""
    x0, x1 = SLICES[name]
    d = Point(cx, cy).buffer(r, resolution=32)
    for w in avoid:
        d = d.difference(w.buffer(clr))
    d = d.intersection(sbox(x0, -200, x1, 200))
    return d if d.area > 0.5 else None

def add_seats(t, name):
    """Wing ledges + H bosses and Main H bosses for one slice.

    Wing seats stay at BB (4.70); Main seats rise to MB (6.00). Main
    bosses are clipped by the Wing plan (+0.10): Main rides 0.10 above
    the Wing top where they lap, so a boss can never stand in the Wing's
    footprint (H2/H3 at (+-13.5, 8.5) sit 0.33 mm off the Wing edge).
    """
    sl = slice_poly(name)
    x0, x1 = SLICES[name]
    for sgn, wing, fps in ((+1, WING_R, INP["wing_r_fp"]),
                           (-1, WING_L, INP["wing_l_fp"])):
        ledge = wing.difference(wing.buffer(-3.5)).intersection(sl)
        ledge = ledge.difference(PB_PLAN)
        lp = prism_poly(ledge, FLOOR, BB)
        if lp is not None:
            for ref, info in fps.items():
                if info["layer"] != "B.Cu" or ref.startswith("TP"):
                    continue
                r = BCU_R.get(info["fp"].split(":")[-1]
                              if ":" in info["fp"] else info["fp"], None)
                if r is None:
                    r = BCU_R.get("TMAG") if "TMAG" in info["fp"] else \
                        (BCU_R["capacitor"] if info["fp"] == "capacitor"
                         else BCU_R["mux"] if info["fp"] == "mux" else 2.0)
                cx, cy = info["asm"]
                if Point(cx, cy).buffer(r + 0.3).intersects(ledge):
                    lp = cut(lp, cyl(cx, cy, r + 0.3, FLOOR - 0.1, BB + 0.1))
            t = fuse(t, lp)
        for ref, info in fps.items():
            if not ref.startswith("H"):
                continue
            cx, cy = info["asm"]
            if Point(cx, cy).intersects(PB_PLAN):
                print(f"  boss omitted (power board): {name} {ref}")
                continue
            d = disc_in_slice(name, cx, cy, 4.0, [], 0.0)
            if d is not None:
                t = fuse(t, prism_poly(d, FLOOR, BB))
    for ref, info in INP["main_fp"].items():
        if not ref.startswith("H"):
            continue
        cx, cy = info["asm"]
        d = disc_in_slice(name, cx, cy, 4.0, [WING_R, WING_L], 0.10)
        if d is not None:
            t = fuse(t, prism_poly(d, FLOOR, MB))
    return t

# Wing underside (B.Cu) keep-out pass, applied AFTER the seats.
BCU_H = {"TMAG": 0.5, "capacitor": 0.9, "mux": 1.0}

def bcu_keepouts(t, name):
    x0, x1 = SLICES[name]
    for sgn, fps in ((+1, INP["wing_r_fp"]), (-1, INP["wing_l_fp"])):
        for ref, info in fps.items():
            if info["layer"] != "B.Cu" or ref.startswith("TP"):
                continue
            fp = info["fp"]
            cls = "TMAG" if "TMAG" in fp else fp
            r = BCU_R.get(cls, 2.0)
            h = BCU_H.get(cls, 1.0)
            cx, cy = info["asm"]
            if not (x0 - 5.0 <= cx <= x1 + 5.0):
                continue
            t = cut(t, cyl(cx, cy, r + 0.3, BB - h - 0.3, BB + 0.05))
    return t

tray_r = bcu_keepouts(add_seats(build_base("right"), "right"), "right")
tray_r = report("tray-right", tray_r)
tray_l = bcu_keepouts(add_seats(build_base("left"), "left"), "left")
tray_l = report("tray-left", tray_l)

# ================================================================ INFILL
infill = bcu_keepouts(add_seats(build_base("infill"), "infill"), "infill")
# slide-switch mounting pad on the hinge wall's inner face (power switch
# stays at (0, -2.87): the PB report's J2 loop is routed to it)
infill = fuse(infill, box(-4.5, 4.5, -3.37, -2.37, 2.2, 8.8))
infill = report("centre-infill", infill)

# ================================================================ HARNESS (J1 -> Main JBATT)
# Row power board J1 (83.03, -50.475) exits along the board Y axis
# (south), runs at floor level UNDER Wing R (cable envelope r1.5 at
# Z 2.0: 0.50..3.50, below the Wing B.Cu bodies' bottoms 3.70 and the
# Wing underside 4.70, above the PCB top 0.15) and ends under Main's
# north edge at (16, 1). The Main-top leg to JBATT (23.2, 35.5) is NOT
# modelled: see REPORT item 3 / stop-and-report (plug 14.5 vs field 9.5).
HARNESS = [(85.35, -49.0), (85.35, -46.0), (62.0, -36.0),
           (34.0, -14.0), (16.0, 1.0)]
HARN_R, HARN_Z = 1.5, 2.0
_hc = LineString(HARNESS).buffer(3.0, resolution=16)
_hnotch = prism_poly(_hc, FLOOR, 3.55)
tray_r = cut(tray_r, _hnotch)
infill = cut(infill, _hnotch)
print("harness centreline length (J1 -> (16,1)):",
      round(LineString(HARNESS).length, 1), "mm")

# ================================================================ HINGE BOSSES (infill)
# Stage B zone-remodel construction, verbatim except the swept
# envelopes are sampled at 1 deg (audit row 7: finer trim).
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
    for d in list(range(1, 96)) + [95]:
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

# Wing passage at the east hinge boss: pre-D-070, Wing R's
# west edge (one straight run from (3.83, -30.63) to
# (15.58, 29.84)) crossed the bay south wall's hinge span at
# X 9.32..10.90, Y -2.37..-0.37 — exactly the east boss post
# (8.9..10.9) — and the wall + post were slotted by the Wing
# plan from 4.40 (0.30 under the board) up to the wall top
# 15.15, so the board edge passed and could still be dropped
# in from above (no lintel). After the D-070 V1 shift the
# edge runs from (6.14, -31.08) to (17.90, 29.39) and crosses
# the wall band at X ~ 11.7..12.1, EAST of the boss post: the
# slot intersection is empty and the cut is a no-op (the Wing
# passes over the 4.45 sill span with the usual 0.25 to its
# underside). The boss keeps its wrap, its south web
# (Y >= -0.37, above the board) and the full post. Mirrored
# cut on the west is a no-op (Wing L's edge passes at
# X ~ -11.5, clear of the west boss) — applied anyway so the
# method is symmetric.
for _wing, _zx in ((WING_R, (8.0, 11.5)), (WING_L, (-11.5, -8.0))):
    _zone = _wing.intersection(sbox(_zx[0], -2.5, _zx[1], -0.2))
    _slot = prism_poly(_zone, 4.40, 15.15)
    if _slot is not None:
        infill = cut(infill, _slot)
infill = report("infill+wingpass", infill)

# ================================================================ PLATES (regions first:
# the shell field is derived around them)
def rot_sq(cx, cy, half, deg):
    th = math.radians(deg)
    c, s = math.cos(th), math.sin(th)
    pts = []
    for (dx, dy) in [(half, half), (-half, half), (-half, -half), (half, -half)]:
        pts.append((cx + c * dx - s * dy, cy + s * dx + c * dy))
    return pts

def plate_region(sgn):
    """Plate outline follows the FINAL key field: union of
    18x18 squares (14x14 hole + 2.0 frame) at the key centres,
    closed (+2.0/-2.0) so the innermost strip key bridges to
    the field, clipped to ENV_IN - 0.3 (envelope-derived, NOT
    Wing - 0.8: the 308 Wing clip left 13 of 21 holes
    corner-open at 0.438 mm cardinal frame). Design minimum:
    >= 1.00 mm of material in ANY direction around every hole,
    verified by perimeter sampling in verify_case_overlap.py.
    """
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

plate_r = build_plate(+1)
plate_l = build_plate(-1)

# ================================================================ SHELL-CENTRAL
def _annulus(r0, r1, z0, z1):
    return cut(cyl(PAD_C0[0], PAD_C0[1], r1, z0, z1),
               cyl(PAD_C0[0], PAD_C0[1], r0, z0, z1))

# Cover-screw boss angles: Stage B's 30/150/210/330 no longer
# works — at 210/330 the bosses (r3.0 at r26.7) would stand on
# the new inboard plates (plate top 10.90 > boss bottom), and
# 270 is blocked by J4. Chosen: 40/150 (north pair; 150 is the
# audited Stage B position — its edge stays 5.24 mm from the
# SW1 centre, below the field only), 225 (SW, ~3.1 mm clear of
# the L plate corner), 320 (SE; 310 measured 1.08 mm3 into the
# JPAD envelope — 320 clears the JPAD box by 2.76 and the R
# plate corner by ~1.1, both verified numerically in
# verify_case_overlap.py).
BOSS_ANGLES = (40, 150, 225, 320)

def build_shell():
    # field plan: centre box minus the plate regions (+0.30) —
    # the field follows the plates, no hand-set windows.
    # v6: the field runs to the inner wall (the south arc is concentric
    # with the trackpad, so there is no straight south cut any more)
    plan = sbox(-44.0, -0.37, 44.0, 95.0).intersection(ENV_IN) \
        .difference(PLATES_EXP)
    parts = [prism_poly(plan, FIELD_Z0, FIELD_Z1)]
    # south skirt band over the 3.2 mm board->wall gap (bottom 7.50 =
    # Main top 7.20 + 0.30); 1.0 mm wide along the inner wall
    SKIRT = ENV_IN.difference(ENV_IN.buffer(-1.0)).intersection(
        sbox(-44.0, 30.0, 44.0, 95.0)).difference(PLATES_EXP)
    parts.append(prism_poly(SKIRT, 7.50, FIELD_Z0))
    # trackpad island (D-053): disc r23.5, surface 12.70. The
    # lower skirt (9.50..11.10) yields where a plate passes
    # beneath: there the island underside is the 11.10 relief
    # plane (0.20 over the plate top) and the seat floor is
    # module-bridged over the crescent (see report).
    disc = Point(*PAD_C0).buffer(23.5, resolution=96)
    parts.append(cyl(PAD_C0[0], PAD_C0[1], 23.5, 11.10, 12.70))
    low = disc.difference(PLATES_EXP)
    parts.append(prism_poly(low, FIELD_Z0, 11.10))
    s = fuse(*parts)
    # seat: O44.6 recess, floor 11.10
    s = cut(s, cyl(PAD_C0[0], PAD_C0[1], 22.3, 11.10, 13.0))
    # levelling annulus r22.3..24.6 -> <= 10.90; rabbet r24.6..28.0
    # floor 10.30, clipped Y <= 69.0 (cover shiplap, Stage B values)
    s = cut(s, _annulus(22.3, 24.6, 10.90, 13.0))
    s = cut(s, _annulus(24.6, 28.0, 10.30, 13.0))
    # J4 mated-plug relief in the field underside (plug envelope
    # X -3.3..3.3, Y 17.5..22.5, top ~9.80 assumed from the
    # connector family record — the same unmeasured dimension
    # as the Fly-side plug; relief floor 10.00)
    s = cut(s, box(-5.0, 5.0, 16.5, 24.0, FIELD_Z0 - 0.05, 10.00))
    # cover screw bosses + pilots (bottom 8.60: clears the
    # raised Main's component blanket top 8.31 by 0.29, and
    # U1 top 8.20 by 0.40)
    for _a in BOSS_ANGLES:
        _t = math.radians(_a)
        sx, sy = PAD_C0[0] + 26.7 * math.cos(_t), \
            PAD_C0[1] + 26.7 * math.sin(_t)
        s = fuse(s, cyl(sx, sy, 3.0, 8.60, 9.60))
    for _a in BOSS_ANGLES:
        _t = math.radians(_a)
        sx, sy = PAD_C0[0] + 26.7 * math.cos(_t), \
            PAD_C0[1] + 26.7 * math.sin(_t)
        s = cut(s, cyl(sx, sy, 0.8, 8.30, 11.20))
    # opening stop post (hinge, ~94.5 deg contact)
    s = fuse(s, box(-STOP_HALF, STOP_HALF, STOP_Y0, STOP_Y1, 10.0, STOP_TOP))
    # the shell's south edge is one straight line at 69.70 (Stage B
    # unification); the island disc is clipped to it like the cover
    # stay inside the inner envelope (field corners at |X| 44
    # would otherwise float past the tray outline SE/SW)
    s = as_solid(s.intersect(prism_poly(ENV_IN, -3.0, 23.0)))
    # OPEN INPUTS: no SW1 hole / plunger (decision pending), no
    # LED holes (light-pipe geometry not supplied). The field
    # over SW1 (-5.0, 70.0) r6.0 and over the LED centres
    # (-8/0/+8, 13) r3.0 is plain by construction (verified).
    return report("shell-central", s)

shell = build_shell()
# conform trim against the fixed base parts (Stage B idiom)
shell = report("shell-central+trim", cut(shell, tray_l, tray_r, infill))

# ================================================================ SHELF (cover + plateaus)
def build_cover():
    """Centre lid over the hinge/latch/switch zone (the old bay's
    E/W skirts and sill skirts are retired with the bay walls)."""
    parts = []
    parts.append(box(-BAY["x"], BAY["x"], BAY["yn"], -0.57, 15.35, 22.00))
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
    """North-band plateaus over the key fields. Audit row 4/5
    fixes: the north edge is FLUSH_Y for EVERY column (the
    envelope's north fill makes the clip keep it), and the south
    edge follows the cap line of the FINAL key field (smooth
    cap-line, no per-key scallops in the outline itself)."""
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
    while e < ENV.bounds[2] if sgn > 0 else e < -ENV.bounds[0]:
        xa, xb = (e, e + 1.0) if sgn > 0 else (-e - 1.0, -e)
        col = ENV.intersection(sbox(xa, -70, xb, 90))
        if col.is_empty:
            e += 1.0
            continue
        yn = FLUSH_Y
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
print(f"cap extent |X| max {CAP_EXTENT:.2f} (plateaus run to the "
      f"envelope edge; north edge FLUSH_Y in every column)")

shelf = build_cover()
for sgn in (+1, -1):
    shelf = fuse(shelf, build_plateau(sgn))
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
# North-row cutback: the plateaus' underside over the cell row, the
# jumper envelopes and J1 is raised 11.10 -> 15.35 (cell top 14.65:
# 0.70 clearance; jumpers Z <= 12.50; J1 mated 7.45). Plan = the cavity
# between the north inner wall and the channel south face, +-88.3.
CUTBACK = (-88.30, 88.30, CH_N, CH_S, 11.0, 15.35)
shelf = cut(shelf, box(*CUTBACK))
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
# Stage B revolved profile (shiplap), verbatim — except the ear /
# screw angles follow the shell bosses (40/150/225/320, see
# BOSS_ANGLES) and the SW1 plunger notch, which is part of the
# OPEN button-form input and is not cut in this pass.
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
for _a in BOSS_ANGLES:
    _t = math.radians(_a)
    SCREW_PTS.append((PAD_C0[0] + 26.7 * math.cos(_t),
                      PAD_C0[1] + 26.7 * math.sin(_t)))
for _a in BOSS_ANGLES:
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
# v6: no south clip / scoop wedge / apron — the cover is the full
# ring concentric with the island (arc R 29.9 about the same centre)
cover = cut(cover, shell)   # conform to the finished shell
# the cover's lower lip (rabbet ledge, Z down to 10.30) yields
# over the inboard plates like the island skirt does: below
# 11.10 the cover is cut back over the plate regions (+0.30),
# leaving a 0.20 air gap over the plate top (10.90)
cover = cut(cover, prism_poly(PLATES_EXP, 9.0, 11.10))
cover = report("trackpad-cover", cover)

# ================================================================ SHELF SWING TRIM
# At +/-11 deg the innermost Wing columns' northernmost caps sit
# SOUTH of the hinge axis line; their band plateaus (part of the
# one-piece shelf) sweep down through the shell field and the
# tray bases when the shelf opens (the 308 finding). Resolution
# in the Stage B idiom: trim the shelf by the swept envelope of
# the case parts over the 0..94.5 deg swing. Audit row 7 fix:
# sampled at 1 deg (308 used 3 deg). The stop post zone
# (|X| < 2) is excluded from the shell source so the designed
# stop contact at 94.5 deg is preserved. The trim is computed
# on the shelf's at-risk piece only, then applied to the full
# shelf with two operations.
_zone = box(-50, 50, -12, 40, -3, 22.5)
_srcs = [as_solid(infill.intersect(_zone)),
         as_solid(tray_l.intersect(_zone)),
         as_solid(tray_r.intersect(_zone)),
         as_solid(shell.intersect(box(-50, -2.0, -12, 40, -3, 22.5))),
         as_solid(shell.intersect(box(2.0, 50, -12, 40, -3, 22.5)))]
_piece = as_solid(shelf.intersect(_zone))
_trimmed = _piece
for _k in range(0, 95):
    _th = 1.0 * _k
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
json.dump({"env_bounds": [round(v, 3) for v in ENV.bounds],
           "env_poly": [[round(x, 3), round(y, 3)]
                        for x, y in ENV.exterior.coords],
           "env_span": [round(ENV.bounds[2] - ENV.bounds[0], 3),
                        round(ENV.bounds[3] - ENV.bounds[1], 3)],
           "cap_extent": CAP_EXTENT,
           "harness": HARNESS, "harness_r": HARN_R, "harness_z": HARN_Z,
           "env_raw_area": ENV_RAW.area, "env_area": ENV.area},
          open(f"{ASM}/params.json", "w"))
