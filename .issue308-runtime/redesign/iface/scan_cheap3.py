import pcbnew as p
from xcheck import XCheck
MM = 1e6
b = p.LoadBoard("work-g16.kicad_pcb")
xc = XCheck(b)
for (x, y) in [(79.36, 122.25), (79.37, 122.23), (79.35, 122.27), (79.36, 122.28), (79.34, 122.25)]:
    v = xc.check('SWDCLK', [], [(x, y)], margin=0.001)
    print("SWDCLK via", (x, y), v[:3] if v else "clean")
