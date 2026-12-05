#!/usr/bin/env python3
"""SE-quadrant joint session (corridor-reserving re-fanout):
rip ADC_A / ADC_C / MUX_A2 inside R1, then re-lay in priority order
BTN -> ADC_B -> ADC_A -> ADC_C -> MUX_A2 on a 0.025 grid world with
region floors. Each net is xcheck-verified against the board BEFORE it
is committed; committed copper becomes foreign obstacle for later nets
(the corridor hold). Aborts without saving on any failure.
Usage: session_west.py <in> <out>"""
import os, sys, time
import numpy as np
import pcbnew as p
from stage_common import compute_terminals, apply_rip
from gridworld import World, LAYERS, F, IN2, B
import router as _router
from router import Router, route_groups, commit, shape_cells
from xroute import region_floor_fn, XRouter
from xcheck import XCheck

MM = 1e6
CU = [p.F_Cu, p.In1_Cu, p.In2_Cu, p.B_Cu]
LAYN = {0: 'F', 4: 'In1', 6: 'In2', 2: 'B'}
SRC, OUT = sys.argv[1], sys.argv[2]
R1 = (78.0, 121.8, 82.6, 126.0)
WIN = (76.5, 119.5, 90.0, 133.0)
RIPNETS = {'VBAT_GATE_M', 'SWDCLK', 'SYS_3V3', 'RESET_N', 'GND'}
_router.MARGIN = float(os.environ.get('IFACE_MARGIN', '0.004'))

b = p.LoadBoard(SRC)
terminals, removals, modifications, additions, via_removals = compute_terminals(b, RIPNETS, R1)
print(f"rip: {len(removals)} tracks, {len(via_removals)} vias, {len(modifications)} mods, "
      f"{len(additions)} additions, {len(terminals)} terminals", flush=True)
apply_rip(b, terminals, removals, modifications, additions, via_removals)

t0 = time.time()
world = World(b, *WIN, cell=0.025)
print(f"world {world.nx}x{world.ny} built {time.time()-t0:.0f}s", flush=True)

def build_groups(net, width):
    """Group masks from pads + track components of `net` on the current board."""
    seeds = []  # list of list[(layer, shape)]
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
    # merge seeds that touch (pad into its track component)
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
            if lay not in LAYERS: continue
            bb = sh.BBox()
            if (bb.GetRight() / MM < WIN[0] or bb.GetLeft() / MM > WIN[2]
                    or bb.GetBottom() / MM < WIN[1] or bb.GetTop() / MM > WIN[3]):
                continue
            li = LAYERS.index(lay)
            for (j, i) in shape_cells(world, sh, width / 2):
                mask[li, j, i] = True
        if mask.any():
            groups.append(mask)
    # pads first (root), then larger groups
    groups.sort(key=lambda m: -int(m.sum()))
    return groups

PLAN = [('SWDIO', 0.10), ('SWDCLK', 0.10), ('SYS_3V3', 0.05), ('RESET_N', 0.05), ('VBAT_GATE_M', 0.05), ('GND', 0.10)]
from router import disc_cells
blocked = {}
xc = XCheck(b)
# SWDIO dive via pre-placement (refanout dive point), verified post-rip
_viol = xc.check('SWDIO', [], [(82.5, 125.7)], margin=0.001)
print("SWDIO dive via (82.5,125.7):", _viol[:2] if _viol else "clean", flush=True)
if _viol:
    print("dive via not clean — aborting (no save)"); sys.exit(1)
_v = p.PCB_VIA(b)
_v.SetPosition(p.VECTOR2I(int(82.5*MM), int(125.7*MM)))
_v.SetWidth(int(0.6*MM)); _v.SetDrill(int(0.3*MM))
_v.SetLayerPair(p.F_Cu, p.B_Cu); _v.SetNet(b.FindNet('SWDIO'))
b.Add(_v)
xc = XCheck(b)
for (net, width) in PLAN:
    t0 = time.time()
    groups = build_groups(net, width)
    print(f"{net}: {len(groups)} groups (sizes {[int(g.sum()) for g in groups]})", flush=True)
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
        viol = xc.check(net, spec_segs, vias, margin=float(os.environ.get('IFACE_XMARGIN', '0.001')))
        if not viol:
            break
        newblock = 0
        for v in viol:
            cand = str(v.get('cand', ''))
            m = _re.match(r"via@\((\d+\.\d+),(\d+\.\d+)\)", cand)
            pts = []
            if m:
                pts = [(float(m.group(1)), float(m.group(2)), float(os.environ.get('IFACE_VBLK', '0.40')))]
            else:
                m2 = _re.match(r"seg\((\d+\.\d+),(\d+\.\d+)\)->\((\d+\.\d+),(\d+\.\d+)\)", cand)
                if m2:
                    pts = [((float(m2.group(1)) + float(m2.group(3))) / 2, (float(m2.group(2)) + float(m2.group(4))) / 2, float(os.environ.get('IFACE_SBLK', '0.35')))]
            for (bx, by, br) in pts:
                for li in range(3):
                    mm = blocked.setdefault(li, np.zeros((world.ny, world.nx), dtype=bool))
                    for (j, i) in disc_cells(world, bx, by, br):
                        if not mm[j, i]: newblock += 1
                        mm[j, i] = True
        print(f"{net}: attempt {attempt} xcheck {len(viol)} viol, blocked {newblock} cells", flush=True)
        for v in viol[:6]: print("    V:", v, flush=True)
        if newblock == 0:
            print(f"{net}: XCHECK unblockable — aborting (no save)")
            for v in viol[:12]:
                print("   ", v)
            p.SaveBoard(OUT + '.partial', b)
            sys.exit(1)
    else:
        print(f"{net}: XCHECK still failing after retries — aborting (no save)")
        p.SaveBoard(OUT + '.partial', b)
        sys.exit(1)
    commit(world, segments, vias, net, width, update_world=True)
    xc = XCheck(b)  # refresh item list incl. committed copper
    print(f"{net}: routed {len(segments)} segs {len(vias)} vias, xcheck clean ({time.time()-t0:.0f}s)", flush=True)

zf = p.ZONE_FILLER(b)
zf.Fill(b.Zones())
p.SaveBoard(OUT, b)
print("saved", OUT)
