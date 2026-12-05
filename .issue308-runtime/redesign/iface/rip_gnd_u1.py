import pcbnew as p
from stage_common import compute_terminals, apply_rip
b = p.LoadBoard("work-en0m3.kicad_pcb")
RECT = (75.4, 123.7, 78.1, 125.3)
terminals, removals, modifications, additions, via_removals = compute_terminals(b, {'GND'}, RECT)
print(f"rip: {len(removals)} tracks, {len(via_removals)} vias, {len(modifications)} mods, {len(additions)} additions, {len(terminals)} terminals")
apply_rip(b, terminals, removals, modifications, additions, via_removals)
zf = p.ZONE_FILLER(b); zf.Fill(b.Zones())
p.SaveBoard("work-en0m4.kicad_pcb", b)
print("saved work-en0m4.kicad_pcb")
