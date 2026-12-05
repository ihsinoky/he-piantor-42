import pcbnew as p
from xcheck import XCheck
MM = 1e6
b = p.LoadBoard("work-g16.kicad_pcb")
xc = XCheck(b)
SEG = [('F', 79.450, 122.900, 80.200, 122.850, 0.1),
       ('F', 80.200, 122.850, 81.500, 122.900, 0.1),
       ('B', 81.500, 122.900, 82.400, 123.600, 0.1),
       ('B', 82.400, 123.600, 83.150, 124.075, 0.1)]
viol = xc.check('SWDIO', SEG, [(81.5, 122.9)], margin=0.001)
print(viol[:4] if viol else "clean")
