import pcbnew as p
from xcheck import XCheck
MM = 1e6
LAYN = {0:'F',4:'In1',6:'In2',2:'B'}
bc = p.LoadBoard("/tmp/wmain-cleanup-backup.kicad_pcb")
b = p.LoadBoard("work-gndl.kicad_pcb")
xc = XCheck(b)
pads = {}
for fp in bc.GetFootprints():
    if str(fp.GetReference()) in ('U2', 'CVAUX'):
        for pad in fp.Pads():
            if str(pad.GetNetname()) == 'GND':
                pos = pad.GetPosition()
                pads[f"{fp.GetReference()}.{pad.GetNumber()}"] = (pos.x/MM, pos.y/MM)
print("pads:", pads)
for t in bc.GetTracks():
    if str(t.GetNetname()) != 'GND': continue
    if t.Type() == p.PCB_VIA_T:
        pos = t.GetPosition(); px, py = pos.x/MM, pos.y/MM
        near = any(abs(px-x) < 3 and abs(py-y) < 3 for (x, y) in pads.values())
        if near:
            viol = xc.check('GND', [], [(px, py)], margin=0.001)
            print("via", (round(px,2), round(py,2)), "xcheck:", "clean" if not viol else viol[:1])
    else:
        s, e = t.GetStart(), t.GetEnd()
        near = any((abs(s.x/MM-x) < 3 and abs(s.y/MM-y) < 3) or (abs(e.x/MM-x) < 3 and abs(e.y/MM-y) < 3) for (x, y) in pads.values())
        if near:
            seg = [(LAYN[t.GetLayer()], s.x/MM, s.y/MM, e.x/MM, e.y/MM, t.GetWidth()/MM)]
            viol = xc.check('GND', seg, [], margin=0.001)
            print("trk", seg[0], "xcheck:", "clean" if not viol else viol[:1])
