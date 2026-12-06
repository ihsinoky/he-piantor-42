# Trackpad semicircle + straight shoulders — FEASIBILITY (stop-and-report)

PO instructions of 2026-12-06 on the decagon-follow-up top
view (branch `case-redesign-overlap`, built case at
`882cbc48d`): (1) remove the two corners flanking the
trackpad island and make the case outline around the
trackpad a **semicircular arc centred on the trackpad
centre** — a deliberate PO exception to the "straight
lines + R corners" case rule, for the trackpad surround
only; (2) make each long diagonal shoulder **one straight
segment** from the semicircle down/outward to the east /
west envelope.

**Verdict: NOT BUILT.** Both instructions were measured
against the current board set before any geometry was
touched, and both bind on features the brief reserved:
the arc at its clearance-preserving radius **clips the
SW1 reserve** (the brief's explicit stop condition), and
no single straight shoulder can meet the arc and keep
**Main's south corners** inside the envelope at rim
≥ 1.200. No case files were changed; the built case
remains the `882cbc48d` state (42/42 PASS, see
REPORT-case-decagon-followup.md), and the verification
suite was not re-run because there is nothing new to
verify. All figures below are analytic (shapely, exact
polygon support functions; scripts under /tmp:
arc_study.py / arc_study2.py / arc_study3.py). Diagram:
`renders/render-trackpad-arc-study.png`. Frame: asm
(X centred, +Y south in the build header's naming; the
figures here use the plotted orientation, +Y up the page).

## 1. The arc — radius candidates measured

Trackpad centre (0, 48); island disc r 23.5. The current
front keeps the island disc **3.20** inside the envelope
(flat at Y 74.70 + tangent facets), so the natural arc
radius is **R 26.7** (front reach unchanged at Y 74.70,
island clearance a uniform 3.20).

### R 26.7 — infeasible on three independent grounds

1. **SW1 reserve clipped (stop condition).** The SW1
   reserve is the feature-free r 6.0 disc at (−15.5,
   64.5) in the shell field; its centre is 22.64 mm from
   the trackpad centre, so the disc rim reaches radius
   **28.64** — the arc cuts **1.94 mm** into the disc and
   **13.06 mm²** of it falls outside the circle. The shell
   is intersected with the inner envelope (envelope
   − 2.0), so the field coverage of the disc drops from
   a plan-area proxy of 97.1 % (the current build's
   volumetric verify value is 87 %, floor 85 %) to
   **69.2 %**, and the r 3.0 core from 100 % to
   **89.5 %** (floor 99 %). Both SW1 verify checks would
   fail. The reserve was not moved.
2. **Main south edge rim collapse.** Main's south edge
   (Y 71.113, |X| ≤ 13) passes *under* the island zone;
   its midpoint sits 1.59 mm and its ends 1.82 mm from
   the arc's inner wall (r 24.7), but the edge **crosses**
   that circle at |X| ≈ 8.92 — the dense-sampled minimum
   distance along the edge is **0.008 mm** vs the 1.200
   floor.
3. **Cover-screw bosses clipped away.** The two +Y
   cover bosses (40° / 150°) stand on the r 26.7 circle
   by design (`BOSS_ANGLES` in build_shell, r 3.0 at
   r 26.7 from the trackpad centre). Their discs are
   currently **100 %** inside the inner wall; under an
   R 26.7 arc envelope only **≈ 10 %** of each disc
   remains inside it — the shell's inner-envelope
   intersect would cut the bosses to slivers.

### LED reserves — clear

The three LED reserve discs (r 3.0 at (−8, 13), (0, 13),
(+8, 13)) lie **36.7–41.0 mm** from the arc, deep inside
the envelope on the opposite side of the island. No clip,
no interaction.

### Larger radii — the trade moves, it does not close

| R | SW1 disc | SW1 field proxy / core | Main south rim | island clearance | front reach → span Y |
|---|---|---|---|---|---|
| 26.7 | **clipped 13.06 mm²** | 69.2 % / 89.5 % ✗ | **0.008** ✗ | 3.20 | 74.70 → 139.07 |
| 28.63 | just inside (0.00 out) | 86.8 % / 100 % | **0.11** ✗ | 5.13 | 76.63 → 141.00 |
| 29.72 | inside | 93.8 % / 100 % | **1.202** ✓ | 6.22 | 77.72 → 142.09 |

(Field proxy = disc area inside the arc's inner wall and
below the shell's Y 69.70 south-edge line; the current
build calibrates 97.1 % proxy ↔ 87 % volumetric, so
R 29.72's 93.8 % proxy projects to ≈ 84 % volumetric —
borderline at the 85 % floor. At R 29.72 the cover
bosses keep 70 % of their discs inside the inner wall,
down from 100 %.)

### Unaffected by construction

A plan-outline change does not touch the island's Z
relationships (skirt bottom 9.50 over Wing top 5.90 =
3.60 mm separation), the island disc itself, the seat /
rabbet, or the trackpad cover and its window — all are
built from the island disc, not from the envelope front.
This is moot while the blockers above stand.

## 2. The shoulders — Main's corners bind, not the Wing steps

Measured on the east side (west is the mirror). Features:
Wing R outline + the 21 key squares (15 × 15, −11°);
Main's SE corner at **(37.5, 70.8)** — the decagon corner
tucked at the island's flank, 43.90 mm from the trackpad
centre. A shoulder line must keep every board ≥ 3.2 mm
inside it (rim 1.200 at the inner wall).

**Tangent family** (line tangent to the R 26.7 arc,
normal angle α; clearance = line-to-feature distance,
negative = feature outside the envelope):

| α | meets east vertical at Y | Main corner clr | Wing+key clr | binding Wing point |
|---|---|---|---|---|
| 62° | 0.68 | −11.04 | −9.55 | (140.9, 14.1) east tip |
| 71° | 26.01 | −7.07 | **+8.61** | (37.5, 54.2) thumb vertex |
| 80° | 49.39 | −2.27 | +14.07 | (37.5, 54.2) |
| 85° | 62.04 | +0.72 | +17.24 | (37.5, 54.2) |
| **88.96°** | **72.06** | **+3.22** | +19.81 | (37.5, 54.2) |

The Wing steps never bind in the workable range — from
α = 71° up they clear by ≥ 8.61 mm. **Main's corner binds
at every α below 88.96°.** The single feasible tangent
line (α = 88.96°, tangent point (0.47, 74.70)) is a
near-horizontal top edge meeting the east vertical at
Y 72.06: envelope area **+8,373 mm² (+26 %, → 40,140)**,
span unchanged — and the boundary-active part of the arc
shrinks to the ~2° sliver between the two tangent points
(89° / 91°), so the trackpad surround would not read as
a semicircle at all. (R 26.7 is independently infeasible,
§1.)

**Lines through the existing side corner (145.86, 26)**
(travel angle β, descending outward):

| β | Wing+key clr | Main corner | reaches the arc? |
|---|---|---|---|
| −10° | −8.97 | **+25.30 outside** | yes |
| −15° | +0.79 | **+15.23 outside** | yes |
| −18° | +6.65 | **+9.12 outside** | yes |
| −20° | +10.55 | **+5.04 outside** | no (gap 2.5) |
| −25° | +12.85 | inside | no (gap 15.0) |

No β satisfies both ends: diagonals that reach the arc
cut Main's corner off the board's own case; diagonals
that keep the corner no longer reach the arc. The line
from the arc's east end (26.7, 48) straight to
(145.86, 26) leaves the corner **24.38 mm** outside.

With the R 29.72 arc the corner-clearing tangent sits at
θ = 84.12° (tangent point (3.04, 77.56)), meets the east
vertical at Y 62.86, Wing clearance +19.70, envelope
+7,429 mm² (→ 39,196), span 291.72 × 142.09 — still a
shallow top run, not the pictured diagonal.

## 3. What would unblock it (PO decisions)

- **(a)** Shrink or relocate the SW1 reserve (its
  case-side form is an open PO decision) **and** accept
  the R 29.72 arc (span Y +3.02, island clearance 6.22
  instead of 3.20, cover bosses at 70 %) **and** accept
  shallow top-run shoulders (+7,429 mm²). A materially
  different case shape, in three separate concessions.
- **(b)** Keep a local +3.2 offset bump at Main's two
  south corners only — the shoulders become
  line–bump–line, not one segment, but the pictured
  diagonal survives everywhere else. (The SW1 / arc
  radius question in §1 still needs its own answer.)
- **(c)** Change Main's south corners themselves
  (a board change — outside this pass).

Until one of these is chosen, the outline stands as
built. The PO exception to the straight-line rule for
the trackpad surround is recorded here as instructed;
it is **not** in force in the built geometry.

## 4. P3 — re-measured, NOT resolved (unchanged)

Same analytic method as the previous passes (plan
overlap × the 1.20 mm Wing slab inside the cells' Z
span): Wing R ∩ cell discs **75.40 mm² ≈ 90 mm³**;
Wing L **75.86 mm² ≈ 91 mm³**; total ≈ 181 mm³ —
identical to the decagon follow-up, as nothing was
built. The outer cells still cannot be seated with the
Wings in place; no fix attempted, no full seating
claimed. The PO options A / B / C in
REPORT-case-south-margin.md stand unchanged.

## Residuals

- Both PO outline instructions are **open, blocked on
  §3** — not silently dropped.
- Wing R H2 / Wing L H4 boss-less on the power-board
  envelope; audit row 15 (mated EZmate plug protrusion)
  unverifiable pending the PO caliper measurement; SW1
  case-side form and the keycap profile remain open PO
  decisions — all unchanged from the previous report.

Renders: `renders/render-trackpad-arc-study.png` (this
study's diagram). The built case renders
(`render-top.png`, `render-section-centre.png`,
`render-section-usb.png`) are unchanged from
`882cbc48d` — the island did not change in section, so
no new centre section was generated.
