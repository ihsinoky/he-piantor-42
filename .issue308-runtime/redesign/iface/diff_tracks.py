import sys
import pcbnew as p
MM = 1e6
def items(fn):
    b = p.LoadBoard(fn)
    out = {}
    for t in b.GetTracks():
        s = t.GetStart(); e = t.GetEnd()
        key = (str(t.GetNetname()), t.GetLayer(),
               round(s.x/MM, 3), round(s.y/MM, 3), round(e.x/MM, 3), round(e.y/MM, 3), round(t.GetWidth()/MM, 3))
        out[key] = out.get(key, 0) + 1
    return out
a = items(sys.argv[1]); bb = items(sys.argv[2])
for k in sorted(bb):
    if bb[k] > a.get(k, 0):
        print("ADDED", k)
for k in sorted(a):
    if a[k] > bb.get(k, 0):
        print("REMOVED", k)
