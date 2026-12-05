# Case redo for the overlap board set (D-069) — producer report

Branch `case-redesign-overlap` (from `interface-overlap-solder`
tip `74faa8d48`), worktree `~/workspace/projects/he-piantor-caseredo`.
Boards of record: Main + Wing 17R / 17L on that branch (final
overlap-solder geometry). Successor to the audited
`case-redesign-308` build; the audit of 2026-12-04 (21 rows) is
the fix list, and §3 below dispositions every row with values
re-measured on this build.

Method: `extract_boards.py` (board files → `inputs.json`;
Wing poses fitted by Kabsch on the 14 JINT pad pairs per side,
residual ≤ 0.00009 mm; pad-parse max error 0.002 mm),
`build_case_overlap.py` (build123d, 9 parts), `verify_case_overlap.py`
(**all checks PASS**, log in `.caseovl-runtime/verify.log`),
`render_case_overlap.py` (top view + USB section + centre section).

Frame (unchanged): asm coordinates, +Y south, case underside
Z −2.65, keytop datum 22.00, north outline limit Y = −64.37.

---

## 1. What changed vs the 308 build

- **Boards**: the Wings sit ~19 mm further inboard and lap
  *under* Main at the two JINT bands (plan distance Main↔Wing =
  0 — that is the solder joint). Wing↔Wing distance is now
  9.978 mm. Wing outlines are the final straight-segment
  polygons (65 segments each, area 9,030.26 mm²), so the case
  outline derived from them carries no per-key scallops.
- **The 1.30 mm Main-over step is absorbed in the seats only**:
  Wing seats (ledge ring + H bosses) top at 4.70 as before;
  Main H bosses rise to **6.00** (Main underside), Main top
  7.20. Nothing else in the Z stack moves: plates stay
  9.40..10.90, keytop datum 22.00, max Z measured **22.000**.
- **Shell re-derived for the raised Main**: field underside
  8.90 → **9.50** (the tallest Main-top part, inductor L1 at
  2.0 mm, tops at 9.20 — it would have breached the old 8.90);
  a local relief pocket (floor 10.00) over the J4 mated-plug
  envelope; trackpad cover bosses raised 7.30 → 8.60 and
  relocated (see §4); south skirt bottom 6.20 → 7.50 (it
  overhangs Main now, not a Wing). The field plan is the centre
  box *minus the plate regions* (+0.30) — no hand-set windows.
- **Case outline**: uniform **+3.2 mm mitre offset** of
  (Main ∪ Wing R ∪ Wing L ∪ island disc r23.5), unioned with a
  full-width north fill to Y = −64.37. Inner wall = outline
  − 2.0, so the Wing→wall rim is 1.20 by construction.
  Measured built span **289.41 × 139.07 mm** (X −145.86..143.55,
  Y −64.37..74.70), identical to the envelope recipe — the
  record is measured from the built parts, not transcribed.
  The assembly is ~28 mm narrower than the 308-era case.
- **FFC is gone** (D-069): no FFC channels, no J_WING
  keep-outs, no field windows for FFC exits. The only cable
  provision left is the EZmate (USB) route, re-derived (§5).
- Dropped: the Stage B wing-lap filler bands around the plates
  (they baffled the FFC channel; the shell field now follows
  the plate edges directly at a 0.30 gap).

## 2. Assembly order the case implies (requirement 6)

The joint bands are covered from above by the shell field
(underside 9.50) and flanked by the plates, so soldering must
happen while only trays + boards are present. The case
therefore implies **install-then-join**:

1. Join tray-left / centre-infill / tray-right.
2. Lay the EZmate cable in its floor corridor and screw the
   Fly into the pocket (the corridor passes *under* Wing R —
   after the Wing is seated it is no longer reachable).
3. Fit the power board and bay hardware (any time before the
   shelf).
4. Seat Wing L / R on their ledges, screw at the H bosses
   (3 per side — see §4 for the two omitted bosses).
5. Seat Main on its raised bosses (6.00), screw H1 first.
6. Bring the EZmate's loose end over Main's north edge, mate
   J4; mate JBATT and JPAD (all on Main's top face, still
   fully accessible).
7. **Solder both JINT bands from above.** Verified: the
   access zones (R: X 8..24, Y 6..34; L: X −25..−9, Y 6..34;
   Z from Main top 7.20 up) contain **0.0000 mm³** of
   tray/infill material. Registration comes from the H bosses
   + screws; screw play (≈ ±0.1 mm for M2 in Ø2.2) is well
   inside the pad capture (0.8 mm-wide pads at 1.27 pitch,
   3.94 mm contact length), and the joint is soldered *after*
   seating, so the fillets form on the seated pose.
8. Fit shell-central (the J4 plug sits in its relief pocket).
9. Fit the two plates.
10. Seat the trackpad module, screw the cover.
11. Fit the north shelf and latch slider.

## 3. Audit disposition table (all 21 rows, re-measured)

| # | Audit item | Disposition on this build (measured) |
|---|---|---|
| 1 | Max Z ≤ 22.00 | **Satisfied** — max Z = 22.000 (shelf top + hinge wraps, as Stage B). |
| 2 | ±11° layout | **Satisfied** — Wing poses fitted from the board files: rotation exactly ∓11.000°, Kabsch residual ≤ 0.00009 mm. |
| 3 | Battery bay D-062 | **Satisfied** — bay constants unchanged (X ±30.25, Y −64.37..−0.37, floor −0.65); cells (Ø14.5 × 50.5 on the power board, top 14.65) fit with shelf open and closed, 0.0000 mm³. Adaptations forced by the inboard Wings are in §4 (fin caps, two boss omissions); the bay itself is untouched. |
| 4 | North flush full width | **Fixed** — the north fill is part of the envelope itself, so no clip can eat it. Per-column measurement on the built parts: **0 bad columns** for the trays and for the shelf plateaus across the full 289.41 mm width (308 build: flush only over 60.50 mm). |
| 5 | No per-key scalloped outline | **Fixed** — the final Wing board outlines are straight-segment polygons (the wa3 disc envelope is gone at board level); the case outline is a uniform +3.2 mitre offset of the board union + island + north fill. No disc-union construction exists anywhere in the build. Plate boundaries still follow the key field (that is the plate idiom), with frames verified in row 6. |
| 6 | Plate cutouts fully framed | **Fixed** — clip changed from Wing−0.8 to envelope−2.3, closing ±2.0. Stated design minimum: **≥ 1.00 mm in any direction**. Measured (240 perimeter samples × 42 holes): **min frame 1.999 mm** (at key (121.7, −27.5)); zero edge-open cutouts. |
| 7 | Hinge off-stop overlaps | **Fixed** — swept-envelope trim and boss envelopes re-run at **1°** sampling (308: 3°/2°). Verified poses 15/30/45/60/75/90°: **zero overlap**; at 94.5°: zero overlap and shelf↔shell distance **0.000** — the by-design stop touch, nothing else. |
| 8 | Wing→wall rim ≥ 1.0 | **Fixed** — offset raised to 3.2 with a 2.0 wall: measured min rim **1.200 mm** (dense boundary sampling, both Wings). |
| 9 | Outline span record | **Fixed** — built span measured from the parts: **289.41 × 139.07 mm**, equal to the envelope recipe. (The D-065 figure belongs to the superseded board set; this assembly is ~28 mm narrower.) |
| 10 | Board clearances (D-065 gaps) | **Superseded by D-069** — the Wings now lap Main (plan distance 0 at the bands, by design of the joint); Wing↔Wing = 9.978 mm measured. The D-065 gap values no longer describe the interface. |
| 11 | FFC provisions | **Superseded by D-069 — removed.** No FFC, channel or keep-out exists in any part. The EZmate route (row 14) is the only cable provision. |
| 12 | Trackpad island D-053 | **Satisfied, and the open clearance is now verified** — island r23.5 @ (0, 48), surface 12.70, seat Ø44.6 floor 11.10, cover profile verbatim; module envelope × shell/cover = 0. Island underside ↔ raised Main top: **2.30 mm** over bare board (skirt bottom 9.50 vs Main top 7.20); over the two plate crescents the skirt is relieved to 11.10 (**0.20** over the plate top) and the seat floor there is module-bridged (enclosed internal void, see §4). U1 (top 8.20) sits outside the disc plan; its clearance to the field is 1.30. |
| 13 | USB Fly pocket | **Satisfied, re-derived** — Fly centre **(138.60, −40.00)**, seat Z 3.00, opening W14 × H5.5 at (Y −40, Z 6.30), mouth X 142.98, wall face **143.28 ≤ envelope max 143.55 (zero footprint growth)**; Wing-east ↔ Fly-west gap 1.96; Fly board / USB-C shell / EZmate housing envelopes × tray = 0; opening wall margins present on all four sides. The 308 coordinates were *not* carried over (assembly narrowed ~28 mm). |
| 14 | EZmate cable ≤ 300 mm | **Satisfied with a new route** — the 308 rim channel cannot exist at a 1.20 mm rim. Route re-derived under Wing R at floor level (moulded corridor notch, tube × trays = 0): centreline **153 mm**, +15% = **176 < 300** (Molex 0369200403). |
| 15 | Mated plug protrusion (PO caliper) | **Still unverifiable — carried open item.** Not measured; seat built at the study's lower bound 3.00. The same assumption bounds the J4 side: plug envelope modelled 2.60 tall (top 9.80) with the field relief floored at 10.00. If the caliper value exceeds the study bound, the pocket seat and the J4 relief both deepen — neither is blocked by other geometry. |
| 16 | LED discs feature-free | **Satisfied** — all three discs (−8/0/+8, 13) hold full plain material, 39.6 mm³ each (full disc at the new 1.40 field thickness). |
| 17 | SW1 neutral reservation | **Satisfied as a reservation** — disc r6.0 at (−15.5, 64.50): core r3.0 in the underside zone is **100% plain** (22.6/22.6 mm³); whole-disc material 137.9/158.3 (87%), the shortfall being the same two pre-existing Stage B causes the audit found (trackpad rabbet annulus crossing the disc rim at Z 10.30..10.90; disc rim past the south-edge line Y 69.70). No hole, boss, plunger or notch added. The field underside over SW1 is 9.50, i.e. a **2.30 mm height budget** over Main top (7.20) for whatever switch the PO chooses. 判断2 remains open (PO). |
| 18 | Antenna band (no standing rule) | **Recorded** — U1 at (−24.25, 54.85); Main south edge Y 71.11; case inner south wall at ≈ 72.31 (the standard 1.20 rim — the outline is Main-derived at those longitudes, unlike the 308 build whose south outline came from the Wing envelope). Field underside over U1: 1.30 mm; nearest cover boss (150°) is 6.6 mm from U1 centre, bottom 8.60 (0.40 over U1 top). No requirement value exists; nothing in the case intrudes on the module. |
| 19 | Symmetry | **Restated honestly** — every case feature is now derived from the board geometry by the same rule on both sides; the 308 case-introduced mismatches are gone. The remaining outline asymmetry (X span −145.86..+143.55, Δ 2.31) is *inherited from the adopted board set*: Main's outline is asymmetric (o_e 13.545 / o_w 15.900) and Wing L's JINT field inherits o_w, so Wing L sits 2.31 mm further out. Decided asymmetries carried, as before: USB pocket east only, SW1 west only, latch east of centre (Stage B). Symmetry of the *case* cannot exceed the symmetry of the boards it must follow at a uniform offset. |
| 20 | Shelf top 22.00 | **Satisfied** — shelf max Z = 22.000. |
| 21 | Interference = 0 | **Satisfied** — board prisms × all parts, all 36 part pairs, Wing underside component envelopes, Main top component envelopes (U1, L1, blanket 1.11, J4 plug, JPAD): **all 0.0000 mm³**. |

## 4. New-geometry adaptations found during the build (all measured)

The inboard Wings cross several Stage B features the 308
boards never reached. Each was resolved in the case, none by
touching the boards:

- **Cell-stop fins under the Wings.** The bay's south fin row
  (tops 10.5) now stands partly under the Wing strips. Fins
  are capped at **4.40** where the Wing plan crosses (0.30
  under the Wing underside); the Wing ledges, added after the
  cap, keep their full 4.70 seat. The north fins are
  untouched. Cell fit/removal re-verified (row 3, §6).
- **Wing passage at the east hinge boss.** Wing R's west edge
  (one straight run (3.83, −30.63) → (15.58, 29.84)) crosses
  the bay south wall's hinge span at X 9.32..10.90 — the east
  hinge boss post (8.9..10.9). Wall + post are slotted by the
  Wing plan from 4.40 to the wall top 15.15, so the board
  passes *and* can still be dropped in from above (no
  lintel). The boss keeps its pin wrap, its south web and the
  post sliver west of the Wing edge; hinge sweep re-verified
  clear (row 7). The mirrored west cut is a no-op (Wing L's
  edge passes at X ≈ −11.5, clear of the west boss).
- **Underside-body keep-out pass.** Wing B.Cu carries the
  TMAG sensors, caps and the three MUX chips hanging to
  ≈ 3.70. Ledge keep-outs alone were not enough: U_MUX_C
  sits 5.10 mm from the Wing R H1 hole centre, i.e. over its
  boss. A second pass cuts every B.Cu body envelope (+0.30)
  out of the finished seat stack (ledges, bosses, fins).
  Verified: underside envelopes × seats = 0.
- **Two Wing H bosses omitted — measured obstruction.**
  Wing R H2 (7.52, −27.88) and Wing L H4 (−9.83, −28.36)
  fall on the power-board envelope (X ±26.25, Y −62.37..−4.37,
  Z −2.50..0.15): a boss to 4.70 cannot stand there. Those
  two holes stay unused; each Wing is held by its other three
  bosses + the ledge ring. This is the one place the case
  could not follow the 308 pattern, and the obstruction is
  the power board, not a case choice.
- **Island / cover yield over the plates.** The innermost
  keys moved ~19 mm inboard: key (29.5, 42.4) is 30.0 mm from
  the island centre, so its plate passes under the island
  disc's rim and under the cover's lower lip. The island
  skirt and the cover lip are relieved to **11.10** over the
  plate regions (+0.30), leaving a 0.20 gap over the plate
  top; the seat floor (11.10) over those two crescents is
  bridged by the module itself (the void is fully enclosed:
  plate below, module above, island ring outside). Module
  envelope × shell/cover = 0.
- **Cover bosses relocated**: Stage B's 30/150/210/330 →
  **40/150/225/320**. At 210/330 the bosses would stand on
  the inboard plates; 270° is blocked by J4; the first SE
  candidate (310°) measured **1.078 mm³ into the JPAD
  envelope** and was moved to 320° (clears the JPAD box by
  2.76 mm, the R plate corner by ~1.1 mm). Engagement is
  shallower than Stage B (boss bottom 8.60): noted, accepted
  — the pilots are unchanged (r0.8).
- **Field windows eliminated as a concept**: the shell field
  plan is the centre box minus the plate regions, so the
  field follows the plates everywhere at a 0.30 gap (the 308
  build needed two hand-placed windows for one strip key).

## 5. USB pocket derivation (row 13)

Rules from the 2026-12-03 study, applied to the *current*
outline (nothing carried over numerically): Wing R east edge
max X over the pocket span (Y −52.79..−27.21) measured on the
final outline = **132.49**; Fly west face placed 1.96 east of
it (the study's as-derived gap) → Fly X 134.45..142.75, centre
(138.60, −40.00); mouth 142.98 (0.235 proud); wall face
**143.28** = mouth + 0.30, which is **0.27 inside the envelope
max (143.55)** — the pocket fits the as-derived outline with
no local growth. Seat ledges at Z 3.00 on the PO-confirmed
local-floor datum; connector floor pad top 0.00 under the
housing; screw pilots at the Fly holes (centre ± 9.50 in Y).
The cable exits the pocket westward, under Wing R, into the
floor corridor (row 14).

## 6. Battery bay and the raised Main (requirement 7)

Main does not overhang the bay at all (its north edge is at
Y +4.988, south of the bay wall at −0.37), so the raised Main
cannot obstruct cell insertion — verified directly anyway:
cells × shelf (open and closed) = 0, cells × trays = 0.
Removal: a purely vertical lift is clear to +5 mm, then
grazes the *open shelf's* E/W skirt fins (a 0.32 mm Y-sliver
at the two side cells' south ends: 1.86 mm³ at +6, 8.88 mm³
at +8). The verified removal path — lift +4, slide 0.8 mm
north (fin-to-fin slack is 1.5 total), lift out to +12 — is
clear at every step (0.0000 mm³). This graze is a shelf-fin
interaction, not a Main interaction, and matches how the
cells come out in practice (they are unseated toward the
north stops first).

## 7. Watch items handed forward (not case defects)

- **Keycap ↔ island rim**: the cap at key (29.5, 42.4)
  reaches 18.3 mm from the island centre in plan — inside
  the island disc radius (23.5). In Z, cap undersides
  (≈ 13, from the Stage B stack) vs island top 12.70 leave
  ≈ 0.3. This belongs to the keycap work (判断1, NIHIL
  adoption still open); the case parts themselves (plate,
  island, cover) are mutually clear as verified.
- **Trackpad cable**: the module-to-JPAD connection detail
  is not modelled (same as the audited 308 build); the case
  keeps the JPAD land clear (row 21 envelopes).
- **Centre-infill is a 2-solid part**, identical in structure
  to the audited 308 part (7.92k + 0.12k mm³ there; 7.60k +
  hinge additions here): the west hinge-boss island is
  captured on the hinge pin between its neighbours — Stage B
  hinge construction, carried unchanged.

## 8. Deliverables

`hardware/case/issue-overlap-redesign/`: 9 parts (STEP +
STL) — tray-left, tray-right, centre-infill, shell-central,
north-shelf, plate-left, plate-right, latch-slider,
trackpad-cover — plus `extract_boards.py`, `inputs.json`,
`build_case_overlap.py`, `verify_case_overlap.py`,
`render_case_overlap.py`, `renders/` (top view, USB-pocket
section, centre section) and this report. Verification: all
checks PASS (`.caseovl-runtime/verify.log`).
