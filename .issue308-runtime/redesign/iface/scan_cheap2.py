import pcbnew as p
from xcheck import XCheck
MM = 1e6
b = p.LoadBoard("work-g16.kicad_pcb")
xc = XCheck(b)
for x in [79.38, 79.40, 79.42, 79.44]:
    v = xc.check('SWDCLK', [], [(x, 122.25)], margin=0.001)
    print("SWDCLK via", x, v[:2] if v else "clean")
for (x, y) in [(80.5, 125.25), (80.65, 125.4), (80.45, 125.15)]:
    v = xc.check('GND', [], [(x, y)], margin=0.001)
    print("GND chain via", (x, y), v[:2] if v else "clean")
