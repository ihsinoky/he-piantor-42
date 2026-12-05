import pcbnew as p
from stage_common import compute_terminals, apply_rip
b = p.LoadBoard("work-swdio1.kicad_pcb")
RECT = (79.30, 122.15, 80.05, 122.35)
terminals, removals, modifications, additions, via_removals = compute_terminals(b, {'SWDCLK'}, RECT)
print(f"rip: {len(removals)} tracks, {len(via_removals)} vias, {len(modifications)} mods, {len(terminals)} terminals")
apply_rip(b, terminals, removals, modifications, additions, via_removals)
zf = p.ZONE_FILLER(b); zf.Fill(b.Zones())
p.SaveBoard("work-swdio2.kicad_pcb", b)
print("saved work-swdio2.kicad_pcb")
