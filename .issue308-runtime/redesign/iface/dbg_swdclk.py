import sys
import pcbnew as p
MM = 1e6
for fn in sys.argv[1:]:
    print("==", fn)
    b = p.LoadBoard(fn)
    for t in b.GetTracks():
        if str(t.GetNetname()) != 'SWDCLK': continue
        s = t.GetStart(); e = t.GetEnd()
        if t.Type() == p.PCB_VIA_T:
            if s.x/MM > 79: print("  VIA", round(s.x/MM,3), round(s.y/MM,3))
        elif t.GetLayer() == p.F_Cu and max(s.x/MM, e.x/MM) > 80.0:
            print("  F", (round(s.x/MM,3), round(s.y/MM,3)), "->", (round(e.x/MM,3), round(e.y/MM,3)), "w", round(t.GetWidth()/MM,2))
