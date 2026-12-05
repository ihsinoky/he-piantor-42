#!/usr/bin/env python3
"""Extract geometry from the current board files (cleanup Main, natural Wings).
Outputs iface/extract2.json. Board-frame coordinates (mm)."""
import json, math, os, sys
import pcbnew

WT = os.path.expanduser("~/workspace/projects/he-piantor-interfacedesign")
MAIN = f"{WT}/hardware/kicad/qualification/issue-292-wmain/wmain.kicad_pcb"
WR = f"{WT}/hardware/kicad/qualification/issue-299-wwing/17R/wwing-17r.kicad_pcb"
WL = f"{WT}/hardware/kicad/qualification/issue-299-wwing/17L/wwing-17l.kicad_pcb"
MM = 1e6

def outline_pts(board):
    # chain Edge.Cuts segments/arcs into an ordered polygon via SHAPE_POLY_SET
    ps = pcbnew.SHAPE_POLY_SET()
    for d in board.GetDrawings():
        if d.GetLayer() == pcbnew.Edge_Cuts:
            sh = d.GetShape()
            ps.AddShape(sh)
    ps.Simplify()
    out = []
    for oi in range(ps.OutlineCount()):
        ring = ps.Outline(oi)
        pts = [(ring.GetPoint(i).x / MM, ring.GetPoint(i).y / MM) for i in range(ring.PointCount())]
        holes = []
        for hi in range(ps.HoleCount(oi)):
            h = ps.Hole(oi, hi)
            holes.append([(h.GetPoint(i).x / MM, h.GetPoint(i).y / MM) for i in range(h.PointCount())])
        out.append({"ring": pts, "holes": holes})
    return out

def fp_info(fp):
    pos = fp.GetPosition()
    pads = []
    for p in fp.Pads():
        pp = p.GetPosition()
        sz = p.GetSize()
        pads.append({"num": str(p.GetNumber()), "net": p.GetNetname(),
                     "x": pp.x / MM, "y": pp.y / MM,
                     "w": sz.x / MM, "h": sz.y / MM,
                     "layer": "B" if p.IsOnLayer(pcbnew.B_Cu) and not p.IsOnLayer(pcbnew.F_Cu) else ("F" if p.IsOnLayer(pcbnew.F_Cu) and not p.IsOnLayer(pcbnew.B_Cu) else "FB"),
                     "drill": p.GetDrillSize().x / MM,
                     "shape": int(p.GetShape())})
    bb = fp.GetBoundingBox()
    return {"ref": fp.GetReference(), "value": fp.GetValue(),
            "x": pos.x / MM, "y": pos.y / MM, "rot": fp.GetOrientationDegrees(),
            "layer": "B" if fp.GetLayer() == pcbnew.B_Cu else "F",
            "bbox": [bb.GetLeft() / MM, bb.GetTop() / MM, bb.GetRight() / MM, bb.GetBottom() / MM],
            "pads": pads}

def board_info(path):
    b = pcbnew.LoadBoard(path)
    fps = [fp_info(fp) for fp in b.GetFootprints()]
    zones = []
    for z in b.Zones():
        pts = []
        o = None
        for attr in ("GetOutline", "Outline"):
            if hasattr(z, attr):
                try:
                    o = getattr(z, attr)()
                except Exception:
                    o = None
            if o:
                break
        if o and o.OutlineCount():
            ring = o.Outline(0)
            pts = [(ring.GetPoint(i).x / MM, ring.GetPoint(i).y / MM) for i in range(ring.PointCount())]
        zones.append({"net": z.GetNetname(), "layers": [b.GetLayerName(l) for l in z.GetLayerSet().Seq()],
                      "keepout": bool(z.GetIsRuleArea()), "pts": pts})
    return {"outline": outline_pts(b), "fps": fps, "zones": zones,
            "tracks": len(list(b.GetTracks()))}

res = {"main": board_info(MAIN), "wing_r": board_info(WR), "wing_l": board_info(WL)}
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "extract2.json")
json.dump(res, open(out, "w"))
print("wrote", out)
for k, v in res.items():
    print(k, "fps", len(v["fps"]), "tracks", v["tracks"], "zones", len(v["zones"]),
          "outline rings", [(len(o["ring"]), len(o["holes"])) for o in v["outline"]])
