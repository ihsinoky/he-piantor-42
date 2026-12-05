import pcbnew as p
from xcheck import XCheck
MM = 1e6
b = p.LoadBoard("work-g14.kicad_pcb")
xc = XCheck(b)
I2 = [('In2', 80.900, 122.050, 80.900, 122.400, 0.1)]
viol = xc.check('SWDCLK', I2, [(80.9, 122.4)], margin=0.001)
print("SWDCLK east via (80.9,122.4)+In2 link:", viol[:3] if viol else "clean")
for (x, y) in [(79.45, 123.3), (79.55, 123.35), (79.35, 123.4), (79.6, 123.45)]:
    viol = xc.check('SYS_3V3', [], [(x, y)], margin=0.001)
    print("SYS", (x, y), viol[:2] if viol else "clean")
