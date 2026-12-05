import pcbnew as p
from xcheck import XCheck
MM = 1e6
b = p.LoadBoard("work-se8.kicad_pcb")
xc = XCheck(b)
CANDS = [
  [('F', 79.250, 124.450, 78.350, 124.650, 0.05)],
  [('F', 79.250, 124.450, 78.350, 124.650, 0.10)],
  [('F', 79.250, 124.450, 78.800, 124.900, 0.05), ('F', 78.800, 124.900, 78.350, 124.650, 0.05)],
  [('F', 79.250, 124.450, 79.250, 125.100, 0.05)],
]
for i, cand in enumerate(CANDS):
    viol = xc.check('GND', cand, [], margin=0.001)
    print("cand", i, viol[:3] if viol else "clean")
