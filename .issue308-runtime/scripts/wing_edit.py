#!/usr/bin/env python3
"""Wing redesign stage 1: placements + new outline + rip-up.
Usage: wing_edit.py <board.kicad_pcb> <outline.json key: wing_r_board|wing_l_board> <side R|L>
Outline JSON: .issue308-runtime/study_polygons.json (board-frame polygons).
Mirror rule for L: board geometry = mirror of R about x=200 (verified on baseline)."""
import sys, json, math, hashlib, os
import pcbnew

MM = 1e6
def V(x, y): return pcbnew.VECTOR2I(int(round(x * MM)), int(round(y * MM)))
def mm(v): return v / MM

board_path, poly_key, side = sys.argv[1], sys.argv[2], sys.argv[3]
RT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
polys = json.load(open(os.path.join(RT, "study_polygons.json")))
poly = [tuple(p) for p in polys[poly_key]]

def mx(x):  # mirror about x=200 for L
    return 200.0 - x if side == "L" else x

b = pcbnew.LoadBoard(board_path)
pro_path = board_path.replace(".kicad_pcb", ".kicad_pro")
pro_before = hashlib.sha256(open(pro_path, "rb").read()).hexdigest() if os.path.exists(pro_path) else None

def fp(ref):
    f = b.FindFootprintByReference(ref)
    assert f is not None, ref
    return f

# ---------------- placements ----------------
# J_WING -> west edge (40.80, 88.00), rot -90 (R) / +90 (L, mirrored), flipped kept
j = fp("J_WING")
j.SetPosition(V(mx(40.80), 88.00))
j.SetOrientationDegrees(-90.0 if side == "R" else 90.0)
pads = sorted(j.Pads(), key=lambda p: str(p.GetNumber()))
cen = (sum(mm(p.GetPosition().x) for p in j.Pads()) / len(pads),
       sum(mm(p.GetPosition().y) for p in j.Pads()) / len(pads))
print(f"J_WING pad centroid: ({cen[0]:.2f},{cen[1]:.2f})  pad1 at "
      f"({mm(j.Pads()[0].GetPosition().x):.2f},{mm(j.Pads()[0].GetPosition().y):.2f})")
for p in j.Pads():
    print("   J_WING pad", str(p.GetNumber()), f"({mm(p.GetPosition().x):.2f},{mm(p.GetPosition().y):.2f})")

# MUX chips along west edge x=49: A y=73, B y=88, C y=103; caps x=55.5 same y
for ref, y in (("U_MUX_A", 73.0), ("U_MUX_B", 88.0), ("U_MUX_C", 103.0)):
    f = fp(ref); f.SetPosition(V(mx(49.0), y)); f.SetOrientationDegrees(-90.0 if side == "R" else 90.0)
    xs = [mm(p.GetPosition().x) for p in f.Pads()]; ys = [mm(p.GetPosition().y) for p in f.Pads()]
    p1 = [p for p in f.Pads() if str(p.GetNumber()) == "1"][0]
    print(f"{ref} -> ({mx(49.0)},{y}) pad bbox x {min(xs):.2f}..{max(xs):.2f} y {min(ys):.2f}..{max(ys):.2f} "
          f"pin1 at ({mm(p1.GetPosition().x):.2f},{mm(p1.GetPosition().y):.2f})")
for ref, y in (("C_MUX_A", 73.0), ("C_MUX_B", 88.0), ("C_MUX_C", 103.0)):
    f = fp(ref); f.SetPosition(V(mx(55.5), y)); f.SetOrientationDegrees(90.0)

# H1 -> (44,104) for R; for L the mirrored hole is H3 -> (156,104)
if side == "R":
    fp("H1").SetPosition(V(44.0, 104.0))
else:
    fp("H3").SetPosition(V(mx(44.0), 104.0))

# ---------------- test points: auto-place in the west strip ----------------
def seg_pt_dist(px, py, ax, ay, bx, by):
    vx, vy = bx - ax, by - ay
    L2 = vx * vx + vy * vy
    t = 0.0 if L2 == 0 else max(0.0, min(1.0, ((px - ax) * vx + (py - ay) * vy) / L2))
    return math.hypot(px - (ax + t * vx), py - (ay + t * vy))

def inside_poly(px, py, erosion=0.0):
    # ray casting + optional erosion via min edge distance
    inside = False
    n = len(poly)
    for i in range(n):
        x1, y1 = poly[i]; x2, y2 = poly[(i + 1) % n]
        if (y1 > py) != (y2 > py):
            xin = x1 + (py - y1) * (x2 - x1) / (y2 - y1)
            if px < xin: inside = not inside
    if not inside: return False
    if erosion > 0:
        d = min(seg_pt_dist(px, py, *poly[i], *poly[(i + 1) % n]) for i in range(n))
        return d >= erosion
    return True

# obstacles: B-side pads (post-move) + all drilled holes
obstacles = []  # (x, y, radius)
for f in b.GetFootprints():
    for p in f.Pads():
        px, py = mm(p.GetPosition().x), mm(p.GetPosition().y)
        drill = mm(p.GetDrillSize().x)
        layers = p.GetLayerSet()
        on_b = layers.Contains(pcbnew.B_Cu)
        if drill > 0:
            obstacles.append((px, py, drill / 2 + 0.95))
        elif on_b:
            obstacles.append((px, py, max(mm(p.GetSize().x), mm(p.GetSize().y)) / 2 + 0.5))
# body rects to avoid (post-move): J_WING housing, MUX chips, caps, H1 hole disc
rects = []
def rect(cx, cy, hx, hy): rects.append((cx - hx, cy - hy, cx + hx, cy + hy))
rect(mx(40.80), 88.0, 3.6, 6.4)                       # J_WING housing + margin
for y in (73.0, 88.0, 103.0):
    rect(mx(49.0), y, 4.3, 4.3)                      # MUX chip + margin
    rect(mx(55.5), y, 2.6, 2.6)                      # MUX cap + margin
rect(mx(44.0), 104.0, 2.8, 2.8)                      # moved hole + margin

tp_refs = sorted([str(f.GetReference()) for f in b.GetFootprints() if str(f.GetReference()).startswith("TP")])
placed = []
for ref in tp_refs:
    f = fp(ref)
    spot = None
    gx = 42.0
    while gx <= 62.01 and spot is None:
        gy = 54.0
        while gy <= 121.01:
            x, y = (mx(gx) if side == "L" else gx), gy
            if inside_poly(x, y, erosion=1.1) and \
               all(math.hypot(x - ox, y - oy) >= r + 0.62 for ox, oy, r in obstacles) and \
               all(not (x0 <= x <= x1 and y0 <= y <= y1) for x0, y0, x1, y1 in rects) and \
               all(math.hypot(x - qx, y - qy) >= 2.6 for qx, qy in placed):
                spot = (x, y); break
            gy += 0.5
        gx += 0.5
    assert spot is not None, f"no spot for {ref}"
    f.SetPosition(V(*spot))
    placed.append(spot)
    obstacles.append((spot[0], spot[1], 0.62))
    print(f"TP {ref} -> ({spot[0]:.2f},{spot[1]:.2f})")

# ---------------- outline ----------------
edge_w = None
for dr in list(b.GetDrawings()):
    if dr.GetLayer() == pcbnew.Edge_Cuts:
        edge_w = dr.GetWidth()
        b.Remove(dr)
print("edge width reused:", edge_w)
n = len(poly)
for i in range(n):
    x1, y1 = poly[i]; x2, y2 = poly[(i + 1) % n]
    if math.hypot(x2 - x1, y2 - y1) < 1e-9: continue
    s = pcbnew.PCB_SHAPE(b)
    s.SetShape(pcbnew.SHAPE_T_SEGMENT)
    s.SetStart(V(x1, y1)); s.SetEnd(V(x2, y2))
    s.SetLayer(pcbnew.Edge_Cuts)
    if edge_w: s.SetWidth(edge_w)
    b.Add(s)

# ---- save phase A. NOTE: KiCad 9.0.9 SWIG quirk — Remove(drawing) corrupts
# in-memory Tracks() iteration and a second LoadBoard in the same process
# returns a broken wrapper, so the rip-up runs as a separate process
# (wing_rip.py). ----
pcbnew.SaveBoard(board_path, b)
print("phase A saved")
sys.exit(0)

# ---------------- rip-up (moved to wing_rip.py) ----------------
FULL_RIP = {f"H_{b_}{i}_RAW" for b_ in "ABC" for i in range(7)} | \
           {"MUX_OUT_A", "MUX_OUT_B", "MUX_OUT_C", "MUX_A0", "MUX_A1", "MUX_A2"}
ZONE_RIP = {"WING_EN", "HALL_3V3", "GND"}
WX0, WY0, WX1, WY1 = (36.0, 0.0, 100.0, 58.0) if side == "R" else (100.0, 0.0, 164.0, 58.0)

def seg_hits_rect(ax, ay, bx, by):
    # segment vs work rect (inclusive): endpoint inside or crossing
    if WX0 <= ax <= WX1 and WY0 <= ay <= WY1: return True
    if WX0 <= bx <= WX1 and WY0 <= by <= WY1: return True
    # check intersection with rect edges via sampling of segment-rect overlap (Liang-Barsky)
    dx, dy = bx - ax, by - ay
    t0, t1 = 0.0, 1.0
    for p_, q_ in ((-dx, ax - WX0), (dx, WX1 - ax), (-dy, ay - WY0), (dy, WY1 - ay)):
        if abs(p_) < 1e-12:
            if q_ < 0: return False
        else:
            t = q_ / p_
            if p_ < 0: t0 = max(t0, t)
            else: t1 = min(t1, t)
            if t0 > t1: return False
    return True

ripped = {}
for t in list(b.GetTracks()):
    net = str(t.GetNetname())
    if isinstance(t, pcbnew.PCB_VIA):
        x, y = mm(t.GetPosition().x), mm(t.GetPosition().y)
        ax = ay = bx = by = None
        hit = (WX0 <= x <= WX1 and WY0 <= y <= WY1) or not inside_poly(x, y)
        full = net in FULL_RIP
        zone = net in ZONE_RIP and hit
    else:
        ax, ay = mm(t.GetStart().x), mm(t.GetStart().y)
        bx, by = mm(t.GetEnd().x), mm(t.GetEnd().y)
        full = net in FULL_RIP
        zone = net in ZONE_RIP and (seg_hits_rect(ax, ay, bx, by)
                                    or not inside_poly(ax, ay) or not inside_poly(bx, by))
    if full or zone:
        ripped[net] = ripped.get(net, 0) + 1
        b.Remove(t)
print("ripped:", dict(sorted(ripped.items())))

pcbnew.SaveBoard(board_path, b)
if pro_before:
    after = hashlib.sha256(open(pro_path, "rb").read()).hexdigest()
    print("kicad_pro changed:", after != pro_before)
print("saved", board_path)
