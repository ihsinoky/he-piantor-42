import pcbnew as p
from xcheck import XCheck
MM = 1e6
b = p.LoadBoard("work-swdio2.kicad_pcb")
xc = XCheck(b)
found = []
x = 79.55
while x <= 80.15:
    y = 122.70
    while y <= 123.10:
        v = xc.check('SWDIO', [], [(round(x,3), round(y,3))], margin=0.001)
        if not v:
            found.append((round(x,3), round(y,3))); print("VIA OK", found[-1])
        y += 0.05
    x += 0.05
print("total", len(found))
