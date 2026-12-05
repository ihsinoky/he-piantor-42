import pcbnew as p
MM = 1e6
b = p.LoadBoard("work-se4.kicad_pcb")
nt = p.PCB_TRACK(b)
nt.SetStart(p.VECTOR2I(int(80.8*MM), int(124.55*MM)))
nt.SetEnd(p.VECTOR2I(int(88.9*MM), int(132.65*MM)))
nt.SetWidth(int(0.1*MM)); nt.SetLayer(p.F_Cu); nt.SetNet(b.FindNet('SWDCLK'))
b.Add(nt)
zf = p.ZONE_FILLER(b); zf.Fill(b.Zones())
p.SaveBoard("work-se5.kicad_pcb", b)
print("saved work-se5.kicad_pcb")
