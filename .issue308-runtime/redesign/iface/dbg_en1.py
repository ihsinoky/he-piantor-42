import pcbnew as p
MM = 1e6
b = p.LoadBoard("/home/hatch/workspace/projects/he-piantor-interfacedesign/hardware/kicad/qualification/issue-292-wmain/wmain.kicad_pcb")
LAYN = {0:'F',4:'In1',6:'In2',2:'B'}
segs = []
for t in b.GetTracks():
    if str(t.GetNetname()) != 'MUX_EN1': continue
    if t.Type() == p.PCB_VIA_T:
        pos = t.GetPosition(); segs.append(('via', pos.x/MM, pos.y/MM))
    else:
        s, e = t.GetStart(), t.GetEnd()
        segs.append((LAYN[t.GetLayer()], s.x/MM, s.y/MM, e.x/MM, e.y/MM))
for s in segs: print(s)
print(len(segs), "items")
