#!/usr/bin/env python3
"""Search via pockets near U1.17: grid over (74.5..80.5, 122.5..127.5);
a pocket is legal if the 0.3 drill clears all foreign copper/drills by
>= 0.25 and the 0.6 disc clears foreign copper by >= 0.05 (FIELD)."""
import pcbnew as p

MM = 1e6
CU = [p.F_Cu, p.In1_Cu, p.In2_Cu, p.B_Cu]
b = p.LoadBoard("work-en0p.kicad_pcb")

items = []  # (net, layer, shape)
for fp in b.GetFootprints():
    for pad in fp.Pads():
        net = str(pad.GetNetname())
        for lay in CU:
            if pad.IsOnLayer(lay):
                items.append((net, lay, pad.GetEffectiveShape(lay)))
for t in b.GetTracks():
    net = str(t.GetNetname())
    if t.Type() == p.PCB_VIA_T:
        for lay in CU:
            items.append((net, lay, t.GetEffectiveShape(lay)))
    else:
        items.append((net, t.GetLayer(), t.GetEffectiveShape(t.GetLayer())))
drills = []
for t in b.GetTracks():
    if t.Type() == p.PCB_VIA_T:
        pos = t.GetPosition()
        drills.append((str(t.GetNetname()), pos.x / MM, pos.y / MM, t.GetDrill() / MM))
for fp in b.GetFootprints():
    for pad in fp.Pads():
        if pad.GetDrillSize().x > 0:
            pos = pad.GetPosition()
            drills.append((str(pad.GetNetname()), pos.x / MM, pos.y / MM, pad.GetDrillSize().x / MM))

def dist_to(shape, x, y, cap, probe_r=0.15):
    pt = p.SHAPE_CIRCLE(p.VECTOR2I(int(x * MM), int(y * MM)), int(probe_r * MM))
    if not shape.Collide(pt, int(cap * MM)):
        return cap
    lo, hi = 0, int(cap * MM)
    if shape.Collide(pt, 0):
        return 0.0
    while hi - lo > 500:
        mid = (lo + hi) // 2
        if shape.Collide(pt, mid): lo = mid
        else: hi = mid
    return lo / MM

best = []
import numpy as np
for x in np.arange(74.6, 80.4, 0.1):
    for y in np.arange(122.6, 127.4, 0.1):
        # hole-to-copper: drill disc (r0.15) edge to foreign copper >= 0.25
        ok = True
        mind = 9e9
        for (net, lay, sh) in items:
            if net == 'MUX_EN0': continue
            bb = sh.BBox()
            if bb.GetRight() / MM < x - 0.75 or bb.GetLeft() / MM > x + 0.75 or bb.GetBottom() / MM < y - 0.75 or bb.GetTop() / MM > y + 0.75:
                continue
            d = dist_to(sh, x, y, 0.75)
            mind = min(mind, d)
            if d < 0.25: ok = False; break
        if not ok: continue
        for (net, dx, dy, dr) in drills:
            if net == 'MUX_EN0': continue
            dd = ((x - dx) ** 2 + (y - dy) ** 2) ** 0.5 - dr / 2 - 0.15
            if dd < 0.25: ok = False; break
        if ok:
            best.append((round(mind, 3), round(float(x), 2), round(float(y), 2)))
best.sort(reverse=True)
print("legal via pockets (centre-to-copper min dist, x, y):", best[:15])
print(len(best), "pockets")
