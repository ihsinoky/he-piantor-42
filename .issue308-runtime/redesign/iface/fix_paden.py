import pcbnew as p
MM = 1e6
b = p.LoadBoard("work-g18.kicad_pcb")
n = 0
for t in b.GetTracks():
    if str(t.GetNetname()) != 'PAD_EN' or t.Type() == p.PCB_VIA_T: continue
    s = t.GetStart()
    if abs(s.x/MM - 89.45) < 0.005 and abs(s.y/MM - 132.6) < 0.005:
        t.SetStart(p.VECTOR2I(int(90.85*MM), int(132.6*MM))); n += 1
print("shortened copies:", n)
b.Save("work-g19.kicad_pcb")
