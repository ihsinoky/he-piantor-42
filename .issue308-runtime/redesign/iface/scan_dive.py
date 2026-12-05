import pcbnew as p
from xcheck import XCheck
MM = 1e6
b = p.LoadBoard("work-se0.kicad_pcb")
xc = XCheck(b)
found = []
x = 81.8
while x <= 86.5:
    y = 124.6
    while y <= 128.6:
        v = xc.check('SWDIO', [], [(round(x,2), round(y,2))], margin=0.001)
        if not v: found.append((round(x,2), round(y,2)))
        y += 0.1
    x += 0.1
print("pockets:", found[:20], "total", len(found))
