import pcbnew as p
from stage_common import compute_terminals, apply_rip
b = p.LoadBoard("work-west.kicad_pcb")
RECT = (78.0, 121.8, 82.6, 126.0)
RIPNETS = {'VBAT_GATE_M', 'SWDCLK', 'SYS_3V3', 'RESET_N', 'GND'}
terminals, removals, modifications, additions, via_removals = compute_terminals(b, RIPNETS, RECT)
print(f"rip: {len(removals)} tracks, {len(via_removals)} vias, {len(modifications)} mods, {len(terminals)} terminals")
apply_rip(b, terminals, removals, modifications, additions, via_removals)
zf = p.ZONE_FILLER(b); zf.Fill(b.Zones())
p.SaveBoard("work-se0.kicad_pcb", b)
print("saved work-se0.kicad_pcb")
