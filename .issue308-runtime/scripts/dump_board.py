#!/usr/bin/env python3
"""Dump a board's full state to JSON: footprints, pads/nets, outline, tracks, zones."""
import sys, json
import pcbnew

def mm(v): return v / 1e6

def main(path, out):
    b = pcbnew.LoadBoard(path)
    d = {"file": path, "footprints": [], "nets": {}, "outline": [], "tracks": 0,
         "vias": 0, "zones": 0, "drawings_edge": 0}
    for code, net in b.GetNetsByNetcode().items():
        d["nets"][str(net.GetNetname())] = code
    for fp in b.GetFootprints():
        f = {"ref": str(fp.GetReference()), "value": str(fp.GetValue()),
             "fp": str(fp.GetFPID().GetLibItemName()),
             "x": mm(fp.GetPosition().x), "y": mm(fp.GetPosition().y),
             "rot": fp.GetOrientationDegrees(),
             "side": "B" if fp.IsFlipped() else "F",
             "dnp": fp.IsDNP(), "pads": []}
        for pad in fp.Pads():
            n = pad.GetNet()
            f["pads"].append({"name": str(pad.GetNumber()),
                              "net": str(n.GetNetname()) if n else "",
                              "x": mm(pad.GetPosition().x), "y": mm(pad.GetPosition().y),
                              "sx": mm(pad.GetSize().x), "sy": mm(pad.GetSize().y),
                              "type": int(pad.GetAttribute()), "drill": mm(pad.GetDrillSize().x)})
        d["footprints"].append(f)
    for t in b.GetTracks():
        if isinstance(t, pcbnew.PCB_VIA): d["vias"] += 1
        else: d["tracks"] += 1
    d["zones"] = b.GetAreaCount()
    # Edge.Cuts drawings
    for dr in b.GetDrawings():
        if dr.GetLayer() == pcbnew.Edge_Cuts:
            d["drawings_edge"] += 1
            s = {"type": int(dr.GetShape())}
            if dr.GetShape() == pcbnew.SHAPE_T_SEGMENT:
                s["a"] = [mm(dr.GetStart().x), mm(dr.GetStart().y)]
                s["b"] = [mm(dr.GetEnd().x), mm(dr.GetEnd().y)]
            elif dr.GetShape() == pcbnew.SHAPE_T_ARC:
                s["start"] = [mm(dr.GetStart().x), mm(dr.GetStart().y)]
                s["mid"] = [mm(dr.GetArcMid().x), mm(dr.GetArcMid().y)]
                s["center"] = [mm(dr.GetCenter().x), mm(dr.GetCenter().y)]
                s["end"] = [mm(dr.GetEnd().x), mm(dr.GetEnd().y)]
            elif dr.GetShape() == pcbnew.SHAPE_T_CIRCLE:
                s["c"] = [mm(dr.GetStart().x), mm(dr.GetStart().y)]
                s["r"] = mm(dr.GetRadius())
            elif dr.GetShape() == pcbnew.SHAPE_T_POLY:
                pts = []
                poly = dr.GetPolyShape()
                for oi in range(poly.OutlineCount()):
                    o = poly.Outline(oi)
                    pts.append([[mm(o.GetPoint(p).x), mm(o.GetPoint(p).y)] for p in range(o.PointCount())])
                s["polys"] = pts
            else:
                s["bbox"] = [mm(dr.GetBoundingBox().GetLeft()), mm(dr.GetBoundingBox().GetTop()),
                             mm(dr.GetBoundingBox().GetRight()), mm(dr.GetBoundingBox().GetBottom())]
            d["outline"].append(s)
    bb = b.GetBoardEdgesBoundingBox()
    d["edges_bbox"] = [mm(bb.GetLeft()), mm(bb.GetTop()), mm(bb.GetRight()), mm(bb.GetBottom())]
    json.dump(d, open(out, "w"), indent=1, sort_keys=True)
    print(f"{path}: {len(d['footprints'])} fps, {d['tracks']} tracks, {d['vias']} vias, "
          f"{d['zones']} zones, {len(d['nets'])} nets, edges_bbox={d['edges_bbox']}")

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
