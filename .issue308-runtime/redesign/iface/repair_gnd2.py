import pcbnew as p
MM = 1e6
b = p.LoadBoard("work-gndl10.kicad_pcb")
def at(pos, x, y): return abs(pos.x/MM - x) < 0.01 and abs(pos.y/MM - y) < 0.01
n = 0
for t in b.GetTracks():
    if str(t.GetNetname()) != 'GND' or t.Type() == p.PCB_VIA_T: continue
    s = t.GetStart(); e = t.GetEnd()
    for (px, py, setter) in [(s.x/MM, s.y/MM, 's'), (e.x/MM, e.y/MM, 'e')]:
        if abs(px - 81.050) < 0.01 and abs(py - 98.600) < 0.01:
            if setter == 's': t.SetStart(p.VECTOR2I(int(81.050*MM), int(98.700*MM)))
            else: t.SetEnd(p.VECTOR2I(int(81.050*MM), int(98.700*MM)))
            n += 1; print("track end moved:", t.GetLayer(), (round(px,2), round(py,2)))
print("edits:", n)
zf = p.ZONE_FILLER(b); zf.Fill(b.Zones())
p.SaveBoard("work-gndl10.kicad_pcb", b)
print("saved")
