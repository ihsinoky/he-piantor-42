import pcbnew as p
MM = 1e6
for path in ("/tmp/wmain-cleanup-backup.kicad_pcb", "work-gndl.kicad_pcb"):
    b = p.LoadBoard(path)
    found = []
    for t in b.GetTracks():
        if t.Type() == p.PCB_VIA_T and str(t.GetNetname()) == 'FB_3V3':
            pos = t.GetPosition()
            if abs(pos.x/MM - 88.0) < 0.3 and abs(pos.y/MM - 99.3) < 0.3:
                found.append((round(pos.x/MM, 3), round(pos.y/MM, 3)))
    print(path.split('/')[-1], "FB_3V3 via near (88,99.3):", found)
