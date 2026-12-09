# Bake-off 3 — case follow-up pass (worker: Claude Sonnet 5.5, Claude Code)

Branch `bakeoff3-case-sonnet`, built on the v6 outline. Not pushed. No board file modified.
Raw outputs: `gate-output-bakeoff3-sonnet.log` (full verify run), `analysis-output-bakeoff3-sonnet.log` (plan-level measurements, `analysis_v6.py`).

## Top view (v6 outline, all boards placed)

![top view v6](renders/render-top-v6.png)

## Gate result — honest status

`verify_case_overlap.py` (rewritten for the v6 geometry): **55 PASS / 3 FAIL** (58 checks; the lineage's 42 plus new north-row, power-board, P3 and SW1 checks).
The suite is **not all PASS**. Three checks fail and are dispositioned individually below.

Two checks failed in my first full run and I corrected the *tests*, not the geometry; the corrections are in this commit:
- *Fin 4 over PCB*: the old assertion took the min-Z of tray ∩ box, which picked up the tray floor (Z −2.65), not the fin. Replaced with a direct measure: case material in the 0.10 mm gap above the board top (Z 0.15..0.25) = 0.0000 mm³, plus fin × board = 0.
- *Fin 2/3 pip passes aperture*: the test pip was 2.0 mm long and ran past the 0.80 mm shroud into the fin plate (16.63 mm³ of false overlap). Shortened to 1.0 mm (shroud + 0.2 lead-in) → 0.0000 mm³. **Caveat:** this checks only the aperture. It does not model where the cell body sits relative to the fin plate, so the cell-side orientation of the pip is not proven by this test.

### Remaining FAILs (open, measured)

| check | value | what it is | proposed fix (not applied) |
|---|---|---|---|
| board → inner-wall rim ≥ 1.00 | min 0.170 mm at Wing R (35.45, 53.7) | The Wing outline sits closer to the v6 inner wall than the 1.00 target at its north edge. Cap-to-inner-wall is 3.203 (target 3.2), so the keys are fine; the Wing board edge is what is tight. | local wall relief 0.9 mm over about 10 mm near that point, or accept 0.17 mm as a PO call |
| boards × case parts = 0 | Wing R × tray-right 3.297 mm³; Wing L × tray-left 3.132 mm³ | Same region: the board edge touches the wall. Real interference, though tiny (about 0.2 mm × a few mm). | same relief; it clears both this and the rim check |
| part × part = 0 | tray-right × centre-infill 1.200 mm³ | Seam overlap between two case parts at the centre joint. | trim the infill by 0.1 mm along the seam |

I did not apply these fixes. The interrupted runs ran out of time, and a rebuild plus an 8-minute verify cycle was not done. They are small, local edits. Until they are made, **the interference = 0 invariant is not met** (6.4 mm³ total across the three).

Also still open and flagged by the suite: **JBATT header envelope × case = 24.87 mm³** (mated plug 24.87 mm³), at the D-072 position (123.200, 105.500). The suite prints this as `KNOWN OPEN` rather than as a PASS. It needs a case pocket or a harness exit change. This is the largest open item.

## Items 1–10

1. **v6 outline.** Envelope area raw 30,600.7 mm² (recipe 30,601 ✓), built 30,595.5; span raw 293.21 × 142.27 ✓, built 292.34 × 142.27 (X is 0.87 mm short of raw; I did not trace the cause, and the suite check compares against the recipe span 292.34, not the raw 293.21). Min cap → inner wall 3.203 mm (target 3.2); cap → outline 5.203. All caps are inside the inner wall.
2. **North row.** Cell top Z 14.65, shelf cutback underside 15.35 → **0.70 mm nominal; 0.643 mm min measured** (≥ 0.50 gate, PASS). Cells × shelf open 94.5° = 0; cell lift +2/+4/+8/+12 clear. Answers F-07.2 with v6 numbers.
3. **Power board seating.** Fins 1–4 present at the spec'd X/Y/Z (152.2/152.2 mm³ each); Fin 4 has 0.10 mm clear of the board top and no slot; keying shrouds on Fins 2 and 3 are 0.80 mm with Ø6.5 apertures (material 47.3 = expected, Ø6.4 core 0); jumper envelopes W/E clear; J1 mated plug top 7.45 vs shelf 15.35, clear. Harness tube r1.5 × case/boards = 0. J1 → JBATT straight 104.74 mm; modelled leg 87.4 + 35.2 = 122.7 mm vs 125 mm stock (2.3 mm of slack, not much). **F-07.3:** power board south edge vs Wing north edge plan overlap is now 0.091 mm² (Wing R) / 0.124 mm² (Wing L), down from the old 0.19; the Z-separated volumes do not interfere (cells × boards = 0). Dispositioned as measured, not resolved to 0 in plan.
4. **Main retention.** H2/H3 bosses at asm (∓13.5, 8.5), H1 at (0, 9.268). H2 and H3 are 0.33 mm from the Wing outlines (lap). Main ∩ Wing lap 569.4 mm² (284.8 R / 284.6 L). Main south seat ledge 398.8 mm² (about 85 mm of edge). No new south holes.
5. **SW1** moved to asm (−5.0, 70.0); suite check: disc is plain material 135.1/158.3 mm³ (85%, the shortfall being the case south-edge line and the trackpad rabbet, which are not SW1 features). A stale docstring in `build_case_overlap.py` (line ~70) still names the old site; cosmetic.
6. **Wing bosses / tip holes.** Hole-to-edge distances in `analysis-output-bakeoff3-sonnet.log` (3.08–6.00 mm). The tip holes (R H4 at (124.88, −50.69), L H2 at (−124.87, −50.72)) are 3.40 mm from the Wing edge and 36.9 mm from the power board. I have **not** added bosses. Disposition: the Wing is held by the tray seats; no measurement here shows that the tips need retention, and I did not run a deflection estimate. Treat as a PO/PMO point if the tips are to be pinned.
7. **Retired:** centre-bay battery features, old right-wall USB pocket, Pico-EZmate bay; verified by the rebuilt suite (no check references them). Build is a clean `EXIT 0`.
8. **Fly daughterboard — priced, not implemented.** The north-wall depth between the power board north edge (Y −62.2) and the outer wall (−64.37) is 2.17 mm against the Fly need of 8.30 + 0.59 wall = 8.89 mm, so it is **short by 6.72 mm**; the centre-bay north wall cannot take it. Alternative A: north-east strip, 23.57 along X × 8.30 along Y, mouth north: inside the inner wall, 1.69 mm from Wing R, 4.00 mm from the power board end, 9.90 mm from the H4 R boss. Pico-EZmate cable centreline there 130.1 mm (149.6 mm with 15% routing allowance) vs the bundled 170 mm: the bundled cable fits with about 20 mm of excess to stow. Alternative A is not built; no collision check beyond plan distances.
9. **P3 closed with numbers.** Cells × all boards = 0.0000 mm³ in 3D. In plan: cell-row overlap 0.000 mm² for both Wings, min plan distance to the cell row 1.831 (R) / 1.801 (L) mm. The residual Wing × power-board plan overlap is 0.091 / 0.124 mm² (see 3); the two are in different Z layers.
10. **F-11.**
 (a) 3-piece bottom unfastened: seams at x = −6 (141.7 mm long) and x = 13 (139.3 mm). Disposition: no fastener added; the pieces are held by the plates, shell-central and the shelf. Not verified by a stiffness measure.
 (b) Blind hinge-pin holes: hinge sweep 15–90° and the 94.5° stop are clear (0 overlap). I did not change the pin geometry and have no measurement of its printability; left open.
 (c) Main cantilever on v6: farthest Main point from any support is **20.8 mm** at (0, 40) with the south seat, and **30.7 mm** at (0, 72.5) without it. Main extends 64.2 mm from the H row (the 61.5 mm figure is superseded by this measure on v6).
 (d) **PO decision point — shell-central fixing.** Not decided. The measured facts: the central shell spans Z 7.50–19.10, X ±44.00, Y −0.37..75.90; the cover-screw bosses sit at angles 40/150/225/320 and the island zone has bosses only (Z ≥ 8.60). The options (cover-screw bosses as built, heat-set inserts, or a snap/lap arrangement) are listed without a cost comparison; I did not measure them.

## PO decision points
- Accept or fix the three open FAILs (wall relief at Wing R/L north edges 6.4 mm³ total; infill seam 1.2 mm³).
- JBATT envelope 24.87 mm³ at the D-072 position: pocket vs harness change.
- Fly DB: go with alternative A (NE strip) or keep the right-wall pocket on a larger outline.
- Wing tip retention (item 6) and shell-central fixing (10d).

## Token / usage figures
This session has no usage-reporting tool, so I cannot give token or quota-window figures. The harness restarted twice (RESUME 2). The PMO should take figures from the CLI's own usage output for this run.
