import pcbnew as p
MM = 1e6
LAYN = {p.F_Cu: 'F', p.In2_Cu: 'In2', p.B_Cu: 'B'}
b = p.LoadBoard("cleanup.kicad_pcb")
for t in b.GetTracks():
    if str(t.GetNetname()) != 'SWDIO': continue
    s = t.GetStart(); e = t.GetEnd()
    sx, sy, ex, ey = s.x/MM, s.y/MM, e.x/MM, e.y/MM
    if t.Type() == p.PCB_VIA_T:
        if 78 < sx < 87 and 121 < sy < 128: print("VIA", round(sx,3), round(sy,3))
        continue
    if (78 < sx < 87 and 121 < sy < 128) or (78 < ex < 87 and 121 < ey < 128):
        print(LAYN.get(t.GetLayer(), '?'), (round(sx,3), round(sy,3)), "->", (round(ex,3), round(ey,3)), "w", round(t.GetWidth()/MM,2))
