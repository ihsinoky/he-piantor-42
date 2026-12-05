import pcbnew as p
from xcheck import XCheck
b = p.LoadBoard("work-g16.kicad_pcb")
xc = XCheck(b)
SEG = [('F', 78.550, 122.050, 78.550, 122.200, 0.1),
       ('F', 78.450, 122.300, 78.550, 122.200, 0.1),
       ('F', 78.450, 123.500, 78.450, 122.300, 0.1),
       ('F', 78.900, 123.950, 78.450, 123.500, 0.1),
       ('F', 78.900, 123.950, 79.150, 124.200, 0.1)]
v = xc.check('GND', SEG, [], margin=0.001)
print("chain+link:", v if v else "clean")
