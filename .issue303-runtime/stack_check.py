#!/usr/bin/env python3
"""Issue #303 row-board CORRECTION: independent 1D stack self-check.

Written for the correction pass (2026-12-07) after the pass-1 review
failed the first row build's joint geometry. This script derives
everything from the AS-SAVED board coordinates (footprint positions,
pad bounding boxes, Edge.Cuts rectangles) plus the Stage 1 datum
(cell body 50.5 max -> body ends at centre +/-25.25; contact faces
at centre +/-26.00; the 209's fin is a case wall 1.52-1.78 thick
whose cell-side face lies ON the - face plane) and proves, for each
joint and each row end, that the axial stack

  [cell body end] [+ button span 0.75] [+ face plane]
  [gap] [fin] [- face plane] [- spring span 0.75] [cell body end]

has NO overlaps and every land on its own cell's side of the fin.
It also restates the pad->net map, the .kicad_pro discipline, and
prints the harness distances the correction report needs.
"""
import math
import pcbnew

ROOT = "/home/hatch/workspace/projects/he-piantor-pwrrow"
DIR = ROOT + "/hardware/kicad/qualification/issue-303-pwr"
PCB = DIR + "/pwr-row.kicad_pcb"
b = pcbnew.LoadBoard(PCB)
fails = []

def check(cond, msg):
    print(("PASS " if cond else "FAIL ") + msg)
    if not cond:
        fails.append(msg)

def mm(v):
    return v / 1e6

# --- geometry from the board -------------------------------------------
pads = {}
centres = {}
for fp in b.GetFootprints():
    ref = fp.GetReference()
    p = fp.GetPosition()
    centres[ref] = (mm(p.x), mm(p.y))
    for pad in fp.Pads():
        bb = pad.GetBoundingBox()
        pads[(ref, pad.GetNumber())] = (
            pad.GetNetname(),
            (mm(bb.GetX()), mm(bb.GetY()),
             mm(bb.GetX()) + mm(bb.GetWidth()),
             mm(bb.GetY()) + mm(bb.GetHeight())))

segs = set()
pts = []
for d in b.GetDrawings():
    if d.GetLayer() == pcbnew.Edge_Cuts:
        s, e = d.GetStart(), d.GetEnd()
        p1 = (round(mm(s.x), 3), round(mm(s.y), 3))
        p2 = (round(mm(e.x), 3), round(mm(e.y), 3))
        segs.add((p1, p2))
        pts += [p1, p2]
xs = sorted({p[0] for p in pts})
ys = sorted({p[1] for p in pts})
bx0, bx1, by0, by1 = min(xs), max(xs), min(ys), max(ys)
print(f"board outline: x [{bx0:.2f},{bx1:.2f}] y [{by0:.2f},{by1:.2f}]"
      f"  ({bx1-bx0:.2f} x {by1-by0:.2f} mm)")
check(abs((bx1 - bx0) - 176.0) < 0.01 and abs((by1 - by0) - 15.4) < 0.01,
      "board is 176.0 x 15.4")

def rect_exists(x0, y0, x1, y1):
    sides = [((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)),
             ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))]
    return all(s in segs or (s[1], s[0]) in segs for s in sides)

slots = []
for i, x0 in enumerate(xs):
    for x1 in xs[i + 1:]:
        for j, y0 in enumerate(ys):
            for y1 in ys[j + 1:]:
                if (x0, y0, x1, y1) == (bx0, by0, bx1, by1):
                    continue
                if rect_exists(x0, y0, x1, y1):
                    slots.append((x0, y0, x1, y1))
slots = sorted(set(slots))
check(len(slots) == 3, f"three fin slots found: {slots}")

# --- pitch / symmetry ----------------------------------------------------
c1, c2, c3 = (centres[r][0] for r in ("BT1", "BT2", "BT3"))
p_w, p_e = c2 - c1, c3 - c2
print(f"centres local {c1:.2f} / {c2:.2f} / {c3:.2f}; pitch {p_w:.2f} / {p_e:.2f}")
check(abs(p_w - p_e) < 0.005, "pitch uniform")
check(abs(c2 - (bx0 + bx1) / 2) < 0.005,
      "middle cell on the board centre (asm x = 0)")
P = (p_w + p_e) / 2
off = -(bx0 + bx1) / 2  # local -> asm x offset
print(f"pitch P = {P:.2f}; centres asm {c1+off:+.2f} / {c2+off:+.2f} / {c3+off:+.2f}")

BODY, FACE = 25.25, 26.00          # Stage 1 datum, rel cell centre
FIN_T = (1.52, 1.78)               # Keystone 209 clip wall range

def slot_for(face):
    """The fin slot whose east edge sits 0.50 east of the - face plane."""
    for s in slots:
        if abs(s[2] - (face + 0.50)) < 0.01:
            return s
    return None

def stack_report(title, items):
    print(f"  {title}")
    for name, a, z in items:
        print(f"    {name:<28} [{a:8.2f}, {z:8.2f}]  span {z-a:5.2f}")

for ref in ("BT1", "BT2", "BT3"):
    c = centres[ref][0]
    face_m, face_p = c - FACE, c + FACE
    body_w, body_e = c - BODY, c + BODY
    p1 = pads[(ref, "1")][1]
    p2 = pads[(ref, "2")][1]
    slot = slot_for(face_m)
    check(slot is not None, f"{ref}: fin slot found for - face {face_m:.2f}")
    sx0, _, sx1, _ = slot
    check(abs(sx0 - (face_m - 2.15)) < 0.01,
          f"{ref}: slot west edge {sx0:.2f} == face - 2.15 (bay idiom)")
    # + side: button span is exactly the 0.75 datum, land spans the face
    check(p1[0] <= face_p <= p1[2],
          f"{ref}: + land [{p1[0]:.2f},{p1[2]:.2f}] spans + face {face_p:.2f}")
    # - side: ear land east of the slot, fin face ON the - face plane
    check(abs(p2[0] - (sx1 + 0.25)) < 0.01,
          f"{ref}: ear land west edge {p2[0]:.2f} == slot east + 0.25")
    for t in FIN_T:
        fin = (face_m - t, face_m)
        check(fin[0] >= sx0 - 0.001 and fin[1] <= sx1 + 0.001,
              f"{ref}: fin (t={t}) [{fin[0]:.2f},{fin[1]:.2f}] inside slot [{sx0:.2f},{sx1:.2f}]")
        check(fin[1] <= body_w + 0.001 and fin[0] >= bx0,
              f"{ref}: fin (t={t}) clear of the cell body (body west end {body_w:.2f})")

# --- joints: the full ordered stack, no overlaps -------------------------
for a_ref, b_ref in (("BT1", "BT2"), ("BT2", "BT3")):
    ca, cb = centres[a_ref][0], centres[b_ref][0]
    a_body_e, a_face = ca + BODY, ca + FACE
    b_body_w, b_face = cb - BODY, cb - FACE
    a_land = pads[(a_ref, "1")][1]
    b_land = pads[(b_ref, "2")][1]
    slot = slot_for(b_face)
    sx0, _, sx1, _ = slot
    fin_max = (b_face - FIN_T[1], b_face)   # thickest fin = tightest
    fin_min = (b_face - FIN_T[0], b_face)
    print(f"joint {a_ref}(+) -> {b_ref}(-), local x:")
    stack_report("ordered stack (west -> east)", [
        (f"{a_ref} body east end", a_body_e, a_body_e),
        ("+ button working span", a_body_e, a_face),
        (f"{a_ref} + land", a_land[0], a_land[2]),
        ("fin slot", sx0, sx1),
        ("fin (t=1.78)", fin_max[0], fin_max[1]),
        ("- spring working span", b_face, b_body_w),
        (f"{b_ref} ear land", b_land[0], b_land[2]),
        (f"{b_ref} body west end", b_body_w, b_body_w),
    ])
    check(a_land[2] <= sx0 - 0.25 + 0.01,
          f"joint {a_ref}/{b_ref}: + land east edge {a_land[2]:.2f} >= 0.25 clear of slot west {sx0:.2f}")
    check(a_land[2] < fin_max[0],
          f"joint {a_ref}/{b_ref}: + land entirely west of the fin (thickest) west face {fin_max[0]:.2f}")
    check(a_face < fin_max[0],
          f"joint {a_ref}/{b_ref}: + face plane {a_face:.2f} west of fin west face {fin_max[0]:.2f}"
          f" (gap {fin_max[0]-a_face:.2f} at t=1.78, {fin_min[0]-a_face:.2f} at t=1.52)")
    check(a_body_e < fin_max[0],
          f"joint {a_ref}/{b_ref}: {a_ref} body clears the fin by {fin_max[0]-a_body_e:.2f} (t=1.78)")
    check(abs((b_face - a_face) - (P - 2 * FACE)) < 0.01,
          f"joint {a_ref}/{b_ref}: face-to-face across the joint {b_face-a_face:.2f} == fin + gaps")
    check(b_land[0] >= sx1 + 0.25 - 0.01,
          f"joint {a_ref}/{b_ref}: ear land west edge {b_land[0]:.2f} >= 0.25 clear of slot east {sx1:.2f}")
    check(b_land[0] > b_face,
          f"joint {a_ref}/{b_ref}: ear land entirely east of the fin east face ({b_face:.2f})")
    check(abs((b_body_w - b_face) - 0.75) < 0.001 and abs((a_face - a_body_e) - 0.75) < 0.001,
          f"joint {a_ref}/{b_ref}: both contact working spans are the 0.75 datum")

# --- row ends --------------------------------------------------------------
c = centres["BT1"][0]
slot = slot_for(c - FACE)
fin_west = (c - FACE) - FIN_T[1]
print(f"west end: slot west {slot[0]:.2f}, fin west face (t=1.78) {fin_west:.2f},"
      f" board west edge {bx0:.2f} -> board material west of slot {slot[0]-bx0:.2f}")
check(slot[0] > bx0 + 1.0, "west end: slot keeps > 1 mm of board to the west edge")
c = centres["BT3"][0]
p1 = pads[("BT3", "1")][1]
print(f"east end: BT3 + face {c+FACE:.2f}, + land east edge {p1[2]:.2f},"
      f" board east edge {bx1:.2f} -> end zone {bx1-p1[2]:.2f}")
check(p1[2] < bx1, "east end: BT3 + land inside the board")

# row hardware envelope in asm (cells + fins + contact faces)
env_w = centres["BT1"][0] - FACE - FIN_T[1] + off
env_e = centres["BT3"][0] + FACE + off
print(f"row hardware envelope (outer fin face .. east + face), asm [{env_w:+.2f}, {env_e:+.2f}]")
check(env_w >= -85.0 and env_e <= 85.0,
      "row hardware envelope inside the PO's +/-85")

# --- topology restated -----------------------------------------------------
expected = {
    ("J1", "1"): "VBAT_OUT", ("J1", "2"): "PACK_NEG",
    ("BT1", "1"): "BRIDGE_N", ("BT1", "2"): "PACK_NEG",
    ("BT2", "1"): "BRIDGE_S", ("BT2", "2"): "BRIDGE_N",
    ("BT3", "1"): "PACK_POS_RAW", ("BT3", "2"): "BRIDGE_S",
    ("F1", "1"): "PACK_POS_RAW", ("F1", "2"): "PACK_POS_FUSED",
    ("J2", "1"): "PACK_POS_FUSED", ("J2", "2"): "VBAT_OUT",
    ("TP1", "1"): "PACK_POS_RAW", ("TP2", "1"): "PACK_NEG",
}
for k, netname in expected.items():
    got = pads.get(k, (None,))[0]
    check(got == netname, f"pad {k} net == {netname} (got {got})")

# --- .kicad_pro discipline ---------------------------------------------------
base = open(DIR + "/pwr.kicad_pro").read().splitlines()
row = open(DIR + "/pwr-row.kicad_pro").read().splitlines()
diff = [(x, y) for x, y in zip(base, row) if x != y]
check(len(base) == len(row) and len(diff) == 1 and
      '"filename": "pwr.kicad_pro"' in diff[0][0] and
      '"filename": "pwr-row.kicad_pro"' in diff[0][1],
      f"pwr-row.kicad_pro == pwr.kicad_pro except the filename field ({len(diff)} diff lines)")

# --- harness distances (report data) ----------------------------------------
def asm_pt(ref, pin=None):
    if pin is None:
        x, y = centres[ref]
    else:
        bb = pads[(ref, pin)][1]
        x, y = (bb[0] + bb[2]) / 2, (bb[1] + bb[3]) / 2
    return (x + off, y - 62.2)

j1 = asm_pt("J1")
j1p1 = asm_pt("J1", "1")
j2 = asm_pt("JBATT") if False else asm_pt("J2")
print(f"J1 centre asm ({j1[0]:+.2f}, {j1[1]:+.2f}); pin 1 asm ({j1p1[0]:+.2f}, {j1p1[1]:+.2f})")
print(f"J2 centre asm ({j2[0]:+.2f}, {j2[1]:+.2f})")
print(f"J1 centre -> Main JBATT (24.0, 47.0): {math.dist(j1, (24.0, 47.0)):.1f} mm")
print(f"J1 pin 1  -> Main JBATT (24.0, 47.0): {math.dist(j1p1, (24.0, 47.0)):.1f} mm")
print(f"J2 centre -> case switch (0, -2.87):  {math.dist(j2, (0.0, -2.87)):.1f} mm")
f1 = asm_pt("F1")
print(f"F1 centre asm ({f1[0]:+.2f}, {f1[1]:+.2f})")

print("\n%d checks failed" % len(fails))
raise SystemExit(1 if fails else 0)
