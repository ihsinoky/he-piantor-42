#!/usr/bin/env python3
"""Transplant the EN1 haul: items present in board-rf2's MUX_EN1 but absent
from fan8n2 (the graft state) are added to the target board.
Usage: transplant_en1haul.py <target_in> <out>"""
import sys
import pcbnew as p

MM = 1e6
RED = '/home/hatch/workspace/projects/he-piantor-mainredesign/.issue308-runtime/redesign'

def items(path):
    b = p.LoadBoard(path)
    segs, vias = {}, {}
    for t in b.GetTracks():
        if str(t.GetNetname()) != 'MUX_EN1':
            continue
        if t.Type() == p.PCB_VIA_T:
            pos = t.GetPosition()
            vias[(round(pos.x / MM, 3), round(pos.y / MM, 3))] = t
        else:
            s, e = t.GetStart(), t.GetEnd()
            k = (t.GetLayer(), round(s.x / MM, 3), round(s.y / MM, 3),
                 round(e.x / MM, 3), round(e.y / MM, 3), round(t.GetWidth() / MM, 3))
            k2 = (t.GetLayer(), k[3], k[4], k[1], k[2], k[5])
            segs[k] = t
            segs[k2] = t
    return segs, vias

rf2s, rf2v = items(f'{RED}/refanout/board-rf2.kicad_pcb')
f8s, f8v = items(f'{RED}/refanout/fan8n2.kicad_pcb')
haul_segs = {k: t for k, t in rf2s.items() if k not in f8s}
haul_vias = {k: t for k, t in rf2v.items() if k not in f8v}
# dedupe orientation twins
seen, use_segs = set(), []
for k, t in haul_segs.items():
    if id(t) not in seen:
        seen.add(id(t))
        use_segs.append(t)
print(f"haul: {len(use_segs)} segments, {len(haul_vias)} vias")

b = p.LoadBoard(sys.argv[1])
netobj = b.FindNet('MUX_EN1')
existing_s, existing_v = items(sys.argv[1])
added = 0
for t in use_segs:
    s, e = t.GetStart(), t.GetEnd()
    k = (t.GetLayer(), round(s.x / MM, 3), round(s.y / MM, 3), round(e.x / MM, 3), round(e.y / MM, 3), round(t.GetWidth() / MM, 3))
    if k in existing_s:
        continue
    nt = p.PCB_TRACK(b)
    nt.SetStart(s); nt.SetEnd(e)
    nt.SetWidth(t.GetWidth()); nt.SetLayer(t.GetLayer()); nt.SetNet(netobj)
    b.Add(nt)
    added += 1
for (x, y), t in haul_vias.items():
    if (x, y) in existing_v:
        continue
    v = p.PCB_VIA(b)
    v.SetPosition(p.VECTOR2I(int(round(x * MM)), int(round(y * MM))))
    v.SetWidth(int(round(0.6 * MM))); v.SetDrill(int(round(0.3 * MM)))
    v.SetViaType(p.VIATYPE_THROUGH); v.SetNet(netobj)
    b.Add(v)
    added += 1
print("added", added)
zf = p.ZONE_FILLER(b)
zf.Fill(b.Zones())
p.SaveBoard(sys.argv[2], b)
print("saved", sys.argv[2])
