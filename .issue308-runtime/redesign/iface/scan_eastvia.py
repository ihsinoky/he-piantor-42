import pcbnew as p
from xcheck import XCheck
MM = 1e6
b = p.LoadBoard("work-g14.kicad_pcb")
xc = XCheck(b)
clean = []
x = 80.8
while x <= 81.05:
    y = 121.9
    while y <= 122.25:
        if not xc.check('SWDCLK', [], [(round(x,2), round(y,2))], margin=0.001):
            clean.append((round(x,2), round(y,2)))
        y += 0.05
    x += 0.05
print("clean:", clean)
