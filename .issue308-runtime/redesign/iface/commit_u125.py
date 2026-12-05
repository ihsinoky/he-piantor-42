import pcbnew as p
MM = 1e6
b = p.LoadBoard("work-se8.kicad_pcb")
nt = p.PCB_TRACK(b)
nt.SetStart(p.VECTOR2I(int(79.25*MM), int(124.45*MM)))
nt.SetEnd(p.VECTOR2I(int(79.25*MM), int(125.10*MM)))
nt.SetWidth(int(0.05*MM)); nt.SetLayer(p.F_Cu); nt.SetNet(b.FindNet('GND'))
b.Add(nt)
zf = p.ZONE_FILLER(b); zf.Fill(b.Zones())
p.SaveBoard("work-g3.kicad_pcb", b)
print("saved work-g3.kicad_pcb")
