#!/usr/bin/env python3
"""GND stitch session v2: connect each isolated GND component in the window
to the main GND component ONE AT A TIME (2-group routes only — route_groups
on many groups is too heavy). Per-stitch xcheck before commit.
Usage: session_gnd2.py <in> <out> <R|L>"""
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
SRC, OUT, SIDE = sys.argv[1], sys.argv[2], sys.argv[3]
if SIDE == 'R':
    WIN = (106.0, 76.0, 128.0, 124.0)
else:
    WIN = (70.0, 76.0, 92.0, 106.0)
_router.MARGIN = float(os.environ.get("IFACE_MARGIN", "0.004"))
VP = float(os.environ.get('IFACE_VP', '1.2'))

b = p.LoadBoard(SRC)
world = World(b, *WIN, cell=0.025)
print(f"world {world.nx}x{world.ny}", flush=True)

blocked = {}
if SIDE == 'R':
    for fp in b.GetFootprints():
        if str(fp.GetReference()) == 'JPAD':
            for pad in fp.Pads():
                if str(pad.GetNumber()) == 'MP':
                    pos = pad.GetPosition(); sz = pad.GetSize()
                    r = max(sz.x, sz.y) / MM / 2 + 0.55
                    for li in range(3):
                        m = blocked.setdefault(li, np.zeros((world.ny, world.nx), dtype=bool))
                        for (j, i) in disc_cells(world, pos.x / MM, pos.y / MM, r):
                            m[j, i] = True

def components(net, width):
    """Return list of (mask, [pad labels]) for the net's components in WIN."""
    seeds = []  # (shapes, label or None)
    for fp in b.GetFootprints():
        for pad in fp.Pads():
            if str(pad.GetNetname()) == net:
                seeds.append(([(lay, pad.GetEffectiveShape(lay)) for lay in CU if pad.IsOnLayer(lay)],
                              f"{fp.GetReference()}.{pad.GetNumber()}"))
    tshapes = []
    for t in b.GetTracks():
        if str(t.GetNetname()) != net: continue
        if t.Type() == p.PCB_VIA_T:
            tshapes.append([(lay, t.GetEffectiveShape(lay)) for lay in CU])
        else:
            tshapes.append([(t.GetLayer(), t.GetEffectiveShape(t.GetLayer()))])
    items = [(s, lbl) for (s, lbl) in seeds] + [(s, None) for s in tshapes]
    par = list(range(len(items)))
    def find(x):
        while par[x] != x:
            par[x] = par[par[x]]; x = par[x]
        return x
    def touch(sa, sb):
        for (la, sha) in sa:
            for (lb, shb) in sb:
                if la == lb and sha.Collide(shb, 0):
                    return True
        return False
    for i in range(len(items)):
        for j in range(i + 1, len(items)):
            if find(i) != find(j) and touch(items[i][0], items[j][0]):
                par[find(i)] = find(j)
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
                    or bb.GetBottom() / MM < WIN[1] or bb.GetTop() / MM > WIN[3]):
                continue
            li = LAYERS.index(lay)
            for (j, i) in shape_cells(world, sh, width / 2):
                mask[li, j, i] = True
        if mask.any():
            out.append((mask, c['pads']))
    return out

WIDTH = 0.20
xc = XCheck(b)
comps = components('GND', WIDTH)
main_i = max(range(len(comps)), key=lambda i: len(comps[i][1]))
main_mask = comps[main_i][0]
WANT = None
if len(sys.argv) > 4:
    WANT = set(sys.argv[4].split(','))
targets = [(m, pads) for i, (m, pads) in enumerate(comps) if i != main_i and pads
           and (WANT is None or any(p in WANT for p in pads))]
targets.sort(key=lambda t: int(t[0].sum()))
print(f"GND components in window: {len(comps)}, targets: {[(p, int(m.sum())) for m, p in targets]}", flush=True)
import re as _re
for (mask, pads) in targets:
    t0 = time.time()
    done = False
    for attempt in range(7):
        r = XRouter(world, 'GND', WIDTH, region_floor_fn, via_penalty=VP, layer_blocked=blocked)
        res = route_groups(r, [main_mask, mask])
        if res is None:
            print(f"GND stitch {pads}: ROUTE FAILED — aborting")
            p.SaveBoard(OUT + '.partial', b); sys.exit(1)
        segments, vias = res
        spec = [(LAYN[L], x1, y1, x2, y2, WIDTH) for (L, x1, y1, x2, y2) in segments]
        viol = xc.check('GND', spec, vias, margin=0.001)
        if not viol:
            done = True
            break
        newblock = 0
        for v in viol:
            m = _re.match(r"via@\((\d+\.\d+),(\d+\.\d+)\)", str(v.get('cand', '')))
            if m:
                vx, vy = float(m.group(1)), float(m.group(2))
                for li in range(3):
                    mm = blocked.setdefault(li, np.zeros((world.ny, world.nx), dtype=bool))
                    for (j, i) in disc_cells(world, vx, vy, 0.35):
                        if not mm[j, i]: newblock += 1
                        mm[j, i] = True
        print(f"GND stitch {pads}: attempt {attempt} xcheck {len(viol)} viol, blocked {newblock} new cells", flush=True)
        if newblock == 0:
            break
    if not done:
        print(f"GND stitch {pads}: XCHECK still failing — aborting")
        for v in viol[:8]: print("   ", v)
        p.SaveBoard(OUT + '.partial', b); sys.exit(1)
    commit(world, segments, vias, 'GND', WIDTH, update_world=True)
    xc = XCheck(b)
    main_mask = main_mask | mask
    # also grow main_mask with the just-committed copper mask
    print(f"GND stitch {pads}: {len(segments)} segs {len(vias)} vias ({time.time()-t0:.0f}s)", flush=True)

zf = p.ZONE_FILLER(b)
zf.Fill(b.Zones())
p.SaveBoard(OUT, b)
print("saved", OUT)
