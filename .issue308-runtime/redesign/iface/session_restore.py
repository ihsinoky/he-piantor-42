#!/usr/bin/env python3
"""Verbatim restore of one net's tracks/vias from the cleanup board within
a rect (items absent in the target). No xcheck filter — the gate judges.
Usage: session_restore.py <in> <out> <net> <x0,y0,x1,y1>"""
import sys
import pcbnew as p
MM = 1e6
SRC, OUT, NET = sys.argv[1], sys.argv[2], sys.argv[3]
R = tuple(float(v) for v in sys.argv[4].split(','))
b = p.LoadBoard(SRC)
bc = p.LoadBoard("/tmp/wmain-cleanup-backup.kicad_pcb")
def tkey(t):
    s, e = t.GetStart(), t.GetEnd()
    return (t.GetLayer(), round(s.x/MM, 3), round(s.y/MM, 3), round(e.x/MM, 3), round(e.y/MM, 3), round(t.GetWidth()/MM, 3))
cur = {tkey(t) for t in b.GetTracks() if t.Type() != p.PCB_VIA_T}
curv = {(round(t.GetPosition().x/MM, 3), round(t.GetPosition().y/MM, 3)) for t in b.GetTracks() if t.Type() == p.PCB_VIA_T}
n = 0
for t in bc.GetTracks():
    if str(t.GetNetname()) != NET: continue
    if t.Type() == p.PCB_VIA_T:
        pos = t.GetPosition(); px, py = pos.x/MM, pos.y/MM
        if not (R[0] <= px <= R[2] and R[1] <= py <= R[3]): continue
        if (round(px, 3), round(py, 3)) in curv: continue
        nv = p.PCB_VIA(b)
        nv.SetPosition(pos); nv.SetWidth(t.GetWidth(t.TopLayer())); nv.SetDrill(t.GetDrill())
        nv.SetLayerPair(t.TopLayer(), t.BottomLayer()); nv.SetNet(b.FindNet(NET))
        b.Add(nv); n += 1
    else:
        s, e = t.GetStart(), t.GetEnd()
        cx, cy = (s.x + e.x)/2/MM, (s.y + e.y)/2/MM
        if not (R[0] <= cx <= R[2] and R[1] <= cy <= R[3]): continue
        if tkey(t) in cur: continue
        nt = p.PCB_TRACK(b)
        nt.SetStart(s); nt.SetEnd(e); nt.SetWidth(t.GetWidth()); nt.SetLayer(t.GetLayer())
        nt.SetNet(b.FindNet(NET))
        b.Add(nt); n += 1
print(f"restored {n} items for {NET}")
zf = p.ZONE_FILLER(b); zf.Fill(b.Zones())
p.SaveBoard(OUT, b)
print("saved", OUT)
