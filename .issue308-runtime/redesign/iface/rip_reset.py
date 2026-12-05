import pcbnew as p
from stage_common import compute_terminals, apply_rip
b = p.LoadBoard("work-swdio2.kicad_pcb")
RECT = (79.1, 122.9, 79.7, 123.5)
terminals, removals, modifications, additions, via_removals = compute_terminals(b, {'RESET_N'}, RECT)
print(f"rip: {len(removals)} tracks, {len(via_removals)} vias, {len(modifications)} mods, {len(terminals)} terminals")
apply_rip(b, terminals, removals, modifications, additions, via_removals)
zf = p.ZONE_FILLER(b); zf.Fill(b.Zones())
p.SaveBoard("work-swdio3.kicad_pcb", b)
print("saved work-swdio3.kicad_pcb")
