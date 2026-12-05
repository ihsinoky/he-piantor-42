import pcbnew as p
from xcheck import XCheck
MM = 1e6
b = p.LoadBoard("work-en0m3.kicad_pcb")
xc = XCheck(b)
found = []
x = 75.6
while x <= 77.6:
    y = 122.0
    while y <= 123.6:
        if abs(x - 76.4) < 0.05 and abs(y - 125.4) < 0.05: continue
        viol = xc.check('MUX_EN0', [], [(round(x,2), round(y,2))], margin=0.001)
        if not viol:
            for w in (0.10, 0.05):
                v2 = xc.check('MUX_EN0', [('F', 76.075, 124.000, round(x,2), round(y,2), w)], [], margin=0.001)
                if not v2:
                    found.append((round(x,2), round(y,2), w))
                    print("COMBO via", (round(x,2), round(y,2)), "link w", w, "clean")
        y += 0.1
    x += 0.1
print("combos:", found[:10], "total", len(found))
