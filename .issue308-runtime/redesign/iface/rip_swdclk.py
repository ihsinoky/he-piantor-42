import pcbnew as p
from stage_common import compute_terminals, apply_rip
MM = 1e6
b = p.LoadBoard("work-g5.kicad_pcb")
RECT = (77.5, 121.8, 82.6, 126.3)
terminals, removals, modifications, additions, via_removals = compute_terminals(b, {'SWDCLK'}, RECT)
print("terminals:", [(n, round(x,2), round(y,2)) for (n, l, x, y, w) in terminals], "removals:", len(removals), "mods:", len(modifications), "adds:", len(additions), "vias:", len(via_removals))
apply_rip(b, terminals, removals, modifications, additions, via_removals)
zf = p.ZONE_FILLER(b); zf.Fill(b.Zones())
p.SaveBoard("work-g6.kicad_pcb", b)
print("saved work-g6.kicad_pcb")
