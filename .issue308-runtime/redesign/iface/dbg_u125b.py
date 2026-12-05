import pcbnew as p
MM = 1e6
b = p.LoadBoard("cleanup.kicad_pcb")
LAYN = {p.F_Cu: 'F', p.In2_Cu: 'In2', p.B_Cu: 'B', p.In1_Cu: 'In1'}
for t in b.GetTracks():
    if str(t.GetNetname()) != 'GND': continue
    bb = t.GetBoundingBox()
    if bb.GetRight()/MM < 78.9 or bb.GetLeft()/MM > 79.6 or bb.GetBottom()/MM < 124.1 or bb.GetTop()/MM > 124.8: continue
    s = t.GetStart(); e = t.GetEnd()
    print(LAYN.get(t.GetLayer(), '?'), "via" if t.Type() == p.PCB_VIA_T else "trk", (round(s.x/MM,3), round(s.y/MM,3)), "->", (round(e.x/MM,3), round(e.y/MM,3)), "w", round(t.GetWidth()/MM,2))
