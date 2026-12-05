import sys
import pcbnew as p
from xcheck import XCheck
MM = 1e6
b = p.LoadBoard("work-en0m2.kicad_pcb")
xc = XCheck(b)
viol = xc.check('MUX_EN0', [], [(76.4, 125.4)], margin=0.001)
print("via (76.4,125.4):", viol[:2] if viol else "clean")
# EN0 pad coordinates
for fp in b.GetFootprints():
    for pad in fp.Pads():
        if str(pad.GetNetname()) == 'MUX_EN0':
            pos = pad.GetPosition()
            print("EN0 pad", fp.GetReference(), pad.GetNumber(), round(pos.x/MM, 3), round(pos.y/MM, 3))
if not viol and '--commit' in sys.argv:
    v = p.PCB_VIA(b)
    v.SetPosition(p.VECTOR2I(int(76.4*MM), int(125.4*MM)))
    v.SetWidth(int(0.6*MM)); v.SetDrill(int(0.3*MM))
    v.SetLayerPair(p.F_Cu, p.B_Cu); v.SetNet(b.FindNet('MUX_EN0'))
    b.Add(v)
    zf = p.ZONE_FILLER(b); zf.Fill(b.Zones())
    p.SaveBoard("work-en0m3.kicad_pcb", b)
    print("saved work-en0m3.kicad_pcb")
