import sys
import pcbnew as p
MM = 1e6
LAYN = {p.F_Cu: 'F', p.In2_Cu: 'In2', p.B_Cu: 'B'}
fn, NET = sys.argv[1], sys.argv[2]
b = p.LoadBoard(fn)
seen = set()
for t in b.GetTracks():
    if str(t.GetNetname()) != NET: continue
    s = t.GetStart(); e = t.GetEnd()
    if t.Type() == p.PCB_VIA_T:
        if 74.2 < s.x/MM < 75.6 and 123.9 < s.y/MM < 126.6: print("VIA", round(s.x/MM,3), round(s.y/MM,3))
        continue
    if 74.2 < s.x/MM < 75.6 and 123.9 < s.y/MM < 126.6 and 74.2 < e.x/MM < 75.6 and 123.9 < e.y/MM < 126.6:
        key = (LAYN.get(t.GetLayer(), '?'), round(s.x/MM,3), round(s.y/MM,3), round(e.x/MM,3), round(e.y/MM,3))
        if key not in seen: seen.add(key); print(key, "w", round(t.GetWidth()/MM,2))
