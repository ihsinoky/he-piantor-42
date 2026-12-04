# Case redesign on the Issue #308 board set (±11°) — report

Date: 2026-12-04. Branch `case-redesign-308`, worktree
`he-piantor-caseredesign`. Directory: `hardware/case/issue-308-redesign/`.

## What was rebuilt

All case parts were regenerated with build123d against the Issue
#308 board set (Main + Wing 17L/17R at ±11°), carrying the Stage B
architecture (three trays + centre infill, centre shell, hinged
north shelf 案2, plates, wing-lap bands, latch) onto the new
geometry:

| part | volume | bbox (asm mm) |
|---|---|---|
| tray-left | 55.24k mm³ | X −158.49..−6.00, Y −64.37..81.70, Z −2.65..15.15 |
| tray-right | 52.66k mm³ | X 13.00..158.53, Y −64.37..81.70, Z −2.65..15.15 |
| centre-infill | 8.10k mm³ | X −10.90..13.00, Y −64.37..81.70, Z −2.65..22.00 |
| shell-central | 11.60k mm³ | X ±41.50, Y −0.37..69.70, Z 6.20..19.10 |
| plate-left / plate-right | 2.44k mm³ each | X ∓40.50..∓154.73, Y −40.18..53.81, Z 9.40..10.90 |
| north-shelf | 61.41k mm³ | X ±155.28, Y −64.37..19.38, Z 8.00..22.00 |
| latch-slider | 0.25k mm³ | Stage B part, unchanged values |
| trackpad-cover | 0.95k mm³ | X ±27.55, Y 20.45..69.00, Z 10.30..12.70 |

Max Z over all parts = **22.00** (the mandated low-deck limit).
Case outline 317.6 × 146.07 mm per §R3; the built envelope peaks
at X ±158.53 (east, the USB wall) — zero footprint growth.

Contents of the pass, per the brief:

- Board seats/mounting for Main + both Wings: perimeter ledge
  rings (top Z 4.70) following the extracted outlines, r4.0
  bosses at all extracted mounting holes, J_WING keep-outs.
- FFC channels for the 25 mm straight FFCs both sides (below).
- USB right-wall pocket per the 2026-12-03 study (below). The
  old right-tray pocket, plate north-rim notch and north gable
  opening are gone, as the study decided.
- Centre battery bay (unchanged footprint X ±30.25,
  Y −64.37..−0.37; NiMH AA ×3 per D-062, cell top 14.65, levelled
  floor −0.65), EZmate route S with a moulded cable notch.
- Cirque Ø40 trackpad window/cover (Stage B shiplap cover,
  island r23.5 top 12.70, seat Ø44.6).
- Shelf hinge 案2 carried from Stage B (axis Y −0.57, Z 19.30,
  stop post ≈94.5°), with one new-geometry adaptation (below).

## Geometry inputs (with sources)

- Board outlines, mounting holes, footprint positions: extracted
  directly from the Issue #308 `.kicad_pcb` files in the
  redesign308 worktree by `extract_boards.py` → `inputs.json`
  (committed). Cross-checked against REPORT-308 §R3 / D-065:
  Main area 3057.78 mm² (record 3,058), Wing area 8028.09 mm²
  (record 8,028), Wing rotation exactly −11.00° about the J_WING
  anchor (fit RMS 0.193 mm), J3 asm (13.98, 16.64) matches wa3
  within 0.004 mm, Wing-L mirror fit RMS 0.008 mm.
- Key centres: wa3 `keys_new_r` (21/side) — the plate holes go at
  the key centres, not at the Wing `MH_*` NPTH positions (sensors
  sit up to 5.08 mm away).
- Connectors: J2 asm (−16.29, 16.19) F.Cu, J3 asm (13.98, 16.64)
  F.Cu (FH12-14S, top-side); J_WING asm (±34.092, 11.098) B.Cu —
  the FFC plugs into Main's top and the Wing's underside and
  dives around the Wing west edge. J4 stays at asm (0, 20).
- USB daughter board (Geon × Wolf Fly): study
  `usb-db-right-wall-study-2026-12-03.md` (PO decision
  2026-12-03) — Fly centre asm (153.84, −40.00), seat Z 3.00,
  mouth plane X 158.22, opening W14 × H5.5 centred (Y −40,
  Z 6.30), cable Molex 0369200403 (300 mm). Fly dimensions from
  the official-STEP record (board 23.57 × 8.30 × 1.59, holes
  Ø2.20 at ±9.50, shell W 8.96 / Z 0.59..4.91 above board bottom,
  EZmate housing bottom to Z −1.45 rel. board bottom).
- Z stack, bay, hinge, latch, cover profile: Stage B case code
  on branch `issue-296-stageb` (tip b5bcced7d), itself generated
  from the issue-232-final lineage.
- Centre LED optical centres: board x 92/100/108, y 83 (D-065) →
  asm (−8, 13), (0, 13), (+8, 13).

## Clearance verification (verify_case308.py, all measured)

- Boards × case parts: **zero interference** (Main, Wing R/L
  prisms at Z 4.70..5.90 vs all 9 parts). Part × part in the
  closed assembly: **zero interference**.
- Board edge → case inner wall (2.0 wall): Wing R/L min **0.99
  mm** (study rim range 1.0–1.7), Main min 2.81 mm.
- Main ↔ Wing R **8.14 mm** (record 8.14), Main ↔ Wing L **7.44
  mm** (record 7.43, Δ0.01 — extraction rounding), Wing ↔ Wing
  **45.22 mm** (record 45.22). Main north edge → bay south wall
  face: 5.36 mm. Antenna band (Main south edge → inner south
  wall): **8.59 mm** (Stage B had 11.8; the new Main's south edge
  is at Y 71.11 vs 67.90 — consequence of the #308 Main outline,
  reported here; no rule it violates is known to this pass).
- Connector envelopes: J2/J3 (top 7.95) clear the shell field
  underside (8.90); J_WING envelopes clear the trays (ledge
  keep-outs work).
- FFC: pad-to-pad spans R **20.87 mm** / L **18.52 mm** (records
  20.87 / 18.52) → 25 mm cables, slack 4.13 / 6.48 mm. Swept
  corridors (r4.5, Z 1.2..8.8, plug zones trimmed) clear of all
  case parts both sides.
- Plates: all 42 switch holes cut; **0 open sides** (material
  ≥0.35 mm beyond the hole edge on all four sides of every key,
  probed). Hole-square coverage ≥ 0.889 — the shortfall is corner
  arcs clipped by the board-edge offset (Wing −0.8) at the
  outermost keys; minimum side frame 0.55 mm.
- USB pocket: Fly board / shell / EZmate envelopes vs tray-right
  = **0.00 mm³** interference (board rests on the seat ledges at
  Z 3.00, contact only). Wing-R east edge → Fly west face:
  **1.91 mm** measured from the board-of-record outline (study
  figure 1.96 from its sampled polygon; Δ0.05, see conflicts).
  Opening margins around the shell: Y 2.52/2.52 mm, Z **0.04** /
  1.14 mm (the study's adopted numbers, implemented as-is).
  Plug shell sweep and plug body sweep east of the wall:
  **clear** of all case parts (shelf spans only |X| ≤ 30.25, so
  insertion is shelf-independent, as the study required).
  Fly shell top (7.91) → plate underside (9.40) = 1.49 mm
  (study figure, reproduced).
- EZmate route S: centreline 214.9 mm (study 214.8), +15% =
  247.1 mm < 300 mm cable. Corridors along all three segments
  clear — a cable notch (floor kept, channel top Z 1.60) is
  moulded where the route crosses the Wing ledge ring at the
  Wing's east edge band and passes the Wing H1 boss (boss top
  intact). Without the notch the ring would block the route the
  study proposed.
- Hinge: shelf vs infill/trays/shell = 0.00 mm³ closed, and
  **clear at 15/30/45/60/75/90/94.5°** after the swing trim
  (below). Keycap envelopes × shelf: 0 intrusions. Stop-post
  zone (|X| < 2) was excluded from the trim sources, so the
  Stage B stop contact at ≈94.5° is preserved.
- Reservations (below): SW1 disc r6.0 holds 194.1 of 215 mm³ of
  plain field material (the missing 10% is the disc's NE rim
  over the trackpad rabbet, where the top is the 10.30 rabbet
  floor, not the 10.90 field); LED discs r3.0 hold the full
  53.7 of 54 mm³ — no hole, boss or rib in any reservation.

## Conflicts found and how they were handled

1. **Shelf swing vs the ±11° key field (new-geometry conflict,
   resolved in the Stage B idiom).** At ±11° the innermost Wing
   columns' bay-side caps sit at asm Y up to +28 near |X| 33..48 —
   south of the hinge axis line. Their band plateaus (part of the
   one-piece shelf) swept through the shell field and tray bases
   (measured: 357.67 mm³ into each tray and 79.59 mm³ into the
   shell at 94.5°; 585.83 mm³ into the shell at 45°). At Stage B's
   ±30° no plateau sat in the swing path, so Stage B never faced
   this. Resolution: the shelf is trimmed by the swept envelope
   of the case parts over 0..94.5° (3° sampling), the same idiom
   as Stage B's pin-head swept-envelope notches. Cost: 8.83k mm³
   of shelf, all inside |X| ≤ 50; the shelf's south extent went
   36.31 → 19.38, i.e. the innermost columns' band plateaus are
   cut back on the hinge side and those caps lose part of their
   dust-cover overhang. The alternative (a shelf that cannot
   open) was not acceptable; splitting the shelf was rejected as
   a bigger departure from 案2 than the trim.
2. **First-pass plate region was wrong (this pass's own
   construction error, caught by verification).** The initial
   region (Wing −3.0, east of the board-x=62 strip line) left 15
   of 21 holes per side open-sided (hole coverage 0.65..0.96;
   key centres only ~5.4 mm inside its boundary) and excluded
   the innermost strip key entirely (board x 48.05, coverage
   0.00). The strip is a PCB routing zone (D-066), not a plate
   keep-out — J_WING is bottom-side and the plate is top-side.
   Rebuilt field-following: union of 18×18 squares (14×14 hole +
   2.0 frame) at the key centres, closed ±1.6 (bridges the strip
   key's 3.0 mm gap), clipped to Wing −0.8. Consequence: the
   strip key's plate corner enters the shell field's plan
   (X ≤ 41.5, Z 8.90..10.90), so the field slab yields two
   plate-passage windows (X ±(37.5..42.0), Y 35..57) — the field
   there overhangs only the FFC channel's south end (Main's east
   edge is at X 36.2); the wing band, which is cut by the shell,
   fills under the plate corner.
3. **USB Wing gap 1.91 vs study 1.96.** Measured from the
   extracted board outline; the study measured its sampled
   polygon (fit RMS 0.193 mm). Reported, not adjusted — the
   pocket follows the study's asm coordinates exactly.
4. **Pocket floor datum (interpretation, flagged).** The study
   puts the "pocket floor at case bottom Z 0" and the EZmate
   housing bottom 1.55 mm above it at seat 3.00. Implemented as
   a local connector floor with top at Z **0.00**, i.e. 0.65
   above the general floor top (−0.65), preserving the study's
   arithmetic exactly. If the study meant the general floor,
   the seat would have to rise by 0.65 (within its 3.00..3.49
   bound) — flagged for PO confirmation, not silently resolved.
   **Confirmation (2026-12-04):** the PO confirmed the
   local-floor reading as implemented. The seat stays at
   Z 3.00 and no geometry changes; the alternative reading
   (general floor, seat +0.65) is closed.
5. **Shelf band east reach.** Cap extent is |X| 156.68 but the
   band is envelope-clipped to |X| 155.28; the easternmost caps'
   east rim (~1.4 mm) is not covered by the band. The envelope
   (§R3) is not exceeded to fix this.

Not carried from Stage B (deliberate): the south band skin +
C0.5 chamfer (the new trays' perimeter ring is already full
height), the abolished-fixing shelf insert bosses, the SW1
plunger and the light-pipe parts (open inputs, below).

## Open inputs and the reservations made for them

1. **SW1 case-side button form (PO 判断2 open: side-wall flush
   vs cover-notch plunger).** The button area is structurally
   neutral: no hole, boss or notch in the shell or the trackpad
   cover (the Stage B cover's Ø5.2 plunger notch was NOT cut).
   Reservation: plain shell field inside a disc r6.0 at asm
   (−15.5, 64.50) (SW1 footprint position, unchanged from Stage
   B). Caveat for the decision: the disc's NE rim overlaps the
   trackpad seat rabbet annulus (r 24.6..28.0 from the island
   centre (0, 44)), where the shell top is the 10.30 rabbet
   floor rather than the 10.90 field.
2. **Three centre light pipes (geometry not yet supplied).**
   Reservations: discs r3.0 at the D-065 optical centres asm
   (−8, 13), (0, 13), (+8, 13) are kept completely feature-free
   in the shell (verified full material) — no holes were drilled
   and no pipe seats moulded.

Also outstanding from the study (not blocking): the mated
EZmate plug's protrusion below the Fly bottom face is unmeasured;
the seat was built at the study's lower bound Z 3.00 (bound
3.00..3.49 already accounts for it).

## Reproduce

```
~/workspace/tools/cad-venv/bin/python extract_boards.py   # inputs.json (needs the redesign308 worktree)
~/workspace/tools/cad-venv/bin/python build_case308.py    # STEP/STL here, BREP in .case308-runtime/asm3d/
~/workspace/tools/cad-venv/bin/python verify_case308.py   # clearance checks -> verify-results.json
~/workspace/tools/cad-venv/bin/python render_case308.py   # renders/
```

Renders: `renders/render-top.png` (top view),
`renders/render-section-usb.png` (section at Y −40 through the
pocket), `renders/render-section-centre.png` (section at X 0:
bay, cells, hinge, trackpad island) — all visually checked.
