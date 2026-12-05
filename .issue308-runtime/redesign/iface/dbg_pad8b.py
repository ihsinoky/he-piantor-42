import pcbnew as p
MM = 1e6
b = p.LoadBoard("work-gndl8.kicad_pcb")
def dist(shape, x, y, cap=1.0):
    pt = p.SHAPE_CIRCLE(p.VECTOR2I(int(x*MM), int(y*MM)), int(0.01*MM))
    capn = int(cap*MM)
    if not shape.Collide(pt, capn): return cap
    if shape.Collide(pt, 0): return 0.0
    lo, hi = 0, capn
    while hi - lo > 500:
        mid = (lo + hi)//2
        if shape.Collide(pt, mid): hi = mid
        else: lo = mid
    return hi/MM
for fp in b.GetFootprints():
    if str(fp.GetReference()) == 'JINT_L':
        for pad in fp.Pads():
            if pad.GetNumber() == '8':
                sh = pad.GetEffectiveShape(p.B_Cu)
                bb = sh.BBox()
                print("pad8 bbox", bb.GetLeft()/MM, bb.GetTop()/MM, bb.GetRight()/MM, bb.GetBottom()/MM)
                for (x, y) in [(82.350, 90.350), (83.0, 90.1), (84.0, 89.95), (82.093, 90.853), (83.65, 89.0), (84.755, 89.883)]:
                    print("  dist to", (x, y), round(dist(sh, x, y), 3))
