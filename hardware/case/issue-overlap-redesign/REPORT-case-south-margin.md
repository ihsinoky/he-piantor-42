# Case south margin + overlap measurements — REPORT

PO review 2026-12-06 (P2, P3, P4) on the case top render of
`case-redesign-overlap` tip `7f4c980db`. This pass: Step 2
measured the two plan overlaps the PO circled; Step 3 rebuilt
the case with a south outline that follows the boards. Board
inputs were refreshed first: Main outline from
`interface-overlap-solder` `56767f567` (the true-polygon
outline, REPORT-main-outline-polygon.md; 47 pts in
`inputs.json`); Wings / keys / pads byte-identical. Frame:
asm/case (X centred, +Y south), Z as in the build header.

## Step 2a — P2: trackpad island ↔ Wings

Island = disc r 23.5 at (0, 48). Plan overlap with the Wing
outlines:

| | overlap | bbox |
|---|---|---|
| Wing R ∩ disc | **60.56 mm²** | X 17.25..23.5, Y 36.08..51.67 |
| Wing L ∩ disc | **27.92 mm²** | X −23.5..−19.56, Y 39.01..50.65 |

Both are slivers at the disc's east/west rims — the Wings'
inner tips reach just under the island's rim.

Z separation, probed on the built solids over exactly those
slivers: the lowest island material above them is the island
skirt at **Z 9.50** (no cover boss — the 8.60 bosses sit at
other azimuths — and no plate material under the disc: plate
volume inside the disc column is 0). Wing top is 5.90.

**Verdict: plan-only overlap, Z separation 3.60 mm over the
Wing boards. No 3D interference, no contact.**

Keycaps: the Wing R key at (29.49, 42.42) has its (16.5 mm,
−11°) keycap overlapping the disc plan by 20.46 mm² at the
rim; the Wing L key at (−31.80, 41.94) clears the disc by
0.62 mm. The R keycap is the watch item already recorded in
REPORT-case-redesign-overlap.md (the keycap profile is an
open PO decision; ≈0.3 mm estimated clearance there). No
keycap solid exists in the case model, so no new interference
is claimed — the item stays with the keycap decision.

## Step 2b — P3: battery bay ↔ Wings — INTERFERENCE FOUND

Bay rect X ±30.25, Y −64.37..−0.37; cavity X ±28.25,
Y −62.37..−2.37; power-board (PB) envelope X ±26.25,
Y −62.37..−4.37, top Z 0.15. Plan overlaps:

| | bay rect | cavity | PB envelope | cell discs |
|---|---|---|---|---|
| Wing R | 778.26 | 670.40 | 584.98 | **80.23** |
| Wing L | 705.87 | 602.75 | 521.36 | **75.85** |

(mm². Cell discs: 3 × r 7.25 at X −16.5 / 0 / +16.5,
centre Y −33.62. Per cell: R — east cell 75.02 + centre
5.22; L — west cell 75.45 + centre 0.40.)

Over the PB envelope the separation is clean: Wing underside
4.70 vs PB top 0.15 → **4.55 mm, plan-only** (this is the zone
of the two no-boss holes, Wing R H2 (7.52, −27.88) and Wing L
H4 (−9.83, −28.36)). Over the rest of the cavity the Wing
tips cantilever over the open well.

**Over the cells it is not clean.** Each Wing has one tip
vertex inside the cavity — Wing R (3.83, −30.63), Wing L
(−6.14, −31.11) — and the tip edges cut across the outer
cell discs. The cells span Z 0.15..14.65; the Wing board
slab is Z 4.70..5.90, i.e. the board plane passes through
the cells. Analytic intersection (exact plan overlap × slab
integration; the OCC boolean on the Wing prism returns a
corrupt value here because of the Wing outline's thin spike
features, so it was not used): **≈ 95 mm³ (R) / 90 mm³ (L)**.

**Verdict: 3D interference as modelled — the outer cells
cannot be seated with the Wings in place.** Earlier passes
verified the cells against the case parts and the shelf
only, never against the Wing boards; that is how this
survived two case builds.

Cell insertion/removal re-verification in the current
geometry, for completeness: against all **case** parts the
recorded path is clear — shelf open, lift +4 → slide 0.8 mm
north → lift to +12, every pose 0.0000 mm³ (a pure vertical
lift grazes the open shelf's E/W skirt fins from +6:
1.864 mm³ at +6, 8.882 mm³ at +8 — the slide exists for
that). But the path cannot start: at rest the cells already
intersect the Wing boards (above).

**Stop-and-report (PO decision needed; not fixed here —
outside Step 3's scope):**
- A. Trim the Wing tips' bay-crossing corners (bare board;
  the edge census must be re-run, and H2/H4 just south of
  the overlap must stay on-board).
- B. Shift the cells north — only 3.5 mm of north margin
  exists in the cavity; insufficient on its own.
- C. Re-sequence assembly (cells before Wings, removal
  needs Wing removal) — contradicts the user-replaceable
  cell design; not recommended.

## Step 3 — P4: case south margin

**Recipe change** (`build_case_overlap.py`): the north
strip (flush line −64.37 full width) and the E/W verticals
are unchanged. The hexagon diagonals and the single south
edge are replaced, for Y ≥ 26, by the **+3.2 mm mitre offset
of (Main ∪ Wings ∪ key switch bodies ∪ SW1 disc)**,
simplified at 0.15 tolerance — a stepped polygon following
the boards. The island front is a 3-facet tangent figure:
flat at Y 74.70 for |X| ≤ 13.90, then facets tangent to the
island disc's r 26.7 offset circle (55°). R 3.0 corner
fillets as before (erode/dilate). Envelope span unchanged:
**289.41 × 139.07 mm**.

**Before / after** (switch body = 15 × 15 mm at each key
centre, rotated ±11°):

| Metric | Before (hexagon) | After (stepped) |
|---|---|---|
| Envelope plan area | 35,728 mm² | **31,353 mm² (−4,376)** |
| Southern keys: max switch→envelope | 30.60 mm | **5.57 mm** |
| — corner key R (47.6, 31.8) | 30.60 | 5.15 |
| — corner key L (−49.9, 31.3) | 30.18 | 5.15 |
| — thumb keys (29.5, 42.4) / (−31.8, 41.9) | 23.49 / 23.97 | 3.73 / 3.73 |
| South boundary samples, corners (\|X\|>40): max dist to a switch | 31.9 mm | 16.0 mm |
| — same, mean | 22.8 mm | 8.8 mm |
| Board→envelope along the south | up to ≈35 mm | **3.20 mm uniform** |

The residual 16.0 mm sample sits at the Y=26 joins on the
far east/west, where the nearest switch is inset from the
Wing's own edge — the board margin there is the same uniform
3.20 mm. The centre front is unchanged by design: the
~34 mm sample maximum at the island flat is the trackpad
island's own apron (disc + 3.2), not dead margin.

**Re-verification** — full `verify_case_overlap.py` on the
rebuilt parts: **42 checks, all PASS**, check set identical
to the pre-change run (which also passed 42/42 with the
Step-1 Main inputs):

| Invariant | Result |
|---|---|
| max Z | **22.000** |
| built span | 289.41 × 139.07 (== envelope, no clip loss) |
| board→inner-wall rim | **min 1.197 mm** at Main south edge (31.98, 68.7) — the new floor set by the +3.2 offset − 2.0 wall (was 1.393 at the Wing R east tip, in the unchanged zone) — ≥ 1.00 ✓ |
| plate frame (any direction) | min 1.999 mm (unchanged) |
| boards × case / part × part | **0.0000 mm³** |
| north flush | full width, 0 bad columns (trays + shelf) |
| hinge | sweeps clear 15–90°, stop-only contact at 94.5° |
| USB pocket | wall 143.28 ≤ envelope max 143.55; mouth setback 0.30; Wing-east ↔ Fly-west gap 1.96 (all unchanged) |
| EZmate route | 153 mm centreline, +15% = 176 < 300 |
| joint-band iron access | 0.0000 mm³ of case material in either band's access zone (install-then-join order unchanged) |
| seats / step | Wing underside bodies × seats 0; Main blanket × shell 0 — with the polygon Main: its circumscribed bump facets sit under the island, blanket top 8.31 < boss bottom 8.60; island-underside boss volume identical (19.19 mm³) |
| SW1 / LED reservations | carried (SW1 disc 87% material — same pre-existing shortfall note) |
| cells × case parts | all 0 (but see Step 2b: cells × **Wing boards** interfere — the case did not change that) |

Renders: `renders/render-top.png` (new outline),
`renders/render-south-margin-overlay.png` (old hexagon vs
new stepped south, full plan + SE corner detail), sections
re-rendered. Scratch (Step-2 measurement scripts, verify
logs) under `.caseovl-runtime/step2/` (not committed).
