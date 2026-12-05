import pcbnew as p
from xcheck import XCheck
MM = 1e6
b = p.LoadBoard("work-g5.kicad_pcb")
xc = XCheck(b)
for (x, y) in [(78.7, 121.9), (78.6, 122.0), (78.8, 121.8), (80.5, 125.25), (80.65, 125.4), (81.0, 125.7), (79.8, 124.85)]:
    viol = xc.check('GND', [], [(x, y)], margin=0.001)
    print((x, y), viol[:2] if viol else "clean")
