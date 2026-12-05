import pcbnew as p
MM = 1e6
b = p.LoadBoard("work-gndl9.kicad_pcb")
def near(v, x, y): return abs(v - x) < 0.01 or abs(v - y) < 0.01
def at(pos, x, y): return abs(pos.x/MM - x) < 0.01 and abs(pos.y/MM - y) < 0.01
n = 0
for t in b.GetTracks():
    if str(t.GetNetname()) != 'GND': continue
    if t.Type() == p.PCB_VIA_T:
        if at(t.GetPosition(), 81.425, 91.100):
            t.SetPosition(p.VECTOR2I(int(81.400*MM), int(91.075*MM))); n += 1; print("via1 moved")
        elif at(t.GetPosition(), 81.050, 98.600):
            t.SetPosition(p.VECTOR2I(int(81.050*MM), int(98.700*MM))); n += 1; print("via2 moved")
    else:
        s = t.GetStart(); e = t.GetEnd()
        if at(s, 81.275, 91.250) and at(e, 81.425, 91.100):
            t.SetEnd(p.VECTOR2I(int(81.400*MM), int(91.075*MM))); n += 1; print("F stub re-ended")
        elif at(s, 81.050, 95.475) and at(e, 81.050, 98.600):
            t.SetEnd(p.VECTOR2I(int(81.050*MM), int(98.700*MM))); n += 1; print("F vertical extended")
        elif at(s, 81.050, 98.600) and at(e, 84.350, 98.600):
            t.SetStart(p.VECTOR2I(int(81.050*MM), int(98.700*MM))); n += 1; print("B horizontal re-started")
print("edits:", n)
zf = p.ZONE_FILLER(b); zf.Fill(b.Zones())
p.SaveBoard("work-gndl10.kicad_pcb", b)
print("saved work-gndl10.kicad_pcb")
