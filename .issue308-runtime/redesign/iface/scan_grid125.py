import pcbnew as p
from xcheck import XCheck
MM = 1e6
b = p.LoadBoard("work-g5.kicad_pcb")
xc = XCheck(b)
clean = []
x = 78.55
while x <= 79.55:
    y = 124.0
    while y <= 125.3:
        if not xc.check('GND', [], [(round(x, 2), round(y, 2))], margin=0.001):
            clean.append((round(x, 2), round(y, 2)))
        y += 0.05
    x += 0.05
print("clean pockets:", clean)
