import pcbnew as p
from xcheck import XCheck
MM = 1e6
b = p.LoadBoard("work-g16.kicad_pcb")
xc = XCheck(b)
def via(net, x, y):
    v = xc.check(net, [], [(x, y)], margin=0.001)
    print("via", net, (x, y), v[:2] if v else "clean")
    return not v
def seg(net, s):
    v = xc.check(net, s, [], margin=0.001)
    print("seg", net, s[0][1:], v[:2] if v else "clean")
    return not v
ok = True
ok &= via('GND', 78.25, 125.05)
ok &= via('SWDCLK', 79.45, 122.25)
ok &= seg('SWDCLK', [('F', 80.750, 124.500, 82.550, 126.300, 0.1)])
ok &= via('GND', 81.25, 125.9)
print("ALL CLEAN" if ok else "SOME BLOCKED")
