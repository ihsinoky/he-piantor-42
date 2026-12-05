import pcbnew as p
from xcheck import XCheck
MM = 1e6
b = p.LoadBoard("cleanup.kicad_pcb")
for t in b.GetTracks():
    if str(t.GetNetname()) != 'GND' or t.Type() == p.PCB_VIA_T: continue
    s = t.GetStart(); e = t.GetEnd()
    for (px, py) in [(s.x/MM, s.y/MM), (e.x/MM, e.y/MM)]:
        if abs(px - 78.9) < 0.06 and abs(py - 123.95) < 0.06:
            print("cleanup seg touching (78.9,123.95):", (round(s.x/MM,3), round(s.y/MM,3)), "->", (round(e.x/MM,3), round(e.y/MM,3)), "layer", t.GetLayer())
            break
b2 = p.LoadBoard("work-g16.kicad_pcb")
xc = XCheck(b2)
SEG = [('F', 78.550, 122.050, 78.550, 122.200, 0.1),
       ('F', 78.450, 122.300, 78.550, 122.200, 0.1),
       ('F', 78.450, 123.500, 78.450, 122.300, 0.1),
       ('F', 78.900, 123.950, 78.450, 123.500, 0.1)]
v = xc.check('GND', SEG, [(79.1, 124.15)], margin=0.001)
print("g16 chain+via:", v[:4] if v else "clean")
