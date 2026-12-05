import pcbnew as p
from xcheck import XCheck
b = p.LoadBoard("work-ne3.kicad_pcb")
xc = XCheck(b)
for (x, y, vx, vy) in [(110.6, 96.8, 110.6, 98.02), (112.6, 96.8, 112.6, 98.3)]:
    seg = [('F', x, y, vx, vy, 0.30)]
    viol = xc.check('GND', seg, [(vx, vy)], margin=0.001)
    print((vx, vy), "violations:", len(viol))
    for v in viol[:6]: print("   ", v)
