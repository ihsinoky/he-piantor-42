#!/usr/bin/env python3
"""Island closer for signal nets. For each island cluster of the target
net (exact geometry incl. fills, verify_conn model) that contains a pad:
  1) try cheap candidates (direct / L / via-onto-copper),
  2) else run a local grid A* (0.1 mm) around the pad with obstacles =
     other-net copper (pads as bboxes, tracks, vias, zone fills),
     moves validated by exact shapely clearance, layer switches via
     vias. Emitted path is shortcut-smoothed, re-validated exactly,
     then confirmed by stitch.py --dry before applying.
Usage: sig_stitch.py <board.kicad_pcb> <NET> [--apply]"""
import sys, os, json, math, heapq, subprocess, tempfile
import pcbnew
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "pylib"))
from shapely.geometry import Polygon, Point, LineString
from shapely.ops import unary_union, nearest_points

MM = 1e6
def mm(v): return v / MM

board_path, NET = sys.argv[1], sys.argv[2]
APPLY = "--apply" in sys.argv
RT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
STITCH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "stitch2.py")
CU = [pcbnew.F_Cu, pcbnew.In1_Cu, pcbnew.In2_Cu, pcbnew.B_Cu]
LAYNAME = {pcbnew.F_Cu: "F.Cu", pcbnew.In1_Cu: "In1.Cu", pcbnew.In2_Cu: "In2.Cu", pcbnew.B_Cu: "B.Cu"}
W = 0.1
CLR = 0.2
OUTLINE_TRK = None
OUTLINE_VIA = None
GRID = 0.05

def load():
    b = pcbnew.LoadBoard(board_path)
    f = pcbnew.ZONE_FILLER(b); f.Fill(b.Zones())
    return b

def zone_fills(b):
    fills = {}
    for z in b.Zones():
        if z.GetIsRuleArea(): continue
        net = str(z.GetNetname())
        if not net: continue
        for layer in CU:
            if not z.GetLayerSet().Contains(layer): continue
            polys = z.GetFilledPolysList(layer)
            for i in range(polys.OutlineCount()):
                ch = polys.Outline(i)
                pts = [(mm(ch.CPoint(j).x), mm(ch.CPoint(j).y)) for j in range(ch.PointCount())]
                if len(pts) >= 3:
                    fills.setdefault((net, layer), []).append(Polygon(pts))
    return fills

def pad_geom(p):
    bb = p.GetBoundingBox()
    return Polygon([(mm(bb.GetLeft()), mm(bb.GetTop())), (mm(bb.GetRight()), mm(bb.GetTop())),
                    (mm(bb.GetRight()), mm(bb.GetBottom())), (mm(bb.GetLeft()), mm(bb.GetBottom()))])

def net_items(b, fills, net):
    items = []
    for fp in b.GetFootprints():
        for p in fp.Pads():
            n = str(p.GetNetname()) if p.GetNet() else ""
            if n != net: continue
            ls = {l for l in CU if p.GetLayerSet().Contains(l)}
            items.append((pad_geom(p), ls, f"{fp.GetReference()}.{p.GetNumber()}",
                          (mm(p.GetPosition().x), mm(p.GetPosition().y)), ls))
    for t in b.GetTracks():
        if str(t.GetNetname()) != net: continue
        if isinstance(t, pcbnew.PCB_VIA):
            items.append((Point(mm(t.GetPosition().x), mm(t.GetPosition().y)).buffer(mm(t.GetWidth()) / 2), set(CU), None, None, None))
        else:
            g = LineString([(mm(t.GetStart().x), mm(t.GetStart().y)), (mm(t.GetEnd().x), mm(t.GetEnd().y))]).buffer(mm(t.GetWidth()) / 2)
            items.append((g, {t.GetLayer()}, None, None, None))
    for (n, layer), polys in fills.items():
        if n != net: continue
        for pg in polys:
            items.append((pg, {layer}, None, None, None))
    return items

def cluster(items):
    parent = list(range(len(items)))
    def find(i):
        while parent[i] != i: parent[i] = parent[parent[i]]; i = parent[i]
        return i
    for i in range(len(items)):
        for j in range(i + 1, len(items)):
            if items[i][1] & items[j][1] and items[i][0].distance(items[j][0]) < 0.002:
                pi, pj = find(i), find(j)
                if pi != pj: parent[pi] = pj
    groups = {}
    for i in range(len(items)): groups.setdefault(find(i), []).append(i)
    out = []
    for idxs in groups.values():
        pads = [(items[i][2], items[i][3], items[i][4]) for i in idxs if items[i][2]]
        by_layer = {}
        for i in idxs:
            for l in items[i][1]:
                by_layer[l] = unary_union([by_layer[l], items[i][0]]) if l in by_layer else items[i][0]
        out.append((pads, unary_union([items[i][0] for i in idxs]), by_layer))
    out.sort(key=lambda c: c[1].area, reverse=True)
    return out

def obstacles(b, fills, net):
    obs = []
    for fp in b.GetFootprints():
        for p in fp.Pads():
            n = str(p.GetNetname()) if p.GetNet() else ""
            if n == net: continue
            ls = {l for l in CU if p.GetLayerSet().Contains(l)}
            obs.append((pad_geom(p), ls))
    for t in b.GetTracks():
        if str(t.GetNetname()) == net: continue
        if isinstance(t, pcbnew.PCB_VIA):
            obs.append((Point(mm(t.GetPosition().x), mm(t.GetPosition().y)).buffer(0.3), set(CU)))
        else:
            g = LineString([(mm(t.GetStart().x), mm(t.GetStart().y)), (mm(t.GetEnd().x), mm(t.GetEnd().y))]).buffer(mm(t.GetWidth()) / 2)
            obs.append((g, {t.GetLayer()}))
    # NOTE: other nets' zone fills are NOT obstacles — KiCad refills clear
    # them around foreign copper (same model as stitch.py / route_astar
    # and the base design's practice). Fills still count as connectors
    # for their own net in net_items()/cluster().
    return obs

def seg_clear(a, bb, layer, obs, w=W):
    g = LineString([a, bb]).buffer(w / 2)
    return all(g.distance(g2) >= CLR - 1e-9 or layer not in ls for g2, ls in obs)

def via_clear(v, obs):
    p = Point(v)
    return all(p.distance(g2) >= 0.5 - 1e-9 for g2, ls in obs)

def repair(pts, layer, obs):
    """Insert nudged waypoints until every segment is exactly clear.
    Returns repaired point list or None."""
    pts = list(pts)
    for _ in range(80):
        bad = None
        for i in range(len(pts) - 1):
            if not seg_clear(pts[i], pts[i + 1], layer, obs):
                bad = i; break
        if bad is None: return pts
        a, b = pts[bad], pts[bad + 1]
        seg = LineString([a, b])
        best = None
        for gg, ls in obs:
            if layer not in ls: continue
            d = seg.distance(gg)
            if d < 0.25 and (best is None or d < best[0]): best = (d, gg)
        if best is None: return None
        d, gg = best
        mid = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
        c = nearest_points(Point(mid), gg)[1]
        vx, vy = mid[0] - c.x, mid[1] - c.y
        n = math.hypot(vx, vy)
        if n < 1e-6:  # segment passes through the obstacle: push perpendicular
            vx, vy = -(b[1] - a[1]), (b[0] - a[0]); n = math.hypot(vx, vy) or 1.0
        push = (0.25 - d) + 0.03
        nm = (mid[0] + vx / n * push, mid[1] + vy / n * push)
        pts = pts[:bad + 1] + [nm] + pts[bad + 1:]
    return None

def try_plan(ops, apply):
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, dir=os.path.dirname(board_path)) as fh:
        json.dump({"ops": ops}, fh); pf = fh.name
    try:
        cmd = [sys.executable, STITCH, board_path, pf] + ([] if apply else ["--dry"])
        r = subprocess.run(cmd, capture_output=True, text=True)
        ok = r.returncode == 0 and "all ops clean" in (r.stdout + r.stderr)
        if not ok: print("  FAIL stitch2:", (r.stdout + r.stderr).strip().splitlines()[-4:])
        return ok
    finally:
        os.unlink(pf)

def ops_from_path(path_pts, layer_seq, via_pts):
    """path_pts: [(x,y)...]; via_pts are points of path_pts where layer
    switches; layer_seq[k] is the layer after k vias (len = vias+1)."""
    ops = []
    li = 0
    cur_layer = layer_seq[0]
    run = [path_pts[0]]
    via_set = [tuple(v) for v in via_pts]
    for i in range(1, len(path_pts)):
        run.append(path_pts[i])
        if tuple(path_pts[i]) in via_set:
            for j in range(len(run) - 1):
                ops.append({"net": NET, "type": "track", "layer": LAYNAME[cur_layer],
                            "a": [round(run[j][0], 3), round(run[j][1], 3)],
                            "b": [round(run[j + 1][0], 3), round(run[j + 1][1], 3)], "width": W})
            ops.append({"net": NET, "type": "via", "at": [round(path_pts[i][0], 3), round(path_pts[i][1], 3)]})
            li += 1
            cur_layer = layer_seq[li]
            run = [path_pts[i]]
    for j in range(len(run) - 1):
        ops.append({"net": NET, "type": "track", "layer": LAYNAME[cur_layer],
                    "a": [round(run[j][0], 3), round(run[j][1], 3)],
                    "b": [round(run[j + 1][0], 3), round(run[j + 1][1], 3)], "width": W})
    return ops

def local_astar(P, pad_layer, main_layers, obs, layers_avail):
    """Grid A* from pad point P to main copper. Returns (pts, via_pts, layer_seq) or None.
    Grid adapts to window span: 0.05 mm for local hops, 0.1 mm for long hauls."""
    # window: pad to nearest main copper point, expanded
    all_main = unary_union(list(main_layers.values()))
    q = nearest_points(P, all_main)[1]
    x0 = min(P.x, q.x) - 11.0; x1 = max(P.x, q.x) + 11.0
    y0 = min(P.y, q.y) - 11.0; y1 = max(P.y, q.y) + 11.0
    span = max(x1 - x0, y1 - y0)
    G = 0.05 if span <= 26.0 else 0.1
    nx = int((x1 - x0) / G) + 1; ny = int((y1 - y0) / G) + 1
    if nx * ny > 1200000: return None
    def centre(i, j): return (x0 + i * G, y0 + j * G)
    # rasterize blocked cells per layer: centre within CLR + W/2 of other copper on that layer
    blocked = {}
    for L in layers_avail:
        grid = [[False] * nx for _ in range(ny)]
        for g, ls in obs:
            if L not in ls: continue
            bx = g.bounds
            i0 = max(0, int((bx[0] - 0.16 - x0) / G)); i1 = min(nx - 1, int((bx[2] + 0.16 - x0) / G) + 1)
            j0 = max(0, int((bx[1] - 0.16 - y0) / G)); j1 = min(ny - 1, int((bx[3] + 0.16 - y0) / G) + 1)
            for j in range(j0, j1 + 1):
                for i in range(i0, i1 + 1):
                    if not grid[j][i] and Point(centre(i, j)).distance(g) < CLR + W / 2 - 1e-9:
                        grid[j][i] = True
        blocked[L] = grid
    # via-blocked: centre within 0.4 of any other copper
    vgrid = [[False] * nx for _ in range(ny)]
    for g, ls in obs:
        bx = g.bounds
        i0 = max(0, int((bx[0] - 0.51 - x0) / G)); i1 = min(nx - 1, int((bx[2] + 0.51 - x0) / G) + 1)
        j0 = max(0, int((bx[1] - 0.51 - y0) / G)); j1 = min(ny - 1, int((bx[3] + 0.51 - y0) / G) + 1)
        for j in range(j0, j1 + 1):
            for i in range(i0, i1 + 1):
                if not vgrid[j][i] and Point(centre(i, j)).distance(g) < 0.5 - 1e-9:
                    vgrid[j][i] = True
    if OUTLINE_TRK is not None:
        from shapely.prepared import prep
        pt_ok = prep(OUTLINE_TRK); pv_ok = prep(OUTLINE_VIA)
        for L in layers_avail:
            for j in range(ny):
                for i in range(nx):
                    if not blocked[L][j][i] and not pt_ok.contains(Point(centre(i, j))):
                        blocked[L][j][i] = True
        for j in range(ny):
            for i in range(nx):
                if not vgrid[j][i] and not pv_ok.contains(Point(centre(i, j))):
                    vgrid[j][i] = True
    # goal cells per layer: centre inside (or within 0.06 of) main copper on that layer
    goal = {}
    for L in layers_avail:
        if L not in main_layers: goal[L] = None; continue
        mg = main_layers[L]
        goal[L] = lambda i, j, mg=mg: Point(centre(i, j)).distance(mg) < 0.06
    si = int(round((P.x - x0) / G)); sj = int(round((P.y - y0) / G))
    start = (si, sj, pad_layer)
    for L in layers_avail: blocked[L][sj][si] = False  # pad cell is home turf
    dist = {start: 0.0}; prev = {}
    pq = [(0.0, start)]
    found = None
    while pq:
        d, cur = heapq.heappop(pq)
        if d > dist.get(cur, 1e18): continue
        ci, cj, L = cur
        if goal[L] and goal[L](ci, cj) and not (ci == si and cj == sj):
            found = cur; break
        for di in (-1, 0, 1):
            for dj in (-1, 0, 1):
                if di == 0 and dj == 0: continue
                ni, nj = ci + di, cj + dj
                if not (0 <= ni < nx and 0 <= nj < ny) or blocked[L][nj][ni]: continue
                if di != 0 and dj != 0 and (blocked[L][cj][ni] or blocked[L][nj][ci]): continue
                nd = d + math.hypot(di, dj)
                st = (ni, nj, L)
                if nd < dist.get(st, 1e18):
                    dist[st] = nd; prev[st] = cur; heapq.heappush(pq, (nd, st))
        if len(layers_avail) > 1 and cur != start and not vgrid[cj][ci]:
            L2 = layers_avail[1] if L == layers_avail[0] else layers_avail[0]
            if not blocked[L2][cj][ci]:
                st = (ci, cj, L2); nd = d + 3.0
                if nd < dist.get(st, 1e18):
                    dist[st] = nd; prev[st] = cur; heapq.heappush(pq, (nd, st))
    if not found: return None
    cells = []
    cur = found
    while cur != start:
        cells.append(cur); cur = prev[cur]
    cells.append(start); cells.reverse()
    pts = [(P.x, P.y)]
    via_pts = []
    layer_seq = [cells[0][2]]
    for k in range(1, len(cells)):
        ci, cj, L = cells[k]
        if L != cells[k - 1][2]:
            via_pts.append(pts[-1])
            layer_seq.append(L)
        else:
            pts.append(centre(ci, cj))
    # end exactly on main copper
    L = cells[-1][2]
    qend = nearest_points(Point(pts[-1]), main_layers[L])[1]
    pts.append((qend.x, qend.y))
    return pts, via_pts, layer_seq

def smooth(pts, layer_at, obs):
    """Greedy shortcut: layer_at(i) gives layer of segment starting at pts[i]."""
    out = [pts[0]]; i = 0
    while i < len(pts) - 1:
        j = len(pts) - 1
        while j > i + 1 and not seg_clear(pts[i], pts[j], layer_at(i), obs): j -= 1
        out.append(pts[j]); i = j
    return out

def attempt(pad, target_layers, obs):
    """Try to stitch one pad (label, (x,y), layers) to target copper.
    Returns True if a plan validated (and was applied when APPLY)."""
    label, (px, py), pad_layers = pad
    pad_layer = pcbnew.B_Cu if (pcbnew.B_Cu in pad_layers and pcbnew.F_Cu not in pad_layers) else pcbnew.F_Cu
    P = Point(px, py)
    layers_avail = [pad_layer] + ([pcbnew.F_Cu] if pad_layer == pcbnew.B_Cu else [pcbnew.B_Cu])
    res = local_astar(P, pad_layer, target_layers, obs, layers_avail)
    if not res: print(f"  FAIL astar {label}"); return False
    pts, via_pts, layer_seq = res
    runs = [[pts[0]]]
    via_set = [tuple(v) for v in via_pts]
    for i in range(1, len(pts)):
        runs[-1].append(pts[i])
        if tuple(pts[i]) in via_set:
            runs.append([pts[i]])
    sm_pts = [runs[0][0]]
    for ri, run in enumerate(runs):
        smr = smooth(run, lambda i, L=layer_seq[ri]: L, obs)
        smr = repair(smr, layer_seq[ri], obs)
        if smr is None: print(f"  FAIL repair {label} run{ri}"); return False
        sm_pts.extend(smr[1:])
    ops = ops_from_path(sm_pts, layer_seq, via_pts)
    li = 0
    for op in ops:
        if op["type"] == "track":
            if not seg_clear(tuple(op["a"]), tuple(op["b"]), layer_seq[li], obs): print(f"  FAIL segclear {label} {op}"); return False
        else:
            if not via_clear(tuple(op["at"]), obs): print(f"  FAIL viaclear {label} {op}"); return False
            li += 1
    if try_plan(ops, APPLY):
        print(("STITCHED " if APPLY else "WOULD-STITCH ") + f"{label} astar {len(sm_pts)} pts {len(via_pts)} vias")
        return True
    return False

UNION = "--union" in sys.argv
b = load(); fills = zone_fills(b)
items = net_items(b, fills, NET)
cls = cluster(items)
print(f"{NET}: {len(cls)} clusters")
if len(cls) <= 1: print("already connected"); sys.exit(0)
obs = obstacles(b, fills, NET)
# outline polygons eroded for track centrelines (0.55) and via centres (0.8)
def _board_outline(bb_):
    segs = []
    for dr in bb_.GetDrawings():
        if dr.GetLayer() == pcbnew.Edge_Cuts:
            if dr.GetShape() == pcbnew.SHAPE_T_SEGMENT:
                segs.append(((mm(dr.GetStart().x), mm(dr.GetStart().y)), (mm(dr.GetEnd().x), mm(dr.GetEnd().y))))
            elif dr.GetShape() == pcbnew.SHAPE_T_ARC:
                segs.append(((mm(dr.GetStart().x), mm(dr.GetStart().y)), (mm(dr.GetArcMid().x), mm(dr.GetArcMid().y))))
                segs.append(((mm(dr.GetArcMid().x), mm(dr.GetArcMid().y)), (mm(dr.GetEnd().x), mm(dr.GetEnd().y))))
    from collections import defaultdict
    adj = defaultdict(list)
    for a, bb2 in segs:
        adj[(round(a[0], 4), round(a[1], 4))].append(bb2)
        adj[(round(bb2[0], 4), round(bb2[1], 4))].append(a)
    start = segs[0][0]; pts = [start]; prev, cur = None, start
    for _ in range(len(segs) + 2):
        cands = [q for q in adj[(round(cur[0], 4), round(cur[1], 4))]
                 if prev is None or (round(q[0], 4), round(q[1], 4)) != (round(prev[0], 4), round(prev[1], 4))]
        if not cands: break
        nb = cands[0]
        if (round(nb[0], 4), round(nb[1], 4)) == (round(start[0], 4), round(start[1], 4)): break
        pts.append(nb); prev, cur = cur, nb
    from shapely.geometry import Polygon as _Poly
    return _Poly(pts)
_ol = _board_outline(b)
OUTLINE_TRK = _ol.buffer(-0.55)
OUTLINE_VIA = _ol.buffer(-0.8)

if UNION:
    for _ in range(24):
        pad_clusters = [c for c in cls if c[0]]
        if len(pad_clusters) <= 1: break
        # closest ordered pair (source has a pad, target any cluster);
        # start from the source pad nearest the target geometry
        best = None
        for i in range(len(cls)):
            if not cls[i][0]: continue
            for j in range(len(cls)):
                if i == j: continue
                d = cls[i][1].distance(cls[j][1])
                if best is None or d < best[0]: best = (d, i, j)
        _, si, ti = best
        src, tgt = cls[si], cls[ti]
        pad = min(src[0], key=lambda p: tgt[1].distance(Point(p[1])))
        ok = attempt(pad, tgt[2], obs)
        if not ok:
            print(f"NO-CANDIDATE union {pad[0]} -> cluster{ti}")
            break
        if not APPLY: break
        b = load(); fills = zone_fills(b); items = net_items(b, fills, NET)
        cls = cluster(items); obs = obstacles(b, fills, NET)
        print(f"{NET}: {len([c for c in cls if c[0]])} pad-clusters remain")
    sys.exit(0)

_, _, main_layers = cls[0]
for pads, geom, _ in cls[1:]:
    if not pads:
        print("SKIP padless island (floating fragment)"); continue
    label, (px, py), pad_layers = pads[0]
    P = Point(px, py)
    d_main = min((mg.distance(P) for mg in main_layers.values()), default=999)
    if d_main > 60.0:
        print(f"FAR {label} @({px:.2f},{py:.2f}) main copper {d_main:.1f}mm away — needs global routing")
        continue
    done = attempt(pads[0], main_layers, obs)
    if done and APPLY:
        b = load(); fills = zone_fills(b); items = net_items(b, fills, NET)
        cls2 = cluster(items)
        if len(cls2) <= 1: print(f"{NET}: now connected"); break
        _, _, main_layers = cls2[0]; obs = obstacles(b, fills, NET)
    if not done: print(f"NO-CANDIDATE {label} @({px:.2f},{py:.2f})")
