import sys
import pcbnew as p
MM = 1e6
LAYN = {0:'F',4:'In1',6:'In2',2:'B'}
b = p.LoadBoard(sys.argv[1])
for net in ('MUX_EN0',):
    print("==", net, "in", sys.argv[1])
    for t in b.GetTracks():
        if str(t.GetNetname()) != net: continue
        if t.Type() == p.PCB_VIA_T:
            pos = t.GetPosition(); print("  via", round(pos.x/MM,3), round(pos.y/MM,3))
        else:
            s, e = t.GetStart(), t.GetEnd()
            print("  ", LAYN[t.GetLayer()], (round(s.x/MM,3), round(s.y/MM,3)), (round(e.x/MM,3), round(e.y/MM,3)), "w", round(t.GetWidth()/MM,3))
