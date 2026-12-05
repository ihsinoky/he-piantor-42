import pcbnew as p
from xcheck import XCheck
MM = 1e6
b = p.LoadBoard("work-se.kicad_pcb")
xc = XCheck(b)
for fp in b.GetFootprints():
    if str(fp.GetReference()) == 'U1':
        for pad in fp.Pads():
            if pad.GetNumber() in ('24', '25', '31', '14', '21'):
                pos = pad.GetPosition()
                x, y = round(pos.x/MM,3), round(pos.y/MM,3)
                viol = xc.check('GND', [], [(x, y)], margin=0.001)
                print("U1." + pad.GetNumber(), (x, y), "via-at-centre:", viol[:2] if viol else "clean")
