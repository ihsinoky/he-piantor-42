#!/usr/bin/env python3
"""Search legal via positions for a net: for each candidate point, xcheck
the via plus an F link segment from a pad point. Report points with zero
violations, ranked by their worst (smallest) margin.
Usage: via_search.py <board> <net> <padx,pady> <x0,y0,x1,y1,step> [linkw]"""
import sys
import pcbnew as p
from xcheck import XCheck

board, net = sys.argv[1], sys.argv[2]
px, py = (float(v) for v in sys.argv[3].split(','))
x0, y0, x1, y1, step = (float(v) for v in sys.argv[4].split(','))
linkw = float(sys.argv[5]) if len(sys.argv) > 5 else 0.10
xc = XCheck(board)
ok = []
nx = int(round((x1 - x0) / step)) + 1
ny = int(round((y1 - y0) / step)) + 1
for iy in range(ny):
    for ix in range(nx):
        x = round(x0 + ix * step, 4)
        y = round(y0 + iy * step, 4)
        v = xc.check(net, [('F', px, py, x, y, linkw)], [(x, y)], margin=0.0)
        if not v:
            ok.append((x, y))
print(f"{len(ok)} legal via points")
for (x, y) in ok:
    print(f"  ({x:.3f},{y:.3f})")
