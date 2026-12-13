# Case outline simplification — straight lines + corner radius

Branch `case-redesign-overlap`, worktree
`~/workspace/projects/he-piantor-caseredo`. Successor pass on
the verified tracing build of the same day
(`REPORT-case-redesign-overlap.md`, commit `81dff8e12`).

PO instruction (2026-12-05): the case outline is to be
composed of basically **straight lines, with a radius at the
corners only** — replacing the envelope that traced every
board step via a uniform +3.2 mitre offset. The Main board
outline has also been straightened in the meantime; its new
file is the board input of record here.

Method: `extract_boards.py` re-run (inputs refreshed, §1),
`build_case_overlap.py` with the new envelope recipe (§2),
`verify_case_overlap.py` — **all checks PASS**, log in
`.caseovl-runtime/verify2.log` — `render_case_overlap.py`
(top view + USB section + centre section).

---

## 1. Board inputs refreshed (Main straightened)

Board files now read by `extract_boards.py` (SHA-256):

| Input | Before (tracing build) | Now |
|---|---|---|
| Main `wmain.kicad_pcb` | `9ce79e6bf06c…` | **`fc5c793af0b6…`** (= `interface-overlap-solder` tip `29803a898`) |
| Wing R `wwing-17r.kicad_pcb` | `a0d3e7e4b05b…` | `a0d3e7e4b05b…` (unchanged) |
| Wing L `wwing-17l.kicad_pcb` | `bc3df4e8a616…` | `bc3df4e8a616…` (unchanged) |
| interface `design.json` | `6babbd7a6c1c…` | `6babbd7a6c1c…` (unchanged) |

Effect of the refresh on `inputs.json`: **only
`main_outline` changes** — 116 → 102 points (the board
commit's fitted-circle chords), max deviation old↔new
0.043 / 0.046 mm, area 3057.78 → 3057.89 mm²,
`main_north_y` 4.988 → 4.971. Every footprint position, both
Wing outlines, both Kabsch transforms (residual
≤ 0.00009 mm), the key fields and the JINT pad sets are
byte-identical to the tracing build's inputs. Pose, seats
and joint bands are therefore unchanged, as expected.

## 2. The new outline recipe

One closed hexagon, straight segments only, filleted with
**one corner radius R = 3.0 mm at all six corners**
(erode/dilate by R with round joins in the build):

| Vertex | (X, Y) asm | Edge that follows |
|---|---|---|
| NW | (−145.86, −64.37) | north edge east — the flush line |
| NE | (+143.55, −64.37) | east side south to Y +26.0 |
| E | (+143.55, +26.0) | SE diagonal to the south edge |
| SE | (+52.0, +74.70) | south edge west, 104 mm wide |
| SW | (−52.0, +74.70) | NW diagonal up to the west side |
| W | (−145.86, +26.0) | west side north, closing the loop |

- **North**: the single straight flush line at
  Y = −64.37. Its straight run between the two R3 tangent
  points is **283.41 mm** (X −142.86..+140.55); the R3 arcs
  at the two north corners are the only places the outline
  leaves the line — that is the PO's corner radius, not a
  step. The battery bay (X ±30.25) sits mid-run.
- **Trackpad / SW1 area** (island disc (0, 48) r23.5, SW1
  at (−15.5, 64.5)): no local bump feature. The south edge
  is one straight line at Y = +74.70 — the island's offset
  reach (71.50 + 3.20) — and the two diagonals make the
  centre a shallow trapezoid front. The disc sits 3.20 mm
  inside the south edge and ≥ 36 mm from the diagonals;
  SW1's reservation is untouched (§4).
- **Fit margins** (measured on the board set): the X
  extremes and the south reach equal the tracing envelope's
  bounds, so the fit is the tracing fit, straightened:
  board→envelope ≥ **3.39 mm** (Wing tips to the verticals),
  island→south edge 3.20 mm.
- Envelope plan area 35,728 mm² vs the tracing envelope's
  30,400 mm² (+5,328): the two concave bays between the Wing
  east/west lobes, the thumbs and the island are now case
  interior (tray floor) instead of outside air. The only
  places the new outline gives material back are the two
  north corner fillets, ≈ 1.9 mm² each.

## 3. Measured results (all re-verified on the built parts)

| Check | Tracing build | This build |
|---|---|---|
| Built outline span | 289.41 × 139.07 mm | **289.41 × 139.07 mm (Δ 0.00 × 0.00)** |
| Max Z | 22.000 | **22.000** |
| North flush, trays (per column) | 0 bad | **0 bad** (straight run at −64.37; corner columns match the R3 arc profile — the verify expectation is now corner-aware, see §5) |
| North flush, shelf plateaus | 0 bad | **0 bad** |
| Board→inner-wall rim, min | 1.200 (design) | **1.393 mm**, at Wing R's east tip (140.16, 12.24) against the east vertical — the requirement is ≥ 1.00 for every board; Main's own minimum is its south edge, 1.59 |
| Plate frame, any direction | 1.999 min | **1.999 min** (same key (121.7, −27.5); plate regions grow only +0.41 mm²/side under the new inner-wall clip) |
| Boards × case parts | 0.0000 mm³ | **0.0000 mm³** |
| Part × part (36 pairs) | 0.0000 mm³ | **0.0000 mm³** |
| Wing underside bodies × seats | 0 | **0** |
| Main top envelopes (U1 / L1 / J4 plug / JPAD / blanket 1.11) × shell | 0 | **0** (all five) |
| Hinge sweep 15–90° | clear | **clear** |
| Hinge 94.5° | stop touch only, distance 0.000 | **stop touch only, distance 0.000, no overlap** |
| Joint-band iron access (R + L) | 0.0000 mm³ | **0.0000 mm³** |
| USB pocket | Fly centre (138.60, −40.00), wall 143.28 ≤ envelope 143.55, gap 1.96 | **identical values** (the east side did not move: the vertical is at the tracing envelope's max X, and the pocket latitudes Y −52.79..−27.21 are on it) |
| Pocket opening margins (N/S/top/bottom) | material on all four sides | **present** (6.4 / 6.4 / 9.3 / 12.6 mm³ in the probe strips) |
| EZmate route | 153 mm, +15% = 176 < 300 | **153 mm, +15% = 176 < 300**, corridor tube × trays = 0 |
| Cells fit / removal path | fit 0; lift+4 → slide 0.8 N → lift clear | **identical** (pure vertical lift still grazes the open shelf's skirt fins from +6 mm: 1.86 mm³ at +6 — same shelf-fin interaction as the tracing build, not an envelope effect) |
| Battery bay / seats / 1.30 step | carried, verified | **carried, re-verified** — same constants; the two power-board boss omissions are unchanged (Wing R H2 (7.52, −27.88), Wing L H4 (−9.83, −28.36) get no boss; 3 bosses + ledge per Wing) |
| SW1 disc | 137.9 / 158.3 mm³ (87%), core 100% plain | **identical** (137.9 / 158.3, core 22.6 / 22.6) |
| LED discs | 39.6 mm³ each, plain | **39.6 mm³ each, plain** |
| Trackpad module × shell / cover | 0 | **0** |
| Island underside ↔ raised Main top | 2.30 mm | **2.30 mm** (unchanged stack; the shell material below 9.50 inside the disc is the cover bosses only, 19.19 mm³, bottoms at 8.60 by design) |

Assembly order is unchanged (install-then-join; both JINT
bands soldered from above after seating — access re-verified
clear above).

## 4. Disposition vs the tracing build

**Changed**
- Envelope recipe: +3.2 mitre trace + north fill →
  straight hexagon + R3 fillets (this report, §2). All
  envelope-derived geometry regenerated: tray slabs and
  perimeter rings, shelf plateau clips, plate clip
  (ENV_IN − 0.3), shell inner-envelope clip.
- Part volumes (final): tray-right 45.82k → 50.11k mm³,
  tray-left 48.97k → 53.32k, centre-infill → 8.01k,
  shell-central 6.56k → 7.02k (its ENV_IN clip grew
  slightly along the diagonals), north-shelf 98.25k →
  98.21k (the corner fillets). The added tray volume is
  floor + ring inside the two straightened bays.
- The case silhouette no longer steps with the boards:
  east/west sides are single verticals, the south is
  diagonal–straight–diagonal.

**Carried over unchanged** (re-verified, not assumed)
- Everything Z: floor/seat/plate/field stack, the 1.30 mm
  Main-over step absorbed in the Main bosses (6.00), max Z.
- The USB pocket derivation and all its numbers; the EZmate
  route; the hinge construction and its stop; the bay, fins
  (incl. the Wing-crossing caps at 4.40), hinge-boss Wing
  passage slot; the B.Cu keep-out pass; the latch; the
  trackpad cover profile and boss angles (40/150/225/320).
- Parts whose geometry does not depend on the envelope
  came out identical: plates (3.60k mm³ each, same bboxes),
  latch-slider (0.25k), trackpad-cover (0.89k).

**Could not be kept / still open** — nothing was lost to
the simplification. The tracing build's one carried open
item stands unchanged: audit row 15 (mated EZmate plug
protrusion, PO caliper) is still unmeasured; the pocket seat
(3.00) and the J4 relief (floor 10.00 over a 2.60-tall plug
envelope) still rest on the study bound, exactly as before.
The keycap ↔ island-rim watch item (cap at key (29.5, 42.4),
≈ 0.3 mm estimated Z clearance) is likewise unchanged and
belongs to the open keycap decision.

## 5. Verify-script changes (same pass)

- The envelope block is the new recipe, identical in build,
  verify and render (the three scripts each carry it, as
  before).
- North-flush checks are corner-aware: a column's expected
  min Y is FLUSH_Y on the straight run and the R3 arc
  profile inside the corner columns (`env_north_min`), so
  the check verifies the built parts follow the new outline
  — including that nothing overshoots north of −64.37.
- The rim check now samples **all three boards** (the
  tracing verify sampled the Wings only) and reports the
  argmin.

## 6. Deliverables

`hardware/case/issue-overlap-redesign/`: refreshed
`inputs.json`; updated `build_case_overlap.py`,
`verify_case_overlap.py`, `render_case_overlap.py`; 9 parts
(STEP + STL) regenerated; `renders/` (top view, USB-pocket
section, centre section); this report. The tracing build
remains described by `REPORT-case-redesign-overlap.md`;
verification logs in `.caseovl-runtime/` (`build2.log`,
`verify2.log`).
