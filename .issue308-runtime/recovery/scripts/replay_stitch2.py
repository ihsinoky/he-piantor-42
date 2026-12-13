#!/usr/bin/env python3
"""Replay the OLD board's route for a net, segment by segment, into the
CURRENT board. For each old segment missing in current: try exact
placement (stitch.py); if blocked, detour that one segment with the
local exact A* (window around the segment); vias detour to the nearest
via-clear point. Board state is reloaded after every applied op set.
Usage: replay_stitch.py <current.kicad_pcb> <old.kicad_pcb> <NET> [--apply]"""
import sys, os, math, collections
import pcbnew
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__))))
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "sig_stitch2.py")).read().split("UNION =")[0]
cur_path, old_path, NET = sys.argv[1], sys.argv[2], sys.argv[3]
APPLY = "--apply" in sys.argv
g = {"__name__": "ss", "__file__": os.path.join(os.path.dirname(os.path.abspath(__file__)), "sig_stitch2.py")}
sys.argv = ["ss", cur_path, NET] + (["--apply"] if APPLY else [])
exec(src, g)
from shapely.geometry import Point, LineString
from shapely.ops import nearest_points

MM = 1e6
def mm(v): return v / MM
LAYNAME = g["LAYNAME"]

def reload():
    b = g["load"](); fills = g["zone_fills"](b)
    items = g["net_items"](b, fills, NET)
    verbatim = set()
    for t in b.GetTracks():
        if str(t.GetNetname()) != NET: continue
        if isinstance(t, pcbnew.PCB_VIA):
            verbatim.add(("VIA", (round(mm(t.GetPosition().x), 2), round(mm(t.GetPosition().y), 2))))
        else:
            a = (round(mm(t.GetStart().x), 2), round(mm(t.GetStart().y), 2))
            bb = (round(mm(t.GetEnd().x), 2), round(mm(t.GetEnd().y), 2))
            verbatim.add((t.GetLayer(), a, bb)); verbatim.add((t.GetLayer(), bb, a))
    return b, fills, items, g["cluster"](items), g["obstacles"](b, fills, NET), verbatim

b, fills, items, cls, obs, verbatim = reload()
print(f"{NET}: {len(cls)} clusters")
if len(cls) <= 1: print("already connected"); sys.exit(0)

oldb = pcbnew.LoadBoard(old_path)
segs = []  # (a, b, layer|'VIA', width)
for t in oldb.GetTracks():
    if str(t.GetNetname()) != NET: continue
    if isinstance(t, pcbnew.PCB_VIA):
        p = (round(mm(t.GetPosition().x), 2), round(mm(t.GetPosition().y), 2))
        segs.append((p, p, "VIA", 0))
    else:
        a = (round(mm(t.GetStart().x), 2), round(mm(t.GetStart().y), 2))
        bb = (round(mm(t.GetEnd().x), 2), round(mm(t.GetEnd().y), 2))
        segs.append((a, bb, t.GetLayer(), round(mm(t.GetWidth()), 2)))

def seg_present(seg, cls):
    a, bb, layer, w = seg
    if layer == "VIA":
        return ("VIA", a) in verbatim
    if (layer, a, bb) in verbatim: return True
    # present only if BOTH endpoints touch the SAME cluster (else it is
    # a needed bridge between two clusters)
    for _, geom, _ in cls:
        if geom.distance(Point(a)) < 0.06 and geom.distance(Point(bb)) < 0.06:
            return True
    return False

def seg_cluster(seg, cls):
    a, bb, _, _ = seg
    ls = LineString([a, bb])
    for ci, (_, geom, _) in enumerate(cls):
        if geom.distance(ls) < 0.06: return ci
    return None

def endpoints(seg): return [seg[0]] if seg[0] == seg[1] else [seg[0], seg[1]]
def adjacent(s1, s2):
    return any(math.hypot(p[0] - q[0], p[1] - q[1]) < 0.15 for p in endpoints(s1) for q in endpoints(s2))

seg_ci = [seg_cluster(s, cls) for s in segs]
adj = collections.defaultdict(list)
for i in range(len(segs)):
    for j in range(i + 1, len(segs)):
        if adjacent(segs[i], segs[j]): adj[i].append(j); adj[j].append(i)

def find_path(target_ci, cls):
    global seg_ci
    seg_ci = [seg_cluster(s, cls) for s in segs]
    start = [i for i, c in enumerate(seg_ci) if c == 0]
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

def try_ops(ops):
    return g["try_plan"](ops, APPLY)

def detour_track(a, bb, layer, cls_target_layers):
    """Local A* from point a (on layer) to disc around bb; returns ops or None."""
    target = {layer: Point(bb).buffer(0.3)}
    P = Point(a)
    layers_avail = [layer] + ([pcbnew.F_Cu] if layer == pcbnew.B_Cu else [pcbnew.B_Cu])
    res = g["local_astar"](P, layer, target, obs, layers_avail)
    if not res: return None
    pts, via_pts, layer_seq = res
    runs = [[pts[0]]]
    via_set = [tuple(v) for v in via_pts]
    for i in range(1, len(pts)):
        runs[-1].append(pts[i])
        if tuple(pts[i]) in via_set: runs.append([pts[i]])
    sm = [runs[0][0]]
    for ri, run in enumerate(runs):
        smr = g["smooth"](run, lambda i, L=layer_seq[ri]: L, obs)
        smr = g["repair"](smr, layer_seq[ri], obs)
        if smr is None: return None
        sm.extend(smr[1:])
    # final connector from path end to bb on the final layer
    if math.hypot(sm[-1][0] - bb[0], sm[-1][1] - bb[1]) > 0.01:
        sm.append(bb)
    ops = g["ops_from_path"](sm, layer_seq, via_pts)
    li = 0
    for op in ops:
        if op["type"] == "track":
            if not g["seg_clear"](tuple(op["a"]), tuple(op["b"]), layer_seq[li], obs): return None
        else:
            if not g["via_clear"](tuple(op["at"]), obs): return None
            li += 1
    return ops

targets = [ci for ci in range(1, len(cls)) if cls[ci][0]]
for target_ci in targets:
    path = find_path(target_ci, cls)
    if path is None:
        print(f"cluster{target_ci}: no old-route path"); continue
    print(f"cluster{target_ci} ({cls[target_ci][0][0][0]}): replaying {len(path)} old segs")
    # expand path: insert a VIA step wherever consecutive segs change layer
    expanded = []
    for k, i in enumerate(path):
        if k > 0:
            prev = segs[path[k - 1]]; cur = segs[i]
            if prev[2] != "VIA" and cur[2] != "VIA" and prev[2] != cur[2]:
                shared = [p for p in endpoints(prev) if p in endpoints(cur)]
                if shared:
                    expanded.append(("VIAAT", shared[0]))
        expanded.append(("SEG", i))
    for kind, val in expanded:
        if kind == "VIAAT":
            b, fills, items, cls, obs, verbatim = reload()
            if len(cls) <= 1: print(f"{NET}: now connected"); sys.exit(0)
            if ("VIA", val) in verbatim: continue
            ops = [{"net": NET, "type": "via", "at": list(val)}]
            if try_ops(ops):
                print(f"  via @{val}: placed (layer-change)")
            else:
                print(f"  via @{val}: FAILED layer-change via")
            continue
        i = val
        seg = segs[i]
        a, bb, layer, w = seg
        b, fills, items, cls, obs, verbatim = reload()
        if len(cls) <= 1: print(f"{NET}: now connected"); sys.exit(0)
        if seg_present(seg, cls): continue
        if layer == "VIA":
            ops = [{"net": NET, "type": "via", "at": list(a)}]
            if try_ops(ops):
                print(f"  via @{a}: placed exact"); continue
            print(f"  via @{a}: exact blocked, detour needed (manual)")
            continue
        ops = [{"net": NET, "type": "track", "layer": LAYNAME[layer], "a": list(a), "b": list(bb), "width": w or 0.1}]
        if try_ops(ops):
            print(f"  seg {a}->{bb}: placed exact"); continue
        # detour: from nearest current copper point to a, then A* a->bb... simpler: A* from a to bb with target disc
        dops = detour_track(a, bb, layer, None)
        if dops and try_ops(dops):
            print(f"  seg {a}->{bb}: placed via detour ({len(dops)} ops)")
        else:
            print(f"  seg {a}->{bb}: FAILED (exact + detour)")
    b, fills, items, cls, obs, verbatim = reload()
    print(f"{NET}: {len(cls)} clusters after replay of cluster{target_ci}")
