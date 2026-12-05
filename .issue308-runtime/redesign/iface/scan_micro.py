import pcbnew as p
from xcheck import XCheck
MM = 1e6
b = p.LoadBoard("work-g14.kicad_pcb")
xc = XCheck(b)
print("SWDCLK pad via:")
for (x, y) in [(79.45, 122.25), (79.47, 122.25), (79.43, 122.22)]:
    viol = xc.check('SWDCLK', [], [(x, y)], margin=0.001)
    print("  ", (x, y), viol[:2] if viol else "clean")
print("SWDCLK east via:")
for (x, y) in [(80.8, 122.05), (80.85, 122.0), (80.75, 122.1), (80.7, 122.05), (80.82, 122.12)]:
    viol = xc.check('SWDCLK', [], [(x, y)], margin=0.001)
    print("  ", (x, y), viol[:2] if viol else "clean")
print("SYS_3V3 via:")
for (x, y) in [(79.45, 123.65), (79.4, 123.6), (79.5, 123.7), (79.42, 123.55)]:
    viol = xc.check('SYS_3V3', [], [(x, y)], margin=0.001)
    print("  ", (x, y), viol[:2] if viol else "clean")
