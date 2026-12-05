import pcbnew as p
MM = 1e6
b = p.LoadBoard("work-gndl8.kicad_pcb")
n = 0
for t in list(b.GetTracks()):
    if t.Type() == p.PCB_VIA_T and str(t.GetNetname()) == 'GND':
        pos = t.GetPosition()
        if abs(pos.x/MM - 85.0) < 0.01 and abs(pos.y/MM - 92.4) < 0.01:
            b.Remove(t); n += 1
print("removed", n)
zf = p.ZONE_FILLER(b); zf.Fill(b.Zones())
p.SaveBoard("work-gndl8b.kicad_pcb", b)
