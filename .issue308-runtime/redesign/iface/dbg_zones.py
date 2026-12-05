import sys
import pcbnew as p
MM = 1e6
for fn in sys.argv[1:]:
    b = p.LoadBoard(fn)
    print("==", fn)
    for z in b.Zones():
        bb = z.GetBoundingBox()
        print("  zone", str(z.GetNetname()), z.GetLayer(), "bbox", round(bb.GetLeft()/MM,1), round(bb.GetTop()/MM,1), round(bb.GetRight()/MM,1), round(bb.GetBottom()/MM,1), "name", z.GetZoneName())
