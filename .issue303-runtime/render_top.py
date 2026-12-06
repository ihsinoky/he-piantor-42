#!/usr/bin/env python3
"""Top-view render of pwr-row.kicad_pcb -> render-pwr-row-top.png.
Draws stored zone fills, pads, tracks/vias, Edge.Cuts (outline +
fin slots) and F.SilkS geometry from the as-saved board with PIL.
(Board has no 3D models, so kicad-cli's 3D render is not usable.)"""
import pcbnew
from PIL import Image, ImageDraw

ROOT = "/home/hatch/workspace/projects/he-piantor-pwrrow"
DIR = ROOT + "/hardware/kicad/qualification/issue-303-pwr"
b = pcbnew.LoadBoard(DIR + "/pwr-row.kicad_pcb")

S = 16.0            # px per mm
PAD = 4.0           # mm margin
W = int((176.0 + 2 * PAD) * S)
H = int((15.4 + 2 * PAD) * S)

def X(x):
    return (x / 1e6 + PAD) * S

def Y(y):
    return (y / 1e6 + PAD) * S

img = Image.new("RGB", (W, H), (24, 24, 24))
dr = ImageDraw.Draw(img)
dr.rectangle([X(0), Y(0), X(176e6), Y(15.4e6)], fill=(16, 78, 52))

COPPER = (216, 164, 65)
COPPER_D = (176, 128, 44)

# zone fills (stored)
for z in b.Zones():
    filled = z.GetFilledPolysList(pcbnew.F_Cu)
    for oi in range(filled.OutlineCount()):
        chain = filled.Outline(oi)
        pts = []
        for pi in range(chain.PointCount()):
            p = chain.CPoint(pi)
            pts.append((X(p.x), Y(p.y)))
        if len(pts) >= 3:
            dr.polygon(pts, fill=COPPER_D)

# tracks and vias
for t in b.GetTracks():
    if t.Type() == pcbnew.PCB_VIA_T:
        p = t.GetPosition()
        r = t.GetWidth() / 1e6 * S / 2
        dr.ellipse([X(p.x) - r, Y(p.y) - r, X(p.x) + r, Y(p.y) + r],
                   fill=COPPER)
        rd = t.GetDrill() / 1e6 * S / 2
        dr.ellipse([X(p.x) - rd, Y(p.y) - rd, X(p.x) + rd, Y(p.y) + rd],
                   fill=(16, 78, 52))
    else:
        s, e = t.GetStart(), t.GetEnd()
        wpx = max(1.0, t.GetWidth() / 1e6 * S)
        dr.line([X(s.x), Y(s.y), X(e.x), Y(e.y)], fill=COPPER, width=int(wpx))

# pads
for fp in b.GetFootprints():
    for pad in fp.Pads():
        bb = pad.GetBoundingBox()
        dr.rectangle([X(bb.GetX()), Y(bb.GetY()),
                      X(bb.GetX() + bb.GetWidth()),
                      Y(bb.GetY() + bb.GetHeight())], fill=COPPER)

# fin slots (holes) over the copper, then all Edge.Cuts as outlines
for d in b.GetDrawings():
    if d.GetLayer() != pcbnew.Edge_Cuts:
        continue
    s, e = d.GetStart(), d.GetEnd()
    dr.line([X(s.x), Y(s.y), X(e.x), Y(e.y)], fill=(250, 204, 21), width=2)
# slot interiors: repaint board-slot darkness inside the three slots
for (x0, y0, x1, y1) in [(5.35, 3.2, 8.0, 12.2), (59.85, 3.2, 62.5, 12.2),
                         (114.35, 3.2, 117.0, 12.2)]:
    dr.rectangle([X(x0 * 1e6), Y(y0 * 1e6), X(x1 * 1e6), Y(y1 * 1e6)],
                 fill=(24, 24, 24), outline=(250, 204, 21), width=2)

# silkscreen shapes (rects/text bounding marks)
for d in b.GetDrawings():
    if d.GetLayer() == pcbnew.F_SilkS and d.Type() == pcbnew.PCB_SHAPE_T:
        bb = d.GetBoundingBox()
        dr.rectangle([X(bb.GetX()), Y(bb.GetY()),
                      X(bb.GetX() + bb.GetWidth()),
                      Y(bb.GetY() + bb.GetHeight())],
                     outline=(230, 230, 230), width=1)

img.save(DIR + "/render-pwr-row-top.png")
print("render written", img.size)
