import pcbnew as p
from xcheck import XCheck
MM = 1e6
b = p.LoadBoard("work-g5.kicad_pcb")
xc = XCheck(b)
P1 = [('F', 79.250, 124.450, 79.000, 124.150, 0.05), ('F', 79.000, 124.150, 78.400, 124.150, 0.05), ('F', 78.400, 124.150, 78.100, 124.450, 0.05)]
P2 = [('F', 79.250, 124.450, 79.050, 124.200, 0.05), ('F', 79.050, 124.200, 78.450, 124.200, 0.05), ('F', 78.450, 124.200, 78.100, 124.450, 0.05)]
for name, cand in [('P1', P1), ('P2', P2)]:
    viol = xc.check('GND', cand, [], margin=0.001)
    print(name, viol[:3] if viol else "clean")
