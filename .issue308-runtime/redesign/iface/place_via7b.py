import pcbnew as p
MM = 1e6
b = p.LoadBoard("work-gndl8b.kicad_pcb")
v = p.PCB_VIA(b)
v.SetPosition(p.VECTOR2I(int(81.400*MM), int(91.075*MM)))
v.SetWidth(int(0.6*MM)); v.SetDrill(int(0.3*MM))
v.SetLayerPair(p.F_Cu, p.B_Cu); v.SetNet(b.FindNet('GND'))
b.Add(v)
zf = p.ZONE_FILLER(b); zf.Fill(b.Zones())
p.SaveBoard("work-gndl8c.kicad_pcb", b)
print("placed via (81.400,91.075), saved work-gndl8c")
