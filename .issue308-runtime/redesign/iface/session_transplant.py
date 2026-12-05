#!/usr/bin/env python3
"""Transplant one net's copper from a source board into the target board,
keeping only items that xcheck clean against the evolving target.
Usage: session_transplant.py <in> <out> <srcboard> <net>"""
import sys
import pcbnew as p
from xcheck import XCheck

MM = 1e6
LAYN = {0: 'F', 4: 'In1', 6: 'In2', 2: 'B'}
SRC, OUT, SRCB, NET = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4]
b = p.LoadBoard(SRC)
bs = p.LoadBoard(SRCB)
xc = XCheck(b)
netobj = b.FindNet(NET)
acc = rej = 0
rej_items = []
for t in bs.GetTracks():
    if str(t.GetNetname()) != NET: continue
    if t.Type() == p.PCB_VIA_T:
        pos = t.GetPosition(); px, py = pos.x / MM, pos.y / MM
        # skip if an identical via exists
        dup = False
        for u in b.GetTracks():
            if u.Type() == p.PCB_VIA_T and str(u.GetNetname()) == NET:
                up = u.GetPosition()
                if abs(up.x / MM - px) < 0.01 and abs(up.y / MM - py) < 0.01: dup = True; break
        if dup: continue
        viol = xc.check(NET, [], [(px, py)], margin=0.001)
        if viol:
            rej += 1; rej_items.append(('via', px, py, viol[:2])); continue
        nv = p.PCB_VIA(b)
        nv.SetPosition(pos); nv.SetWidth(t.GetWidth(t.TopLayer())); nv.SetDrill(t.GetDrill())
        nv.SetLayerPair(t.TopLayer(), t.BottomLayer()); nv.SetNet(netobj)
        b.Add(nv); acc += 1; xc = XCheck(b)
    else:
        s, e = t.GetStart(), t.GetEnd()
        dup = False
        for u in b.GetTracks():
            if u.Type() != p.PCB_VIA_T and str(u.GetNetname()) == NET and u.GetLayer() == t.GetLayer():
                us, ue = u.GetStart(), u.GetEnd()
                if (abs(us.x - s.x) < 10000 and abs(us.y - s.y) < 10000 and abs(ue.x - e.x) < 10000 and abs(ue.y - e.y) < 10000) or \
                   (abs(us.x - e.x) < 10000 and abs(us.y - e.y) < 10000 and abs(ue.x - s.x) < 10000 and abs(ue.y - s.y) < 10000):
                    dup = True; break
        if dup: continue
        seg = [(LAYN[t.GetLayer()], s.x / MM, s.y / MM, e.x / MM, e.y / MM, t.GetWidth() / MM)]
        viol = xc.check(NET, seg, [], margin=0.001)
        if viol:
            rej += 1; rej_items.append(('seg', seg[0], viol[:2])); continue
        nt = p.PCB_TRACK(b)
        nt.SetStart(s); nt.SetEnd(e); nt.SetWidth(t.GetWidth()); nt.SetLayer(t.GetLayer())
        nt.SetNet(netobj)
        b.Add(nt); acc += 1; xc = XCheck(b)
print(f"{NET}: transplanted {acc}, rejected {rej}")
for r in rej_items[:14]:
    print("   REJ", r)
zf = p.ZONE_FILLER(b); zf.Fill(b.Zones())
p.SaveBoard(OUT, b)
print("saved", OUT)
