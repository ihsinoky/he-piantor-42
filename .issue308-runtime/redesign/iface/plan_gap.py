import pcbnew as p
from xcheck import XCheck
MM = 1e6
b = p.LoadBoard("work-g16.kicad_pcb")
xc = XCheck(b)
for name, seg in [('G1', [('In2', 78.140, 124.020, 78.020, 124.420, 0.1)]),
                  ('G2', [('In2', 78.160, 124.000, 78.040, 124.450, 0.1)]),
                  ('G3', [('In2', 78.200, 123.980, 78.060, 124.480, 0.1)])]:
    viol = xc.check('SWDIO', seg, [], margin=0.001)
    print(name, viol[:3] if viol else "clean")
