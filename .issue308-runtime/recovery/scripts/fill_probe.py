#!/usr/bin/env python3
"""For each island pad of NET (per verify_conn-style census incl. fills),
find nearby points inside the net's own fill (any layer) for a via stitch.
Usage: fill_probe.py <board> <NET> [max_r]"""
import sys, os, math
import pcbnew
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "pylib"))
from shapely.geometry import Polygon, Point
from shapely.ops import unary_union

MM = 1e6
def mm(v): return v / MM
board_path, NET = sys.argv[1], sys.argv[2]
MAXR = float(sys.argv[3]) if len(sys.argv) > 3 else 4.0
CU = [pcbnew.F_Cu, pcbnew.In1_Cu, pcbnew.In2_Cu, pcbnew.B_Cu]

b = pcbnew.LoadBoard(board_path)
f = pcbnew.ZONE_FILLER(b); f.Fill(b.Zones())
fills = []
for z in b.Zones():
    if z.GetIsRuleArea() or str(z.GetNetname()) != NET: continue
    for layer in CU:
        if not z.GetLayerSet().Contains(layer): continue
        polys = z.GetFilledPolysList(layer)
        for i in range(polys.OutlineCount()):
            ch = polys.Outline(i)
            pts = [(mm(ch.CPoint(j).x), mm(ch.CPoint(j).y)) for j in range(ch.PointCount())]
            if len(pts) >= 3: fills.append(Polygon(pts))
own = unary_union(fills)

# island pads: pads whose bbox does not touch own fill and not touching same-net track/via copper on a shared layer
tracks = []
for t in b.GetTracks():
    if str(t.GetNetname()) != NET: continue
    if isinstance(t, pcbnew.PCB_VIA):
        tracks.append(Point(mm(t.GetPosition().x), mm(t.GetPosition().y)).buffer(0.3))
    else:
        from shapely.geometry import LineString
        tracks.append(LineString([(mm(t.GetStart().x), mm(t.GetStart().y)), (mm(t.GetEnd().x), mm(t.GetEnd().y))]).buffer(mm(t.GetWidth())/2))
for fp in b.GetFootprints():
    for p in fp.Pads():
        n = str(p.GetNetname()) if p.GetNet() else ""
        if n != NET: continue
        bb = p.GetBoundingBox()
        g = Polygon([(mm(bb.GetLeft()), mm(bb.GetTop())), (mm(bb.GetRight()), mm(bb.GetTop())),
                     (mm(bb.GetRight()), mm(bb.GetBottom())), (mm(bb.GetLeft()), mm(bb.GetBottom()))])
        if g.distance(own) < 0.002: continue
        if any(g.distance(t) < 0.002 for t in tracks): continue
        px, py = mm(p.GetPosition().x), mm(p.GetPosition().y)
        cands = []
        r = 0.55
        while r <= MAXR:
            for k in range(24):
                a = 2 * math.pi * k / 24
                vx, vy = px + r * math.cos(a), py + r * math.sin(a)
                v = Point(vx, vy)
                if own.contains(v):  # via centre inside fill
                    cands.append((round(r, 2), round(vx, 2), round(vy, 2)))
            if cands: break
            r += 0.25
        print(f"{fp.GetReference()}.{p.GetNumber()} @({px:.2f},{py:.2f}) -> {cands[:4] if cands else 'NONE'}")
