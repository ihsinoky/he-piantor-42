import pcbnew as p
MM = 1e6
for fn in ["/home/hatch/workspace/projects/he-piantor-interfacedesign/hardware/kicad/qualification/issue-299-wwing/17R/wwing-17r.kicad_pcb",
           "/home/hatch/workspace/projects/he-piantor-interfacedesign/hardware/kicad/qualification/issue-292-wmain/wmain.kicad_pcb"]:
    b = p.LoadBoard(fn)
    xs, ys, n = [], [], 0
    for d in b.GetDrawings():
        if d.GetLayer() == p.Edge_Cuts:
            n += 1
            s = d.GetStart(); e = d.GetEnd()
            xs += [s.x/MM, e.x/MM]; ys += [s.y/MM, e.y/MM]
    print(fn.split('/')[-1], "edge items", n, "x", round(min(xs),1), round(max(xs),1), "y", round(min(ys),1), round(max(ys),1))
    bb = b.GetBoardEdgesBoundingBox()
    print("  edges bbox:", bb.GetLeft()/MM, bb.GetTop()/MM, bb.GetRight()/MM, bb.GetBottom()/MM)
