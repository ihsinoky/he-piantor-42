import pcbnew as p
MM = 1e6
for path in ("/tmp/wmain-cleanup-backup.kicad_pcb", "work-ne2.kicad_pcb"):
    b = p.LoadBoard(path)
    print("==", path)
    for fp in b.GetFootprints():
        if str(fp.GetReference()) == 'JPAD':
            for pad in fp.Pads():
                pos = pad.GetPosition()
                print("  JPAD." + str(pad.GetNumber()), str(pad.GetNetname()), round(pos.x/MM, 2), round(pos.y/MM, 2))
    for t in b.GetTracks():
        if str(t.GetNetname()) != 'GND': continue
        if t.Type() == p.PCB_VIA_T:
            pos = t.GetPosition()
            if 106 < pos.x/MM < 118 and 90 < pos.y/MM < 104: print("  GND via", round(pos.x/MM,2), round(pos.y/MM,2))
        else:
            s, e = t.GetStart(), t.GetEnd()
            if (106 < s.x/MM < 118 and 90 < s.y/MM < 104) or (106 < e.x/MM < 118 and 90 < e.y/MM < 104):
                print("  GND trk L", t.GetLayer(), (round(s.x/MM,2), round(s.y/MM,2)), (round(e.x/MM,2), round(e.y/MM,2)), "w", t.GetWidth()/MM)
