#!/usr/bin/env python3
"""Issue #303 row-board checker: series topology + geometry on the
ROUTED pwr-row.kicad_pcb, mirroring board_check.py (bay board).

CORRECTION build (2026-12-07, PO option A): pitch 54.5, board
176.0 x 15.4. Updated from the first row build (pitch 50.5, board
170) after the pass-1 review failed the joint geometry. Changes vs
the first version: outline/centres/slots constants; item 8's end
zone is now "east of BT3's centre + 20.5" (F1 sits west-shifted on
the north strip by design); item 9 no longer expects the joint
lands to overlap -- they now stand on opposite sides of the joint
fin slot, each 0.25 clear, and the bridge is the pour wrapping the
slot (neck probes added under item 10).

Loads the board as saved (no refill, no edits) and asserts:
 1. pad->net map equals the Stage 1 topology (schematic unchanged)
 2. series walk J1.2 -> BT1 -> BT2 -> BT3 -> F1 -> J2 -> J1.1 visits
    each cell exactly once; no net touches both terminals of any cell
 3. outline bbox is exactly 176.0 x 15.4 mm
 4. cell centres; POSITIVE pads span their +26.00 mm face line;
    NEGATIVE ends: ear pad ends 0.25 clear (east) of the fin slot's
    east edge, and that edge sits 0.50 east of the face line (the
    case fin's cell-side face lies ON the face line)
 5. the three fin slots exist in Edge.Cuts at the design coordinates
 6. no footprint pad within 0.2 of a slot rect; no via copper either
 7. tongue strips (N/S long-edge strips): no pad / via inside
 8. F1 / J1 / J2 pads inside the east end region (x >= 163.0)
 9. joint lands stand on opposite sides of their fin slot, each
    >= 0.25 clear of it (the bridge is completed by the pour)
10. all four pours carry stored fill; no stored fill inside the
    slots; bridge pours DO fill the necks N and S of the joint slots
11. board file carries the 0.8 mm thickness edit
"""
import pcbnew

ROOT = "/home/hatch/workspace/projects/he-piantor-pwrrow"
PCB = ROOT + "/hardware/kicad/qualification/issue-303-pwr/pwr-row.kicad_pcb"
b = pcbnew.LoadBoard(PCB)
fails = []

def check(cond, msg):
    print(("PASS " if cond else "FAIL ") + msg)
    if not cond:
        fails.append(msg)

pads = {}   # (ref, pin) -> (netname, x_mm, y_mm, w_mm, h_mm) board-frame
for fp in b.GetFootprints():
    ref = fp.GetReference()
    for pad in fp.Pads():
        bb = pad.GetBoundingBox()
        x0, y0 = bb.GetX() / 1e6, bb.GetY() / 1e6
        w, h = bb.GetWidth() / 1e6, bb.GetHeight() / 1e6
        pads[(ref, pad.GetNumber())] = (
            pad.GetNetname(), x0 + w / 2, y0 + h / 2, w, h)

expected = {
    ("J1", "1"): "VBAT_OUT", ("J1", "2"): "PACK_NEG",
    ("BT1", "1"): "BRIDGE_N", ("BT1", "2"): "PACK_NEG",
    ("BT2", "1"): "BRIDGE_S", ("BT2", "2"): "BRIDGE_N",
    ("BT3", "1"): "PACK_POS_RAW", ("BT3", "2"): "BRIDGE_S",
    ("F1", "1"): "PACK_POS_RAW", ("F1", "2"): "PACK_POS_FUSED",
    ("J2", "1"): "PACK_POS_FUSED", ("J2", "2"): "VBAT_OUT",
    ("TP1", "1"): "PACK_POS_RAW", ("TP2", "1"): "PACK_NEG",
}
for k, net in expected.items():
    got = pads.get(k, (None,))[0]
    check(got == net, f"pad {k} net == {net} (got {got})")

comp_nets = {}
for (ref, pin), (net, *_rest) in pads.items():
    comp_nets.setdefault(ref, []).append(net)
seq = [pads[("J1", "2")][0]]
cur_comp, cur_net = "J1", seq[0]
for nxt in ["BT1", "BT2", "BT3", "F1", "J2"]:
    shared = set(comp_nets[cur_comp]) & set(comp_nets[nxt])
    check(shared == {cur_net}, f"{cur_comp}->{nxt} entered via {cur_net} (shared {shared})")
    others = [n for n in comp_nets[nxt] if n != cur_net]
    check(len(others) == 1, f"{nxt} exits via exactly one other net {others}")
    cur_net = others[0]
    seq.append(cur_net)
    cur_comp = nxt
check(pads[("J1", "1")][0] == cur_net, "walk ends at J1.1 net VBAT_OUT")
check(seq == ["PACK_NEG", "BRIDGE_N", "BRIDGE_S", "PACK_POS_RAW",
              "PACK_POS_FUSED", "VBAT_OUT"], f"series net order {seq}")
for cell in ["BT1", "BT2", "BT3"]:
    check(comp_nets[cell][0] != comp_nets[cell][1],
          f"{cell} terminals on distinct nets {comp_nets[cell]}")

# outline bbox + slot geometry from Edge.Cuts segments
segs = set()
xs, ys = [], []
for d in b.GetDrawings():
    if d.GetLayer() == pcbnew.Edge_Cuts:
        s, e = d.GetStart(), d.GetEnd()
        p1 = (round(s.x / 1e6, 3), round(s.y / 1e6, 3))
        p2 = (round(e.x / 1e6, 3), round(e.y / 1e6, 3))
        segs.add((p1, p2)); segs.add((p2, p1))
        xs += [p1[0], p2[0]]; ys += [p1[1], p2[1]]
w, h = max(xs) - min(xs), max(ys) - min(ys)
check(abs(w - 176.0) < 0.01 and abs(h - 15.4) < 0.01, f"outline {w:.2f} x {h:.2f} mm")

SLOTS = {"S1(BT1-)": (5.35, 3.2, 8.00, 12.2),
         "S2(BT2-)": (59.85, 3.2, 62.50, 12.2),
         "S3(BT3-)": (114.35, 3.2, 117.00, 12.2)}
for name, (x0, y0, x1, y1) in SLOTS.items():
    for side in [((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)),
                 ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))]:
        check(side in segs, f"slot {name} side {side} in Edge.Cuts")

# cell centres + contact faces (all cells: + east, - west)
centres = {"BT1": (33.5, 7.7), "BT2": (88.0, 7.7), "BT3": (142.5, 7.7)}
slot_east = {"BT1": 8.00, "BT2": 62.50, "BT3": 117.00}
for ref, (cx, cy) in centres.items():
    fp = b.FindFootprintByReference(ref)
    p = fp.GetPosition()
    check(abs(p.x / 1e6 - cx) < 0.01 and abs(p.y / 1e6 - cy) < 0.01,
          f"{ref} centre ({p.x/1e6:.2f},{p.y/1e6:.2f})")
    net, x, y, pw, ph = pads[(ref, "1")]
    face = cx + 26.0
    check(x - pw / 2 <= face <= x + pw / 2,
          f"{ref}.1 (+) pad x-span [{x-pw/2:.2f},{x+pw/2:.2f}] covers face {face:.2f}")
    net, x, y, pw, ph = pads[(ref, "2")]
    pad_west = x - pw / 2
    check(abs(pad_west - (slot_east[ref] + 0.25)) < 0.01,
          f"{ref}.2 (-) pad west edge {pad_west:.2f} == slot east {slot_east[ref]:.2f} + 0.25")
    check(abs((slot_east[ref] - 0.50) - (cx - 26.0)) < 0.01,
          f"{ref} fin face {slot_east[ref]-0.50:.2f} == -face {cx-26.0:.2f}")

def box_overlap(a, r, grow=0.0):
    return (a[0] < r[2] + grow and a[2] > r[0] - grow and
            a[1] < r[3] + grow and a[3] > r[1] - grow)

for (ref, pin), (net, x, y, pw, ph) in pads.items():
    box = (x - pw / 2, y - ph / 2, x + pw / 2, y + ph / 2)
    for name, r in SLOTS.items():
        check(not box_overlap(box, r, 0.19),
              f"pad {ref}.{pin} >=0.2 clear of slot {name}")
vias = []
for t in b.GetTracks():
    if t.Type() == pcbnew.PCB_VIA_T:
        p = t.GetPosition()
        vias.append((p.x / 1e6, p.y / 1e6))
check(len(vias) == 2, f"exactly 2 vias (PACK_NEG return), got {len(vias)}")
for (x, y) in vias:
    for name, (x0, y0, x1, y1) in SLOTS.items():
        check(not (x0 - 0.49 < x < x1 + 0.49 and y0 - 0.49 < y < y1 + 0.49),
              f"via ({x:.1f},{y:.1f}) copper >=0.2 clear of slot {name}")

# tongue strips on the N/S long edges: no pads / vias inside
STRIPS = [(0.0, 0.0, 176.0, 0.5), (0.0, 14.9, 176.0, 15.4)]
for (ref, pin), (net, x, y, pw, ph) in pads.items():
    box = (x - pw / 2, y - ph / 2, x + pw / 2, y + ph / 2)
    for r in STRIPS:
        check(not box_overlap(box, r), f"pad {ref}.{pin} outside tongue strip {r}")
for (x, y) in vias:
    for r in STRIPS:
        check(not (r[0] - 0.3 < x < r[2] + 0.3 and r[1] - 0.3 < y < r[3] + 0.3),
              f"via ({x:.1f},{y:.1f}) outside tongue strip {r}")

# east end region: F1 / J1 / J2 pads at x >= 163.0 (east of BT3's
# centre + 20.5; F1 is west-shifted onto the north strip by design,
# clear of BT3's + land in y -- DRC arbitrates the rest)
for ref in ["F1", "J1", "J2"]:
    for pin in ["1", "2"]:
        net, x, y, pw, ph = pads[(ref, pin)]
        check(x - pw / 2 >= 163.0 - 0.001,
              f"{ref}.{pin} pad west edge {x-pw/2:.2f} >= 163.0 (end region)")

# joint lands on opposite sides of the joint fin slot, each 0.25 clear
def padbox(refpin):
    net, x, y, pw, ph = pads[refpin]
    return (x - pw / 2, y - ph / 2, x + pw / 2, y + ph / 2)
joints = [(("BT1", "1"), "S2(BT2-)", ("BT2", "2")),
          (("BT2", "1"), "S3(BT3-)", ("BT3", "2"))]
for west_ref, sname, east_ref in joints:
    sx0, sy0, sx1, sy1 = SLOTS[sname]
    wb = padbox(west_ref)
    eb = padbox(east_ref)
    check(wb[2] <= sx0 - 0.25 + 0.01,
          f"{west_ref[0]}.1 (+) land east edge {wb[2]:.2f} <= slot {sname} west {sx0:.2f} - 0.25")
    check(eb[0] >= sx1 + 0.25 - 0.01,
          f"{east_ref[0]}.2 (-) land west edge {eb[0]:.2f} >= slot {sname} east {sx1:.2f} + 0.25")

zones = {z.GetNetname(): z for z in b.Zones()}
for name in ["PACK_NEG", "BRIDGE_N", "BRIDGE_S", "PACK_POS_RAW"]:
    z = zones.get(name)
    ok = z is not None and z.GetFilledPolysList(pcbnew.F_Cu).OutlineCount() > 0
    check(ok, f"zone (net {name}) present with stored fill")

def probes(r):
    x0, y0, x1, y1 = r
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    pts = [(cx, cy), (x0 + 0.05, y0 + 0.05), (x1 - 0.05, y0 + 0.05),
           (x0 + 0.05, y1 - 0.05), (x1 - 0.05, y1 - 0.05),
           (cx, y0 - 0.18), (cx, y1 + 0.18), (x0 - 0.18, cy), (x1 + 0.18, cy)]
    return [(pcbnew.VECTOR2I(int(px * 1e6), int(py * 1e6))) for px, py in pts]
for name, r in SLOTS.items():
    for zname, z in zones.items():
        filled = z.GetFilledPolysList(pcbnew.F_Cu)
        for pt in probes(r):
            inside = any(filled.Outline(oi).PointInside(pt)
                         for oi in range(filled.OutlineCount()))
            check(not inside,
                  f"zone {zname} fill clear of slot {name} probe ({pt.x/1e6:.2f},{pt.y/1e6:.2f})")

# bridge pours must fill the necks N and S of their joint slot
def point_in_fill(zname, px, py):
    filled = zones[zname].GetFilledPolysList(pcbnew.F_Cu)
    pt = pcbnew.VECTOR2I(int(px * 1e6), int(py * 1e6))
    return any(filled.Outline(oi).PointInside(pt)
               for oi in range(filled.OutlineCount()))
for zname, sname in [("BRIDGE_N", "S2(BT2-)"), ("BRIDGE_S", "S3(BT3-)")]:
    sx0, sy0, sx1, sy1 = SLOTS[sname]
    cx = (sx0 + sx1) / 2
    for py in (2.6, 12.8):
        check(point_in_fill(zname, cx, py),
              f"zone {zname} fills neck at ({cx:.2f},{py:.2f}) beside slot {sname}")

txt = open(PCB).read()
check("(thickness 0.8)" in txt, "board file carries 0.8 mm thickness")

print("\n%d checks failed" % len(fails))
raise SystemExit(1 if fails else 0)
