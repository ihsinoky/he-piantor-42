import pcbnew as p
MM = 1e6
b = p.LoadBoard("cleanup.kicad_pcb")
for fp in b.GetFootprints():
    for pad in fp.Pads():
        if str(pad.GetNetname()) != 'GND': continue
        pos = pad.GetPosition()
        if abs(pos.x/MM - 78.85) < 0.6 and abs(pos.y/MM - 121.75) < 0.6:
            print("PAD", fp.GetReference(), pad.GetNumber(), (round(pos.x/MM,3), round(pos.y/MM,3)), "size", (round(pad.GetSize().x/MM,2), round(pad.GetSize().y/MM,2)))
for t in b.GetTracks():
    if str(t.GetNetname()) != 'GND' or t.Type() == p.PCB_VIA_T: continue
    s = t.GetStart(); e = t.GetEnd()
    # point-segment distance to (78.85,121.75)
    import math
    ax, ay, bx, by = s.x/MM, s.y/MM, e.x/MM, e.y/MM
    px, py = 78.85, 121.75
    dx, dy = bx-ax, by-ay
    L2 = dx*dx + dy*dy
    tt = 0 if L2 == 0 else max(0, min(1, ((px-ax)*dx + (py-ay)*dy)/L2))
    cx, cy = ax + tt*dx, ay + tt*dy
    d = math.hypot(px-cx, py-cy) - t.GetWidth()/MM/2
    if d < 0.02:
        print("TRACK near:", (round(ax,2), round(ay,2)), "->", (round(bx,2), round(by,2)), "layer", t.GetLayer(), "w", round(t.GetWidth()/MM,2), "d", round(d,3))
