#!/usr/bin/env python3
"""HALL_3V3 L-branch session: route ONLY the tree group (contains U3.6) to
the JINT_L.14 pad group; the already-connected JINT_R.14 branch stays in the
world as same-net copper. Retry-with-blocking loop on xcheck grazes.
Usage: session_hall.py <in> <out>"""
import os, sys, time
import numpy as np
import pcbnew as p
from gridworld import World, LAYERS
import router as _router
from router import route_groups, commit, shape_cells, disc_cells
from xroute import region_floor_fn, XRouter
from xcheck import XCheck

MM = 1e6
CU = [p.F_Cu, p.In1_Cu, p.In2_Cu, p.B_Cu]
LAYN = {0: 'F', 4: 'In1', 6: 'In2', 2: 'B'}
SRC, OUT = sys.argv[1], sys.argv[2]
WIN = (66.0, 74.0, 98.0, 112.0)
_router.MARGIN = float(os.environ.get("IFACE_MARGIN", "0.004"))

b = p.LoadBoard(SRC)
world = World(b, *WIN, cell=0.025)
print(f"world {world.nx}x{world.ny}", flush=True)

def components(net, width):
    items = []
    for fp in b.GetFootprints():
        for pad in fp.Pads():
            if str(pad.GetNetname()) == net:
                items.append(([(lay, pad.GetEffectiveShape(lay)) for lay in CU if pad.IsOnLayer(lay)],
                              f"{fp.GetReference()}.{pad.GetNumber()}"))
    for t in b.GetTracks():
        if str(t.GetNetname()) != net: continue
        if t.Type() == p.PCB_VIA_T:
            items.append(([(lay, t.GetEffectiveShape(lay)) for lay in CU], None))
        else:
            items.append(([(t.GetLayer(), t.GetEffectiveShape(t.GetLayer()))], None))
    par = list(range(len(items)))
    def find(x):
        while par[x] != x: par[x] = par[par[x]]; x = par[x]
        return x
    def touch(sa, sb):
        for (la, sha) in sa:
            for (lb, shb) in sb:
                if la == lb and sha.Collide(shb, 0): return True
        return False
    for i in range(len(items)):
        for j in range(i + 1, len(items)):
            if find(i) != find(j) and touch(items[i][0], items[j][0]): par[find(i)] = find(j)
    comps = {}
    for i, (s, lbl) in enumerate(items):
        c = comps.setdefault(find(i), {'shapes': [], 'pads': []})
        c['shapes'].extend(s)
        if lbl: c['pads'].append(lbl)
    out = []
    for c in comps.values():
        mask = np.zeros((3, world.ny, world.nx), dtype=bool)
        for (lay, sh) in c['shapes']:
            if lay not in LAYERS: continue
            bb = sh.BBox()
            if (bb.GetRight() / MM < WIN[0] or bb.GetLeft() / MM > WIN[2]
                    or bb.GetBottom() / MM < WIN[1] or bb.GetTop() / MM > WIN[3]): continue
            li = LAYERS.index(lay)
            for (j, i) in shape_cells(world, sh, width / 2): mask[li, j, i] = True
        if mask.any(): out.append((mask, c['pads']))
    return out

comps = components('HALL_3V3', 0.20)
tree = next(m for m, pads in comps if 'U3.6' in pads)
padg = next(m for m, pads in comps if 'JINT_L.14' in pads)
print("groups selected", flush=True)
blocked = {}
xc = XCheck(b)
import re as _re
for attempt in range(9):
    r = XRouter(world, 'HALL_3V3', 0.20, region_floor_fn, via_penalty=1.2, layer_blocked=blocked)
    res = route_groups(r, [tree, padg])
    if res is None:
        print("ROUTE FAILED"); sys.exit(1)
    segments, vias = res
    spec = [(LAYN[L], x1, y1, x2, y2, 0.20) for (L, x1, y1, x2, y2) in segments]
    viol = xc.check('HALL_3V3', spec, vias, margin=0.001)
    if not viol:
        commit(world, segments, vias, 'HALL_3V3', 0.20, update_world=True)
        print(f"routed {len(segments)} segs {len(vias)} vias (attempt {attempt})", flush=True)
        break
    newblock = 0
    for v in viol:
        cand = str(v.get('cand', ''))
        m = _re.match(r"via\((\d+\.\d+),(\d+\.\d+)\)", cand) or _re.match(r"via@\((\d+\.\d+),(\d+\.\d+)\)", cand)
        pts = []
        if m: pts = [(float(m.group(1)), float(m.group(2)), 0.40)]
        else:
            m2 = _re.match(r"seg\((\d+\.\d+),(\d+\.\d+)\)->\((\d+\.\d+),(\d+\.\d+)\)", cand)
            if m2: pts = [((float(m2.group(1)) + float(m2.group(3))) / 2, (float(m2.group(2)) + float(m2.group(4))) / 2, 0.35)]
        for (bx, by, br) in pts:
            for li in range(3):
                mm = blocked.setdefault(li, np.zeros((world.ny, world.nx), dtype=bool))
                for (j, i) in disc_cells(world, bx, by, br):
                    if not mm[j, i]: newblock += 1
                    mm[j, i] = True
    print(f"attempt {attempt}: {len(viol)} viol, blocked {newblock}", flush=True)
    if newblock == 0:
        for v in viol[:10]: print("   ", v)
        sys.exit(1)
else:
    print("still failing"); sys.exit(1)

zf = p.ZONE_FILLER(b); zf.Fill(b.Zones())
p.SaveBoard(OUT, b)
print("saved", OUT)
