import pcbnew as p
from xcheck import XCheck
MM = 1e6
b = p.LoadBoard("work-g14.kicad_pcb")
xc = XCheck(b)
clean = []
x = 81.1
while x <= 82.7:
    y = 121.85
    while y <= 122.4:
        if not xc.check('SWDCLK', [], [(round(x,2), round(y,2))], margin=0.001):
            clean.append((round(x,2), round(y,2)))
        y += 0.05
    x += 0.05
print("clean:", clean)
# In2 eastward extension feasibility
I2 = [('In2', 80.350, 122.050, 81.600, 122.050, 0.1)]
viol = xc.check('SWDCLK', I2, [], margin=0.001)
print("In2 ext:", viol[:2] if viol else "clean")
