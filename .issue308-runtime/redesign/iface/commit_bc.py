import pcbnew as p
MM = 1e6
b = p.LoadBoard("work-g3.kicad_pcb")
def seg(x1, y1, x2, y2, w):
    nt = p.PCB_TRACK(b)
    nt.SetStart(p.VECTOR2I(int(round(x1*MM)), int(round(y1*MM))))
    nt.SetEnd(p.VECTOR2I(int(round(x2*MM)), int(round(y2*MM))))
    nt.SetWidth(int(round(w*MM))); nt.SetLayer(p.F_Cu); nt.SetNet(b.FindNet('GND'))
    b.Add(nt)
seg(79.250, 121.350, 78.850, 121.750, 0.05)
seg(79.250, 125.100, 79.650, 124.850, 0.05)
zf = p.ZONE_FILLER(b); zf.Fill(b.Zones())
p.SaveBoard("work-g5.kicad_pcb", b)
print("saved work-g5.kicad_pcb")
