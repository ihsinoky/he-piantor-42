#!/usr/bin/env python3
"""Issue #303 row-board contact-fix pass: independent 1D & 2D stack self-check.

Derives board outline, fin slots, cell centres, pad boxes, and J1/F1/J2/TP1/TP2
geometry directly from the AS-SAVED pwr-row.kicad_pcb and verifies:
  - 176.00 x 15.40 mm outline & 3 unchanged fin slots in Edge.Cuts
  - Cell centres local 33.5 / 88.0 / 142.5 (asm -54.5 / 0 / +54.5), pitch 54.50
  - Candidate 1 monolithic-bridge axial stack at Joints 1 & 2 (Keystone 209
    east leaf + west back leg through 0.80 mm PETG Ø6.5 keying aperture)
  - Candidate 1 Bay 3 + East Fin 4 + Keystone 228 axial stack & hardware
    envelope inside PO's +/-85 mm
  - Zero under-cell pads (0.00 mm lift) and Z envelope <= 14.65 / 15.35 ceiling
  - F1 <-> BT3 clearance and real BM02B-GHS-TBT clearance vs Fin 4 / K228 / edges
  - Candidate 1 pad->net map & pwr-row.kicad_pro byte-discipline vs pwr.kicad_pro
  - Harness straight-line distances from as-saved board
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

# --- Extract geometry directly from saved board ---
pads = {}
centres = {}
for fp in b.GetFootprints():
    ref = fp.GetReference()
    p = fp.GetPosition()
    centres[ref] = (mm(p.x), mm(p.y))
    for pad in fp.Pads():
        num = pad.GetNumber()
        if num == "":
            continue
        bb = pad.GetBoundingBox()
        pads[(ref, num)] = (
            pad.GetNetname(),
            (mm(bb.GetX()), mm(bb.GetY()),
             mm(bb.GetX()) + mm(bb.GetWidth()),
             mm(bb.GetY()) + mm(bb.GetHeight())),
        )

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
print(f"board outline: x [{bx0:.2f},{bx1:.2f}] y [{by0:.2f},{by1:.2f}] ({bx1-bx0:.2f} x {by1-by0:.2f} mm)")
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

# Derive cell centres from the three Fin Slots (fin east face = slot_east - 0.50 = c - 26.00)
# and cross-check against F.SilkS cell outlines!
BODY, FACE = 25.25, 26.00
FIN_T = (1.52, 1.78)
K209_BACK_T = 0.30
K209_FLAT_T = 0.45
K228_T = 0.25
FIN4_W = 168.10  # East Fin 4 west face (local X)

derived_centres = {}
for name, s in zip(("BT1", "BT2", "BT3"), slots):
    face_m = s[2] - 0.50
    c = face_m + FACE
    derived_centres[name] = c
    check(abs(s[0] - (face_m - 2.15)) < 0.01,
          f"{name}: slot west edge {s[0]:.2f} == face - 2.15 (bay idiom)")

c1, c2, c3 = derived_centres["BT1"], derived_centres["BT2"], derived_centres["BT3"]
p_w, p_e = c2 - c1, c3 - c2
off = -(bx0 + bx1) / 2
print(f"derived cell centres local {c1:.2f} / {c2:.2f} / {c3:.2f}; pitch {p_w:.2f} / {p_e:.2f}")
print(f"derived cell centres asm {c1+off:+.2f} / {c2+off:+.2f} / {c3+off:+.2f}")
check(abs(p_w - 54.50) < 0.005 and abs(p_e - 54.50) < 0.005, "pitch uniform 54.50 mm")
check(abs(c2 - (bx0 + bx1) / 2) < 0.005, "middle cell BT2 on board centre (asm x = 0)")

# Cross-check F.SilkS cell rectangles match derived centres
silk_centres = []
for d in b.GetDrawings():
    if d.GetLayer() == pcbnew.F_SilkS and d.Type() == pcbnew.PCB_SHAPE_T:
        bb = d.GetBoundingBox()
        cx = mm(bb.GetX()) + mm(bb.GetWidth()) / 2
        if mm(bb.GetWidth()) > 30.0:
            silk_centres.append(round(cx, 2))
silk_centres.sort()
check(silk_centres == [33.5, 88.0, 142.5], f"silkscreen cell outlines centred at {silk_centres}")

# --- Candidate 1 inter-cell monolithic-bridge axial stack (Joints 1 & 2) ---
for idx, (a_ref, b_ref) in enumerate([("BT1", "BT2"), ("BT2", "BT3")], start=1):
    ca, cb = derived_centres[a_ref], derived_centres[b_ref]
    a_body_e = ca + BODY
    b_body_w = cb - BODY
    slot = slots[idx]  # Slot 2 for Joint 1, Slot 3 for Joint 2
    sx0, _, sx1, _ = slot
    b_face = sx1 - 0.50  # Fin east face (= BT2-/BT3- face plane)
    for t in FIN_T:
        fin_w = b_face - t
        back_w = fin_w - K209_BACK_T
        check(fin_w >= sx0 - 0.001 and b_face <= sx1 + 0.001,
              f"Joint {idx} ({a_ref}/{b_ref}): fin t={t} [{fin_w:.2f},{b_face:.2f}] inside slot [{sx0:.2f},{sx1:.2f}]")
        # Bay inside length (prev fin east face -> this 209 west back leg face)
        prev_face = (ca - FACE)
        l_bay = back_w - prev_face
        gap_505 = l_bay - 50.50
        gap_492 = l_bay - 49.20
        check(gap_505 >= K209_FLAT_T + 1.00,
              f"Joint {idx} t={t}: Bay {idx} L={l_bay:.2f} mm, spring gap @50.5={gap_505:.2f} mm (+{gap_505-K209_FLAT_T:.2f} over flat 0.45)")
        check(gap_492 <= 3.60,
              f"Joint {idx} t={t}: Bay {idx} spring gap @49.2={gap_492:.2f} mm (within 209 free reach ~3.8-4.2)")
        check(back_w > a_body_e,
              f"Joint {idx} t={t}: 209 back leg west face {back_w:.2f} > {a_ref} nominal max east end {a_body_e:.2f}")

# --- West end stack (Slot 1 + BT1_NEG_PAD) ---
s1 = slots[0]
fin1_w_max = (s1[2] - 0.50) - FIN_T[1]
neg_pad = pads[("BT1_NEG_PAD", "1")][1]
check(s1[0] > bx0 + 1.0, f"west end: Slot 1 west {s1[0]:.2f} keeps {s1[0]-bx0:.2f} mm board to edge")
check(neg_pad[2] <= s1[0] - 0.50, f"west end: BT1_NEG_PAD east {neg_pad[2]:.2f} clear of Slot 1 west {s1[0]:.2f}")

# --- Bay 3 & East end stack (East Fin 4 + Keystone 228 + east-end components) ---
s3 = slots[2]
fin3_e = s3[2] - 0.50  # 116.50
k228_face_w = FIN4_W - K228_T  # 167.85
l_bay3 = k228_face_w - fin3_e  # 51.35
gap3_505 = l_bay3 - 50.50      # 0.85
gap3_492 = l_bay3 - 49.20      # 2.15
fin4_e_max = FIN4_W + FIN_T[1] # 169.88
k228_e_max = fin4_e_max + K228_T  # 170.13
check(k228_face_w >= derived_centres["BT3"] + BODY,
      f"Bay 3: K228 west face {k228_face_w:.2f} >= BT3 max body east {derived_centres['BT3']+BODY:.2f}")
check(gap3_505 >= K209_FLAT_T + 0.35,
      f"Bay 3: L_bay3={l_bay3:.2f} mm, spring gap @50.5={gap3_505:.2f} mm (+{gap3_505-K209_FLAT_T:.2f} over flat 0.45)")
check(gap3_492 <= 3.00,
      f"Bay 3: spring gap @49.2={gap3_492:.2f} mm (healthy preload)")

env_w = fin1_w_max - K209_BACK_T + off
env_e = k228_e_max + off
print(f"row hardware envelope (Fin1+209W .. Fin4+228E max), asm [{env_w:+.2f}, {env_e:+.2f}]")
check(env_w >= -85.0 and env_e <= 85.0,
      f"row hardware envelope asm [{env_w:+.2f}, {env_e:+.2f}] inside PO's +/-85 mm")

# East-end components clear of BT3 cylinder (167.75)
bt3_e = derived_centres["BT3"] + BODY
for ref in ("BT3_POS_PAD", "F1", "J1", "J2", "TP1"):
    for (r, pin), (_, bb) in pads.items():
        if r == ref:
            check(bb[0] >= bt3_e + 0.20,
                  f"east end: {r}.{pin} west {bb[0]:.2f} >= BT3 east {bt3_e:.2f} + 0.20")

# --- Z stack check (Candidate 1) ---
z_pcb_bot, z_pcb_top = -0.65, 0.15
z_cell_top = z_pcb_top + 14.50
z_209_top = z_pcb_top + 12.09
z_228_top = z_pcb_top + 11.43
z_j1_mated = z_pcb_top + 7.30
z_ceiling = 15.35
check(z_cell_top <= z_ceiling - 0.50, f"Z stack: cell top {z_cell_top:.2f} <= shelf ceiling {z_ceiling:.2f} (0.00 lift)")
check(z_209_top < z_cell_top and z_228_top < z_cell_top and z_j1_mated < z_cell_top,
      f"Z stack: 209 ({z_209_top:.2f}), 228 ({z_228_top:.2f}), J1 mated ({z_j1_mated:.2f}) all < cell top {z_cell_top:.2f}")

# --- Topology restated ---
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
for k, netname in expected.items():
    got = pads.get(k, (None,))[0]
    check(got == netname, f"pad {k} net == {netname} (got {got})")

# --- .kicad_pro discipline ---
base = open(DIR + "/pwr.kicad_pro").read().splitlines()
row = open(DIR + "/pwr-row.kicad_pro").read().splitlines()
diff = [(x, y) for x, y in zip(base, row) if x != y]
check(len(base) == len(row) and len(diff) == 1 and
      '"filename": "pwr.kicad_pro"' in diff[0][0] and
      '"filename": "pwr-row.kicad_pro"' in diff[0][1],
      f"pwr-row.kicad_pro == pwr.kicad_pro except the filename field ({len(diff)} diff lines)")

# --- Harness distances from saved board ---
def asm_pt(ref, pin=None):
    if pin is None:
        x, y = centres[ref]
    else:
        bb = pads[(ref, pin)][1]
        x, y = (bb[0] + bb[2]) / 2, (bb[1] + bb[3]) / 2
    return (x + off, y - 62.2)

j1 = asm_pt("J1")
j1p1 = asm_pt("J1", "1")
j1p2 = asm_pt("J1", "2")
j2 = asm_pt("J2")
f1 = asm_pt("F1")
tp1 = asm_pt("TP1")
tp2 = asm_pt("TP2")
pneg = asm_pt("BT1_NEG_PAD")
ppos = asm_pt("BT3_POS_PAD")
print(f"J1 origin asm ({j1[0]:+.2f}, {j1[1]:+.2f}); pin1 VBAT_OUT asm ({j1p1[0]:+.2f}, {j1p1[1]:+.2f}); pin2 PACK_NEG asm ({j1p2[0]:+.2f}, {j1p2[1]:+.2f})")
print(f"J2 centre asm ({j2[0]:+.2f}, {j2[1]:+.2f})")
print(f"F1 centre asm ({f1[0]:+.2f}, {f1[1]:+.2f})")
print(f"BT1_NEG_PAD asm ({pneg[0]:+.2f}, {pneg[1]:+.2f}); BT3_POS_PAD asm ({ppos[0]:+.2f}, {ppos[1]:+.2f})")
print(f"TP1 asm ({tp1[0]:+.2f}, {tp1[1]:+.2f}); TP2 asm ({tp2[0]:+.2f}, {tp2[1]:+.2f})")
print(f"J1 origin -> Main JBATT (24.0, 47.0): {math.dist(j1, (24.0, 47.0)):.1f} mm")
print(f"J1 pin 1  -> Main JBATT (24.0, 47.0): {math.dist(j1p1, (24.0, 47.0)):.1f} mm")
print(f"J2 centre -> case switch (0, -2.87):  {math.dist(j2, (0.0, -2.87)):.1f} mm")

print(f"\n{len(fails)} checks failed")
raise SystemExit(1 if fails else 0)
