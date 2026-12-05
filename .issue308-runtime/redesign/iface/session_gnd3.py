#!/usr/bin/env python3
"""GND stitch session v3:
1) transplant GND tracks deleted by the interface rip from the CLEANUP board
   (file-level geometry identity), keeping only those that xcheck clean
   against the current board;
2) for each still-isolated JINT GND pad (list via argv), cast a ray inward
   along the pad's long axis and lay a straight B.Cu segment from the pad
   centre into the GND zone fill (or a GND track), xcheck-verified.
Usage: session_gnd3.py <in> <out> <R|L> <pad1,pad2,...>"""
import os, sys
sys.path.insert(0, os.path.expanduser("~/workspace/goals/he-piantor-42-keyboard-pmo/hidden_files/overlap-solder-study/pylibs"))
import numpy as np
import pcbnew as p
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
from xcheck import XCheck

MM = 1e6
SRC, OUT, SIDE = sys.argv[1], sys.argv[2], sys.argv[3]
PADS = sys.argv[4].split(',') if len(sys.argv) > 4 else []
CLEANUP = "/tmp/wmain-cleanup-backup.kicad_pcb"
LAYN = {0: 'F', 4: 'In1', 6: 'In2', 2: 'B'}

b = p.LoadBoard(SRC)
zf = p.ZONE_FILLER(b); zf.Fill(b.Zones())
xc = XCheck(b)

# ---- 1) transplant deleted GND tracks from cleanup
bc = p.LoadBoard(CLEANUP)
def track_key(t):
    s, e = t.GetStart(), t.GetEnd()
    return (t.GetLayer(), round(s.x / MM, 4), round(s.y / MM, 4), round(e.x / MM, 4), round(e.y / MM, 4), round(t.GetWidth() / MM, 3))
cur = {track_key(t) for t in b.GetTracks() if t.Type() != p.PCB_VIA_T}
WIN = (104.0, 74.0, 130.0, 126.0) if SIDE == 'R' else (66.0, 74.0, 98.0, 140.0)
added = 0
for t in bc.GetTracks():
    if str(t.GetNetname()) != 'GND' or t.Type() == p.PCB_VIA_T: continue
    s, e = t.GetStart(), t.GetEnd()
    cx, cy = (s.x + e.x) / 2 / MM, (s.y + e.y) / 2 / MM
    if not (WIN[0] <= cx <= WIN[2] and WIN[1] <= cy <= WIN[3]): continue
    if track_key(t) in cur: continue
    seg = [(LAYN[t.GetLayer()], s.x / MM, s.y / MM, e.x / MM, e.y / MM, t.GetWidth() / MM)]
    if xc.check('GND', seg, [], margin=0.001): continue
    nt = p.PCB_TRACK(b)
    nt.SetStart(s); nt.SetEnd(e); nt.SetWidth(t.GetWidth()); nt.SetLayer(t.GetLayer())
    nt.SetNet(b.FindNet('GND'))
    b.Add(nt); added += 1
    xc = XCheck(b)
print(f"transplanted {added} GND tracks", flush=True)
# vias of GND deleted in the window: check drill pairs before adding any
curv = {(round(t.GetPosition().x / MM, 3), round(t.GetPosition().y / MM, 3)) for t in b.GetTracks() if t.Type() == p.PCB_VIA_T}
vadded = 0
for t in bc.GetTracks():
    if str(t.GetNetname()) != 'GND' or t.Type() != p.PCB_VIA_T: continue
    pos = t.GetPosition(); px, py = pos.x / MM, pos.y / MM
    if not (WIN[0] <= px <= WIN[2] and WIN[1] <= py <= WIN[3]): continue
    if (round(px, 3), round(py, 3)) in curv: continue
    if xc.check('GND', [], [(px, py)], margin=0.001): continue
    nv = p.PCB_VIA(b)
    nv.SetPosition(pos); nv.SetWidth(t.GetWidth()); nv.SetDrill(t.GetDrill())
    nv.SetLayerPair(t.TopLayer(), t.BottomLayer()); nv.SetNet(b.FindNet('GND'))
    b.Add(nv); vadded += 1
    xc = XCheck(b)
print(f"transplanted {vadded} GND vias", flush=True)

# ---- 2) ray stitches into the GND fill
zf.Fill(b.Zones())
fillpolys = []
for z in b.Zones():
    if z.GetIsRuleArea() or str(z.GetNetname()) != 'GND': continue
    for lay in z.GetLayerSet().Seq():
        if lay != p.B_Cu: continue
        polys = z.GetFilledPolysList(lay)
        for i in range(polys.OutlineCount()):
            ol = polys.Outline(i)
            pts = [(ol.Point(k).x / MM, ol.Point(k).y / MM) for k in range(ol.PointCount())]
            holes = []
            for h in range(polys.HoleCount(i)):
                hl = polys.Hole(i, h)
                holes.append([(hl.Point(k).x / MM, hl.Point(k).y / MM) for k in range(hl.PointCount())])
            try:
                fillpolys.append(Polygon(pts, holes))
            except Exception:
                pass
fill_u = unary_union([q for q in fillpolys if q.is_valid and q.area > 0])
print(f"GND B.Cu fill polygons: {len(fillpolys)}", flush=True)

# GND track shapes (B.Cu) as extra ray targets
trk_u = []
for t in b.GetTracks():
    if str(t.GetNetname()) == 'GND' and t.Type() != p.PCB_VIA_T and t.GetLayer() == p.B_Cu:
        s, e = t.GetStart(), t.GetEnd()
        trk_u.append(LineString([(s.x / MM, s.y / MM), (e.x / MM, e.y / MM)]).buffer(t.GetWidth() / MM / 2))
targets_u = unary_union(trk_u + [fill_u]) if trk_u else fill_u

for fp in b.GetFootprints():
    ref = str(fp.GetReference())
    for pad in fp.Pads():
        lbl = f"{ref}.{pad.GetNumber()}"
        if lbl not in PADS: continue
        pos = pad.GetPosition(); cx, cy = pos.x / MM, pos.y / MM
        # inward direction: away from the board edge along the pad's long axis.
        # R field: pads' long axis points WNW (inward = -nin? use design normals)
        ang = np.radians(101.0 if SIDE == 'R' else 79.0)  # placeholder, refined below
        # derive from pad orientation: long axis direction of the pad shape
        bb = pad.GetEffectiveShape(p.B_Cu).BBox()
        # cast 4 rays (both axis directions); choose the one hitting targets soonest
        best = None
        for deg in (0, 90, 180, 270):
            pass
        # pad long axis: use footprint orientation: JINT_R fp at -79 -> inward normal (-0.9817, 0.1906); JINT_L inward (0.9817, 0.1906)
        nin = np.array([-0.9817, 0.1906]) if SIDE == 'R' else np.array([0.9817, 0.1906])
        for dvec in (nin, -nin):
            ray = LineString([(cx, cy), (cx + dvec[0] * 8, cy + dvec[1] * 8)])
            inter = ray.intersection(targets_u)
            if inter.is_empty: continue
            # distance from centre to first contact
            d = inter.distance(Point(cx, cy)) if hasattr(inter, 'distance') else 9e9
            # shapely: distance from point to intersection geometry = gap length along ray approx
            seg = LineString([(cx, cy), (cx + dvec[0] * 8, cy + dvec[1] * 8)])
            hit = seg.intersection(targets_u.boundary)
            if hit.is_empty: continue
            dh = hit.distance(Point(cx, cy))
            if best is None or dh < best[0]: best = (dh, dvec)
        if best is None:
            print(f"{lbl}: NO ray hit — skipped", flush=True)
            continue
        dh, dvec = best
        ex, ey = cx + dvec[0] * (dh + 0.35), cy + dvec[1] * (dh + 0.35)
        seg = [('B', cx, cy, round(float(ex), 3), round(float(ey), 3), 0.20)]
        viol = xc.check('GND', seg, [], margin=0.001)
        if viol:
            print(f"{lbl}: stitch xcheck {len(viol)} viol — skipped; {viol[:3]}", flush=True)
            continue
        nt = p.PCB_TRACK(b)
        nt.SetStart(p.VECTOR2I(int(round(cx * MM)), int(round(cy * MM))))
        nt.SetEnd(p.VECTOR2I(int(round(ex * MM)), int(round(ey * MM))))
        nt.SetWidth(int(0.20 * MM)); nt.SetLayer(p.B_Cu); nt.SetNet(b.FindNet('GND'))
        b.Add(nt)
        xc = XCheck(b)
        print(f"{lbl}: stitch len {dh + 0.35:.2f} dir {dvec}", flush=True)

zf.Fill(b.Zones())
p.SaveBoard(OUT, b)
print("saved", OUT)
