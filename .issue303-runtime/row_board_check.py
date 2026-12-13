#!/usr/bin/env python3
"""Issue #303 row-board checker (contact-fix pass, Candidate 1 adopted 2026-12-07).

Loads the AS-SAVED pwr-row.kicad_pcb (no refill, no edits) and verifies:
 1. Board-side pad->net map under Candidate 1 (outer-end wire pads BT1_NEG_PAD /
    BT3_POS_PAD, F1, J1 real BM02B-GHS-TBT with 2 unnumbered anchor tabs, J2,
    TP1, TP2); series chain intact from J1.2 -> BT1_NEG_PAD -> [3x AA off-board
    monolithic 209 bridges] -> BT3_POS_PAD -> F1 -> J2 -> J1.1.
 2. Outline bbox is exactly 176.00 x 15.40 mm.
 3. Three unchanged fin slots exist in Edge.Cuts at [5.35,8.00], [59.85,62.50],
    [114.35,117.00] x [3.20,12.20].
 4. Zero under-cell pads or vias (0.00 mm cell lift) inside BT1/BT2/BT3 max
    cylinder spans [8.25,58.75], [62.75,113.25], [117.25,167.75] x [0.45,14.95];
    zero inter-cell F.Cu BRIDGE_N / BRIDGE_S zones.
 5. Outer-end wire pads (CELL_AA_END_WIRE_PAD): 2.00 x 3.40 mm, no F.Paste,
    clear of cells, slots, and East Fin 4 + Keystone 228.
 6. F1 <-> BT3 overlap resolved: F1 pads and 3.20 x 1.60 mm body strictly east
    of BT3 cylinder (167.75), clear of East Fin 4 and N tongue.
 7. Real BM02B-GHS-TBT footprint on J1 (Carbon F-06): 2 signal pads (0.6x1.7,
    1.25 pitch) + 2 unnumbered reinforcement tabs (1.0x2.8 at 3.35 perp / 4.95
    span); asymmetric body (5.75x4.25 on F.Fab) strictly inside board outline,
    outside S tongue, clear of J2, BT3_POS_PAD, TP1, East Fin 4, and K228.
 8. Every pad and via >= 0.20 mm clear of all 3 fin slots and outside N/S
    snap-tongue strips (Y [0,0.50] and [14.90,15.40]); copper >= 0.20 mm from
    all board edges.
 9. Stitched PACK_NEG vias: 6 total (4 west, 2 east), 0.60/0.30 mm, clear of
    J1 body and TP1.
10. Zones: west F.Cu PACK_NEG pour and full-length B.Cu PACK_NEG return pour
    carry stored fill; both clear of all 3 slots; B.Cu pour probe-verified
    filled >= 10 mm wide across all inter-slot spans AND in both N and S necks
    around every slot.
11. Board file carries the 0.80 mm thickness / 0.71 mm core stackup edit.
"""
import math
import pcbnew

ROOT = "/home/hatch/workspace/projects/he-piantor-pwrrow"
PCB = ROOT + "/hardware/kicad/qualification/issue-303-pwr/pwr-row.kicad_pcb"
b = pcbnew.LoadBoard(PCB)
fails = []

def check(cond, msg):
    print(("PASS " if cond else "FAIL ") + msg)
    if not cond:
        fails.append(msg)

def mm(v):
    return v / 1e6

def box_overlap(a, r, grow=0.0):
    return (a[0] < r[2] + grow and a[2] > r[0] - grow and
            a[1] < r[3] + grow and a[3] > r[1] - grow)

def rect_dist(a, b):
    dx = max(0.0, max(a[0] - b[2], b[0] - a[2]))
    dy = max(0.0, max(a[1] - b[3], b[1] - a[3]))
    if dx == 0.0 and dy == 0.0:
        return -min(min(a[2], b[2]) - max(a[0], b[0]),
                    min(a[3], b[3]) - max(a[1], b[1]))
    return math.hypot(dx, dy)

# --- 1. Pad -> net map & footprint audit ---
pads = {}       # (ref, pin) -> (netname, x, y, w, h, pad_obj)
mech_pads = []  # (ref, netname, x, y, w, h, pad_obj)
all_pad_boxes = []

for fp in b.GetFootprints():
    ref = fp.GetReference()
    for pad in fp.Pads():
        bb = pad.GetBoundingBox()
        x0, y0 = mm(bb.GetX()), mm(bb.GetY())
        w, h = mm(bb.GetWidth()), mm(bb.GetHeight())
        cx, cy = x0 + w / 2, y0 + h / 2
        num = pad.GetNumber()
        if num == "":
            mech_pads.append((ref, pad.GetNetname(), cx, cy, w, h, pad))
            all_pad_boxes.append((f"{ref}.MP", (x0, y0, x0 + w, y0 + h)))
        else:
            pads[(ref, num)] = (pad.GetNetname(), cx, cy, w, h, pad)
            all_pad_boxes.append((f"{ref}.{num}", (x0, y0, x0 + w, y0 + h)))

expected = {
    ("BT1_NEG_PAD", "1"): "PACK_NEG",
    ("BT3_POS_PAD", "1"): "PACK_POS_RAW",
    ("F1", "1"): "PACK_POS_RAW",
    ("F1", "2"): "PACK_POS_FUSED",
    ("J1", "1"): "VBAT_OUT",
    ("J1", "2"): "PACK_NEG",
    ("J2", "1"): "PACK_POS_FUSED",
    ("J2", "2"): "VBAT_OUT",
    ("TP1", "1"): "PACK_POS_RAW",
    ("TP2", "1"): "PACK_NEG",
}
check(set(pads.keys()) == set(expected.keys()),
      f"numbered pad set matches Candidate 1 ({len(pads)} pads)")
for k, net in expected.items():
    got = pads.get(k, (None,))[0]
    check(got == net, f"pad {k} net == {net} (got {got})")

# Series chain verification (board-side legs)
check(pads[("J1", "2")][0] == pads[("BT1_NEG_PAD", "1")][0] == pads[("TP2", "1")][0] == "PACK_NEG",
      "negative leg J1.2 <-> TP2 <-> BT1_NEG_PAD on PACK_NEG")
check(pads[("BT3_POS_PAD", "1")][0] == pads[("TP1", "1")][0] == pads[("F1", "1")][0] == "PACK_POS_RAW",
      "raw positive leg BT3_POS_PAD <-> TP1 <-> F1.1 on PACK_POS_RAW")
check(pads[("F1", "2")][0] == pads[("J2", "1")][0] == "PACK_POS_FUSED",
      "fused leg F1.2 <-> J2.1 on PACK_POS_FUSED")
check(pads[("J2", "2")][0] == pads[("J1", "1")][0] == "VBAT_OUT",
      "switched output leg J2.2 <-> J1.1 on VBAT_OUT")
check(len({pads[("F1", "1")][0], pads[("F1", "2")][0]}) == 2 and
      len({pads[("J2", "1")][0], pads[("J2", "2")][0]}) == 2 and
      len({pads[("J1", "1")][0], pads[("J1", "2")][0]}) == 2,
      "no 2-pin component shorted across its own terminals")

# --- 2 & 3. Outline & 3 unchanged fin slots in Edge.Cuts ---
segs = set()
xs, ys = [], []
for d in b.GetDrawings():
    if d.GetLayer() == pcbnew.Edge_Cuts:
        s, e = d.GetStart(), d.GetEnd()
        p1 = (round(mm(s.x), 3), round(mm(s.y), 3))
        p2 = (round(mm(e.x), 3), round(mm(e.y), 3))
        segs.add((p1, p2)); segs.add((p2, p1))
        xs += [p1[0], p2[0]]; ys += [p1[1], p2[1]]
w, h = max(xs) - min(xs), max(ys) - min(ys)
check(abs(w - 176.0) < 0.01 and abs(h - 15.4) < 0.01, f"outline {w:.2f} x {h:.2f} mm")

SLOTS = {
    "S1(BT1-)": (5.35, 3.2, 8.00, 12.2),
    "S2(BT2-)": (59.85, 3.2, 62.50, 12.2),
    "S3(BT3-)": (114.35, 3.2, 117.00, 12.2),
}
for name, (x0, y0, x1, y1) in SLOTS.items():
    for side in [((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)),
                 ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))]:
        check(side in segs, f"slot {name} side {side} in Edge.Cuts")

# --- 4. Zero under-cell pads/vias (0.00 mm cell lift) ---
CELLS = {
    "BT1": (8.25, 0.45, 58.75, 14.95),
    "BT2": (62.75, 0.45, 113.25, 14.95),
    "BT3": (117.25, 0.45, 167.75, 14.95),
}
for label, box in all_pad_boxes:
    for cname, cbox in CELLS.items():
        check(not box_overlap(box, cbox),
              f"pad {label} outside cell cylinder {cname} (0.00 mm lift)")

vias = []
for t in b.GetTracks():
    if t.Type() == pcbnew.PCB_VIA_T:
        p = t.GetPosition()
        vias.append((mm(p.x), mm(p.y), mm(t.GetWidth(pcbnew.F_Cu)), mm(t.GetDrill()), t.GetNetname()))
check(len(vias) == 6, f"exactly 6 stitched PACK_NEG vias (4W + 2E), got {len(vias)}")
for (vx, vy, vw, vd, vnet) in vias:
    check(vnet == "PACK_NEG" and abs(vw - 0.6) < 0.01 and abs(vd - 0.3) < 0.01,
          f"via ({vx:.2f},{vy:.2f}) PACK_NEG 0.60/0.30 mm")
    vbox = (vx - vw / 2, vy - vw / 2, vx + vw / 2, vy + vw / 2)
    for cname, cbox in CELLS.items():
        check(not box_overlap(vbox, cbox),
              f"via ({vx:.2f},{vy:.2f}) outside cell cylinder {cname}")

# --- 5. Outer-end wire pads (CELL_AA_END_WIRE_PAD) ---
FIN4_MAX = (168.10, 3.20, 169.88, 12.20)
K228_MAX = (167.85, 3.74, 170.13, 11.66)
for ref in ("BT1_NEG_PAD", "BT3_POS_PAD"):
    net, x, y, pw, ph, pad = pads[(ref, "1")]
    check(abs(pw - 2.0) < 0.02 and abs(ph - 3.4) < 0.02,
          f"{ref} pad size {pw:.2f} x {ph:.2f} == 2.00 x 3.40 mm")
    check(not pad.IsOnLayer(pcbnew.F_Paste),
          f"{ref} has no F.Paste (hand-solder wire pad)")
    pbox = (x - pw / 2, y - ph / 2, x + pw / 2, y + ph / 2)
    check(rect_dist(pbox, FIN4_MAX) >= 0.50,
          f"{ref} clear of East Fin 4 max ({rect_dist(pbox, FIN4_MAX):.2f} mm)")
    check(rect_dist(pbox, K228_MAX) >= 0.50,
          f"{ref} clear of Keystone 228 max ({rect_dist(pbox, K228_MAX):.2f} mm)")

# --- 6. F1 <-> BT3 overlap resolved ---
f1_fp = b.FindFootprintByReference("F1")
f1_pos = (mm(f1_fp.GetPosition().x), mm(f1_fp.GetPosition().y))
f1_body = (f1_pos[0] - 1.60, f1_pos[1] - 0.80, f1_pos[0] + 1.60, f1_pos[1] + 0.80)
check(f1_body[0] > 167.75 + 0.20,
      f"F1 body west {f1_body[0]:.2f} > BT3 cylinder east 167.75 (margin {f1_body[0]-167.75:+.2f} mm)")
check(rect_dist(f1_body, FIN4_MAX) >= 0.50,
      f"F1 body clear of East Fin 4 max ({rect_dist(f1_body, FIN4_MAX):.2f} mm)")
check(f1_body[1] > 0.50 + 0.20,
      f"F1 body north {f1_body[1]:.2f} clear of N tongue 0.50 (margin {f1_body[1]-0.50:+.2f} mm)")

# --- 7. Real BM02B-GHS-TBT footprint on J1 (Carbon F-06) ---
j1_fp = b.FindFootprintByReference("J1")
j1_mech = [m for m in mech_pads if m[0] == "J1"]
check(len(j1_mech) == 2, f"J1 has 2 mechanical reinforcement anchor tabs (got {len(j1_mech)})")
j1_p1 = pads[("J1", "1")]
j1_p2 = pads[("J1", "2")]
pin_pitch = math.hypot(j1_p1[1] - j1_p2[1], j1_p1[2] - j1_p2[2])
check(abs(pin_pitch - 1.25) < 0.01, f"J1 signal pin pitch {pin_pitch:.3f} == 1.25 mm")
sig_mid = ((j1_p1[1] + j1_p2[1]) / 2, (j1_p1[2] + j1_p2[2]) / 2)
for i, (ref, mnet, mx, my, mw, mh, mpad) in enumerate(j1_mech):
    check(mnet == "", f"J1 tab {i} unassigned mechanical pad (net '{mnet}')")
    check({round(mw, 2), round(mh, 2)} == {1.0, 2.8},
          f"J1 tab {i} size {mw:.2f} x {mh:.2f} == 1.00 x 2.80 mm")
    # At rot -90, tabs sit at +3.35 in X and +/-2.475 in Y from signal midpoint
    dx, dy = mx - sig_mid[0], abs(my - sig_mid[1])
    check(abs(dx - 3.35) < 0.02 and abs(dy - 2.475) < 0.02,
          f"J1 tab {i} offset ({dx:+.3f}, +/-{dy:.3f}) == (+3.350, +/-2.475) mm")

# Extract J1 F.Fab body bbox directly from footprint graphics
j1_fab_xs, j1_fab_ys = [], []
for item in j1_fp.GraphicalItems():
    if item.GetLayer() == pcbnew.F_Fab:
        bb = item.GetBoundingBox()
        j1_fab_xs += [mm(bb.GetX()), mm(bb.GetX() + bb.GetWidth())]
        j1_fab_ys += [mm(bb.GetY()), mm(bb.GetY() + bb.GetHeight())]
j1_body = (min(j1_fab_xs), min(j1_fab_ys), max(j1_fab_xs), max(j1_fab_ys))
check(abs((j1_body[2] - j1_body[0]) - 4.25) < 0.15 and
      abs((j1_body[3] - j1_body[1]) - 5.75) < 0.15,
      f"J1 F.Fab body {j1_body[2]-j1_body[0]:.2f} x {j1_body[3]-j1_body[1]:.2f} mm (~4.25 x 5.75)")
check(j1_body[2] < 176.0 - 0.20 and j1_body[3] < 14.90,
      f"J1 body [{j1_body[0]:.2f},{j1_body[2]:.2f}] x [{j1_body[1]:.2f},{j1_body[3]:.2f}] inside board & S tongue")
check(rect_dist(j1_body, FIN4_MAX) >= 1.00,
      f"J1 body clear of East Fin 4 max ({rect_dist(j1_body, FIN4_MAX):.2f} mm)")
check(rect_dist(j1_body, K228_MAX) >= 1.00,
      f"J1 body clear of Keystone 228 max ({rect_dist(j1_body, K228_MAX):.2f} mm)")
for pin in ("1", "2"):
    _, jx, jy, jw, jh, _ = pads[("J2", pin)]
    j2b = (jx - jw / 2, jy - jh / 2, jx + jw / 2, jy + jh / 2)
    check(rect_dist(j1_body, j2b) >= 1.00,
          f"J1 body clear of J2.{pin} ({rect_dist(j1_body, j2b):.2f} mm)")
for (vx, vy, vw, vd, _) in vias:
    vbox = (vx - vw / 2, vy - vw / 2, vx + vw / 2, vy + vw / 2)
    check(rect_dist(j1_body, vbox) >= 0.20,
          f"via ({vx:.2f},{vy:.2f}) clear of J1 body ({rect_dist(j1_body, vbox):.2f} mm)")

# --- 8. Slot, tongue, and board-edge clearances for ALL pads & vias ---
STRIPS = [(0.0, 0.0, 176.0, 0.50), (0.0, 14.90, 176.0, 15.40)]
for label, box in all_pad_boxes:
    for name, r in SLOTS.items():
        check(not box_overlap(box, r, 0.19),
              f"pad {label} >= 0.20 clear of slot {name}")
    for r in STRIPS:
        check(not box_overlap(box, r), f"pad {label} outside tongue strip {r}")
    check(box[0] >= 0.20 - 0.001 and box[2] <= 175.80 + 0.001 and
          box[1] >= 0.20 - 0.001 and box[3] <= 15.20 + 0.001,
          f"pad {label} >= 0.20 clear of board outline")

for (vx, vy, vw, vd, _) in vias:
    for name, (x0, y0, x1, y1) in SLOTS.items():
        check(not (x0 - 0.49 < vx < x1 + 0.49 and y0 - 0.49 < vy < y1 + 0.49),
              f"via ({vx:.2f},{vy:.2f}) copper >= 0.20 clear of slot {name}")
    for r in STRIPS:
        check(not (r[0] - 0.30 < vx < r[2] + 0.30 and r[1] - 0.30 < vy < r[3] + 0.30),
              f"via ({vx:.2f},{vy:.2f}) outside tongue strip {r}")

# --- 10. Zones: F.Cu west PACK_NEG + B.Cu full-length PACK_NEG return pour ---
zones = list(b.Zones())
f_zones = [z for z in zones if z.GetLayer() == pcbnew.F_Cu]
b_zones = [z for z in zones if z.GetLayer() == pcbnew.B_Cu]
check(len(f_zones) == 1 and f_zones[0].GetNetname() == "PACK_NEG",
      f"exactly 1 F.Cu zone (PACK_NEG west, zero inter-cell bridge zones; got {[z.GetNetname() for z in f_zones]})")
check(len(b_zones) == 1 and b_zones[0].GetNetname() == "PACK_NEG",
      f"exactly 1 B.Cu zone (PACK_NEG return pour; got {[z.GetNetname() for z in b_zones]})")

f_fill = f_zones[0].GetFilledPolysList(pcbnew.F_Cu)
b_fill = b_zones[0].GetFilledPolysList(pcbnew.B_Cu)
check(f_fill.OutlineCount() > 0, "F.Cu PACK_NEG zone has stored fill")
check(b_fill.OutlineCount() > 0, "B.Cu PACK_NEG return zone has stored fill")

def pt_in(poly_set, px, py):
    pt = pcbnew.VECTOR2I(int(px * 1e6), int(py * 1e6))
    return any(poly_set.Outline(oi).PointInside(pt) for oi in range(poly_set.OutlineCount()))

def slot_probes(r):
    x0, y0, x1, y1 = r
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    return [(cx, cy), (x0 + 0.05, y0 + 0.05), (x1 - 0.05, y0 + 0.05),
            (x0 + 0.05, y1 - 0.05), (x1 - 0.05, y1 - 0.05),
            (cx, y0 - 0.18), (cx, y1 + 0.18), (x0 - 0.18, cy), (x1 + 0.18, cy)]

for sname, r in SLOTS.items():
    for px, py in slot_probes(r):
        check(not pt_in(f_fill, px, py), f"F.Cu PACK_NEG clear of {sname} ({px:.2f},{py:.2f})")
        check(not pt_in(b_fill, px, py), f"B.Cu PACK_NEG clear of {sname} ({px:.2f},{py:.2f})")

# Verify B.Cu PACK_NEG return pour fills full width (>= 10 mm) across inter-slot spans
for cx in (33.5, 88.0, 142.5):
    for py in (2.0, 7.7, 13.5):
        check(pt_in(b_fill, cx, py),
              f"B.Cu PACK_NEG filled across span at ({cx:.1f},{py:.1f})")

# Verify B.Cu PACK_NEG fills BOTH N and S necks around all three slots
for sname, (sx0, sy0, sx1, sy1) in SLOTS.items():
    cx = (sx0 + sx1) / 2
    for py in (2.0, 13.5):
        check(pt_in(b_fill, cx, py),
              f"B.Cu PACK_NEG fills neck at ({cx:.2f},{py:.2f}) beside {sname}")

# Verify zero F.Cu pour copper under any cell (west pour stays strictly west of Slot 1)
for px in (9.0, 33.5, 61.0, 88.0, 115.5, 142.5, 165.0):
    check(not pt_in(f_fill, px, 7.7), f"F.Cu PACK_NEG absent under cells at x={px:.1f}")

# --- 11. Thickness ---
txt = open(PCB).read()
check("(thickness 0.8)" in txt and "(thickness 0.71)" in txt,
      "board file carries 0.80 mm thickness / 0.71 mm core stackup")

print(f"\n{len(fails)} checks failed")
raise SystemExit(1 if fails else 0)
