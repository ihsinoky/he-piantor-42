import pcbnew as p
MM = 1e6
b = p.LoadBoard("work-ne.kicad_pcb")
zf = p.ZONE_FILLER(b); zf.Fill(b.Zones())
for z in b.Zones():
    ls = [int(x) for x in z.GetLayerSet().Seq()]
    print("zone", z.GetZoneName(), "net", z.GetNetname(), "rule", z.GetIsRuleArea(), "layers", ls,
          "fills", {lay: z.GetFilledPolysList(lay).OutlineCount() for lay in ls if lay in (0,2,4,6)})
n = 0
for t in b.GetTracks():
    if str(t.GetNetname()) == 'GND' and t.Type() != p.PCB_VIA_T and t.GetLayer() == p.B_Cu:
        s, e = t.GetStart(), t.GetEnd()
        if 104 < s.x/MM < 130 and 74 < s.y/MM < 126: n += 1
print("GND B.Cu tracks in NE window:", n)
