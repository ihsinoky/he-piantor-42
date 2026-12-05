import pcbnew as p
from stage_common import compute_terminals, apply_rip
b = p.LoadBoard("work-g8.kicad_pcb")
RECT = (79.0, 121.5, 81.2, 123.2)
terminals, removals, modifications, additions, via_removals = compute_terminals(b, {'VBAT_GATE_M'}, RECT)
print("terminals:", [(n, round(x,2), round(y,2)) for (n, l, x, y, w) in terminals], "removals:", len(removals), "mods:", len(modifications), "vias:", len(via_removals))
apply_rip(b, terminals, removals, modifications, additions, via_removals)
zf = p.ZONE_FILLER(b); zf.Fill(b.Zones())
p.SaveBoard("work-g10.kicad_pcb", b)
print("saved work-g10.kicad_pcb")
