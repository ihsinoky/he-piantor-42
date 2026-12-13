#!/usr/bin/env python3
"""Rip up routed copper of signal nets inside a region box, on a COPY.
Keeps footprints, zone fills, and GND/HALL_3V3 (plane nets) untouched.
A track/via is deleted if its bounding box intersects the region.
Usage: rip_strip.py <in.kicad_pcb> <out.kicad_pcb> <xmax> [nets...]
Default nets: all except GND and HALL_3V3."""
import sys
import pcbnew

MM = 1e6
src, dst, xmax = sys.argv[1], sys.argv[2], float(sys.argv[3])
only = set(sys.argv[4:]) if len(sys.argv) > 4 else None
KEEP = {"GND", "HALL_3V3", ""}
b = pcbnew.LoadBoard(src)
killed = {}
for t in list(b.GetTracks()):
    n = str(t.GetNetname())
    if n in KEEP: continue
    if only and n not in only: continue
    bb = t.GetBoundingBox()
    if bb.GetLeft() / MM <= xmax:  # bbox starts west of the cut
        if bb.GetRight() / MM <= xmax + 40:  # sanity: not a board-wide item
            b.Remove(t)
            killed[n] = killed.get(n, 0) + 1
pcbnew.SaveBoard(dst, b)
print("ripped:", dict(sorted(killed.items())))
print("total:", sum(killed.values()))
