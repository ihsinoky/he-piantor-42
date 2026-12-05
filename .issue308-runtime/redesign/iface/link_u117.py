import sys
import pcbnew as p
from xcheck import XCheck
MM = 1e6
b = p.LoadBoard("work-en0m3.kicad_pcb")
xc = XCheck(b)
CANDS = [
  [('F', 76.075, 124.000, 76.400, 125.400, 0.05)],
  [('F', 76.075, 124.000, 76.400, 125.400, 0.10)],
  [('F', 76.075, 124.000, 76.075, 125.000, 0.10), ('F', 76.075, 125.000, 76.400, 125.400, 0.10)],
  [('F', 76.075, 124.000, 76.500, 124.600, 0.10), ('F', 76.500, 124.600, 76.400, 125.400, 0.10)],
]
for i, cand in enumerate(CANDS):
    viol = xc.check('MUX_EN0', cand, [], margin=0.001)
    print("cand", i, "viol:", viol[:3] if viol else "clean")
