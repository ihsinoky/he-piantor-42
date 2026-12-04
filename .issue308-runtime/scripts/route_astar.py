#!/usr/bin/env python3
"""Grid A* router for bounded rework on dense KiCad boards.
Model notes:
 - Zone fills are FLUID (they re-flow at refill): never obstacles, never
   routing targets. Zone nets are connected by refill + DRC check after.
 - Obstacles = pads, existing tracks, vias (all inflated by
   clearance + halfwidths), rule areas (no_tracks / no_vias), outline
   (eroded by edge margin).
 - Connectivity/targets come from a geometric union-find over each net's
   copper (pads + tracks + vias), so kept stubs count as connected.
Usage: route_astar.py <board.kicad_pcb> <spec.json>
spec: {"nets": ["H_A0_RAW", ...] or {"NET": width, ...},
       "layers": ["F.Cu", "B.Cu"], "grid": 0.1, "clearance": 0.1,
       "via_dia": 0.6, "via_drill": 0.3, "via_cost": 30.0,
       "default_width": 0.1, "edge_margin": 0.25}
Writes the board in place (adds tracks/vias only)."""
import sys, os, json, math, heapq, hashlib
import numpy as np
import pcbnew

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "pylib"))
from shapely.geometry import Polygon, Point, LineString
from shapely.ops import unary_union

MM = 1e6
def mm(v): return v / MM

board_path, spec_path = sys.argv[1], sys.argv[2]
spec = json.load(open(spec_path))
GRID = spec.get("grid", 0.1)
CLR = spec.get("clearance", 0.1)
VIA_D = spec.get("via_dia", 0.6)
VIA_DR = spec.get("via_drill", 0.3)
VIA_COST = spec.get("via_cost", 30.0)
EDGE_M = spec.get("edge_margin", 0.25)
LAYER_NAMES = spec.get("layers", ["F.Cu", "B.Cu"])
LAYERS = [getattr(pcbnew, n.replace(".", "_")) if hasattr(pcbnew, n.replace(".", "_")) else None
          for n in LAYER_NAMES]
CLR_EFF = CLR + 0.05   # grid-quantisation safety margin on obstacle inflation
LAYER_IDS = {}
for n in LAYER_NAMES:
    LAYER_IDS[n] = {"F.Cu": pcbnew.F_Cu, "B.Cu": pcbnew.B_Cu,
                    "In1.Cu": pcbnew.In1_Cu, "In2.Cu": pcbnew.In2_Cu}[n]
LAYERS = [LAYER_IDS[n] for n in LAYER_NAMES]
NL = len(LAYERS)

net_widths = {}
if isinstance(spec["nets"], dict):
    net_widths = dict(spec["nets"])
    NETS = list(spec["nets"].keys())
else:
    NETS = list(spec["nets"])
DEF_W = spec.get("default_width", 0.1)
def width_of(net): return net_widths.get(net, DEF_W)

b = pcbnew.LoadBoard(board_path)
pro_path = board_path.replace(".kicad_pcb", ".kicad_pro")
pro_before = hashlib.sha256(open(pro_path, "rb").read()).hexdigest() if os.path.exists(pro_path) else None

# ---------------- collect geometry ----------------
# outline
edge_segs = []
for dr in b.GetDrawings():
    if dr.GetLayer() == pcbnew.Edge_Cuts:
        t = dr.GetShape()
        if t == pcbnew.SHAPE_T_SEGMENT:
            edge_segs.append(((mm(dr.GetStart().x), mm(dr.GetStart().y)),
                              (mm(dr.GetEnd().x), mm(dr.GetEnd().y))))
        elif t == pcbnew.SHAPE_T_ARC:
            c = dr.GetCenter(); m = dr.GetArcMid(); s = dr.GetStart(); e = dr.GetEnd()
            edge_segs.append(((mm(s.x), mm(s.y)), (mm(m.x), mm(m.y))))
            edge_segs.append(((mm(m.x), mm(m.y)), (mm(e.x), mm(e.y))))
def chain(segs):
    from collections import defaultdict
    adj = defaultdict(list)
    for a, bb in segs:
        adj[(round(a[0], 4), round(a[1], 4))].append(bb)
        adj[(round(bb[0], 4), round(bb[1], 4))].append(a)
    start = segs[0][0]
    pts = [start]; prev, cur = None, start
    for _ in range(len(segs) + 2):
        cands = [p for p in adj[(round(cur[0], 4), round(cur[1], 4))]
                 if prev is None or (round(p[0], 4), round(p[1], 4)) != (round(prev[0], 4), round(prev[1], 4))]
        if not cands: break
        nb = cands[0]
        if (round(nb[0], 4), round(nb[1], 4)) == (round(start[0], 4), round(start[1], 4)): break
        pts.append(nb); prev, cur = cur, nb
    return pts
outline = Polygon(chain(edge_segs))
assert outline.is_valid and outline.area > 100, f"outline problem: {outline.area}"

# rule areas
rule_track, rule_via = [], []   # (polygon, layerset)
for z in b.Zones():
    if z.GetIsRuleArea():
        ls = set(z.GetLayerSet().Seq())
        o = z.Outline()
        for i in range(o.OutlineCount()):
            ch = o.Outline(i)
            pts = [(mm(ch.CPoint(j).x), mm(ch.CPoint(j).y)) for j in range(ch.PointCount())]
            if len(pts) >= 3:
                pg = Polygon(pts)
                if z.GetDoNotAllowTracks(): rule_track.append((pg, ls))
                if z.GetDoNotAllowVias(): rule_via.append((pg, ls))

# pads
pads = []  # dict: net, layers(set of layer idx), bbox (x0,y0,x1,y1), centre
for f in b.GetFootprints():
    for p in f.Pads():
        ls = set()
        pl = p.GetLayerSet()
        for li, lid in enumerate(LAYERS):
            if pl.Contains(lid): ls.add(li)
        if not ls: continue
        bb = p.GetBoundingBox()
        pads.append({"net": str(p.GetNetname()), "layers": ls,
                     "bbox": (mm(bb.GetLeft()), mm(bb.GetTop()), mm(bb.GetRight()), mm(bb.GetBottom())),
                     "c": (mm(p.GetPosition().x), mm(p.GetPosition().y)),
                     "ref": f"{f.GetReference()}.{p.GetNumber()}"})
# tracks & vias
tracks = []  # (a, b, halfw, layer_idx, net)
vias = []    # (pos, radius, net)
for t in b.GetTracks():
    net = str(t.GetNetname())
    if isinstance(t, pcbnew.PCB_VIA):
        vias.append(((mm(t.GetPosition().x), mm(t.GetPosition().y)), mm(t.GetWidth(pcbnew.F_Cu)) / 2, net))
    else:
        lid = t.GetLayer()
        if lid in LAYERS:
            tracks.append(((mm(t.GetStart().x), mm(t.GetStart().y)),
                           (mm(t.GetEnd().x), mm(t.GetEnd().y)),
                           mm(t.GetWidth()) / 2, LAYERS.index(lid), net))

# ---------------- grid ----------------
if spec.get("window"):
    wx0, wy0, wx1, wy1 = spec["window"]
    ox, oy = wx0, wy0
    W = int(math.ceil((wx1 - wx0) / GRID))
    H = int(math.ceil((wy1 - wy0) / GRID))
else:
    ox, oy = outline.bounds[0] - 1.0, outline.bounds[1] - 1.0
    W = int(math.ceil((outline.bounds[2] - outline.bounds[0] + 2.0) / GRID))
    H = int(math.ceil((outline.bounds[3] - outline.bounds[1] + 2.0) / GRID))
print(f"grid {W}x{H} @ {GRID} mm, {NL} layers; outline area {outline.area:.0f}")
def cell_xy(cx, cy): return (ox + (cx + 0.5) * GRID, oy + (cy + 0.5) * GRID)
def cell_of(x, y): return (int((x - ox) / GRID), int((y - oy) / GRID))

def raster_capsule(mask, a, bb, r):
    x0 = max(0, int((min(a[0], bb[0]) - r - ox) / GRID) - 1); x1 = min(W - 1, int((max(a[0], bb[0]) + r - ox) / GRID) + 1)
    y0 = max(0, int((min(a[1], bb[1]) - r - oy) / GRID) - 1); y1 = min(H - 1, int((max(a[1], bb[1]) + r - oy) / GRID) + 1)
    if x1 < x0 or y1 < y0: return
    xs = ox + (np.arange(x0, x1 + 1) + 0.5) * GRID
    ys = oy + (np.arange(y0, y1 + 1) + 0.5) * GRID
    X, Y = np.meshgrid(xs, ys)
    vx, vy = bb[0] - a[0], bb[1] - a[1]
    L2 = vx * vx + vy * vy
    if L2 == 0: d = np.hypot(X - a[0], Y - a[1])
    else:
        t = np.clip(((X - a[0]) * vx + (Y - a[1]) * vy) / L2, 0, 1)
        d = np.hypot(X - (a[0] + t * vx), Y - (a[1] + t * vy))
    mask[y0:y1 + 1, x0:x1 + 1] |= d <= r

def raster_rect(mask, bbox, r):
    # exact: mark cells whose CENTRE lies in the rect expanded by r
    x0 = max(0, int((bbox[0] - r - ox) / GRID) - 1); x1 = min(W - 1, int((bbox[2] + r - ox) / GRID) + 1)
    y0 = max(0, int((bbox[1] - r - oy) / GRID) - 1); y1 = min(H - 1, int((bbox[3] + r - oy) / GRID) + 1)
    if x1 < x0 or y1 < y0: return
    xs = ox + (np.arange(x0, x1 + 1) + 0.5) * GRID
    ys = oy + (np.arange(y0, y1 + 1) + 0.5) * GRID
    X, Y = np.meshgrid(xs, ys)
    mask[y0:y1 + 1, x0:x1 + 1] |= (X >= bbox[0] - r) & (X <= bbox[2] + r) & \
                                  (Y >= bbox[1] - r) & (Y <= bbox[3] + r)

def raster_poly(mask, pg, r):
    buf = pg.buffer(r)
    x0 = max(0, int((buf.bounds[0] - ox) / GRID) - 1); x1 = min(W - 1, int((buf.bounds[2] - ox) / GRID) + 1)
    y0 = max(0, int((buf.bounds[1] - oy) / GRID) - 1); y1 = min(H - 1, int((buf.bounds[3] - oy) / GRID) + 1)
    if x1 < x0 or y1 < y0: return
    xs = ox + (np.arange(x0, x1 + 1) + 0.5) * GRID
    ys = oy + (np.arange(y0, y1 + 1) + 0.5) * GRID
    X, Y = np.meshgrid(xs, ys)
    from shapely import contains_xy
    mask[y0:y1 + 1, x0:x1 + 1] |= contains_xy(buf, X, Y)

# base blocked masks per layer (everything except the net being routed is
# re-added per net: build "all copper" once per layer with per-item inflation
# depending on routed width — inflation = item_half + CLR + new_half; since
# new_half <= 0.15 for our widths, precompute at max and rebuild per width
# class if needed. Here: two width classes (<=0.1 and 0.3) handled by
# parameter.)
def build_masks(new_half, exclude_net=None):
    blocked = [np.zeros((H, W), dtype=bool) for _ in range(NL)]
    via_blocked = np.zeros((H, W), dtype=bool)
    # outline erosion
    inner = outline.buffer(-(EDGE_M + new_half))
    inside_mask = np.zeros((H, W), dtype=bool)
    raster_poly(inside_mask, inner, 0.0)
    for li in range(NL):
        blocked[li] |= ~inside_mask
    # rule areas
    for pg, ls in rule_track:
        for li, lid in enumerate(LAYERS):
            if lid in ls: raster_poly(blocked[li], pg, new_half)
    for pg, ls in rule_via:
        if any(lid in ls for lid in LAYERS): raster_poly(via_blocked, pg, VIA_D / 2)
    # pads
    for p in pads:
        if p["net"] == exclude_net: continue
        for li in p["layers"]:
            raster_rect(blocked[li], p["bbox"], CLR_EFF + new_half)
        raster_rect(via_blocked, p["bbox"], VIA_D / 2 + CLR_EFF)
    # tracks
    for a, bb, hw, li, net in tracks:
        if net == exclude_net: continue
        raster_capsule(blocked[li], a, bb, hw + CLR_EFF + new_half)
        raster_capsule(via_blocked, a, bb, hw + CLR_EFF + VIA_D / 2)
    # vias
    for pos, r, net in vias:
        if net == exclude_net: continue
        for li in range(NL):
            raster_capsule(blocked[li], pos, pos, r + CLR_EFF + new_half)
        raster_capsule(via_blocked, pos, pos, r + CLR_EFF + VIA_D / 2)
    # via vs outline: via centre must keep via radius + edge margin inside
    inner_v = outline.buffer(-(EDGE_M + VIA_D / 2))
    inside_v = np.zeros((H, W), dtype=bool)
    raster_poly(inside_v, inner_v, 0.0)
    via_blocked |= ~inside_v
    return blocked, via_blocked

# free-mask for a net: unblock its own copper (pads, tracks, vias of the net).
# NOTE: via_blocked is NEVER cleared — a new via may not sit on/near any pad
# or via, including the net's own (the smoke run shorted a via onto the
# neighbouring MUX pin through a cleared window).
def unblock_net(blocked, via_blocked, net, new_half):
    bl = [m.copy() for m in blocked]
    vb = via_blocked.copy()
    for p in pads:
        if p["net"] == net:
            for li in p["layers"]:
                # clear a window around the pad so paths can land on it
                raster_rect_clear(bl[li], p["bbox"], CLR_EFF + new_half + 0.02)
    for a, bb, hw, li, n2 in tracks:
        if n2 == net:
            raster_capsule_clear(bl[li], a, bb, hw + CLR_EFF + new_half + 0.02)
    for pos, r, n2 in vias:
        if n2 == net:
            for li in range(NL):
                raster_capsule_clear(bl[li], pos, pos, r + CLR_EFF + new_half + 0.02)
    return bl, vb

def raster_rect_clear(mask, bbox, r):
    x0 = max(0, int((bbox[0] - r - ox) / GRID) - 1); x1 = min(W - 1, int((bbox[2] + r - ox) / GRID) + 1)
    y0 = max(0, int((bbox[1] - r - oy) / GRID) - 1); y1 = min(H - 1, int((bbox[3] + r - oy) / GRID) + 1)
    if x1 >= x0 and y1 >= y0: mask[y0:y1 + 1, x0:x1 + 1] = False

def raster_capsule_clear(mask, a, bb, r):
    tmp = np.zeros_like(mask)
    raster_capsule(tmp, a, bb, r)
    mask &= ~tmp

# ---------------- per-net clusters (union-find over copper items) ----------
def net_clusters(net):
    items = []  # (kind, layers, geom-key)
    for p in pads:
        if p["net"] == net:
            items.append(("pad", p["layers"], p))
    for ti, (a, bb, hw, li, n2) in enumerate(tracks):
        if n2 == net: items.append(("trk", {li}, (a, bb, hw)))
    for pos, r, n2 in vias:
        if n2 == net: items.append(("via", set(range(NL)), (pos, r)))
    parent = list(range(len(items)))
    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]; i = parent[i]
        return i
    def geom(it):
        kind, _, g = it
        if kind == "pad":
            x0, y0, x1, y1 = g["bbox"]
            return Polygon([(x0, y0), (x1, y0), (x1, y1), (x0, y1)])
        if kind == "trk":
            a, bb, hw = g
            return LineString([a, bb]).buffer(hw, cap_style=1)
        pos, r = g
        return Point(pos).buffer(r)
    geoms = [geom(it) for it in items]
    for i in range(len(items)):
        for j in range(i + 1, len(items)):
            if items[i][1] & items[j][1] and geoms[i].buffer(0.002).intersects(geoms[j]):
                pi, pj = find(i), find(j)
                if pi != pj: parent[pi] = pj
    clusters = {}
    for i, it in enumerate(items):
        clusters.setdefault(find(i), []).append(it)
    return list(clusters.values()), items

def cluster_mask(cluster_items, expand):
    masks = [np.zeros((H, W), dtype=bool) for _ in range(NL)]
    for kind, layers, g in cluster_items:
        for li in layers:
            if kind == "pad":
                raster_rect(masks[li], g["bbox"], expand)
            elif kind == "trk":
                a, bb, hw = g
                raster_capsule(masks[li], a, bb, hw + expand)
            else:
                pos, r = g
                raster_capsule(masks[li], pos, pos, r + expand)
    return masks

# ---------------- A* (array-based, no direction state) ----------------
DIRS = [(1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1), (0, -1), (1, -1)]
def astar(start_masks, goal_masks, blocked, via_blocked):
    from scipy.ndimage import distance_transform_edt, binary_erosion
    hcost = [distance_transform_edt(~goal_masks[li]) * GRID for li in range(NL)]
    goal = goal_masks
    g = np.full((NL, H, W), np.inf, dtype=np.float64)
    came = np.full((NL, H, W), -1, dtype=np.int32)  # flattened predecessor id, -2 = start
    import heapq as hq
    openh = []
    HW = H * W
    def sid(li, y, x): return li * HW + y * W + x
    for li in range(NL):
        # boundary cells of the start mask only (interior starts are useless)
        m = start_masks[li]
        if not m.any(): continue
        bnd = m & ~binary_erosion(m, border_value=0)
        ys, xs = np.nonzero(bnd)
        for x, y in zip(xs.tolist(), ys.tolist()):
            if g[li, y, x] > 0:
                g[li, y, x] = 0.0
                came[li, y, x] = -2
                hq.heappush(openh, (float(hcost[li][y, x]), 0.0, sid(li, y, x)))
    best = None
    SQ2 = 1.41421356
    while openh:
        f, gc, s = hq.heappop(openh)
        li, rem = divmod(s, HW)
        y, x = divmod(rem, W)
        if gc > g[li, y, x]: continue
        if goal[li][y, x]:
            best = s; break
        bl = blocked[li]
        for dx, dy in DIRS:
            nx, ny = x + dx, y + dy
            if not (0 <= nx < W and 0 <= ny < H): continue
            if bl[ny, nx]: continue
            if dx and dy and (bl[y, nx] or bl[ny, x]): continue
            ng = gc + GRID * (SQ2 if dx and dy else 1.0)
            if ng < g[li, ny, nx]:
                g[li, ny, nx] = ng
                came[li, ny, nx] = s
                hq.heappush(openh, (ng + float(hcost[li][ny, nx]), ng, sid(li, ny, nx)))
        if NL > 1 and not via_blocked[y, x]:
            for li2 in range(NL):
                if li2 == li or blocked[li2][y, x]: continue
                ng = gc + VIA_COST * GRID
                if ng < g[li2, y, x]:
                    g[li2, y, x] = ng
                    came[li2, y, x] = s
                    hq.heappush(openh, (ng + float(hcost[li2][y, x]), ng, sid(li2, y, x)))
    if best is None: return None
    path = []
    s = best
    while s != -2:
        li, rem = divmod(s, HW)
        y, x = divmod(rem, W)
        path.append((x, y, li))
        s = int(came[li, y, x])
    path.reverse()
    return path

# ---------------- path -> segments (runs + smoothing + vias) ----------------
def path_to_segments(net, path):
    """Returns (segments, vias): segments = (a, b, layer_idx), vias = (x, y).
    The returned geometry is EXACTLY what gets emitted and registered as
    obstacle copper for later nets."""
    w = width_of(net)
    runs = []
    vias = []
    cur = [path[0]]
    for cell in path[1:]:
        if cell[2] != cur[-1][2]:
            runs.append(cur)
            vias.append(cell_xy(cell[0], cell[1]))
            cur = [cell]
        else:
            cur.append(cell)
    runs.append(cur)
    mask_by_layer = blocked_by_net[net]
    segs = []
    for run in runs:
        if len(run) < 2: continue
        li = run[0][2]
        pts = [cell_xy(x, y) for (x, y, _) in run]
        if not spec.get("smooth", True):
            simp = pts
        else:
            mask = mask_by_layer[li]
            def seg_clear(p, q):
                n = max(2, int(math.hypot(q[0] - p[0], q[1] - p[1]) / (GRID / 4)) + 1)
                for i in range(n + 1):
                    x = p[0] + (q[0] - p[0]) * i / n
                    y = p[1] + (q[1] - p[1]) * i / n
                    cx, cy = cell_of(x, y)
                    if not (0 <= cx < W and 0 <= cy < H) or mask[cy, cx]:
                        return False
                return True
            simp = [pts[0]]
            i = 0
            while i < len(pts) - 1:
                j = len(pts) - 1
                while j > i + 1 and not seg_clear(pts[i], pts[j]):
                    j -= 1
                simp.append(pts[j])
                i = j
        for i in range(1, len(simp)):
            segs.append((simp[i - 1], simp[i], li))
    return segs, vias

def emit_net(net, routed):
    ni = netinfo(net)
    w = width_of(net)
    for segs, vias in routed:
        for (ax, ay), (bx, by), li in segs:
            t = pcbnew.PCB_TRACK(b)
            t.SetStart(pcbnew.VECTOR2I(int(round(ax * MM)), int(round(ay * MM))))
            t.SetEnd(pcbnew.VECTOR2I(int(round(bx * MM)), int(round(by * MM))))
            t.SetWidth(int(round(w * MM)))
            t.SetLayer(LAYERS[li])
            t.SetNet(ni)
            b.Add(t); added[0] += 1
        for vx, vy in vias:
            via = pcbnew.PCB_VIA(b)
            via.SetPosition(pcbnew.VECTOR2I(int(round(vx * MM)), int(round(vy * MM))))
            via.SetWidth(int(round(VIA_D * MM)))
            via.SetDrill(int(round(VIA_DR * MM)))
            via.SetNet(ni)
            b.Add(via); added[1] += 1

def netinfo(name):
    return b.GetNetInfo().GetNetItem(name)

added = [0, 0]

# ---------------- routing loop ----------------
results = {}
blocked_by_net = {}
for net in NETS:
    w = width_of(net); hw = w / 2
    blocked, via_blocked = build_masks(hw, exclude_net=net)
    blocked_by_net[net] = blocked
    clusters, _ = net_clusters(net)
    if len(clusters) <= 1:
        results[net] = "already-connected"
        print(f"{net}: already connected (1 cluster)", flush=True)
        continue
    clusters.sort(key=len, reverse=True)
    tree = clusters[0]
    rest = clusters[1:]
    routed = []
    failed = 0
    for ci, cl in enumerate(rest):
        sm = cluster_mask(tree, 0.0)
        gm = cluster_mask(cl, spec.get("goal_expand", -0.01))  # default: land INSIDE target copper
        path = astar(sm, gm, blocked, via_blocked)
        if path is None or len(path) < 2:
            failed += 1
            print(f"{net}: cluster {ci + 1} UNREACHABLE", flush=True)
            continue
        segs, vias_p = path_to_segments(net, path)
        routed.append((segs, vias_p))
        # register the EMITTED geometry as tree copper + obstacles
        pseudo = [("trk", {li}, (a, bb, hw)) for (a, bb, li) in segs]
        pseudo += [("via", set(range(NL)), (vp, VIA_D / 2)) for vp in vias_p]
        tree = tree + pseudo
        for (a, bb, li) in segs:
            tracks.append((a, bb, hw, li, net))
        for vp in vias_p:
            vias.append((vp, VIA_D / 2, net))
    results[net] = f"clusters {len(clusters)} -> failed {failed}"
    print(f"{net}: {results[net]}, paths {len(routed)}", flush=True)
    emit_net(net, routed)
    pcbnew.SaveBoard(board_path, b)
    print(f"{net}: emitted + saved (cumulative {added[0]} tracks, {added[1]} vias)", flush=True)

if pro_before:
    after = hashlib.sha256(open(pro_path, "rb").read()).hexdigest()
    print("kicad_pro changed:", after != pro_before)
print(f"DONE: added {added[0]} tracks, {added[1]} vias total")
print(json.dumps(results, indent=1))
