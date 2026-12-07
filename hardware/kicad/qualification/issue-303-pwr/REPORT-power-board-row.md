# Issue #303 — power board row redesign (north-row floor board)

**Status: COMPLETE 2026-12-06. DRAFT — NOT FOR ORDER.**
**GEOMETRY SUPERSEDED 2026-12-07** by `REPORT-power-board-row-correction.md`:
the pass-1 review failed this build's joint geometry (pitch 50.5
vs the 52.0 face datum + fin), and the PO approved a grown pitch
(54.50, board 176). This report remains the record of the first
build; its electrical results stand, its positions/envelope do not.
Branch `power-board-row-redesign` (from `issue-303-pwr` tip `da0d058fb`).

Design basis: `STUDY-main-impact-v6-revision.md` (branch
`interface-overlap-solder`) candidate **(a)**, PO-approved — a long
board under the north battery row, doubling as the row's support
floor. The bay board (`pwr.kicad_pcb`) is untouched on this branch;
the schematic is untouched (byte-identical), so the Stage 1 ERC 0
stands and the series topology is preserved by construction.

- Board: `pwr-row.kicad_pcb` — **170.0 × 15.4 mm, 2 layers, 0.8 mm**
  (same stackup as the bay board), SHA-256
  `1182e5ad33d3ea173911fb78698c026ce22aa7e51ce9f767e83b74a5dec88aeb`.
- Project: `pwr-row.kicad_pro` — a copy of the tuned `pwr.kicad_pro`
  (filename field adjusted), so the row board carries the same rules.
  `pwr.kicad_pro` itself is unchanged (SHA-256 `1df89d32…` before
  and after the build; the pcbnew save cycle did not rewrite it).
- Tooling: `.issue303-runtime/build_row_board.py` (build),
  `.issue303-runtime/row_board_check.py` (checker),
  `.issue303-runtime/drc-row.rpt` (DRC). Render:
  `render-pwr-row-top.png` (this directory).

## As built

Board-local frame: origin NW corner, +x east, +y south; row axis at
local y = 7.7. **asm = local + (−85, −62.2)**: board asm extent
x ±85.0, y −62.2..−46.8 — inside the feasibility study's row channel
band (asm y −62.4..−46.7). Z: board top at **Z 0.15** (the old
board's level), so the board occupies Z −0.65..+0.15 and the cells
seat on it as their floor (cell envelope 0.15–14.65, unchanged).

- **Cells** lie E–W, centres asm (−50.5, −54.5) / (0, −54.5) /
  (+50.5, −54.5), **all oriented + east / − west** — a series row:
  at each joint the west cell's + faces the east cell's −. Contact
  faces at centre ±26.00 (Stage 1 datum: IEC AA max 50.5 +
  0.75/end). Keystone **209 springs on all three − (west) ends,
  ~~5231 buttons on all three + (east) ends~~** *(ERRATUM 2026-12-07 / D-065: Keystone
  5231 is an SMT leaf spring, 13.84 mm tall, 7.62 mm tail, NOT a positive
  button with a keying recess; contact method superseded by Candidate 1
  in `REPORT-power-board-contact-fix.md`)* — the Stage 1 keying
  idiom, unchanged.
- **Negative ends** keep the bay board's fin idiom: a case fin rises
  through a board slot, its cell-side face ON the −26.00 plane, the
  ear land ending 0.25 clear of the slot edge. Slots (local)
  [face−2.15, face+0.50] × y [3.2, 12.2] at faces 8.5 / 59.0 / 109.5
  (asm x spans [−78.65, −76.0], [−28.15, −25.5], [22.35, 25.0]).
- **Bridges**: at each joint the two facing lands overlap into a
  single island (BT1.1+BT2.2 = BRIDGE_N, BT2.1+BT3.2 = BRIDGE_S),
  fatted by a pour each — the bridge length is ≈ 0, shorter than
  the bay board's pour bridges.
- **East end zone** (local x ≥ 163.2, east of BT3's + land) carries
  F1, J2, J1 and TP1; TP2 sits in the west end zone. **PACK_NEG**
  returns from BT1's ear land to J1.2 on **B.Cu** along local
  y = 14.3 (south of all three slots), vias at local (5.0, 14.3)
  and (165.2, 14.3). PACK_POS_RAW is a pour from BT3.1 to F1.1;
  PACK_POS_FUSED and VBAT_OUT are short F.Cu tracks in the end zone.

## Connectors (asm) and harness lengths

| Item | Position (asm) | Notes |
|---|---|---|
| J1 centre | (81.8, −49.9) | pin 1 (81.18, −49.9) = VBAT_OUT (+), pin 2 (82.43, −49.9) = PACK_NEG — same pinout as the bay board |
| J2 centre | (81.6, −54.5) | pads (79.6, −54.5) fused / (83.6, −54.5) output |
| F1 centre | (81.0, −58.8) | PTC 1206, + leg as before |

- **Battery leads: 0 mm** (contacts integral on the board, as today).
- **J1 → Main JBATT (east band)**: Main's redesign puts JBATT in the
  east band (Main board x 112–134, y 104–122 → asm x 12..34,
  y 34..52, centre (23, 43)). Straight-line from J1: **≈ 110 mm** to
  the band centre, ≈ 97 mm to the nearest corner (34, 34) — a
  ≈ 120 mm routed class GH–GH cable (the current design's class is
  ≈ 100 mm). If Main instead takes JBATT's north-edge slot
  (asm (7.5, 8.2)), the same J1 gives ≈ 94 mm straight-line.
- **J2 → power switch**: the switch stays on the bay south wall
  (pads centre asm (0, −2.87)). Straight-line **≈ 97 mm**, a
  ≈ 105 mm routed two-wire loop through the freed bay.

## Fixing assumption (for the case follow-up)

The board is the row channel's floor, trapped under the cells:
**case snap tongues on both long edges** (the 0.5 mm edge strips are
kept pad/via-free along the full length and marked on Dwgs.User) +
**end stops at both board ends**. The 209 springs land on **case
fins rising through the board's three fin slots** (fin 1.52–1.78 mm
thick, cell-side face on the −26.00 plane; the west fin continues
the channel end wall; the two joint fins, bodies at asm
x [−27.78, −26.0] and [22.72, 24.5] for max thickness, are new
mid-channel case features). Tongue/claw/fin design is the case
follow-up's, as the bay board's fixing was Issue #296's.

## Verification (as-saved board)

- **DRC (kicad-cli): 0 violations / 0 unconnected pads / 0 footprint
  errors** — the bay board's clean standard, under the tuned
  project settings.
- **Checker: 256 PASS / 0 FAIL** — pad→net map equals the Stage 1
  topology; series walk J1.2 → BT1 → BT2 → BT3 → F1 → J2 → J1.1
  traverses each cell exactly once, no net on both terminals of any
  cell; outline exactly 170.0 × 15.4; every + pad spans its +26.00
  face line; every − ear land ends 0.25 clear of its slot with the
  fin face on the −26.00 plane; joint lands overlap into one island
  per bridge; all four pours carry stored fill, probe-verified
  clear of the slots; tongue strips pad/via-free.
- **ERC**: schematic untouched — Stage 1 ERC 0 stands.

## Deviations from the revision study

1. **Width 15.4, not ≈ 16.** Centred on the row axis, 15.4 sits
   inside the measured channel band (−62.4..−46.7) with clearance
   on both sides; a full 16.0 would stand proud of the band's
   south edge. Length 170 as studied.
2. **J1/J2 sit in the east end zone, not on the south edge.** The
   study's ≈ 90 mm output / ≈ 44 mm switch figures priced
   south-edge sites, but the cell row covers the board's south
   edge (cells span local x 9.25..163.2 over the axis; a 2.9 mm GH
   connector and hand-soldered wire pads cannot sit under a cell).
   The end zones are the first available sites: output ≈ 110,
   switch loop ≈ 97 straight-line. Alternatives priced: J1 at the
   west end ≈ 140 (worse, and the fused + rail would then cross
   the board instead of the − rail); a southward tab at the east
   end could reach ≈ 104 but invents case geometry outside the
   feasibility study's measured mods — not taken. Neither number
   threatens feasibility (stock GH cable class; a plain wire loop).
3. **Uniform cell orientation** (+ east) instead of the bay's
   alternating: forced by the row's series geometry. Schematic,
   nets and contact-part assignment unchanged (deviation 3 in the
   study's terms is a non-issue — the study's "alternating" was a
   property of the side-by-side bay, not of the topology).
4. **New footprint variant** `CELL_AA_CONTACT_PAIR_J` for BT1/BT2:
   the + land is trimmed on its joint side (ends 0.25 east of the
   joint fin slot, still spans the +26.00 face), because the slot
   would otherwise mill the full-length land. Precedent: the bay
   board's pad-2 trim in its fixing revision. BT3 keeps the full
   land. The schematic's footprint assignment is a project-level
   note for adoption time; the board is built standalone per the
   project's established idiom, as the bay board was.
5. **Joint fins are new mid-channel case features** (the bay's fins
   stood in its end walls). Fallback if the case stage rejects
   them: board-edge doubler tabs in the same slots (Stage-1
   input 5 idiom) — the slot positions serve either.

## Follow-ups

- **Case follow-up**: channel fins (incl. the two joint fins),
  snap tongues/claws and end stops per the fixing assumption
  above; switch-wire routing through the freed bay.
- **Build-time fit checks** *(superseded 2026-12-07 by D-065 /
  `REPORT-power-board-contact-fix.md` — Keystone 5231 is an SMT leaf
  spring, 13.84 mm tall, 7.62 mm tail, not a positive button; open
  bench gate is now Candidate 1's 209 back-leg contact through the
  0.80 mm PETG Ø6.5 mm keying aperture)*: ~~the joint contact stack —
  5231 tab and 209 ear share the merged joint lands~~ — and
  reverse-insertion keying, with real contacts and a real cell.
- **Manufacturing**: package not regenerated. Parts are unchanged
  (F1 + J1 PCBA; contacts hand-fit; switch off-board); the
  `manufacturing/` package still describes the bay board —
  regenerate CPL/Gerbers when the row design is adopted.
