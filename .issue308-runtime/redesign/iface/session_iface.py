#!/usr/bin/env python3
"""Interface pad-field session (NE or NW): rip the interface nets' copper
inside the pad-field strip rect, then re-route every interface net to its
JINT pad (priority order, corridor reservation, per-net xcheck before
commit). Aborts without saving on any failure.
Usage: session_iface.py <in> <out> <R|L>"""
import os, sys, time
import numpy as np
import pcbnew as p
from stage_common import compute_terminals, apply_rip
from gridworld import World, LAYERS
import router as _router
from router import Router, route_groups, commit, shape_cells
from xroute import region_floor_fn, XRouter
from xcheck import XCheck

MM = 1e6
CU = [p.F_Cu, p.In1_Cu, p.In2_Cu, p.B_Cu]
LAYN = {0: 'F', 4: 'In1', 6: 'In2', 2: 'B'}
SRC, OUT, SIDE = sys.argv[1], sys.argv[2], sys.argv[3]
if SIDE == 'R':
    RECT = (110.0, 78.0, 126.0, 104.0)
    WIN = (102.0, 74.0, 134.0, 112.0)
    EN = 'MUX_EN1'
else:
    RECT = (72.0, 78.0, 90.0, 104.0)
    WIN = (66.0, 74.0, 98.0, 112.0)
    EN = 'MUX_EN0'
RIPNETS = {'MUX_OUT_A', 'MUX_OUT_B', 'MUX_OUT_C', 'MUX_A0', 'MUX_A1', 'MUX_A2', EN, 'HALL_3V3', 'GND'}
_router.MARGIN = float(os.environ.get("IFACE_MARGIN", "0.004"))

b = p.LoadBoard(SRC)
terminals, removals, modifications, additions, via_removals = compute_terminals(b, RIPNETS, RECT)
print(f"rip: {len(removals)} tracks, {len(via_removals)} vias, {len(modifications)} mods, "
      f"{len(additions)} additions, {len(terminals)} terminals", flush=True)
apply_rip(b, terminals, removals, modifications, additions, via_removals)

t0 = time.time()
world = World(b, *WIN, cell=0.025)
print(f"world {world.nx}x{world.ny} built {time.time()-t0:.0f}s", flush=True)

# Extra blocked discs: JPAD mechanical (MP) pads — keep router copper/vias
# >= ~0.21 exact from them (the grid model grazed one at 0.2003).
from router import disc_cells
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
    print("blocked discs around JPAD MP pads:", len(blocked), "layers", flush=True)
    # forced-slot via graze at (111.800,85.075) vs JINT_R.13 (0.1507 vs FAN 0.15+margin)
    for li in range(3):
        m = blocked.setdefault(li, np.zeros((world.ny, world.nx), dtype=bool))
        for (j, i) in disc_cells(world, 111.800, 85.075, 0.45):
            m[j, i] = True
for spec in os.environ.get('EXTRA_BLOCK', '').split(';'):
    if not spec: continue
    bx, by, br = (float(v) for v in spec.split(','))
    for li in range(3):
        m = blocked.setdefault(li, np.zeros((world.ny, world.nx), dtype=bool))
        for (j, i) in disc_cells(world, bx, by, br):
            m[j, i] = True

def build_groups(net, width):
    seeds = []
    for fp in b.GetFootprints():
        for pad in fp.Pads():
            if str(pad.GetNetname()) == net:
                seeds.append([(lay, pad.GetEffectiveShape(lay)) for lay in CU if pad.IsOnLayer(lay)])
    tracks = [t for t in b.GetTracks() if str(t.GetNetname()) == net]
    tshapes = []
    for t in tracks:
        if t.Type() == p.PCB_VIA_T:
            tshapes.append([(lay, t.GetEffectiveShape(lay)) for lay in CU])
        else:
            tshapes.append([(t.GetLayer(), t.GetEffectiveShape(t.GetLayer()))])
    par = list(range(len(tshapes)))
    def find(x):
        while par[x] != x:
            par[x] = par[par[x]]
            x = par[x]
        return x
    def shapes_touch(sa, sb):
        for (la, sha) in sa:
            for (lb, shb) in sb:
                if la == lb and sha.Collide(shb, 0):
                    return True
        return False
    for i in range(len(tshapes)):
        for j in range(i + 1, len(tshapes)):
            if find(i) != find(j) and shapes_touch(tshapes[i], tshapes[j]):
                par[find(i)] = find(j)
    comps = {}
    for i, ts in enumerate(tshapes):
        comps.setdefault(find(i), []).extend(ts)
    seeds.extend(comps.values())
    merged = []
    for s in seeds:
        placed = False
        for m in merged:
            if shapes_touch(s, m):
                m.extend(s)
                placed = True
                break
        if not placed:
            merged.append(list(s))
    groups = []
    for s in merged:
        mask = np.zeros((3, world.ny, world.nx), dtype=bool)
        for (lay, sh) in s:
            if lay not in LAYERS:
                continue
            bb = sh.BBox()
            if (bb.GetRight() / MM < WIN[0] or bb.GetLeft() / MM > WIN[2]
                    or bb.GetBottom() / MM < WIN[1] or bb.GetTop() / MM > WIN[3]):
                continue
            li = LAYERS.index(lay)
            for (j, i) in shape_cells(world, sh, width / 2):
                mask[li, j, i] = True
        if mask.any():
            groups.append(mask)
    groups.sort(key=lambda m: -int(m.sum()))
    return groups

PLAN = [('MUX_OUT_C', 0.20), ('MUX_OUT_B', 0.20), ('MUX_OUT_A', 0.20),
        (EN, 0.20), ('MUX_A2', 0.20), ('MUX_A1', 0.20), ('MUX_A0', 0.20),
        ('HALL_3V3', 0.20)]
xc = XCheck(b)
for (net, width) in PLAN:
    t0 = time.time()
    groups = build_groups(net, width)
    print(f"{net}: {len(groups)} groups (sizes {[int(g.sum()) for g in groups]})", flush=True)
    if len(groups) < 2:
        print(f"{net}: already single-group in window — skip", flush=True)
        continue
    import re as _re
    segments = vias = None
    for attempt in range(9):
        r = XRouter(world, net, width, region_floor_fn, via_penalty=1.2, layer_blocked=blocked)
        res = route_groups(r, groups)
        if res is None:
            print(f"{net}: ROUTE FAILED — aborting (no save)")
            p.SaveBoard(OUT + '.partial', b)
            sys.exit(1)
        segments, vias = res
        spec_segs = [(LAYN[L], x1, y1, x2, y2, width) for (L, x1, y1, x2, y2) in segments]
        viol = xc.check(net, spec_segs, vias, margin=0.001)
        if not viol:
            break
        newblock = 0
        for v in viol:
            cand = str(v.get('cand', ''))
            m = _re.match(r"via@\((\d+\.\d+),(\d+\.\d+)\)", cand)
            pts = []
            if m:
                pts = [(float(m.group(1)), float(m.group(2)), 0.40)]
            else:
                m2 = _re.match(r"seg\((\d+\.\d+),(\d+\.\d+)\)->\((\d+\.\d+),(\d+\.\d+)\)", cand)
                if m2:
                    pts = [((float(m2.group(1)) + float(m2.group(3))) / 2, (float(m2.group(2)) + float(m2.group(4))) / 2, 0.35)]
            for (bx, by, br) in pts:
                for li in range(3):
                    mm = blocked.setdefault(li, np.zeros((world.ny, world.nx), dtype=bool))
                    for (j, i) in disc_cells(world, bx, by, br):
                        if not mm[j, i]: newblock += 1
                        mm[j, i] = True
        print(f"{net}: attempt {attempt} xcheck {len(viol)} viol, blocked {newblock} cells", flush=True)
        if newblock == 0:
            print(f"{net}: XCHECK {len(viol)} violations, no blockable candidate — aborting (no save)")
            for v in viol[:12]:
                print("   ", v)
            p.SaveBoard(OUT + '.partial', b)
            sys.exit(1)
    else:
        print(f"{net}: XCHECK still failing after retries — aborting (no save)")
        p.SaveBoard(OUT + '.partial', b)
        sys.exit(1)
    commit(world, segments, vias, net, width, update_world=True)
    xc = XCheck(b)
    print(f"{net}: routed {len(segments)} segs {len(vias)} vias, xcheck clean ({time.time()-t0:.0f}s)", flush=True)

zf = p.ZONE_FILLER(b)
zf.Fill(b.Zones())
p.SaveBoard(OUT, b)
print("saved", OUT)
