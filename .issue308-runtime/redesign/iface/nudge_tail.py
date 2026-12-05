import pcbnew as p
MM = 1e6
b = p.LoadBoard("work-g17.kicad_pcb")
MOVES = {(88.9, 132.7): (88.9, 132.75), (89.0, 132.8): (89.0, 132.9),
         (89.05, 132.8): (89.05, 132.9), (89.1, 132.85): (89.1, 132.95),
         (90.55, 132.85): (90.55, 132.95)}
n = 0
for t in b.GetTracks():
    if str(t.GetNetname()) != 'SWDCLK' or t.Type() == p.PCB_VIA_T: continue
    for get, setf in [(t.GetStart, t.SetStart), (t.GetEnd, t.SetEnd)]:
        pt = get(); key = (round(pt.x/MM, 2), round(pt.y/MM, 2))
        if key in MOVES:
            nx, ny = MOVES[key]
            setf(p.VECTOR2I(int(nx*MM), int(ny*MM))); n += 1
print("endpoints moved:", n)
b.Save("work-g18.kicad_pcb")
