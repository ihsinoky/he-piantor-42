#!/usr/bin/env python3
"""Via-to-plane stitches for zone nets (GND / HALL_3V3 on the Wings).
For each island cluster of the target net (exact geometry incl. fills,
same model as verify_conn.py), propose: a via whose centre sits inside
the net's own F.Cu zone fill, plus a short track from an island pad to
the via on the pad's layer. Candidates are pre-checked against ALL
copper incl. other nets' fills; the final authority is stitch.py
(--dry, then apply), one island per plan.
Usage: plane_stitch.py <board.kicad_pcb> <NET> [--apply]
Prints one line per island: STITCHED / WOULD-STITCH / NO-CANDIDATE."""
import sys, os, json, math, subprocess, tempfile
import pcbnew
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "pylib"))
from shapely.geometry import Polygon, Point, LineString
from shapely.ops import unary_union

MM = 1e6
def mm(v): return v / MM

board_path, NET = sys.argv[1], sys.argv[2]
APPLY = "--apply" in sys.argv
RT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
STITCH = os.path.join(RT, "scripts", "stitch.py")
CU = [pcbnew.F_Cu, pcbnew.In1_Cu, pcbnew.In2_Cu, pcbnew.B_Cu]
LAYNAME = {pcbnew.F_Cu: "F.Cu", pcbnew.In1_Cu: "In1.Cu", pcbnew.In2_Cu: "In2.Cu", pcbnew.B_Cu: "B.Cu"}
TRACK_W = 0.3

def load():
    b = pcbnew.LoadBoard(board_path)
    f = pcbnew.ZONE_FILLER(b); f.Fill(b.Zones())
    return b

def zone_fills(b):
    """net -> list of shapely polys (all layers merged per net+layer)."""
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

def clusters_of(b, fills, net):
    """Exact-geometry clusters for one net: returns list of (pads, geom)."""
    items = []  # (geom, layers, padlabel or None)
    for fp in b.GetFootprints():
        for p in fp.Pads():
            n = str(p.GetNetname()) if p.GetNet() else ""
            if n != net: continue
            ls = {l for l in CU if p.GetLayerSet().Contains(l)}
            bb = p.GetBoundingBox()
            g = Polygon([(mm(bb.GetLeft()), mm(bb.GetTop())), (mm(bb.GetRight()), mm(bb.GetTop())),
                         (mm(bb.GetRight()), mm(bb.GetBottom())), (mm(bb.GetLeft()), mm(bb.GetBottom()))])
            items.append((g, ls, f"{fp.GetReference()}.{p.GetNumber()}",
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
    # union-find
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
        geom = unary_union([items[i][0] for i in idxs])
        out.append((pads, geom))
    out.sort(key=lambda pg: pg[1].area, reverse=True)
    return out

def other_copper(b, fills, net):
    """Obstacles: other nets' pads/tracks/vias/fills as (geom, layers)."""
    obs = []
    for fp in b.GetFootprints():
        for p in fp.Pads():
            n = str(p.GetNetname()) if p.GetNet() else ""
            if n == net: continue
            ls = {l for l in CU if p.GetLayerSet().Contains(l)}
            bb = p.GetBoundingBox()
            g = Polygon([(mm(bb.GetLeft()), mm(bb.GetTop())), (mm(bb.GetRight()), mm(bb.GetTop())),
                         (mm(bb.GetRight()), mm(bb.GetBottom())), (mm(bb.GetLeft()), mm(bb.GetBottom()))])
            obs.append((g, ls))
    for t in b.GetTracks():
        if str(t.GetNetname()) == net: continue
        if isinstance(t, pcbnew.PCB_VIA):
            obs.append((Point(mm(t.GetPosition().x), mm(t.GetPosition().y)).buffer(0.3), set(CU)))
        else:
            g = LineString([(mm(t.GetStart().x), mm(t.GetStart().y)), (mm(t.GetEnd().x), mm(t.GetEnd().y))]).buffer(mm(t.GetWidth()) / 2)
            obs.append((g, {t.GetLayer()}))
    for (n, layer), polys in fills.items():
        if n == net: continue
        for pg in polys: obs.append((pg, {layer}))
    return obs

def try_plan(ops, apply):
    plan = {"ops": ops}
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, dir=os.path.dirname(board_path)) as fh:
        json.dump(plan, fh); pf = fh.name
    try:
        cmd = [sys.executable, STITCH, board_path, pf] + ([] if apply else ["--dry"])
        r = subprocess.run(cmd, capture_output=True, text=True)
        ok = r.returncode == 0 and "all ops clean" in (r.stdout + r.stderr)
        return ok, (r.stdout + r.stderr).strip().splitlines()
    finally:
        os.unlink(pf)

b = load()
fills = zone_fills(b)
own_fill = unary_union([pg for (n, l), polys in fills.items() if n == NET for pg in polys])
obs = other_copper(b, fills, NET)
cls = clusters_of(b, fills, NET)
print(f"{NET}: {len(cls)} clusters (incl. fills)")
if len(cls) <= 1:
    print("already connected"); sys.exit(0)
main_geom = cls[0][1]
results = []
for pads, geom in cls[1:]:
    if not pads:
        results.append(("island without pads (pure copper fragment)", None)); continue
    label, (px, py), pad_layers = pads[0]
    layer = pcbnew.B_Cu if pcbnew.B_Cu in pad_layers else pcbnew.F_Cu
    done = False
    # candidate via points: rings around the pad, prefer inside own fill
    cands = []
    for r in (0.9, 1.3, 1.8, 2.4, 3.0, 3.8, 4.6):
        for k in range(16):
            a = 2 * math.pi * k / 16
            vx, vy = px + r * math.cos(a), py + r * math.sin(a)
            v = Point(vx, vy)
            if not own_fill.contains(v): continue
            # via copper clearance to other copper (all layers): >= 0.1 beyond via radius 0.3
            if any(v.distance(g) < 0.1 - 1e-9 and (ls & set(CU)) for g, ls in obs): continue
            # drill clearance: stitch.py enforces >= 0.25 hole-to-copper; approximate with 0.1+0.15
            seg = LineString([(px, py), (vx, vy)]).buffer(TRACK_W / 2)
            if any(seg.distance(g) < 0.1 - 1e-9 and layer in ls for g, ls in obs): continue
            cands.append((r, vx, vy))
        if cands: break
    for r, vx, vy in cands[:6]:
        ops = [{"net": NET, "type": "track", "layer": LAYNAME[layer], "a": [px, py], "b": [round(vx, 3), round(vy, 3)], "width": TRACK_W},
               {"net": NET, "type": "via", "at": [round(vx, 3), round(vy, 3)]}]
        ok, lines = try_plan(ops, APPLY)
        if ok:
            results.append((f"{label} via @({vx:.2f},{vy:.2f}) r={r}", "STITCHED" if APPLY else "WOULD-STITCH"))
            done = True
            if APPLY:  # board changed: reload state for next island
                b = load(); fills = zone_fills(b); own_fill = unary_union([pg for (n, l), polys in fills.items() if n == NET for pg in polys]); obs = other_copper(b, fills, NET)
            break
    if not done:
        results.append((f"{label} @({px:.2f},{py:.2f})", "NO-CANDIDATE"))
for label, st in results: print(st, label)
