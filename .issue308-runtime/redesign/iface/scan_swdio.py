import pcbnew as p
from xcheck import XCheck
MM = 1e6
b = p.LoadBoard("work-west.kicad_pcb")
xc = XCheck(b)
# JSWD.2 position
for fp in b.GetFootprints():
    for pad in fp.Pads():
        if str(pad.GetNetname()) == 'SWDIO':
            pos = pad.GetPosition()
            print("SWDIO pad", fp.GetReference(), pad.GetNumber(), round(pos.x/MM,3), round(pos.y/MM,3))
found = []
x = 79.9
while x <= 82.2:
    y = 121.6
    while y <= 124.4:
        v = xc.check('SWDIO', [], [(round(x,2), round(y,2))], margin=0.001)
        if not v:
            for w in (0.10, 0.05):
                v2 = xc.check('SWDIO', [('F', 79.450, 122.900, round(x,2), round(y,2), w)], [], margin=0.001)
                if not v2:
                    found.append((round(x,2), round(y,2), w)); print("COMBO", found[-1])
        y += 0.1
    x += 0.1
print("total", len(found))
