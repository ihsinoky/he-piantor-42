import pcbnew as p
from xcheck import XCheck
MM = 1e6
b = p.LoadBoard("work-g3.kicad_pcb")
xc = XCheck(b)
A = [('F', 75.900, 125.500, 75.500, 125.900, 0.05), ('F', 75.500, 125.900, 74.450, 125.900, 0.05)]
B = [('F', 79.250, 121.350, 78.850, 121.750, 0.05)]
C = [('F', 79.250, 124.450, 79.250, 125.100, 0.05), ('F', 79.250, 125.100, 79.650, 124.850, 0.05)]
for name, cand in [('A', A), ('B', B), ('C', C)]:
    viol = xc.check('GND', cand, [], margin=0.001)
    print(name, viol[:3] if viol else "clean")
