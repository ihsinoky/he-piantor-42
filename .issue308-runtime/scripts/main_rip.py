#!/usr/bin/env python3
"""Main redesign stage 1b: rip-up (separate process — see wing_edit.py note).
Full rip: link nets + LED nets + HALL_3V3. GND: near-field rip only
(midpoint within 14 mm of old/new J2/J3 centres, or outside new outline).
Usage: main_rip.py <wmain.kicad_pcb>"""
import sys, os, json, math, hashlib
import pcbnew

MM = 1e6
def mm(v): return v / MM

board_path = sys.argv[1]
RT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
study = json.load(open(os.path.join(RT, "study_polygons.json")))
poly = [tuple(p) for p in study["main_board"]]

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
pro_before = hashlib.sha256(open(pro_path, "rb").read()).hexdigest()

FULL_RIP = {"MUX_OUT_A", "MUX_OUT_B", "MUX_OUT_C", "MUX_A0", "MUX_A1", "MUX_A2",
            "MUX_EN0", "MUX_EN1", "HALL_3V3", "LED_DRV", "LED_A",
            "LED_DRV_L", "LED_A_L", "LED_DRV_R", "LED_A_R"}
CENTRES = [(75.7452, 111.8239), (124.2548, 111.8239),   # old J2 / J3
           (83.71, 86.19), (113.98, 86.64)]              # new J2 / J3

def near_connector(x, y):
    return any(math.hypot(x - cx, y - cy) <= 14.0 for cx, cy in CENTRES)

ripped = {}
for t in list(b.GetTracks()):
    net = str(t.GetNetname())
    if isinstance(t, pcbnew.PCB_VIA):
        x, y = mm(t.GetPosition().x), mm(t.GetPosition().y)
        rip = net in FULL_RIP or (net == "GND" and (near_connector(x, y) or not inside_poly(x, y)))
    else:
        ax, ay = mm(t.GetStart().x), mm(t.GetStart().y)
        bx, by = mm(t.GetEnd().x), mm(t.GetEnd().y)
        mx, my = (ax + bx) / 2, (ay + by) / 2
        rip = net in FULL_RIP or (net == "GND" and (near_connector(mx, my)
                                                    or not inside_poly(ax, ay) or not inside_poly(bx, by)))
    if rip:
        ripped[net] = ripped.get(net, 0) + 1
        b.Remove(t)
print("ripped:", dict(sorted(ripped.items())))
pcbnew.SaveBoard(board_path, b)
after = hashlib.sha256(open(pro_path, "rb").read()).hexdigest()
print("kicad_pro changed:", after != pro_before)
print("saved", board_path)
