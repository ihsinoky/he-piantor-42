import numpy as np
import pcbnew as p
from xcheck import XCheck
b = p.LoadBoard("work-gndl3.kicad_pcb")
xc = XCheck(b)
cx, cy = 81.1256, 95.8395
nin = np.array([0.9817, 0.1906]); sv = np.array([-0.1906, 0.9817])
for (d, lat) in [(2.05, 0.0), (2.05, 0.55), (2.6, 0.0), (3.2, 0.0), (3.2, 0.8), (3.8, 0.0), (4.4, 0.0), (2.05, 1.1), (2.6, -1.1)]:
    vx = cx + nin[0]*d + sv[0]*lat; vy = cy + nin[1]*d + sv[1]*lat
    seg = [('B', cx, cy, round(float(vx),3), round(float(vy),3), 0.20)]
    viol = xc.check('GND', seg, [(round(float(vx),3), round(float(vy),3))], margin=0.001)
    print((d, lat), "->", (round(float(vx),2), round(float(vy),2)), "viol:", len(viol), viol[:1] if viol else "")
