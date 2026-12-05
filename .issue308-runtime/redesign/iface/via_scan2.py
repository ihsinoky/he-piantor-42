import numpy as np
import pcbnew as p
from xcheck import XCheck
b = p.LoadBoard("work-en0p.kicad_pcb")
xc = XCheck(b)
ok = []
for x in np.arange(74.6, 80.41, 0.2):
    for y in np.arange(122.6, 127.41, 0.2):
        if not xc.check('MUX_EN0', [], [(round(float(x), 2), round(float(y), 2))], margin=0.001):
            ok.append((round(float(x), 2), round(float(y), 2)))
print(len(ok), "xcheck-clean via pockets (0.2 grid)")
# cluster summary: print min/max and a coarse map
if ok:
    xs = [q[0] for q in ok]; ys = [q[1] for q in ok]
    print("x range", min(xs), max(xs), "y range", min(ys), max(ys))
    print(ok[:40])
