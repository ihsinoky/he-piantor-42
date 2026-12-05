import pcbnew as p
from stage_common import compute_terminals, apply_rip
b = p.LoadBoard("work-g7.kicad_pcb")
RECT = (79.9, 123.3, 81.8, 125.2)
terminals, removals, modifications, additions, via_removals = compute_terminals(b, {'SWDIO'}, RECT)
print("terminals:", [(n, round(x,2), round(y,2)) for (n, l, x, y, w) in terminals], "removals:", len(removals), "mods:", len(modifications), "vias:", len(via_removals))
apply_rip(b, terminals, removals, modifications, additions, via_removals)
# place SWDCLK via (80.65, 124.35)
MM = 1e6
v = p.PCB_VIA(b)
v.SetPosition(p.VECTOR2I(int(80.65*MM), int(124.35*MM)))
v.SetWidth(int(0.6*MM)); v.SetDrill(int(0.3*MM))
v.SetLayerPair(p.F_Cu, p.B_Cu); v.SetNet(b.FindNet('SWDCLK'))
b.Add(v)
zf = p.ZONE_FILLER(b); zf.Fill(b.Zones())
p.SaveBoard("work-g8.kicad_pcb", b)
print("saved work-g8.kicad_pcb")
