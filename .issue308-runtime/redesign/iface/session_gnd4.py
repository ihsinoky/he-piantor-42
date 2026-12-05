#!/usr/bin/env python3
"""GND stitch session v4: for each listed pad, lay a short track on the
pad's own copper layer from the pad centre to a via into the In1 GND plane.
Via candidates are searched (axial distance / lateral offset grid) until
the (segment, via) pair xchecks clean.
Usage: session_gnd4.py <in> <out> <R|L> <pad1,pad2,...>"""
import os, sys
import numpy as np
import pcbnew as p
from xcheck import XCheck

MM = 1e6
SRC, OUT, SIDE = sys.argv[1], sys.argv[2], sys.argv[3]
PADS = sys.argv[4].split(',')
LAYID = {'F': p.F_Cu, 'B': p.B_Cu}

b = p.LoadBoard(SRC)
xc = XCheck(b)
padmap = {}
for fp in b.GetFootprints():
    for pad in fp.Pads():
        padmap[f"{fp.GetReference()}.{pad.GetNumber()}"] = pad

for lbl in PADS:
    pad = padmap[lbl]
    pos = pad.GetPosition(); cx, cy = pos.x / MM, pos.y / MM
    layname = 'B' if lbl.startswith('JINT') else 'F'
    if lbl.startswith('JINT'):
        nin = np.array([-0.9817, 0.1906]) if SIDE == 'R' else np.array([0.9817, 0.1906])
        side_vec = np.array([0.1906, 0.9817]) if SIDE == 'R' else np.array([-0.1906, 0.9817])
        cands = []
        for d in (2.05, 2.30, 2.60, 2.90, 3.20):
            for lat in (0.0, 0.30, -0.30, 0.55, -0.55, 0.80, -0.80):
                cands.append((d, lat))
    else:
        nin = np.array([0.0, 1.0]); side_vec = np.array([1.0, 0.0])
        cands = [(d, lat) for d in (1.2, 1.6, 2.0, 2.4) for lat in (0.0, 0.5, -0.5, 1.0, -1.0, 1.5, -1.5)]
    done = False
    for (d, lat) in cands:
        vx = cx + nin[0] * d + side_vec[0] * lat
        vy = cy + nin[1] * d + side_vec[1] * lat
        seg = [(layname, cx, cy, round(float(vx), 3), round(float(vy), 3), 0.20)]
        viol = xc.check('GND', seg, [(round(float(vx), 3), round(float(vy), 3))], margin=0.001)
        if viol: continue
        nt = p.PCB_TRACK(b)
        nt.SetStart(p.VECTOR2I(int(round(cx * MM)), int(round(cy * MM))))
        nt.SetEnd(p.VECTOR2I(int(round(vx * MM)), int(round(vy * MM))))
        nt.SetWidth(int(0.20 * MM)); nt.SetLayer(LAYID[layname]); nt.SetNet(b.FindNet('GND'))
        b.Add(nt)
        nv = p.PCB_VIA(b)
        nv.SetPosition(p.VECTOR2I(int(round(vx * MM)), int(round(vy * MM))))
        nv.SetWidth(int(0.6 * MM)); nv.SetDrill(int(0.3 * MM))
        nv.SetLayerPair(p.F_Cu, p.B_Cu); nv.SetNet(b.FindNet('GND'))
        b.Add(nv)
        xc = XCheck(b)
        print(f"{lbl}: stitch via at ({vx:.3f},{vy:.3f}) d={d} lat={lat}", flush=True)
        done = True
        break
    if not done:
        print(f"{lbl}: NO clean stitch found — aborting")
        p.SaveBoard(OUT + '.partial', b); sys.exit(1)

zf = p.ZONE_FILLER(b); zf.Fill(b.Zones())
p.SaveBoard(OUT, b)
print("saved", OUT)
