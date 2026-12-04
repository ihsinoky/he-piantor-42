"""Issue #308 case redesign — clearance verification.

Loads the built BREPs from .case308-runtime/asm3d/ and checks, with
numbers: overall envelope/height, board interference, key/plate
coverage, 2D clearances (shapely, from inputs.json), FFC channels,
the USB pocket (study of 2026-12-03), the EZmate route-S corridor,
the shelf hinge (closed + 94.5 deg), cap clearance, and the two
open-input reservations (SW1 / centre LEDs).
"""
import build123d as bd
from shapely.geometry import Polygon, box as sbox
import json, math, os

HERE = os.path.dirname(os.path.abspath(__file__))
INP = json.load(open(os.path.join(HERE, "inputs.json")))
ASM = os.path.expanduser(
    "~/workspace/projects/he-piantor-caseredesign/.case308-runtime/asm3d")
ZB, FLOOR, BB, BT, PB, PT, KT = -2.65, -0.65, 4.70, 5.90, 9.40, 10.90, 22.00

def load(name):
    return bd.import_brep(f"{ASM}/{name}.brep")

def box(x0, x1, y0, y1, z0, z1):
    return bd.Solid.make_box(x1 - x0, y1 - y0, z1 - z0,
                             bd.Plane(origin=(x0, y0, z0)))

def cyl(cx, cy, r, z0, z1):
    return bd.Solid.make_cylinder(r, z1 - z0, bd.Plane(origin=(cx, cy, z0)))

def prism(pts, z0, z1):
    pts = list(pts)
    area = sum(pts[i][0] * pts[i + 1][1] - pts[i + 1][0] * pts[i][1]
               for i in range(len(pts) - 1))
    if area < 0:
        pts.reverse()
    w = bd.Wire.make_polygon([bd.Vector(x, y, 0) for (x, y) in pts] +
                             [bd.Vector(*pts[0], 0)])
    return bd.extrude(bd.Face(w), z1 - z0).moved(bd.Location((0, 0, z0)))

def ivol(a, b):
    try:
        r = a.intersect(b)
    except Exception:
        return -1.0
    if r is None:
        return 0.0
    if isinstance(r, (list, bd.ShapeList)):
        return sum(x.volume for x in r if hasattr(x, "volume"))
    return r.volume

parts = {n: load(n) for n in
         ("tray-left", "tray-right", "centre-infill", "shell-central",
          "north-shelf", "plate-left", "plate-right", "latch-slider",
          "trackpad-cover")}
out = []
def say(s):
    print(s); out.append(s)

# ---------------------------------------------------------- envelope
for n, s in parts.items():
    bb = s.bounding_box()
    say(f"PART {n:15s} vol {s.volume/1000:8.2f}k  "
        f"X {bb.min.X:8.2f}..{bb.max.X:8.2f}  Y {bb.min.Y:8.2f}..{bb.max.Y:8.2f}"
        f"  Z {bb.min.Z:6.2f}..{bb.max.Z:6.2f}")
mx = max(s.bounding_box().max.Z for s in parts.values())
say(f"CHECK max Z over all parts = {mx:.2f} (limit 22.00)")

# ---------------------------------------------------------- boards
ENV = Polygon(INP["env_outline"]); ENV_IN = ENV.buffer(-2.0)
MAIN = Polygon(INP["main_outline"])
WR = Polygon(INP["wing_r_outline"]); WL = Polygon(INP["wing_l_outline"])
main_prism = prism(INP["main_outline"], BB, BT)
wr_prism = prism(INP["wing_r_outline"], BB, BT)
wl_prism = prism(INP["wing_l_outline"], BB, BT)
for bn, bp in (("Main", main_prism), ("WingR", wr_prism), ("WingL", wl_prism)):
    for pn, ps in parts.items():
        v = ivol(bp, ps)
        if v > 0.5:
            say(f"INTERFERENCE {bn} x {pn}: {v:.2f} mm3")
say("CHECK board x case interference: only lines above (none = clean)")

# connector envelopes
j3_env = box(13.98 - 6, 13.98 + 6, 16.64 - 4.5, 16.64 + 4.5, BT, BT + 2.05)
j2_env = box(-16.29 - 6, -16.29 + 6, 16.19 - 4.5, 16.19 + 4.5, BT, BT + 2.05)
say(f"CHECK J3 envelope x shell = {ivol(j3_env, parts['shell-central']):.2f} mm3"
    f" (connector top {BT+2.05:.2f} vs field underside 8.90)")
say(f"CHECK J2 envelope x shell = {ivol(j2_env, parts['shell-central']):.2f} mm3")
jwr_env = box(34.092 - 6, 34.092 + 6, 11.098 - 4.5, 11.098 + 4.5, BB - 2.05, BB)
jwl_env = box(-34.092 - 6, -34.092 + 6, 11.098 - 4.5, 11.098 + 4.5, BB - 2.05, BB)
say(f"CHECK J_WING R envelope x tray-right = {ivol(jwr_env, parts['tray-right']):.2f} mm3")
say(f"CHECK J_WING L envelope x tray-left  = {ivol(jwl_env, parts['tray-left']):.2f} mm3")

# ---------------------------------------------------------- 2D clearances
for nm, P in (("WingR", WR), ("WingL", WL), ("Main", MAIN)):
    say(f"2D {nm}: inside inner-wall polygon = {ENV_IN.contains(P)}, "
        f"edge-to-inner-wall min = {P.boundary.distance(ENV_IN.boundary):.2f} mm")
say(f"2D Main <-> WingR = {MAIN.distance(WR):.2f} mm (record 8.14)")
say(f"2D Main <-> WingL = {MAIN.distance(WL):.2f} mm (record 7.43)")
say(f"2D WingR <-> WingL = {WR.distance(WL):.2f} mm (record 45.22)")
say(f"2D Main north edge min Y = {min(p[1] for p in INP['main_outline']):.2f}"
    f" -> bay south wall face -0.37 gap = "
    f"{min(p[1] for p in INP['main_outline']) + 0.37:.2f} mm")
say(f"2D antenna band (inner south 79.70 - Main south "
    f"{max(p[1] for p in INP['main_outline']):.2f}) = "
    f"{79.70 - max(p[1] for p in INP['main_outline']):.2f} mm")

# ---------------------------------------------------------- plates / keys
def rot_sq(cx, cy, half, deg):
    th = math.radians(deg); c, s = math.cos(th), math.sin(th)
    return [(cx + c * dx - s * dy, cy + s * dx + c * dy)
            for (dx, dy) in [(half, half), (-half, half),
                             (-half, -half), (half, -half)]]

def plate_region_poly(sgn):
    wing = WR if sgn > 0 else WL
    keys = INP["keys_r"] if sgn > 0 else INP["keys_l"]
    deg = -11.0 if sgn > 0 else 11.0
    from shapely.ops import unary_union
    from shapely.geometry import Point
    reg = unary_union([Polygon(rot_sq(kx, ky, 9.0, deg))
                       for (kx, ky) in keys])
    reg = reg.buffer(1.6).buffer(-1.6)
    return reg.intersection(wing.buffer(-0.8))

for sgn, pn in ((+1, "plate-right"), (-1, "plate-left")):
    keys = INP["keys_r"] if sgn > 0 else INP["keys_l"]
    deg = -11.0 if sgn > 0 else 11.0
    plate = parts[pn]
    region = plate_region_poly(sgn)
    from shapely.geometry import Point
    rows = []
    for (kx, ky) in keys:
        hole = prism(rot_sq(kx, ky, 6.0, deg), PB, PT)
        blocked = ivol(hole, plate) > 1.0
        sq = Polygon(rot_sq(kx, ky, 7.0, deg))
        cov = region.intersection(sq).area / sq.area
        frame = region.boundary.distance(Point(kx, ky)) - 7.0
        rows.append((round(cov, 3), round(frame, 2), kx, ky,
                     "BLOCKED" if blocked else ""))
    rows.sort()
    say(f"CHECK {pn}: hole coverage min / frame min (worst 4): {rows[:4]}")

# hole side closure: material must exist 0.35 mm beyond the
# hole edge on all four sides of every switch hole (corner arcs
# may be clipped by the board-edge offset; open sides may not)
from shapely.geometry import Point as _Pt
for sgn, pn in ((+1, "plate-right"), (-1, "plate-left")):
    keys = INP["keys_r"] if sgn > 0 else INP["keys_l"]
    deg = -11.0 if sgn > 0 else 11.0
    region = plate_region_poly(sgn)
    th = math.radians(deg); c, s = math.cos(th), math.sin(th)
    open_ct = 0
    for (kx, ky) in keys:
        for (ux, uy) in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            dx, dy = ux * 7.35, uy * 7.35
            px, py = kx + c * dx - s * dy, ky + s * dx + c * dy
            if not region.contains(_Pt(px, py)):
                open_ct += 1
    say(f"CHECK {pn}: switch-hole open sides = {open_ct} of "
        f"{len(keys) * 4}")

# static assembly: part x part interference (closed state)
names = list(parts)
for i in range(len(names)):
    for j in range(i + 1, len(names)):
        v = ivol(parts[names[i]], parts[names[j]])
        if v > 0.5:
            say(f"PART-INTERFERENCE {names[i]} x {names[j]}: {v:.2f} mm3")
say("CHECK part x part interference: only lines above (none = clean)")

# ---------------------------------------------------------- FFC
def tube(p, q, r, z0, z1):
    """Capsule (stadium) prism between two points."""
    import shapely.geometry as sg
    poly = sg.LineString([p, q]).buffer(r, resolution=24)
    return prism(list(poly.exterior.coords), z0, z1)

j3p = INP["connectors_wa3"]["j3_pad"]; jwp = INP["connectors_wa3"]["jwing_r_pad"]
j2o = INP["main_fp"]["J2"]["asm"]; jwlo = INP["wing_l_fp"]["J_WING"]["asm"]
span_r = math.hypot(j3p[0] - jwp[0], j3p[1] - jwp[1])
# L pad centre: mirror of R pad offset from origin (same connector)
j2p = [j2o[0] - (jwp[0] - 34.092), j2o[1] + (jwp[1] - 11.098)]
jwlp = [-jwp[0], jwp[1]]
span_l = math.hypot(j2p[0] - jwlp[0], j2p[1] - jwlp[1])
say(f"FFC span R pad-to-pad = {span_r:.2f} mm (record 20.87); 25 mm cable slack "
    f"{25 - span_r:.2f}")
say(f"FFC span L pad-to-pad = {span_l:.2f} mm (record 18.52); 25 mm cable slack "
    f"{25 - span_l:.2f}")
# corridor: middle of the run (trim 7 mm at each end for the plugs)
def midseg(p, q, trim=7.0):
    d = math.hypot(q[0] - p[0], q[1] - p[1])
    u = ((q[0] - p[0]) / d, (q[1] - p[1]) / d)
    return ((p[0] + u[0] * trim, p[1] + u[1] * trim),
            (q[0] - u[0] * trim, q[1] - u[1] * trim))
for lbl, p, q, tn in (("R", j3p, jwp, "tray-right"), ("L", j2p, jwlp, "tray-left")):
    a, b = midseg(p, q)
    cor = tube(a, b, 4.5, 1.2, 8.8)
    hits = {pn: ivol(cor, ps) for pn, ps in parts.items()}
    hits = {k: round(v, 2) for k, v in hits.items() if v > 0.5}
    say(f"FFC corridor {lbl} x case parts: {hits if hits else 'clear'}")

# ---------------------------------------------------------- USB pocket
fly_board = box(149.69, 157.99, -51.79, -28.21, 3.00, 4.59)
fly_shell = box(150.90, 158.22, -44.48, -35.52, 3.59, 7.91)
fly_ez = box(150.45, 154.98, -43.30, -36.70, 1.55, 3.00)
for nm, env_ in (("board", fly_board), ("shell", fly_shell), ("ezmate", fly_ez)):
    say(f"USB Fly {nm} x tray-right = {ivol(env_, parts['tray-right']):.2f} mm3")
seg = WR.intersection(sbox(140, -51.79, 160, -28.21))
say(f"USB WingR east edge max X in pocket span = {seg.bounds[2]:.2f}"
    f" -> gap to Fly west face 149.69 = {149.69 - seg.bounds[2]:.2f} mm"
    f" (study 1.96)")
say("USB opening margins: shell Y -44.48..-35.52 in opening -47..-33 "
    "(2.52/2.52); shell Z 3.59..7.91 in opening 3.55..9.05 (0.04/1.14)")
plug = box(158.22, 190, -44.45, -35.55, 4.95, 7.65)
body = box(158.53, 190, -46.0, -34.0, 3.30, 9.30)
for nm, tg in (("plug shell sweep", plug), ("plug body sweep", body)):
    hits = {pn: round(ivol(tg, ps), 2) for pn, ps in parts.items()}
    hits = {k: v for k, v in hits.items() if v > 0.5}
    say(f"USB {nm} x case: {hits if hits else 'clear'}")
# EZmate route S corridor (cable lying in the notch, top <= 1.60)
route = [(152.72, -40.0), (152.72, 22.0), (30.0, 22.0), (0.0, 19.2)]
ln = sum(math.hypot(route[i + 1][0] - route[i][0], route[i + 1][1] - route[i][1])
         for i in range(3))
say(f"EZmate route S centreline = {ln:.1f} mm (study 214.8); +15% = "
    f"{ln * 1.15:.1f} vs 300 mm cable")
for i in range(3):
    z0 = 0.05 if i == 0 else -0.60   # seg1 lies on the pocket floor (top 0.00)
    cor = tube(route[i], route[i + 1], 3.5, z0, 1.55)
    v = ivol(cor, parts["tray-right"])
    say(f"EZmate route seg{i + 1} corridor x tray-right above floor: {v:.2f} mm3")

# ---------------------------------------------------------- hinge
AX_Y, AX_Z = -0.57, 19.30
def rot_ax(s, deg):
    return s.moved(bd.Location((0, AX_Y, AX_Z))
                   * bd.Location((0, 0, 0), (deg, 0, 0))
                   * bd.Location((0, -AX_Y, -AX_Z)))
shelf = parts["north-shelf"]
for pn in ("centre-infill", "tray-left", "tray-right", "shell-central"):
    say(f"HINGE closed: shelf x {pn} = {ivol(shelf, parts[pn]):.2f} mm3")
for deg in (15.0, 30.0, 45.0, 60.0, 75.0, 90.0, 94.5):
    o = rot_ax(shelf, -deg)
    hits = {pn: round(ivol(o, parts[pn]), 2)
            for pn in ("centre-infill", "tray-left", "tray-right",
                       "shell-central")}
    hits = {k: v for k, v in hits.items() if v > 0.5}
    say(f"HINGE {deg:5.1f}deg: {hits if hits else 'clear'}")
# ---------------------------------------------------------- caps vs shelf
capbad = 0
for sgn in (+1, -1):
    keys = INP["keys_r"] if sgn > 0 else INP["keys_l"]
    deg = -11.0 if sgn > 0 else 11.0
    for (kx, ky) in keys:
        cp = prism(rot_sq(kx, ky, 8.25, deg), 13.0, 22.0)
        if ivol(cp, shelf) > 0.5:
            capbad += 1
say(f"CHECK keycap envelopes x north-shelf: {capbad} intrusions")

# ---------------------------------------------------------- reservations
sw1 = cyl(-15.5, 64.50, 6.0, 8.95, 10.85)
say(f"RESERVE SW1 disc r6.0 material in shell = {ivol(sw1, parts['shell-central']):.1f}"
    f" mm3 (full = {math.pi * 36 * 1.9:.0f}; plain field, no hole/boss)")
for nm, (lx, ly) in INP["led_centres"].items():
    pr = cyl(lx, ly, 3.0, 8.95, 10.85)
    say(f"RESERVE LED {nm} ({lx:+.0f},{ly:.0f}) disc r3.0 material = "
        f"{ivol(pr, parts['shell-central']):.1f} mm3 (full = {math.pi * 9 * 1.9:.0f})")

json.dump(out, open(f"{ASM}/verify-results.json", "w"), indent=1)
print("written", f"{ASM}/verify-results.json")
