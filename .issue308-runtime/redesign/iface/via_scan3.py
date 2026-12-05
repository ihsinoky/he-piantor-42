import numpy as np
import pcbnew as p
from xcheck import XCheck
b = p.LoadBoard("work-gndl4.kicad_pcb")
xc = XCheck(b)
ok = []
for x in np.arange(82.0, 90.01, 0.2):
    for y in np.arange(82.0, 100.01, 0.2):
        if not xc.check('GND', [], [(round(float(x), 2), round(float(y), 2))], margin=0.001):
            ok.append((round(float(x), 2), round(float(y), 2)))
print(len(ok), "clean pockets")
for q in ok: print(q)
