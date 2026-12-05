import pcbnew as p
from xcheck import XCheck
MM = 1e6
b = p.LoadBoard("work-se5.kicad_pcb")
xc = XCheck(b)
found = []
x = 80.9
while x <= 82.6:
    y = 124.0
    while y <= 126.4:
        v = xc.check('SWDIO', [], [(round(x,2), round(y,2))], margin=0.001)
        if not v: found.append((round(x,2), round(y,2)))
        y += 0.1
    x += 0.1
print("pockets:", found[:20], "total", len(found))
