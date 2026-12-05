import sys
import pcbnew as p
from xcheck import XCheck
MM = 1e6
b = p.LoadBoard("work-gndl8.kicad_pcb")
# find the orphan via exact position
for t in b.GetTracks():
    if t.Type() == p.PCB_VIA_T and str(t.GetNetname()) == 'GND':
        pos = t.GetPosition()
        if 83.0 < pos.x/MM < 84.3 and 88.8 < pos.y/MM < 89.2:
            print("orphan via at", pos.x/MM, pos.y/MM)
xc = XCheck(b)
for cand in [[('B', 82.336, 89.606, 82.431, 89.115, 0.20), ('B', 82.431, 89.115, 83.650, 89.000, 0.20)],
             [('B', 82.336, 89.606, 82.900, 89.300, 0.20), ('B', 82.900, 89.300, 83.650, 89.000, 0.20)],
             [('B', 82.336, 89.606, 83.650, 89.000, 0.20)]]:
    viol = xc.check('GND', cand, [], margin=0.001)
    print("cand", cand[0][3:5], "viol:", viol[:2] if viol else "clean")
