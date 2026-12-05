import pcbnew as p
from stage_common import compute_terminals, apply_rip
from xcheck import XCheck
b = p.LoadBoard("work-west.kicad_pcb")
RECT = (78.9, 122.35, 80.3, 123.35)
terminals, removals, modifications, additions, via_removals = compute_terminals(b, {'VBAT_GATE_M'}, RECT)
print(f"rip: {len(removals)} tracks, {len(via_removals)} vias, {len(modifications)} mods, {len(terminals)} terminals")
apply_rip(b, terminals, removals, modifications, additions, via_removals)
xc = XCheck(b)
viol = xc.check('SWDIO', [], [(79.42, 122.80)], margin=0.0)
print("SWDIO via post-rip:", viol[:2] if viol else "clean")
if not viol:
    v = p.PCB_VIA(b)
    v.SetPosition(p.VECTOR2I(int(79.42*1e6), int(122.80*1e6)))
    v.SetWidth(int(0.6*1e6)); v.SetDrill(int(0.3*1e6))
    v.SetLayerPair(p.F_Cu, p.B_Cu); v.SetNet(b.FindNet('SWDIO'))
    b.Add(v)
    zf = p.ZONE_FILLER(b); zf.Fill(b.Zones())
    p.SaveBoard("work-swdio2.kicad_pcb", b)
    print("saved work-swdio2.kicad_pcb")
