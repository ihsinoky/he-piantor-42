#!/usr/bin/env python3
"""Dump tracks/vias of given nets, and pads in a region.
Usage: dump_net.py <board> NET1,NET2,... [x0,y0,x1,y1]
       dump_net.py <board> --pads REF [x0,y0,x1,y1]"""
import sys
import pcbnew as p

MM = 1e6
LAYN = {0: 'F', 4: 'In1', 6: 'In2', 2: 'B'}
path = sys.argv[1]
b = p.LoadBoard(path)
reg = None
if len(sys.argv) > 3 and sys.argv[2] != '--pads':
    reg = tuple(float(v) for v in sys.argv[3].split(','))

def inreg(x, y):
    return reg is None or (reg[0] <= x <= reg[2] and reg[1] <= y <= reg[3])

if sys.argv[2] == '--pads':
    ref = sys.argv[3] if len(sys.argv) > 3 else None
    reg = None
    if len(sys.argv) > 4:
        reg = tuple(float(v) for v in sys.argv[4].split(','))
    for fp in b.GetFootprints():
        r = str(fp.GetReference())
        if ref and r != ref:
            continue
        pos = fp.GetPosition()
        print(f"== {r} at ({pos.x/MM:.3f},{pos.y/MM:.3f}) rot {fp.GetOrientationDegrees():.1f}")
        for pad in fp.Pads():
            pp = pad.GetPosition()
            if not inreg(pp.x / MM, pp.y / MM):
                continue
            sz = pad.GetSize()
            print(f"  {r}.{pad.GetNumber():>3} net={str(pad.GetNetname()):14} "
                  f"({pp.x/MM:8.3f},{pp.y/MM:8.3f}) size {sz.x/MM:.2f}x{sz.y/MM:.2f} "
                  f"drill {pad.GetDrillSize().x/MM:.2f} layers "
                  f"{''.join(LAYN[l][0] if l != 6 else '2' for l in (0,4,6,2) if pad.IsOnLayer(l))}")
    sys.exit(0)

nets = sys.argv[2].split(',')
for t in b.GetTracks():
    net = str(t.GetNetname())
    if net not in nets:
        continue
    if t.Type() == p.PCB_VIA_T:
        pos = t.GetPosition()
        if inreg(pos.x / MM, pos.y / MM):
            print(f"{net:14} VIA  ({pos.x/MM:8.3f},{pos.y/MM:8.3f}) d{t.GetDrill()/MM:.2f} w{t.GetWidth()/MM:.2f}")
    else:
        s, e = t.GetStart(), t.GetEnd()
        mx, my = (s.x + e.x) / 2 / MM, (s.y + e.y) / 2 / MM
        if inreg(mx, my):
            print(f"{net:14} {LAYN[t.GetLayer()]:4} ({s.x/MM:8.3f},{s.y/MM:8.3f})->({e.x/MM:8.3f},{e.y/MM:8.3f}) w{t.GetWidth()/MM:.2f}")
