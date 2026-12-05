import pcbnew as p
from xcheck import XCheck
MM = 1e6
b = p.LoadBoard("work-swdio1.kicad_pcb")
xc = XCheck(b)
found = []
x = 79.30
while x <= 79.75:
    y = 122.78
    while y <= 123.02:
        v = xc.check('SWDIO', [], [(round(x,3), round(y,3))], margin=0.001)
        if not v:
            found.append((round(x,3), round(y,3))); print("VIA OK", found[-1])
        y += 0.04
    x += 0.04
print("total", len(found))
