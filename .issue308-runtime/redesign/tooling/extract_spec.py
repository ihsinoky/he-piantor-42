#!/usr/bin/env python3
"""Extract one net's copper from a board as an xcheck spec json.
Usage: extract_spec.py <board> <net> <out.json>"""
import sys, json
import pcbnew as p

MM = 1e6
LAYN = {0: 'F', 4: 'In1', 6: 'In2', 2: 'B'}
b = p.LoadBoard(sys.argv[1])
net = sys.argv[2]
segs, vias = [], []
for t in b.GetTracks():
    if str(t.GetNetname()) != net:
        continue
    if t.Type() == p.PCB_VIA_T:
        pos = t.GetPosition()
        vias.append([round(pos.x / MM, 4), round(pos.y / MM, 4)])
    else:
        s, e = t.GetStart(), t.GetEnd()
        segs.append([LAYN[t.GetLayer()], round(s.x / MM, 4), round(s.y / MM, 4),
                     round(e.x / MM, 4), round(e.y / MM, 4), round(t.GetWidth() / MM, 3)])
json.dump({'segments': segs, 'vias': vias}, open(sys.argv[3], 'w'))
print(f"{net}: {len(segs)} segments, {len(vias)} vias")
