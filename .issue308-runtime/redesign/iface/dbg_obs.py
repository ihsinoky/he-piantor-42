import pcbnew as p
MM = 1e6
b = p.LoadBoard("work-gndl8c.kicad_pcb")
LAYN = {p.F_Cu: 'F', p.In2_Cu: 'In2', p.B_Cu: 'B'}
seen = set()
for t in b.GetTracks():
    net = str(t.GetNetname())
    if net in ('GND',): continue
    lay = t.GetLayer()
    if lay not in LAYN: continue
    s = t.GetStart(); e = t.GetEnd()
    pts = [(s.x/MM, s.y/MM), (e.x/MM, e.y/MM)]
    if t.Type() == p.PCB_VIA_T: pts = [(s.x/MM, s.y/MM)]
    if all(79.0 < x < 82.2 and 89.5 < y < 99.5 for (x, y) in pts) or any(79.0 < x < 82.2 and 89.5 < y < 99.5 for (x, y) in pts):
        key = (net, LAYN[lay], tuple((round(x,2), round(y,2)) for (x, y) in pts))
        if key not in seen:
            seen.add(key)
            print(key)
