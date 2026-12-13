#!/usr/bin/env python3
"""Path-guided gap stitching. The OLD board was fully connected; its
route for the net is a guide. Find the old route's segment chain from
the net's main cluster to the island cluster; the segments missing in
the CURRENT board form gaps; close each gap with the local exact A*
(sig_stitch.attempt) between the gap's endpoints, windowed on the gap.
Usage: guide_stitch.py <current.kicad_pcb> <old.kicad_pcb> <NET> [--apply]"""
import sys, os, math
import pcbnew
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__))))
# sig_stitch runs its main flow at import; exec only its defs (up to UNION=)
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "sig_stitch.py")).read().split("UNION =")[0]
cur_path, old_path, NET = sys.argv[1], sys.argv[2], sys.argv[3]
APPLY = "--apply" in sys.argv
g = {"__name__": "ss", "__file__": os.path.join(os.path.dirname(os.path.abspath(__file__)), "sig_stitch.py")}
sys.argv = ["ss", cur_path, NET] + (["--apply"] if APPLY else [])
exec(src, g)
from shapely.geometry import Point
from shapely.ops import nearest_points
MM = 1e6
def mm(v): return v / MM

g["board_path"] = cur_path
g["NET"] = NET
b = g["load"](); fills = g["zone_fills"](b)
items = g["net_items"](b, fills, NET)
cls = g["cluster"](items)
print(f"{NET}: {len(cls)} clusters")
if len(cls) <= 1: print("already connected"); sys.exit(0)
obs = g["obstacles"](b, fills, NET)

# old route segments: (a, b, layer) tracks; vias as (p, p, 'VIA')
oldb = pcbnew.LoadBoard(old_path)
segs = []
for t in oldb.GetTracks():
    if str(t.GetNetname()) != NET: continue
    if isinstance(t, pcbnew.PCB_VIA):
        p = (round(mm(t.GetPosition().x), 2), round(mm(t.GetPosition().y), 2))
        segs.append((p, p, "VIA"))
    else:
        a = (round(mm(t.GetStart().x), 2), round(mm(t.GetStart().y), 2))
        bb = (round(mm(t.GetEnd().x), 2), round(mm(t.GetEnd().y), 2))
        segs.append((a, bb, t.GetLayer()))

def seg_present(seg):
    a, bb, layer = seg
    mid = Point((a[0] + bb[0]) / 2, (a[1] + bb[1]) / 2)
    # present if midpoint lies on current copper of the net (any cluster)
    allc = None
    for _, geom, _ in cls:
        if geom.distance(mid) < 0.06: return True
    return False

# graph over old segments: adjacency via shared endpoints (0.15 tolerance) or via points
def endpoints(seg): return [seg[0]] if seg[0] == seg[1] else [seg[0], seg[1]]
def adjacent(s1, s2):
    for p in endpoints(s1):
        for q in endpoints(s2):
            if math.hypot(p[0] - q[0], p[1] - q[1]) < 0.15: return True
    return False

# assign each old segment to a current cluster (touches its geometry)
from shapely.geometry import LineString
def seg_cluster(seg):
    a, bb, _ = seg
    ls = LineString([a, bb])
    for ci, (_, geom, _) in enumerate(cls):
        if geom.distance(ls) < 0.06: return ci
    return None

seg_ci = [seg_cluster(s) for s in segs]
main_ci = 0
# BFS from segments of main cluster to segments of each other cluster
import collections
adj = collections.defaultdict(list)
for i in range(len(segs)):
    for j in range(i + 1, len(segs)):
        if adjacent(segs[i], segs[j]):
            adj[i].append(j); adj[j].append(i)

def find_path(target_ci):
    start = [i for i, c in enumerate(seg_ci) if c == main_ci]
    goal = {i for i, c in enumerate(seg_ci) if c == target_ci}
    if not start or not goal: return None
    prev = {s: None for s in start}
    dq = collections.deque(start)
    hit = None
    while dq:
        u = dq.popleft()
        if u in goal: hit = u; break
        for v in adj[u]:
            if v not in prev: prev[v] = u; dq.append(v)
    if hit is None: return None
    path = []
    u = hit
    while u is not None: path.append(u); u = prev[u]
    return path[::-1]

for target_ci in range(1, len(cls)):
    if not cls[target_ci][0]:
        print(f"cluster{target_ci}: padless fragment — skipped (merges physically when crossed)")
        continue
    path = find_path(target_ci)
    if path is None:
        print(f"cluster{target_ci}: no old-route path found"); continue
    # gaps = maximal runs of missing segments along the path
    gaps = []
    run = []
    for i in path:
        if seg_present(segs[i]):
            if run: gaps.append(run); run = []
        else:
            run.append(i)
    if run: gaps.append(run)
    print(f"cluster{target_ci} ({cls[target_ci][0][0][0]}): old path {len(path)} segs, {len(gaps)} gaps")
    for gap in gaps:
        # gap endpoints: entry point = first missing seg's start (near present copper),
        # target = the cluster copper at the far end of the gap
        first = segs[gap[0]]
        entry = Point(first[0])
        # choose start point: nearest point of main-cluster copper to entry
        start_pt = nearest_points(entry, cls[main_ci][1])[1]
        layer = first[2] if first[2] != "VIA" else pcbnew.B_Cu
        fake_pad = (f"gap@{NET}", (start_pt.x, start_pt.y), {layer})
        ok = g["attempt"](fake_pad, cls[target_ci][2], obs)
        print("  gap", len(gap), "segs:", "STITCHED" if ok else "FAILED")
        if ok and APPLY:
            b = g["load"](); fills = g["zone_fills"](b); items = g["net_items"](b, fills, NET)
            cls = g["cluster"](items); obs = g["obstacles"](b, fills, NET)
            if len(cls) <= 1: print(f"{NET}: now connected"); break
