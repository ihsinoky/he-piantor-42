import pcbnew as p
from xcheck import XCheck
MM = 1e6
b = p.LoadBoard("work-g5.kicad_pcb")
xc = XCheck(b)
SPUR = [('F', 79.250, 124.800, 79.050, 124.800, 0.05)]
for (x, y) in [(79.05, 124.8), (79.0, 124.9), (79.1, 124.6)]:
    viol = xc.check('GND', SPUR, [(x, y)], margin=0.001)
    print((x, y), viol[:3] if viol else "clean")
