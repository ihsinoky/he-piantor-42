#!/usr/bin/env python3
"""Generic join session: connect all in-window components of ONE net
(optionally only the components containing the listed pad labels).
Retry-with-blocking on xcheck grazes.
Usage: session_join.py <in> <out> <net> <x0,y0,x1,y1> [padlabels]"""
import os, sys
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
SRC, OUT, NET = sys.argv[1], sys.argv[2], sys.argv[3]
WIN = tuple(float(v) for v in sys.argv[4].split(','))
LABELS = set(sys.argv[5].split(',')) if len(sys.argv) > 5 else None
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

comps = components(NET, float(os.environ.get("IFACE_W", "0.20")))
groups = [m for (m, pads) in comps if LABELS is None or any(p in LABELS for p in pads)
          or (LABELS and 'NOPAD' in LABELS and not pads)]
print(f"{NET}: {len(comps)} components, {len(groups)} selected: {[p for (m, p) in comps]}", flush=True)
if len(groups) < 2:
    print("nothing to join"); sys.exit(0)
blocked = {}
xc = XCheck(b)
import re as _re
for attempt in range(9):
    r = XRouter(world, NET, float(os.environ.get("IFACE_W", "0.20")), region_floor_fn, via_penalty=1.2, layer_blocked=blocked)
    res = route_groups(r, groups)
    if res is None:
        print("ROUTE FAILED"); p.SaveBoard(OUT + '.partial', b); sys.exit(1)
    segments, vias = res
    spec = [(LAYN[L], x1, y1, x2, y2, float(os.environ.get("IFACE_W", "0.20"))) for (L, x1, y1, x2, y2) in segments]
    viol = xc.check(NET, spec, vias, margin=float(os.environ.get("IFACE_XMARGIN", "0.001")))
    if os.environ.get("IFACE_CAPTURE") and attempt == 0:
        commit(world, segments, vias, NET, float(os.environ.get("IFACE_W", "0.20")), update_world=True)
        print(f"CAPTURED {len(segments)} segs {len(vias)} vias with {len(viol)} viol", flush=True)
        break
    if not viol:
        commit(world, segments, vias, NET, float(os.environ.get("IFACE_W", "0.20")), update_world=True)
        print(f"routed {len(segments)} segs {len(vias)} vias (attempt {attempt})", flush=True)
        break
    newblock = 0
    for v in viol:
        cand = str(v.get('cand', ''))
        m = _re.match(r"via@\((\d+\.\d+),(\d+\.\d+)\)", cand)
        pts = []
        if m: pts = [(float(m.group(1)), float(m.group(2)), float(os.environ.get('IFACE_VBLK', '0.40')))]
        else:
            m2 = _re.match(r"seg\((\d+\.\d+),(\d+\.\d+)\)->\((\d+\.\d+),(\d+\.\d+)\)", cand)
            if m2: pts = [((float(m2.group(1)) + float(m2.group(3))) / 2, (float(m2.group(2)) + float(m2.group(4))) / 2, float(os.environ.get('IFACE_SBLK', '0.35')))]
        for (bx, by, br) in pts:
            for li in range(3):
                mm = blocked.setdefault(li, np.zeros((world.ny, world.nx), dtype=bool))
                for (j, i) in disc_cells(world, bx, by, br):
                    if not mm[j, i]: newblock += 1
                    mm[j, i] = True
    print(f"attempt {attempt}: {len(viol)} viol, blocked {newblock}", flush=True)
    for v in viol[:6]: print("    V:", v, flush=True)
    if newblock == 0:
        for v in viol[:10]: print("   ", v)
        sys.exit(1)
else:
    print("still failing"); sys.exit(1)

zf = p.ZONE_FILLER(b); zf.Fill(b.Zones())
p.SaveBoard(OUT, b)
print("saved", OUT)
