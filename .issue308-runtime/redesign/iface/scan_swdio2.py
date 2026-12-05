import pcbnew as p
from xcheck import XCheck
MM = 1e6
b = p.LoadBoard("work-west.kicad_pcb")
xc = XCheck(b)
found = []
x = 78.7
while x <= 79.9:
    y = 121.2
    while y <= 122.3:
        v = xc.check('SWDIO', [], [(round(x,2), round(y,2))], margin=0.001)
        if not v:
            found.append((round(x,2), round(y,2))); print("VIA OK", found[-1])
        y += 0.1
    x += 0.1
print("total", len(found))
