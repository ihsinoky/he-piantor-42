import pcbnew as p
from stage_common import compute_terminals, apply_rip
b = p.LoadBoard("work-g11.kicad_pcb")
RECT = (78.6, 121.5, 82.6, 126.3)
NETS = {'VBAT_GATE_M', 'SWDIO', 'SWDCLK', 'SYS_3V3'}
terminals, removals, modifications, additions, via_removals = compute_terminals(b, NETS, RECT)
print("terminals:", [(n, round(x,2), round(y,2)) for (n, l, x, y, w) in terminals], "removals:", len(removals), "mods:", len(modifications), "vias:", len(via_removals))
apply_rip(b, terminals, removals, modifications, additions, via_removals)
zf = p.ZONE_FILLER(b); zf.Fill(b.Zones())
p.SaveBoard("work-g12.kicad_pcb", b)
print("saved work-g12.kicad_pcb")
