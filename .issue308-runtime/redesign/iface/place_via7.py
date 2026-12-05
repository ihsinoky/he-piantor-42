import sys
import pcbnew as p
from xcheck import XCheck
MM = 1e6
b = p.LoadBoard("work-gndl8b.kicad_pcb")
xc = XCheck(b)
for (x, y) in [(81.400, 91.075), (81.375, 91.050), (81.450, 91.125), (81.350, 91.100), (81.475, 91.050)]:
    viol = xc.check('GND', [], [(x, y)], margin=0.001)
    print((x, y), "viol:", viol[:2] if viol else "clean")
