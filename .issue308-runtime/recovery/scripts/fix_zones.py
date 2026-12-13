#!/usr/bin/env python3
"""Recut copper-zone outlines to the produced board outline (inset),
and (17L) move the H3 phi5 rule area to follow the moved H3 hole.
Usage: fix_zones.py <board.kicad_pcb> <wingR|wingL|main>"""
import sys, os, hashlib, json
import pcbnew
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "pylib"))
from shapely.geometry import Polygon
from shapely.ops import unary_union

path, kind = sys.argv[1], sys.argv[2]
pro = path.replace(".kicad_pcb", ".kicad_pro")
pro_before = hashlib.sha256(open(pro, "rb").read()).hexdigest()
b = pcbnew.LoadBoard(path)
MM = 1e6

# --- board outline polygon from Edge.Cuts segments ---
segs = []
for dr in b.GetDrawings():
    if dr.GetLayer() == pcbnew.Edge_Cuts:
        assert int(dr.GetShape()) == 0, f"non-segment edge item {dr.GetShape()}"
        segs.append(((dr.GetStart().x/MM, dr.GetStart().y/MM), (dr.GetEnd().x/MM, dr.GetEnd().y/MM)))
# chain endpoints
from collections import defaultdict
adj = defaultdict(list)
for i,(a,bb) in enumerate(segs):
    adj[a].append(i); adj[bb].append(i)
used = [False]*len(segs)
start = segs[0][0]
chain = [start]; cur = start
for _ in range(len(segs)):
    nxt = None
    for i in adj[cur]:
        if not used[i]:
            used[i] = True
            a,bb = segs[i]
            nxt = bb if a == cur else a
            break
    assert nxt is not None, "outline chain broken"
    chain.append(nxt); cur = nxt
    if cur == start: break
assert len(chain) >= 4 and chain[0] == chain[-1], "outline not closed"
board_poly = Polygon(chain)
assert board_poly.is_valid, "board polygon invalid"
print(f"board outline: {len(chain)-1} pts, area {board_poly.area:.1f}")

def set_zone_outline(zone, poly):
    ring = list(poly.exterior.coords)
    ps = pcbnew.SHAPE_POLY_SET()
    ch = pcbnew.SHAPE_LINE_CHAIN()
    for x, y in ring[:-1]:
        ch.Append(pcbnew.VECTOR2I(int(round(x*MM)), int(round(y*MM))))
    ch.SetClosed(True)
    ps.AddOutline(ch)
    zone.SetOutline(ps)
    ps.thisown = 0  # ZONE takes ownership; SWIG must not free it (segfault otherwise)

if kind in ("wingR", "wingL"):
    inset = board_poly.buffer(-0.05).simplify(0.02)
    assert inset.geom_type == "Polygon"
    for i in range(b.GetAreaCount()):
        z = b.GetArea(i)
        if not z.GetIsRuleArea() and z.GetNetname() in ("GND", "HALL_3V3"):
            set_zone_outline(z, inset)
            print(f"zone {i} '{z.GetZoneName()}' outline recut (inset 0.05)")
    if kind == "wingL":
        # H3 phi5 rule area: centre (160.1,117.0) -> (156.0,104.0)
        for i in range(b.GetAreaCount()):
            z = b.GetArea(i)
            if z.GetZoneName() == "Mounting H3 phi5":
                o = z.Outline(); bb = o.BBox()
                cx, cy = (bb.GetX()+bb.GetRight())/2/MM, (bb.GetY()+bb.GetBottom())/2/MM
                print(f"H3 rule area centre before: ({cx:.2f},{cy:.2f})")
                assert abs(cx-160.1) < 0.2 and abs(cy-117.0) < 0.2
                ch0 = o.Outline(0)
                poly = Polygon([(ch0.GetPoint(i).x/MM, ch0.GetPoint(i).y/MM) for i in range(ch0.PointCount())])
                from shapely.affinity import translate
                set_zone_outline(z, translate(poly, xoff=156.0-cx, yoff=104.0-cy))
                print("H3 rule area moved to centre (156.0,104.0)")
else:  # main
    inset = board_poly.buffer(-0.025).simplify(0.02)
    assert inset.geom_type == "Polygon"
    for i in range(b.GetAreaCount()):
        z = b.GetArea(i)
        if not z.GetIsRuleArea() and z.GetNetname() == "GND":
            set_zone_outline(z, inset)
            print(f"zone {i} GND outline recut (inset 0.025)")

filler = pcbnew.ZONE_FILLER(b)
filler.Fill(b.Zones())
pcbnew.SaveBoard(path, b)
after = hashlib.sha256(open(pro, "rb").read()).hexdigest()
print("kicad_pro changed:", after != pro_before)
print("saved", path)
