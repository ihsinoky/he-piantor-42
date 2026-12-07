# Issue #303 — power board row CORRECTION (grown pitch, PO option A)

**Status: COMPLETE 2026-12-07. DRAFT — NOT FOR ORDER.**
Branch `power-board-row-redesign`. This report supersedes the
geometry of `REPORT-power-board-row.md` (the first row build,
7474e24d4); that build's electrical results stand, its joint
geometry does not.

## Why

The independent pass-1 review (Claude Code Opus, measure-first;
`~/workspace/review-scratch/REVIEW-pwr-pass1.md` §3) FAILED the
first row build: contact faces sit at centre ±26.00 (52.0 mm
face-to-face per cell) but the drawn pitch was 50.5, so each joint
was 1.5 mm short before hardware — the joint fin landed 2.3–2.5 mm
inside the west cell's body and each joint's + land sat on the far
side of its fin, under the next cell. Root cause: the row was laid
out on butted cells (3 × 50.5) with no allowance for the contact +
fin stack. **PO decision 2026-12-07, option A: grow the pitch so
the existing contact + fin idiom fits; contact parts and joint
fins unchanged.**

## Pitch derivation (from the stack, not assumed)

Stage 1 datum (unchanged, per cell): IEC AA max length 50.5 →
body ends at centre ±25.25; axial contact allowance 0.75 mm/end →
contact faces at centre ±26.00. Parts check against that datum:

- **Keystone 209** (leaf spring, − ends): clips onto a
  **1.52–1.78 mm wall** (Keystone catalog K75: "Clips easily onto
  .060 (1.52) to .070 (1.78) wall") — the case fin is that wall,
  its cell-side face ON the −26.00 plane, and the leaf works in
  the 0.75 mm between the fin face and the body end. Keystone's
  layout guide (catalog p.42, Fig. 2) rates a 209+209 AA pair at
  L = 57.4 mm inside, i.e. ≈ 3.45 mm of deflection per spring at
  max cell length — the leaf's working reach covers the full AA
  length-tolerance band (the gap grows to ≈ 2.8 mm for a
  minimum-length 49.2 mm cell seated against its button), so the
  0.75 datum stands.
- ~~**Keystone 5231** (button, + ends): its contact face is the
  +26.00 plane; the button works in the 0.75 mm between the body
  end and that plane, its solder tab on the board land west of
  the plane. Nothing of the part stands east of the face plane.~~
  **[ERRATUM 2026-12-07 (D-065): Keystone 5231 / 5231TR is an SMT
  leaf-spring contact (13.84 mm tall, 7.62 × 5.08 mm pad / 6.99 mm
  tail depth, no keying recess), NOT a positive button. Disqualified
  and superseded by Candidate 1 (3× Keystone 209 monolithic bridges +
  1× Keystone 228 on East Fin 4) in `REPORT-power-board-contact-fix.md`.]**

Per joint, along the axis, rel the WEST cell's centre (fin
thickness t ∈ [1.52, 1.78]):

| # | Element | Span (rel W centre) | Size |
|---|---|---|---|
| 1 | west cell body east end | +25.25 | — |
| 2 | + button working span | +25.25 .. +26.00 | 0.75 |
| 3 | + face plane | +26.00 | — |
| 4 | + land (JE) | +22.30 .. +26.10 | spans the face, +0.10 past it |
| 5 | land→slot clearance | +26.10 .. +26.35 | 0.25 |
| 6 | fin slot | +26.35 .. +29.00 | [face−2.15, face+0.50] idiom |
| 7 | fin body | +26.72 .. +28.50 (t=1.78) / +26.98 .. +28.50 (t=1.52) | 1.52–1.78 |
| 8 | gap, + face → fin west face | +26.00 .. fin | **0.72 (t max) – 0.98 (t min)** |
| 9 | − face plane = fin east face | +28.50 | — |
| 10 | − spring working span | +28.50 .. +29.25 | 0.75 |
| 11 | east cell body west end | +29.25 | — |
| 12 | east cell ear land | +29.25 .. +32.20 | west edge = slot east + 0.25 |

Pitch = 25.25 + 0.75 + gap + t + 0.75 + 25.25 = 52.00 + gap + t.
The binding constraint is the + land: it must span the +26.00
face plane AND end ≥ 0.25 west of the slot's west edge
(slot west = pitch − 28.15), giving pitch ≥ 54.40 with the land
ending exactly ON the face plane. **Adopted pitch 54.50** — the
land reaches 0.10 past the face plane and every clearance in the
stack is positive (no zero-margin element). The reviewer's
estimate (≈ 53.5–53.8) priced the fin alone; the land/slot
clearance chain adds the remaining ≈ 0.7. A 54.40 / 174 mm
variant was rejected: it zeroes the land margin past the face
plane to save ≈ 1 mm of harness.

Row ends (same arithmetic): west end — BT1's − fin as above
(fin west face at asm −82.28 for t = 1.78), slot asm
[−82.65, −80.00], 5.35 mm of board west of the slot carrying TP2
and the PACK_NEG pour/via. East end — BT3's + face plane at asm
+80.50, full + land to asm +82.20, then the end zone below.

## As built (correction)

- Board: `pwr-row.kicad_pcb` — **176.0 × 15.4 mm, 2 layers,
  0.8 mm** (PO cap 176 respected), SHA-256
  `0a37efcbe1056ba11ae3dd87c1f1a5fd633a07ee4ad259738dd5966f57e8c54c`.
  **asm = local + (−88, −62.2)**: board asm extent x ±88.0,
  y −62.2..−46.8 (channel band unchanged), top Z 0.15 (unchanged).
- Cells: centres asm **(−54.5, −54.5) / (0, −54.5) / (+54.5,
  −54.5)**, pitch **54.50**, all + east / − west (unchanged).
  ~~209 springs on all − ends, 5231 buttons on all + ends (unchanged).~~
  **[ERRATUM 2026-12-07 (D-065): Keystone 5231 is an SMT leaf spring
  (13.84 mm tall, 7.62 mm tail), NOT a positive button; contact
  method superseded by Candidate 1 in `REPORT-power-board-contact-fix.md`.]**
- New footprint **`CELL_AA_CONTACT_PAIR_JE`** for BT1/BT2: pad 1
  trimmed on its EAST side (rel-centre span +22.30..+26.10) to end
  0.25 west of the joint fin slot. (The first build's `_J` variant
  trimmed the west side — correct only while the slot sat west of
  the face plane.) BT3 keeps the full `CELL_AA_CONTACT_PAIR`.
- Bridges: the joint lands no longer overlap (the slot stands
  between them, by design now). Each bridge is completed by its
  pour wrapping the slot north and south (0.75 mm necks,
  probe-verified filled). Topology is unchanged: pad→net map
  identical to the baseline and the first row build; series walk
  J1.2 → BT1 → BT2 → BT3 → F1 → J2 → J1.1.
- Fin slots (local): [5.35, 8.00] / [59.85, 62.50] /
  [114.35, 117.00] × y [3.2, 12.2] — the bay idiom
  [face−2.15, face+0.50] about each − face plane, unchanged.
- PACK_NEG returns on B.Cu at local y 14.3, vias at (4.2, 14.3)
  and (172.0, 14.3). Tongue strips: 0.5 mm on both long edges
  over the full 176 mm, clear of all copper (checker-verified).

## Final numbers for the case follow-up (supersede the first report)

| Item | Value (asm) |
|---|---|
| Board | 176.0 × 15.4 × 0.8; x ±88.0, y −62.2..−46.8, top Z 0.15 |
| Cell centres | (−54.5, −54.5) / (0, −54.5) / (+54.5, −54.5); pitch 54.50 |
| Row hardware envelope (cells+fins+faces) | x **[−82.28, +80.50]** — inside the PO's ≈ ±85 |
| Fin slots, x spans | [−82.65, −80.00] / [−28.15, −25.50] / **[+26.35, +29.00]** *(erratum 2026-12-07: previously listed as `[+22.35, +25.00]`, a 4.00 mm stale typo from the 50.5 mm-pitch build; actual `Edge.Cuts` in `pwr-row.kicad_pcb` is `local [114.35, 117.00]` = `asm [+26.35, +29.00]`)*; y [−59.0, −50.0] |
| Fin bodies (east face ON the − face plane) | faces at −80.50 / −26.00 / +28.50; thickness 1.52–1.78 westward from each face |
| J1 centre | **(84.9, −49.9)**; pin 1 (84.27, −49.9) VBAT_OUT, pin 2 (85.53, −49.9) PACK_NEG (pinout unchanged) |
| J2 centre | **(86.3, −54.5)**; pads N–S: J2.1 fused (86.3, −56.5), J2.2 out (86.3, −52.5) |
| F1 centre | (81.0, −58.8) |
| End stops | at the board ends, x = ±88.0 (case features just outside) |
| Snap tongues | both long edges, 0.5 mm strips, full length (unchanged) |

Harness straight-line distances (re-measured on the as-saved
board): **J1 → Main JBATT (asm (24.0, 47.0)): 114.4 mm** from the
J1 centre, 114.1 from pin 1 (≈ 125 mm routed class GH–GH cable —
select the stock length at build; the first build's figure was
112.8, the +1.6 is the row growth). **J2 → case switch (asm
(0, −2.87)): 100.6 mm** (≈ 110 routed class two-wire loop; first
build 96.6, +4.0 from the row growth and the N–S pad stack).

East-zone alternatives priced, per the brief: **J2 to the west
end** — 100.6 mm, *identical* (the switch sits at asm x 0, so the
ends are equidistant), but PACK_POS_FUSED and VBAT_OUT would then
run the board's full length on F.Cu through the south strip,
crossing the PACK_NEG feed — rejected: zero harness gain, worse
routing. **178 mm board with the old E–W J2** — J2 ≈ 99.9 but
J1 ≈ 115.5 and the board breaks the PO's 176 cap — rejected.
The adopted layout keeps J1 on the south side (shortest JBATT
run, the manufactured cable) and stacks J2's wire pads N–S,
which is what lets the 5.8 mm east zone close at 176.

## Schematic footprint naming (review §2 note) — disposition

Recorded explicitly, per the brief's either/or: **the schematic
stays unchanged.** The placed BT1/BT2/BT3 instances in
`pwr.kicad_sch` carry *empty* Footprint properties (the project's
standalone-board idiom); the one footprint name in the schematic
system is the shared library symbol `pwr:CELL_AA` →
`pwr:CELL_AA_CONTACT_PAIR`. The row board needs *different*
footprints for BT1/BT2 (JE) and BT3 (full) from that one shared
symbol, so the assignment cannot be expressed in the library
symbol — it is inherently per-board. The board of record carries
it (BT1/BT2 = JE, BT3 = full). **Adoption checklist item:** when
the design enters the schematic-driven flow, set the instance
Footprint properties BT1/BT2 = `pwr:CELL_AA_CONTACT_PAIR_JE`,
BT3 = `pwr:CELL_AA_CONTACT_PAIR` (or split the CELL_AA symbol).
Until then `pwr.kicad_sch` remains byte-identical and the Stage 1
ERC 0 stands.

## Verification (as-saved board)

- **DRC (kicad-cli): 0 violations / 0 unconnected pads /
  0 footprint errors** (`.issue303-runtime/drc-row.rpt`).
- **Checker** (`.issue303-runtime/row_board_check.py`, updated
  for the corrected geometry): **262 PASS / 0 FAIL** — pad→net
  map, series walk, outline 176.0 × 15.4, face/ear-land/slot
  relations, tongue strips, joint lands on opposite sides of
  their slots, bridge pours filled incl. the slot necks.
- **Stack self-check** (`.issue303-runtime/stack_check.py`, new):
  **62 PASS / 0 FAIL** — derives slots/centres/pads from the
  saved board and proves the per-joint and per-end 1D stack
  (no overlaps; every land on its own cell's side of the fin;
  both contact working spans exactly the 0.75 datum; envelope
  inside ±85; .kicad_pro discipline below).
- **`.kicad_pro`**: `pwr-row.kicad_pro` differs from the baseline
  `pwr.kicad_pro` in exactly one line — the `filename` field
  (machine-checked in the stack check). The build script now
  snapshots and restores it, because pcbnew's save cycle
  otherwise rewrites it from the fresh board's default design
  settings (observed during this pass; the first build's record
  was restored the same way in effect).
- ERC: schematic untouched — Stage 1 ERC 0 stands.
- Tooling: `.issue303-runtime/build_row_board_correction.py`
  (build; the first build's script is kept as its record),
  `row_board_check.py`, `stack_check.py`, `render_top.py`.
  Render: `render-pwr-row-top.png` (regenerated).

## Deviations from the first row build

1. Pitch 50.5 → **54.50**; centres asm ±50.5/0 → **±54.5/0**;
   board 170 → **176** (the PO's cap). The ±79 row envelope of
   the v6 figure record is superseded by the measured envelope
   above ([−82.28, +80.50] hardware; board ±88).
2. `_J` footprint replaced by **`_JE`** (trim on the opposite
   side) for BT1/BT2.
3. Joint lands no longer overlap into one island; the bridge is
   the pour around the fin slot. (Electrically identical;
   mechanically this is the correction itself.)
4. East end zone rearranged: F1 west-shifted onto the north
   strip (81.0, −58.8); J1 stays south (84.9, −49.9); **J2's wire
   pads now stack N–S** at (86.3, −54.5) instead of E–W — the
   E–W pair (5.6 mm span) cannot meet the 0.2 edge clearance in
   the 5.8 mm zone.
5. TP1 moved to local (166.5, 13.0) (still under BT3's + end,
   not probe-accessible with a cell fitted — as before);
   TP2 to local (2.9, 3.4).
6. Harness figures moved: J1→JBATT 112.8 → **114.4**;
   J2→switch 96.6 → **100.6** (row growth; see alternatives).

## Follow-ups (unchanged in kind)

- **Case follow-up**: embody the table above — channel fins at
  the new joint planes, snap tongues, end stops at ±88, switch
  loop ≈ 110 routed class. Cell-swap clearances re-verify
  against the new centres (the +4.0 mm per joint is axial play
  in the row's favour).
- **Build-time fit check** *(superseded 2026-12-07 by D-065 /
  `REPORT-power-board-contact-fix.md`)*: ~~the joint contact stack —
  5231 tab trimmed to the JE land and 209 ear on the fin~~ — Keystone
  5231 was misidentified (it is an SMT leaf spring, 13.84 mm tall,
  7.62 mm tail, not a button with a keying recess); the open bench
  gate is now verifying the Candidate 1 monolithic Keystone 209
  back-leg contact through the 0.80 mm PETG Ø6.5 mm keying aperture.
- **Manufacturing**: package not regenerated; `manufacturing/`
  still describes the bay board — regenerate at adoption,
  together with the schematic footprint assignment above.
