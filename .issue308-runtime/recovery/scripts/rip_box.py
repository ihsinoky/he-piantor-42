#!/usr/bin/env python3
"""Rip tracks/vias of given nets whose bbox intersects box (x<=xmax, ymin<=y<=ymax)."""
import sys
import pcbnew
MM = 1e6
src, dst, xmax, ymin, ymax = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4]), float(sys.argv[5])
nets = set(sys.argv[6:])
b = pcbnew.LoadBoard(src)
killed = {}
for t in list(b.GetTracks()):
    n = str(t.GetNetname())
    if n not in nets: continue
    bb = t.GetBoundingBox()
    if bb.GetLeft()/MM <= xmax and bb.GetRight()/MM >= 30.0 and bb.GetTop()/MM <= ymax and bb.GetBottom()/MM >= ymin:
        b.Remove(t); killed[n] = killed.get(n, 0) + 1
pcbnew.SaveBoard(dst, b)
print("ripped:", dict(sorted(killed.items())), "total:", sum(killed.values()))
