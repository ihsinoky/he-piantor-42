import pcbnew as p
from xcheck import XCheck
MM = 1e6
b = p.LoadBoard("work-g8.kicad_pcb")
xc = XCheck(b)
for (x, y) in [(79.45, 122.25), (79.5, 122.25), (79.45, 122.2), (80.5, 122.05), (80.6, 122.0), (80.45, 122.1)]:
    viol = xc.check('SWDCLK', [], [(x, y)], margin=0.001)
    print((x, y), viol[:2] if viol else "clean")
# B continuation from (80.5,122.05) to the B chain end (80.9,122.6), and F link (80.75,124.5)->(82.55,126.3)
B1 = [('B', 80.500, 122.050, 80.900, 122.600, 0.1)]
F1 = [('F', 80.750, 124.500, 82.550, 126.300, 0.1)]
I1 = [('In2', 80.350, 122.050, 80.500, 122.050, 0.1)]
for name, cand in [('B1', B1), ('F1', F1), ('I1', I1)]:
    viol = xc.check('SWDCLK', cand, [], margin=0.001)
    print(name, viol[:2] if viol else "clean")
