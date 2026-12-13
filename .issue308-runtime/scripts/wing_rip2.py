#!/usr/bin/env python3
"""Wing redesign stage 1b v2: anchor-preserving rip-up.
- MUX_OUT_A/B/C, MUX_A0/A1/A2: full rip.
- H_*_RAW: keep copper within 5 mm of the net's sensor OUT pad (U_Hxx.4)
  (local fanout stub); rip the rest.
- WING_EN: keep copper within 5 mm of any sensor pin-3 pad or TP_W_EN;
  rip the rest (tree trunks + old strip).
- WING_EN/HALL_3V3/GND zone nets: rip inside the work rect or outside the
  new outline (as v1).
Usage: wing_rip2.py <board.kicad_pcb> <poly key> <side R|L>"""
import sys, json, math, hashlib, os
import pcbnew

MM = 1e6
def mm(v): return v / MM

board_path, poly_key, side = sys.argv[1], sys.argv[2], sys.argv[3]
RT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
polys = json.load(open(os.path.join(RT, "study_polygons.json")))
poly = [tuple(p) for p in polys[poly_key]]

def seg_pt_dist(px, py, ax, ay, bx, by):
    vx, vy = bx - ax, by - ay
    L2 = vx * vx + vy * vy
    t = 0.0 if L2 == 0 else max(0.0, min(1.0, ((px - ax) * vx + (py - ay) * vy) / L2))
    return math.hypot(px - (ax + t * vx), py - (ay + t * vy))

def inside_poly(px, py):
    inside = False
    n = len(poly)
    for i in range(n):
        x1, y1 = poly[i]; x2, y2 = poly[(i + 1) % n]
        if (y1 > py) != (y2 > py):
            xin = x1 + (py - y1) * (x2 - x1) / (y2 - y1)
            if px < xin: inside = not inside
    return inside

b = pcbnew.LoadBoard(board_path)
pro_path = board_path.replace(".kicad_pcb", ".kicad_pro")
pro_before = hashlib.sha256(open(pro_path, "rb").read()).hexdigest() if os.path.exists(pro_path) else None

# anchors from the (already re-placed) board
raw_anchor = {}   # net -> (x, y) of sensor OUT pad
en_anchors = []   # sensor pin-3 pads + TP_W_EN
for f in b.GetFootprints():
    ref = str(f.GetReference())
    for p in f.Pads():
        num, net = str(p.GetNumber()), str(p.GetNetname())
        x, y = mm(p.GetPosition().x), mm(p.GetPosition().y)
        if ref.startswith("U_H") and num == "4" and net.endswith("_RAW"):
            raw_anchor[net] = (x, y)
        if net == "WING_EN" and ((ref.startswith("U_H") and num == "3") or ref == "TP_W_EN"):
            en_anchors.append((x, y))
print(f"anchors: {len(raw_anchor)} RAW, {len(en_anchors)} EN")

FULL_RIP = {"MUX_OUT_A", "MUX_OUT_B", "MUX_OUT_C", "MUX_A0", "MUX_A1", "MUX_A2"}
ZONE_RIP = {"WING_EN", "HALL_3V3", "GND"}
WX0, WY0, WX1, WY1 = (36.0, 0.0, 100.0, 58.0) if side == "R" else (100.0, 0.0, 164.0, 58.0)

def seg_hits_rect(ax, ay, bx, by):
    if WX0 <= ax <= WX1 and WY0 <= ay <= WY1: return True
    if WX0 <= bx <= WX1 and WY0 <= by <= WY1: return True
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

def near_any(x, y, pts, r=5.0):
    return any(math.hypot(x - qx, y - qy) <= r for qx, qy in pts)

ripped, kept = {}, {}
for t in list(b.GetTracks()):
    net = str(t.GetNetname())
    rip = False
    if isinstance(t, pcbnew.PCB_VIA):
        x, y = mm(t.GetPosition().x), mm(t.GetPosition().y)
        if net in FULL_RIP: rip = True
        elif net in raw_anchor: rip = not near_any(x, y, [raw_anchor[net]])
        elif net == "WING_EN":
            rip = not near_any(x, y, en_anchors)
        elif net in ZONE_RIP:
            rip = (WX0 <= x <= WX1 and WY0 <= y <= WY1) or not inside_poly(x, y)
    else:
        ax, ay = mm(t.GetStart().x), mm(t.GetStart().y)
        bx, by = mm(t.GetEnd().x), mm(t.GetEnd().y)
        if net in FULL_RIP: rip = True
        elif net in raw_anchor:
            a = raw_anchor[net]
            rip = seg_pt_dist(a[0], a[1], ax, ay, bx, by) > 5.0
        elif net == "WING_EN":
            keep = any(seg_pt_dist(qx, qy, ax, ay, bx, by) <= 5.0 for qx, qy in en_anchors)
            rip = not keep  # anchor rule dominates: keep only near-anchor copper
        elif net in ZONE_RIP:
            rip = seg_hits_rect(ax, ay, bx, by) or not inside_poly(ax, ay) or not inside_poly(bx, by)
    if rip:
        ripped[net] = ripped.get(net, 0) + 1
        b.Remove(t)
    elif net in FULL_RIP or net in raw_anchor or net in ZONE_RIP:
        kept[net] = kept.get(net, 0) + 1
print("ripped:", dict(sorted(ripped.items())))
print("kept (touched nets):", dict(sorted(kept.items())))
pcbnew.SaveBoard(board_path, b)
if pro_before:
    after = hashlib.sha256(open(pro_path, "rb").read()).hexdigest()
    print("kicad_pro changed:", after != pro_before)
print("saved", board_path)
