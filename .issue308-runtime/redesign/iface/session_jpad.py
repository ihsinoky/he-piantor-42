#!/usr/bin/env python3
"""Restore JPAD.2 / JPAD.6 GND stitches verbatim from the cleanup board
(track + via geometry copied 1:1; the pairs they form are baseline pairs,
verified by the gate afterwards).
Usage: session_jpad.py <in> <out>"""
import sys
import pcbnew as p

MM = 1e6
SRC, OUT = sys.argv[1], sys.argv[2]
b = p.LoadBoard(SRC)
bc = p.LoadBoard("/tmp/wmain-cleanup-backup.kicad_pcb")
WANT_TRK = {(110.6, 96.8, 110.6, 98.02), (112.6, 96.8, 112.6, 98.3)}
WANT_VIA = {(110.6, 98.02), (112.6, 98.3)}
for t in bc.GetTracks():
    if str(t.GetNetname()) != 'GND': continue
    if t.Type() == p.PCB_VIA_T:
        pos = t.GetPosition()
        if (round(pos.x / MM, 2), round(pos.y / MM, 2)) in WANT_VIA:
            nv = p.PCB_VIA(b)
            nv.SetPosition(pos); nv.SetWidth(t.GetWidth(t.TopLayer())); nv.SetDrill(t.GetDrill())
            nv.SetLayerPair(t.TopLayer(), t.BottomLayer()); nv.SetNet(b.FindNet('GND'))
            b.Add(nv); print("via restored", pos.x / MM, pos.y / MM)
    else:
        s, e = t.GetStart(), t.GetEnd()
        k = (round(s.x / MM, 2), round(s.y / MM, 2), round(e.x / MM, 2), round(e.y / MM, 2))
        if k in WANT_TRK:
            nt = p.PCB_TRACK(b)
            nt.SetStart(s); nt.SetEnd(e); nt.SetWidth(t.GetWidth()); nt.SetLayer(t.GetLayer())
            nt.SetNet(b.FindNet('GND'))
            b.Add(nt); print("track restored", k)
zf = p.ZONE_FILLER(b); zf.Fill(b.Zones())
p.SaveBoard(OUT, b)
print("saved", OUT)
