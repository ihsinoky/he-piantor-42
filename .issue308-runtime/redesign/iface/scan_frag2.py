import pcbnew as p
from xcheck import XCheck
MM = 1e6
b = p.LoadBoard("work-g5.kicad_pcb")
xc = XCheck(b)
for (x, y) in [(79.25, 125.6), (79.25, 125.9), (79.0, 125.6), (78.3, 122.1), (78.15, 122.05), (78.4, 121.9), (78.2, 121.7)]:
    viol = xc.check('GND', [], [(x, y)], margin=0.001)
    print((x, y), viol[:2] if viol else "clean")
# link segment candidates
L1 = [('F', 79.250, 125.100, 79.250, 125.600, 0.05)]
L2 = [('F', 78.550, 122.050, 78.300, 122.100, 0.05)]
for name, cand in [('L1', L1), ('L2', L2)]:
    viol = xc.check('GND', cand, [], margin=0.001)
    print(name, viol[:2] if viol else "clean")
