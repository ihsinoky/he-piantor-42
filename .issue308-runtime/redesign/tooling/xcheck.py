#!/usr/bin/env python3
"""Exact candidate-copper verification (the 'exact census inside the loop').

Given a board and a candidate set of segments/vias for ONE net, measure
every candidate item's exact distance (SHAPE::Collide binary search) to
all foreign copper, plus the via-specific rules:
  - segment/via-disc to foreign copper >= regional floor
    (FIELD 0.05 / FAN 0.15 / outside 0.20; pair region classified exactly
     as mygate.py does: candidate item midpoint + foreign item rep point)
  - via drill to any other drill (incl. same net): edge >= 0.25
  - via drill to foreign track/pad copper: >= 0.25 (hole-to-copper)
  - via disc centre to board edge: >= 0.80; segment to edge: >= 0.50
Distances capped at 0.35 mm (beyond that, no rule binds).

Library use:  from xcheck import XCheck; xc = XCheck(board_path);
              viol = xc.check(net, segments, vias)
segments: list of (layer_name, x1, y1, x2, y2, width)
vias:     list of (x, y)   (0.6/0.3 through vias)
CLI: xcheck.py <board> <net> <spec.json>
"""
import sys, json, math
import pcbnew as p

MM = 1e6
CU = [p.F_Cu, p.In1_Cu, p.In2_Cu, p.B_Cu]
LAYN = {0: 'F', 4: 'In1', 6: 'In2', 2: 'B'}
LAYID = {v: k for k, v in LAYN.items()}
CAP = 0.35
FIELD = (69.3, 119.05, 80.9, 128.9)
FANPOLY = [(113.719, 82.158), (115.419, 90.894), (108.351, 92.268), (106.652, 83.532)]
FLOORS = {'FIELD': 0.05, 'FAN': 0.15, 'outside': 0.20}

def in_poly(x, y, poly):
    inside = False
    n = len(poly)
    for k in range(n):
        x1, y1 = poly[k]
        x2, y2 = poly[(k + 1) % n]
        if (y1 > y) != (y2 > y):
            xi = x1 + (y - y1) * (x2 - x1) / (y2 - y1)
            if x < xi:
                inside = not inside
    return inside

def region_of(pa, pb):
    pts = [q for q in (pa, pb) if q]
    for (x, y) in pts:
        if FIELD[0] <= x <= FIELD[2] and FIELD[1] <= y <= FIELD[3]:
            return 'FIELD'
    for (x, y) in pts:
        if in_poly(x, y, FANPOLY):
            return 'FAN'
    return 'outside'

def shape_dist(sa, sb, cap=CAP):
    cap_nm = int(cap * MM)
    if not sa.Collide(sb, cap_nm):
        return cap
    if sa.Collide(sb, 0):
        return 0.0
    lo, hi = 0, cap_nm
    while hi - lo > 500:
        mid = (lo + hi) // 2
        if sa.Collide(sb, mid):
            hi = mid
        else:
            lo = mid
    return hi / MM

def point_dist(shape, x, y, cap):
    """exact distance from point (mm) to shape, capped at cap."""
    pt = p.VECTOR2I(int(x * MM), int(y * MM))
    cap_nm = int(cap * MM)
    if not shape.Collide(pt, cap_nm):
        return cap
    if shape.Collide(pt, 0):
        return 0.0
    lo, hi = 0, cap_nm
    while hi - lo > 500:
        mid = (lo + hi) // 2
        if shape.Collide(pt, mid):
            hi = mid
        else:
            lo = mid
    return hi / MM

class XCheck:
    def __init__(self, board):
        self.b = board if not isinstance(board, str) else p.LoadBoard(board)
        b = self.b
        self.items = []   # (net, layer, shape, label, rep_pt, bbox)
        for fp in b.GetFootprints():
            ref = fp.GetReference()
            for pad in fp.Pads():
                net = str(pad.GetNetname())
                pos = pad.GetPosition()
                rep = (pos.x / MM, pos.y / MM)
                for lay in CU:
                    if pad.IsOnLayer(lay):
                        sh = pad.GetEffectiveShape(lay)
                        self.items.append((net, lay, sh, f"{ref}.{pad.GetNumber()}", rep, sh.BBox()))
        for t in b.GetTracks():
            net = str(t.GetNetname())
            if t.Type() == p.PCB_VIA_T:
                pos = t.GetPosition()
                rep = (pos.x / MM, pos.y / MM)
                for lay in CU:
                    sh = t.GetEffectiveShape(lay)
                    self.items.append((net, lay, sh, f"via@({rep[0]:.3f},{rep[1]:.3f})", rep, sh.BBox()))
            else:
                s, e = t.GetStart(), t.GetEnd()
                rep = ((s.x + e.x) / 2 / MM, (s.y + e.y) / 2 / MM)
                lay = t.GetLayer()
                sh = t.GetEffectiveShape(lay)
                self.items.append((net, lay, sh, f"trk({s.x/MM:.2f},{s.y/MM:.2f})->({e.x/MM:.2f},{e.y/MM:.2f})", rep, sh.BBox()))
        # NOTE: zone fills are deliberately excluded. A committed board is
        # zone-refilled before the census gate, and the refill carves the
        # zone's own clearance (>= 0.20 everywhere on this board, verified:
        # zero fill pairs < 0.20 in the refilled censuses of both baseline
        # states) around candidate copper. Checking candidates against the
        # stale stored fill would only produce false positives.
        self.drills = []
        for t in b.GetTracks():
            if t.Type() == p.PCB_VIA_T:
                pos = t.GetPosition()
                self.drills.append((pos.x / MM, pos.y / MM, t.GetDrillValue() / MM / 2))
        for fp in b.GetFootprints():
            for pad in fp.Pads():
                if pad.GetDrillSize().x > 0:
                    pos = pad.GetPosition()
                    self.drills.append((pos.x / MM, pos.y / MM, pad.GetDrillSize().x / MM / 2))
        # edge shapes
        self.edges = []
        for d in b.GetDrawings():
            if d.GetLayer() == p.Edge_Cuts:
                self.edges.append(d.GetEffectiveShape(p.Edge_Cuts))

    def _cand_seg_shape(self, lay, x1, y1, x2, y2, w):
        t = p.PCB_TRACK(self.b)
        t.SetLayer(lay)
        t.SetStart(p.VECTOR2I(int(x1 * MM), int(y1 * MM)))
        t.SetEnd(p.VECTOR2I(int(x2 * MM), int(y2 * MM)))
        t.SetWidth(int(w * MM))
        return t.GetEffectiveShape(lay)

    def _cand_via(self, x, y):
        v = p.PCB_VIA(self.b)
        v.SetPosition(p.VECTOR2I(int(x * MM), int(y * MM)))
        v.SetWidth(int(0.6 * MM))
        v.SetDrill(int(0.3 * MM))
        return v

    def check(self, net, segments=(), vias=(), margin=0.001, floors=None):
        fl = dict(FLOORS)
        if floors:
            fl.update(floors)
        viol = []
        cand = []  # (layer, shape, label, rep)
        for (lname, x1, y1, x2, y2, w) in segments:
            lay = LAYID[lname]
            sh = self._cand_seg_shape(lay, x1, y1, x2, y2, w)
            cand.append((lay, sh, f"seg({x1:.3f},{y1:.3f})->({x2:.3f},{y2:.3f})w{w}", ((x1 + x2) / 2, (y1 + y2) / 2), 'seg'))
            # edge clearance for segments
            for es in self.edges:
                d = shape_dist(sh, es, 0.55)
                if d < 0.50 + margin:
                    viol.append({'kind': 'edge', 'cand': cand[-1][2], 'd': round(d, 4), 'req': 0.50})
        via_objs = []
        for (x, y) in vias:
            v = self._cand_via(x, y)
            via_objs.append(v)
            for lay in CU:
                sh = v.GetEffectiveShape(lay)
                cand.append((lay, sh, f"via@({x:.3f},{y:.3f})", (x, y), 'via'))
            # drill-drill vs all existing drills
            for (dx, dy, dr) in self.drills:
                edge = math.hypot(x - dx, y - dy) - 0.15 - dr
                if edge < 0.25 + margin:
                    viol.append({'kind': 'drill-drill', 'cand': f"via@({x:.3f},{y:.3f})",
                                 'other': f"drill@({dx:.3f},{dy:.3f})r{dr:.3f}", 'd': round(edge, 4), 'req': 0.25})
            # edge clearance for via centre (disc r 0.3 + 0.50)
            for es in self.edges:
                d = point_dist(es, x, y, 0.85)
                if d < 0.80 + margin:
                    viol.append({'kind': 'edge', 'cand': f"via@({x:.3f},{y:.3f})", 'd': round(d, 4), 'req': 0.80})
        # candidate copper vs foreign copper
        cap_nm = int(CAP * MM)
        for (lay, sh, label, rep, kind) in cand:
            bb = sh.BBox()
            for (onet, olay, osh, olabel, orep, obb) in self.items:
                if olay != lay or onet == net:
                    continue
                if (bb.GetRight() + cap_nm < obb.GetLeft() or obb.GetRight() + cap_nm < bb.GetLeft()
                        or bb.GetBottom() + cap_nm < obb.GetTop() or obb.GetBottom() + cap_nm < bb.GetTop()):
                    continue
                d = shape_dist(sh, osh)
                if d >= CAP:
                    continue
                reg = region_of(rep, orep)
                req = fl[reg]
                if d < req + margin:
                    viol.append({'kind': 'copper', 'cand': label, 'other': olabel, 'onet': onet,
                                 'layer': LAYN[lay], 'region': reg, 'd': round(d, 4), 'req': req})
                # hole-to-copper for candidate vias (drill disc vs foreign copper)
                if kind == 'via':
                    pass
        # hole-to-copper: candidate via drill (r 0.15) vs foreign copper
        for (x, y) in vias:
            for (onet, olay, osh, olabel, orep, obb) in self.items:
                if onet == net:
                    continue
                ob = obb
                pad_nm = int(0.45 * MM)
                if (int(x * MM) + pad_nm < ob.GetLeft() or ob.GetRight() + pad_nm < int(x * MM)
                        or int(y * MM) + pad_nm < ob.GetTop() or ob.GetBottom() + pad_nm < int(y * MM)):
                    continue
                d = point_dist(osh, x, y, 0.45) - 0.15
                if d < 0.25 + margin:
                    viol.append({'kind': 'hole-copper', 'cand': f"via@({x:.3f},{y:.3f})", 'other': olabel,
                                 'onet': onet, 'layer': LAYN[olay], 'd': round(d, 4), 'req': 0.25})
        return viol

if __name__ == '__main__':
    board, net, specf = sys.argv[1], sys.argv[2], sys.argv[3]
    spec = json.load(open(specf))
    xc = XCheck(board)
    v = xc.check(net, [tuple(s) for s in spec.get('segments', [])],
                 [tuple(q) for q in spec.get('vias', [])])
    print(f"{len(v)} violations")
    for r in v:
        print(" ", r)
