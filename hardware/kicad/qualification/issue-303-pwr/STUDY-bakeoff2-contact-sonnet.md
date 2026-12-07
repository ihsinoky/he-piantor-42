# Bake-off round 2 — cell-contact connection method (worker: sonnet)

Study only. `pwr.kicad_pcb`, `pwr-row.kicad_pcb` and the schematic are untouched.
Date of all web figures: 2026-12-07 (Octopart seller feeds, see §6). Branch
`bakeoff2-contact-sonnet`, base fa6d92622.

## 0. Summary (read this first)

1. **The gap is bigger than "no path from the 209 eyelet to the ear land".**
   The Keystone catalog sheet for **5231** (M60 §1 FRev3 p.10, retrieved via
   Octopart's datasheet mirror) shows it is a **surface-mount leaf spring**
   (13.8 mm tall, 5.1 mm wide, 0.25 mm spring steel, tail 7.6 mm long on the
   side *away* from the spring). It is **not a "button" contact and has no
   recessed location facility**. `docs/decisions.md:1396` and design-note
   line 59 call it a button; both are wrong. Consequences: (a) the
   reverse-insertion keying claimed for it (audit C8) does not exist;
   (b) its 7.6 mm tail cannot sit where footprint pad 1 puts it (§1.3).
2. **Both polarities have an open interface at the joints**, not only the 209.
   A plain 5231 cannot be placed at a joint without its tail running into the
   case fin; every other standard Keystone positive contact needs more axial
   room than the 0.72–0.98 mm the row leaves between the + face plane and
   the fin (§3).
3. The ear-land lift problem itself has a **cheap, clean fix that works at
   the existing pitch**: relocate the 209 solder point out of the cylinder
   footprint into the board's side corridors / the inter-cell gap (§2.4).
   That part is common to both candidates.
4. **Recommendation:** Candidate A (5223 plate + 209 + gap-pad jumper), which
   needs pitch 54.5 → 55.1 (board 176.0 → 178.4). That crosses the PO's
   176 mm cap, so it is a **priced PO decision**. Candidate B (trimmed 5231,
   existing pitch) is cheaper and board-neutral but its joint is mechanically
   unproven; I list it as the gated alternative with a $-scale mock-up test.
5. Two things I could not verify from primary sources and which gate the
   recommendation: the 209's real axial working range (§1.2) and the exact
   5223 boss form/tab width (§1.4). Both are cheap to settle with parts in
   hand (§7).

## 1. Verified current state

### 1.1 Board (read from `pwr-row.kicad_pcb`, `REPORT-power-board-row-correction.md`)

- 176.0 × 15.4 × 0.8 mm; local = asm + (88.0, 62.2); cell centres local
  x 33.5 / 88.0 / 142.5, y 7.7; pitch 54.50; footprints BT1/BT2
  `CELL_AA_CONTACT_PAIR_JE`, BT3 `CELL_AA_CONTACT_PAIR`, all rotated −90°.
- Footprint pads (JE): pad 1 (+ land) rel-centre east +22.30..+26.10, 5.0 y ×
  3.80 x; pad 2 (209 "ear land") at 23.775 west, rel −25.25..−22.30, 5.0 ×
  2.95. Pad 2 is therefore under **its own cell's west end**; the brief's
  "under the neighbouring cell" is the same land seen from the west cell's
  frame (+29.25..+32.20).
- Fin slots (local): [5.35, 8.00] / [59.85, 62.50] / [114.35, 117.00] ×
  y [3.2, 12.2]. The bridge between a + land and the next − land is carried by
  the pour wrapping the slot north and south (0.75 mm necks) — this net
  path **already exists** and is reused below.
- Other copper near the ends: TP2 (2.9, 3.4), PACK_NEG via (4.2, 14.3) west;
  F1 (169.0, 3.4), J1 (172.9, 12.3), J2 (174.3, 7.7) east.

### 1.2 Keystone 209 (catalog p.12 "Snap-on contacts", mirror
`datasheet.octopart.com/209-Keystone-datasheet-10928094.pdf`, read as image)

| Item | Datasheet | Brief / repo |
|---|---|---|
| Material | 0.012" (0.30) spring steel, Ni plate | same |
| Clip gap | 0.062" (1.57) nominal; text: clips onto 1.52–1.78 | same |
| Width | 0.312" (7.9) | 7.9 |
| Length (plan) | **0.476" (12.1)** | 11.4 (distributor listing) |
| Spring depth shown | 0.250" (6.4) overall, 0.254 (6.5) ref | not stated |
| Feature | "Solder ear to facilitate soldering of wire lead" | eyelet ≈ Z 10 |

The drawing gives no ear position; Z ≈ 10 is the brief's figure, not mine.
**Open point:** the repo reads Keystone's layout guide (p.42 Fig. 2, L = 57.4
inside for 209+209 on AA) as ≈ 3.45 mm of spring per end *at maximum cell
length*, then budgets only 0.75 mm per end in the pitch. A 6.4 mm free-depth
leaf compressed to 0.75 mm is near solid. If the vendor's 3.45 is the right
working figure, the row is short by ≈ 2.7 mm per − end (pitch ≈ 57.2).
I could not retrieve p.34/p.42 to settle it → §7 gate G1. It affects every
candidate equally, so it does not change the ranking.

### 1.3 Keystone 5231 (catalog p.10, mirror `...5231-Keystone-datasheet-10930007.pdf`)

SMT leaf spring "AA · CR2 · A · 9V", 0.010" spring steel, tin-nickel; bulk
5231 / reel 5231TR / matte-tin 5331. Side view: upright 13.8 (0.545) tall
(11.0 ref to the spring crest), tail 7.6 (0.300) long, spring leaf 7.6 deep
on the **opposite side from the tail**; width 5.1 (0.200); solder hole Ø2.5
at 2.8 from the tail end. Reel: 32 mm tape, 250 pcs.

Fit against the row (2026-12-07 arithmetic from these dimensions):
- Footprint pad 1 puts the land **west** of the + face plane (under the
  cell, +22.3..+26.1). The part's tail is on the side opposite the spring,
  i.e. **east** of the upright when the spring faces the cell. Pad 1 is on
  the wrong side for this part.
- Tail east: upright at + face (local joint 1: 59.5), tail would run 59.5 →
  67.1. The fin slot starts at 59.85 and the fin stands 61.2–62.0 → the tail
  runs through the fin and the slot. **Not placeable as drawn.**
- Height 13.8 + board top 0.15 = 13.95 < 14.65: Z is fine.

### 1.4 Keystone 5223 (catalog p.15 "Spring & button contacts", mirror
`...5223-Keystone-datasheet-10924727.pdf`, read as image; some dims are
legible only at ~±0.1 mm)

"+ positive button with tab", plate 0.020" (0.51) steel, Ni plate;
plate 0.441 (11.2) wide × 0.472 (12.0) tall; button Ø0.236 (6.0), relief
0.057 (1.4); solder tab 0.118 (3.0) long below the plate, hole Ø0.060 (1.5),
tab width ≈ 1.7–2.8 (not legible). The button has **no spring** (the spring
function is the opposite polarity's 209).

### 1.5 Why the 209 interface is open (verified)

- The 209 clips on the fin; the fin is a *case* part. Nothing on the board
  touches it, and the only "path" is a land under the cell.
- Cell cylinder lift over a flat land. R = 7.25 (Ø14.5 = IEC max, matches the
  brief's cell top Z 14.65 = 0.15 + 14.5). Free height above the board at
  lateral offset d from the cell axis, h = R − √(R² − d²):

| d (mm) | 0 | 2.5 | 3.5 | 4.5 | 4.7 | 5.5 | 6.5 |
|---|---|---|---|---|---|---|---|
| h (mm) | 0 | 0.45 | 0.90 | 1.57 | 1.73 | 2.53 | 4.04 |

  Pad 2 spans d ≤ 2.5 → the cell touches it along the tangent line, so any
  solder/lead (0.3–1.5 mm) lifts the cell. The shelf margin is only 0.70.
- **The cylinder leaves board-edge corridors free.** Board half-width 7.7;
  tongue strips take 0.5 → copper corridors at d = 4.7..7.2 (local y
  0.5..3.0 south, 12.4..14.9 north) have ≥ 1.73 mm free height, enough for
  a 0.9 mm wire plus solder (≈ 1.4 mm). And the **inter-cell gap** (nub tip
  to the next shoulder, 4.0 mm at pitch 54.5) has no cylinder at all.

## 2. Candidates

Common element (both candidates) — §2.4 below: the 209's solder ear is
wired to a **gap pad** in the side corridor, not to a land under the cell.

### 2.1 Axial budget at a joint (measured from the report's stack table)

Reference datum: west cell nub tip = c_W + 25.25; + face plane = +26.00
(0.75 beyond the tip); fin west face at pitch P: c_W + P − 26.00 − t.
At P = 54.50, gap + face → fin west face = **0.72 (t = 1.78) to 0.98 (t = 1.52)**.

| + contact | Axial space it needs (tip → back of part) | Fits 54.50? |
|---|---|---|
| 5231 as drawn (tail east) | 7.6 tail through the fin | **No** (tail hits fin) |
| 5231, tail trimmed (B) | leaf works in 0.75; upright 0.25 back-to-front; tail ≤ 0.35 before the slot | geometry yes, joint weak |
| 5223 plate (A) | boss 1.4 + plate 0.51 = 1.91 from tip; fin west face must be ≥ tip + 1.91 | **No**: short by 0.44 (t = 1.78) / 0.18 (t = 1.52), see below |

On the common datum (tip = c_W+25.25):
fin west face (t = 1.78) = c_W + 54.5 − 26.0 − 1.78 = c_W + 26.72; the 5223
back face needs c_W + 25.25 + 1.91 = c_W + 27.16 → **short by 0.44 (t = 1.78),
0.18 (t = 1.52)**. Pitch for zero overlap = 54.5 + 0.44 = 54.94; adopt
**55.10** (0.16 clearance at t = 1.78). Per joint +0.6, two joints +1.2 →
board **177.2**; plus the east-end rework below (+1.2) → **178.4**.

### 2.2 Candidate A — 5223 plate (+) + 209 on fin (−) + gap-pad jumper

Contacts
- − end (3×): Keystone 209 clipped on the case fin, unchanged. The ear is
  wired (AWG26 silicone, ≈ 15 mm) to the gap pad.
- + end (3×): Keystone 5223 plate stands on the board against the cell's +
  nub; its boss crest = nub tip of a max-length cell. Cell compliance is
  provided by the 209 alone (the cell is pushed onto the + boss by the 209
  spring; shorter cells simply sit further from the − fin, 209 reach ≥ 2.8 mm
  for a 49.2 mm cell per the repo's own reading).

Fit numbers (P = 55.10, local, joint j with west centre c_W):
- boss crest c_W+25.25; plate flat face c_W+26.65; back c_W+27.16.
- fin west face c_W + 55.10 − 26.00 − 1.78 = c_W+27.32 (t = 1.78) /
  c_W+27.58 (t = 1.52): clearance 0.16 / 0.42.
- Z: plate bottom on board top (0.15) + 12.0 = 12.15 < 14.65 ✓ (2.50 spare).
  Gap pad + wire: ≤ 1.4 mm in a zone with 0 cylinder (gap) ✓.
- Tab: 3.0 long; board 0.8 → 2.2 mm would protrude below. **Builder trims the
  tab to ≈ 1.0 mm** with cutters (one cut per plate, 3 plates) or the board
  floor Z budget is re-checked (case floor at −0.65; not assumed).

Resistance (class estimates — I found no Keystone resistance spec; the
vendor-neutral "< 30 mΩ" is an SMT-spring claim from a non-Keystone page;
the repo's own study uses 50 mΩ per contact, which I carry as the upper
bound):

| Element (per joint) | Low | High |
|---|---|---|
| 5223 boss ↔ cell + nub | 10 | 40 |
| 5223 plate + tab solder | 2 | 3 |
| pour necks (2 parallel, 0.75 × ~3 mm × 35 µm) | 1 | 2 |
| corridor pad solder + jumper wire (AWG26, 15 mm, 134 mΩ/m) + ear solder | 4 | 6 |
| 209 clip/body | 2 | 4 |
| 209 leaf ↔ cell − | 20 | 50 |
| **joint** | **≈ 40** | **≈ 105** |

Ends: BT1− (209 + jumper + trace) ≈ 30–60; BT3+ (5223 + trace) ≈ 15–50.
**Chain total ≈ 125–315 mΩ.** Design current: the repo holds the load model
(4.65 Wh/day, ≈ 0.2 W mean) but no peak input-current figure I could find;
I used **1.0 A at 3.0 V cell stack** (peak load ≈ 1.6–2.5 W ÷ (3.0 V × 0.85)
= 0.63–1.0 A; the brief's 1–2 A class is the upper edge). At 1.0 A the drop
is **0.125–0.315 V = 28–105 % of the 0.30–0.45 V budget** (low estimate vs
0.45 V; high vs 0.30 V). At 0.63 A: 18–66 %. The high end is only safe if
the real leaf resistance is nearer 30 than 50 mΩ → measure (§7 G2).
Note the budget must also carry the cells' own ≈ 3×(20–30) mΩ and F1.

Swap: pull the cell out against the 209 (lift the + end first, slide away
from the − leaf), reverse to insert; tool-free. Cycle tolerance: Keystone
publishes no rating; leaf steel 0.30 mm used well inside its range, a
set-rotation of ~1 swap/2–14 days ≈ 25–180 swaps/yr per cell → low
exposure. Contact keeps under shock because the 209 spring holds the cell
against the rigid boss.

Assembly steps (builder, one-off): 1) reflow/hand-solder board; 2) fit 3×
5223 into slots, trim tabs, solder 2 joints each (6 joints); 3) clip 3× 209
on the case fins; 4) solder 3× jumpers ear → gap pad (6 joints); 5) fit cells.
= 4 operations, ≈ 12 hand joints.

Parts / availability (Octopart seller feeds, 2026-12-07; DigiKey, Mouser and
Farnell pages returned 403/JS and could not be read here):

| Part | Distributor | Stock | Price (USD) |
|---|---|---|---|
| 209 | Future Electronics | 28,060 | 0.1919 @1 · 0.138 @750 |
| 209 | Heilind Americas | 25,773 | 0.1919 @1 · 0.1502 @9,700 |
| 209 | TME (KEYS209) | 1,836 | 0.268 @10 · 0.191 @100 |
| 209 | RS | 64 | 0.29 @1 |
| 5223 | Future Electronics | 12,340 | 0.0969 @1 · 0.0864 @1,000 |
| 5223 | TME (KEYS5223) | 3,450 | 0.143 @10 · 0.11 @100 |
| 5223 | RS | 640 | 0.34 @1 |
| 5223 | Farnell UK | — | web-search snippet: "no longer stocked" (not re-read) |

Lifecycle: all listed as active offers on 2026-12-07; the Octopart
"Lifecycle Status" field was not extracted — treat as unconfirmed.
Cost: 3×209 + 3×5223 ≈ 3×0.19 + 3×0.10 ≈ **$0.9** (+ wire, shipping).

### 2.3 Candidate B — trimmed 5231 (+) + 209 (−) + gap-pad jumper, pitch 54.50

Contacts: − as in A. + = 5231 with the builder cutting the tail to ≈ 0.4 mm
and standing it with spring toward the cell; upright 0.25 at the + face
plane (c_W+26.00..26.25), tail rests on a 0.35–0.85 mm land
[c_W+25.5, c_W+26.35] (slot west edge = c_W+26.35), spring-leaf working zone
0.75 mm as in the repo's model.

Fit: pitch unchanged; Z 13.95 < 14.65 ✓. Mechanics: the cell pushed by the
209 loads the upright toward the fin (0.72–0.98 air gap behind it, so it can
deflect ≤ 0.7 mm then seats on the fin); the tail end is pressed *into* the
land by that moment. Joint area 5.1 × 0.4–0.85 ≈ 2–4 mm² — weak and
unproven (the part is designed for a 7.6 mm tail).
Resistance: as A, but the + contact is a leaf (20–50): joint ≈ 50–115 mΩ,
chain ≈ 150–340 mΩ (+25 mΩ vs A at both ends of the range).
Swap: identical; the cell's + nub sliding on a leaf wears the tin-nickel plate
a little more than on a boss.
Assembly: same count as A (cut tail ×3 extra).
Parts: 5231 TME 3,953 pcs @ 0.293 @10 / 0.234 @500; Bisco 2,500 @ 0.1498 @5,000;
Heilind/Newark/Sager/Interstate list 0 stock (reel MOQ 5,000 pricing at
$0.1498–0.1593) → **only TME is practically buyable for a hobby quantity**
(single-source in practice; fails the "≥ 2 distributors with stock" rule for
small lots). 3 × 0.29 ≈ $0.9 + 209s ≈ **$1.5**.
Reverse insertion: not keyed (leaf on both ends).

### 2.4 Common fix: relocating the 209 solder point (both candidates)

Replace pad 2 (under the cell, 5.0 × 2.95 at rel −25.25..−22.30) with a
**gap pad** on the existing pour:

- Joint j (j = 1, 2), local coordinates, pitch P:
  centre x = c_W + 28.10 (inside the nub-tip→shoulder gap
  [c_W+25.25, c_W+P−25.25]), y = 1.90, size 3.0 (x) × 2.2 (y) → spans
  x [c_W+26.60, c_W+29.60], y [0.80, 3.00]. d = 7.7−3.0..7.7−0.8 = 4.7..6.9
  → also outside any cylinder because it lies in the gap. Overlap with the
  fin slot (y ≥ 3.2): none (0.2 clear); mask/paste normal.
  Connected to the − net by 0.75 mm trace/pour to the existing
  slot-wrapping neck (south neck already exists).
- BT1− (west end): pad at x [0.8, 4.6] y [12.4, 14.9] on PACK_NEG joined to
  the existing via (4.2, 14.3); keep ≥ 0.25 from the via (shift pad west if
  DRC objects).
- BT3+ (east end) in A: plate's tab pad per §3.
- Remove F.Paste on the old pad 2 (or delete it): nothing is soldered under
  the cell. Net connectivity is preserved through the gap pad, so the
  netlist/topology check should be unchanged (series walk J1.2 → BT1 → BT2
  → BT3 → F1 → J2 → J1.1).

## 3. Exact board changes for the recommendation (Candidate A)

All numbers local (x along board from the west edge, y from the south edge).
P = 55.10 → centres c1 = 33.50, c2 = 88.60, c3 = 143.70; board 178.4 × 15.4.
**This breaks the PO's 176 mm cap by 2.4 mm → decision point D1.**

1. **Board outline:** x 0..178.4 (west zone 5.35 unchanged).
2. **Fin slots** (− face plane = c_E − 26.00, slot [face−2.15, face+0.50],
   y [3.2, 12.2], unchanged idiom): [5.35, 8.00] (BT1−, unchanged) /
   [60.45, 63.10] / [115.55, 118.20]. West edge of the two interior slots
   extended **0.40 west** (→ 60.05 / 115.15) in y [5.2, 10.2] to pass the
   5223 tab with 0.25 clearance (tab ≈ 0.51 thick at x c_W+26.65..27.16 =
   60.15..60.66 / 115.25..115.76). *(Tab width unverified, §7 G3.)*
3. **Pad 1 (+ land) → 5223 foot:** delete the +22.30..+26.10 land. Add a
   plate-foot pad per + end: x [c_W+26.20, c_W+27.20] (1.0 wide, covers the
   plate footprint ±0.25), y [2.1, 5.2] and [10.2, 13.3] (two 3.1 mm foot
   pads either side of the tab slot — the plate overhangs the slot and
   rests on these; solder fillet each), joined to the + pour.
4. **Pad 2 → gap pad:** §2.4 coordinates (joint pads at x [c_W+26.60,
   c_W+29.60] = [60.10, 63.10] / [115.20, 118.20], y [0.80, 3.00]).
5. **East end (BT3+):** plate back face at c3+27.16 = 170.86; foot pads
   as in (3) at [169.90, 170.90]. F1 (now 169.0, 3.4) collides with the foot
   pad's south end (y 2.1–5.2): move F1 and TP1 **≥ 2.5 mm east**
   (east zone grows 7.5 → 8.7 mm). J1/J2 move +2.4 with the board edge.
   This is the one item I have not laid out to DRC; implementer must run it.
6. **Footprint:** new standalone `CELL_AA_CONTACT_PAIR_5223.kicad_mod`
   (not added here; the pad table above is its content).
7. **Mask/paste:** F.Paste removed from the old pad 2 area; the cell
   rests on mask-covered copper only.
8. **Do not change:** fin positions relative to the − face plane, tongues,
   PACK_NEG return (B.Cu y 14.3), board thickness.

**If PO rejects 178.4:** use Candidate B at 176.0: change only §2.4 (gap
pads) and replace pad 1 by [c_W+25.50, c_W+26.35] × y [5.15, 10.25] (5.1 wide),
subject to gate G4.

## 4. Why not the other routes (short)

- 5231 as drawn / any 5231 tail across the joint: tail 7.6 vs 4.0 gap.
- Two 209s back-to-back on one fin: each clip straddles the same 1.5–1.8 mm
  wall; 7.9 mm width × 2 does not fit a 9 mm fin / 15.4 mm board.
- Coil-spring contacts (5201/5222/5204 class): free length ≈ 10.5 mm vs
  ≈ 2 mm of space.
- Soldered cell pigtails: violates constraint 1.
- Wire direct to the ear land under the cell: lifts the cell 1.0–1.5 mm
  against 0.70 margin (the brief's own figure; d ≤ 2.5 gives h ≤ 0.45).

## 5. Risks and PO decision points

- **D1 (PO):** accept board 178.4 (+2.4, +≈ $0 at JLC 2-layer pricing for
  this size — not re-quoted) or choose B. Case outline/harness lengths follow.
- **D2 (PO):** Reverse-insertion keying does not exist (no recessed button;
  C8 is open). A reversed cell in the 3-cell chain gives ≈ 1.2 V net → the
  converter does not start (cold-start 3.0 V per D-048); no damaging current
  path was found, but cell reversal under load is possible if a user inserts
  one backward during use. Case keying or accept the risk.
- **R1:** 209 axial working range (§1.2) may force a pitch near 57 mm for
  any candidate; gate G1 before ordering boards.
- **R2:** F1 = Littelfuse 1206L050-class: hold 0.5 A / trip ~1 A (decisions.md
  D-059 text). That is *below* the 0.63–1.0 A design current used here; the
  PTC datasheet was not checked in this study but the mismatch is on the
  record and should be resolved before the contact budget matters.
- **R3:** 5223 button boss orientation (raised vs dished) read from a
  low-res drawing; if dished it changes §2.1 by up to 1.4 mm.
- **R4:** 5231 single-source for small lots (TME).
- **R5:** Fin height/notch for the jumper path is a case matter; wire runs in
  the gap beside the fin, so only a ≥ 1.5 mm clear corridor on the gap side is
  required — not verified in case files.

## 6. Sources

- Keystone catalog M60 sheets (Octopart datasheet mirror):
  209 p.12 `209-Keystone-datasheet-10928094.pdf`; 5231 p.10
  `5231-Keystone-datasheet-10930007.pdf`; 5223 p.15
  `5223-Keystone-datasheet-10924727.pdf`. Rendered and read as images.
- Octopart seller feeds fetched 2026-12-07: `octopart.com/part/keystone/{209,5231,5223,5224,5226,5232,5233}`.
- Repo: `REPORT-power-board-row-correction.md`, `pwr-row.kicad_pcb`,
  `pwr.pretty/CELL_AA_CONTACT_PAIR_JE.kicad_mod`, `docs/decisions.md:1396`,
  `.issue303-runtime/design-note.md`.
- Not obtained: keyelco.com (Cloudflare 403), DigiKey/Mouser/Farnell pages,
  Keystone layout guide p.32/34/42. The build guide Step 2-2 text is not in
  this checkout; I relied on the brief's quote.

## 7. Gates before any board spin

- **G1** Measure a real 209 on a 1.6 mm wall + AA cell: force and axial
  compression at 0.75 / 2.0 / 3.45 mm.
- **G2** 4-wire resistance of 209↔cell and 5223↔cell (target ≤ 40 mΩ each).
- **G3** Caliper the 5223: boss form, tab width, plate back face.
- **G4** (B only) Pull/push test of a trimmed 5231 soldered to a 0.4–0.85 mm land.
Cost of G1–G4 ≈ 3 each of 209/5223/5231 ≈ $2 + shipping.

## 8. Usage

My tool reported no token/usage figures in this session; no self-report is
available. The PMO's before/after snapshots are authoritative.
