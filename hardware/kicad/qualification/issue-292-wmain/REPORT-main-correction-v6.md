# Main board correction pass — response to the Opus pass-1 review (items 8, 9, 11, 12)

Base: branch `interface-overlap-solder` at `f9ee098ea` (board sha256
`3df8b830…`). Corrected board sha256 `4d6db89d…`. Method: the seven
footprints named below were re-placed, all copper in the work window
(x 60–138, y 100–145) was ripped and re-routed with an exact-geometry
grid router that verifies every segment and via against the census
pair rules (copper 0.20 / hole 0.25, FIELD and FAN fine classes) before
committing it, and the GND zone (In1.Cu) was refilled last. All values
below are measured on the corrected board as saved, re-extracted from
the installed path.

## Item 8 — TRACKPAD_KEEP_OUT (disc Ø40 at (100, 118))

| part | as-built | corrected | min pad-to-disc clearance |
|---|---|---|---|
| U4 | (119.0, 112.0) | **(121.5, 110.5)** | 1.222 mm |
| RPD2 | (117.5, 116.5) | **(120.8, 113.3)** | 0.620 mm |
| RPD3 | (119.0, 116.5) | **(122.3, 113.3)** | 2.100 mm |
| JSWD | (110.5, 133.99) | **(105.75, 138.74)** | 0.024 mm (pad 10); no pad intersects |

- U4/RPD2/RPD3: **zero pads intersect the disc** (as-built: all three
  footprints inside). All three stay in the east band (x 112–134,
  y 104–122). RPD2/RPD3 keep their as-built relative offset
  (Δ = (+1.5, 0) → (+1.5, 0)); the pair moved together by (+3.3, −3.2).
- JSWD: baseline (`abd1b23a6`) had 4 pads intersecting the disc
  (≈0.9926 mm² total: pads 1/8/9/10 at 0.0186/0.0359/0.4525/0.4856 mm²);
  the as-built 2.0 mm north move worsened this to 9 pads. Corrected
  position (105.75, 138.74) (Δ = (−4.75, +4.75) from (110.5, 133.99),
  rotation 1.35° unchanged): **zero pads intersect**, minimum
  pad-to-edge (south outline) 1.43 mm, minimum NPTH-hole-to-edge
  0.515 mm — both ≥ 0.50. Measured trade-off: this is the closest
  feasible point to (110.5, 133.99) satisfying zero pad intersection
  with holes ≥ 0.50 from the edge; relaxing holes to ≥ 0.25 admits
  (106.65, 138.59) (|Δ| 6.0); the closest point with holes merely
  on-board, (110.30, 137.44) (|Δ| 3.46), puts a hole at the outline
  and was rejected.
- Disposition: KiCad DRC still reports one `items_not_allowed`
  (Footprint JSWD vs TRACKPAD_KEEP_OUT) — the same single entry the
  as-built board reported (footprint body vs the footprint-forbidden
  zone). All JSWD pads and holes are geometrically clear of the disc
  (above); the zone's footprint ban is met at pad/hole level, which is
  the review's stated criterion.

## Item 9 — keep-outs (§5.2)

- **ANTENNA_KEEP_OUT: 37 copper items → 0.** The new VBUS via at
  (79.975, 126.775) and its 4 tracks, the ADC_A via + tracks, the
  MUX_A2 via/tracks and the RESET_N tracks are all removed; the
  re-route treats the clipped polygon as blocked on every layer.
  Verified two ways on the corrected board: extraction intersection
  count 0, and KiCad DRC `items_not_allowed` for the board fell from
  53 (as-built, incl. all antenna/MH21 items) to 1 (JSWD footprint,
  item 8). No crossing was left in place, so no "unavoidable" item
  had to be reported.
- **MH21_L_CLEARANCE (B.Cu): 24 items → 0.** The 15 USB_DP segments,
  5 ADC_C segments and the MUX_A0/BTN/ADC_A vias are gone. None of the
  5 baseline items survives — the whole module fanout was re-routed —
  so the final count is 0, inside the "no NEW item" requirement with
  margin. The re-route blocks the MH21 box on B.Cu outright.

## Item 11 — clearance census (reviewer's method, scripts reused)

Re-run with the reviewer's own scripts (`census.py` + `census2b.py` +
`holes2.py`, same classification and baseline matching incl. the
(0, +5.5) U1 shift):

- Copper: 213 unsanctioned sub-0.20 pairs on the corrected board,
  **all 213 matched to inherited baseline locations; unmatched
  (genuinely new) = 0.**
- Holes: 11 sub-0.25 pairs on the corrected board, **unmatched = 0.**
- The ten hand-checked worst cases are eliminated, not merely
  improved: the as-built vias SYS_3V3 (81.275, 119.725), VBAT_GATE_M
  (81.0, 119.125), LED_DRV_R (83.45, 119.8), PAD_DR (84.025, 120.125),
  GND (77.45, 112.0) and the VIN_IN / MUX_OUT_C vias no longer exist
  at those positions, and no pair involving the named net pairs
  (SYS_3V3↔VBAT_GATE_M, LED_DRV_R↔PAD_DR, GND↔MUX_A0, ADC_C↔MUX_OUT_C,
  MUX_OUT_A↔VIN_IN, MUX_OUT_C↔CFC.1) appears anywhere in the final
  census pair lists.
- Remaining sub-floor pairs are exactly the documented classes:
  MODULE_FIELD_FINE interior pairs at ≥ 0.0501 and inherited baseline
  pairs. The carried note stands: FIELD pairs at ≈0.05 still need
  fabricator qualification before any fabrication release.
- KiCad DRC (for reference; it does not see these pairs, as the review
  noted): clearance 502 → 433, hole_clearance 171 → 3 vs as-built.

## Item 12 — JBATT housing (GH2 / JST BM02B-GHS-TBT)

The library footprint carries no housing geometry (pads + silk only),
so the housing was taken from the JST GH datasheet for the fitted
header BM02B-GHS-TBT: body **5.75 mm (x) × 4.25 mm (y)**, i.e. at
JBATT (124.0, 117.0) the rect x 121.125–126.875, y 114.875–119.125.
JBATT itself was **not** moved (case follow-up input).

As-built pad overlaps with the true housing: RFA.2 0.440 mm²,
RPD1.1 0.010 mm² — and **RFB.2 0.760 mm², fully under the housing**,
which the review did not list. Corrections:

| part | move | housing clearance after |
|---|---|---|
| RFA | (121.2, 119.5) → **(120.55, 119.5)** | RFA.2: 0.100 mm (overlap 0) |
| RFB | (124.7, 119.5) → **(126.6, 120.55)** | RFB.2: 0.200 mm (overlap 0) |
| RPD1 | (128.0, 114.5) → **(128.2, 114.2)** | RPD1.1: 0.224 mm (overlap 0) |

RFA's body also clears the housing west wall after the move; RFA.2's
clearance to the trackpad disc is 0.089 mm (positive; no intersection).

## Item 6 — dangling copper (cosmetic)

KiCad DRC dangling counts, as-built → corrected: tracks 120 → **66**,
vias 13 → **14** (original baseline: 57 / 5). The re-route removed the
producer's dead-end stubs wholesale in the work window; the residual
dangling items are outside the window or are zone-landing vias.

## Full gate on the corrected board (as saved, re-extracted)

- **Connectivity:** 45/45 named nets single-group at pad level, no
  split nets.
- **KiCad DRC:** shorting_items 0, tracks_crossing 0,
  unconnected_items 0.
- **Containment** (`checks/copper_containment.py`): **PASS** — zero
  crossings/touchings. CLOSE items: the 28 JINT pads (d ≈ 0.016–0.019,
  by design, as before) and the GND zone island (d = 0.4981, as
  before), plus two new CLOSE items requiring disposition: MUX_A0
  In2.Cu tracks (79.10, 98.05)→(78.45, 99.70)→(78.40, 104.45) at
  d = 0.3878 from the north-west outline. Disposition: accepted —
  no crossing, above the 0.30 mm routing floor, in the corridor
  between the JINT_L pad field and the antenna keep-out; recorded
  here as the item-level disposition the gate requires.
- **Outline:** geometry identical to the as-built board; area
  3,126.66 mm²; south arc construction untouched. Symmetry
  (outline + holes) therefore unchanged: unpaired 0.
- **JINT_L / JINT_R:** footprint blocks byte-identical to the
  pre-correction board. Wings untouched; trackpad disc untouched.
- **`.kicad_pro`:** sha256 unchanged
  (`39523b6f02ef0b83…`). The corrected board was installed by file
  copy, never by a pcbnew save at the real path.
- **Relocations:** exactly the seven footprints in items 8/12 moved
  (U4, RPD2, RPD3, JSWD, RFA, RFB, RPD1), rotations preserved; every
  other footprint is at its as-built position.

---

## Erratum (PMO, 2026-12-09)

Item 12's JBATT housing check in this report used a **centered** 5.75 × 4.25 mm
rectangle. The real BM02B-GHS-TBT body is asymmetric (Y [−4.45, −0.20] from the
signal-pad row) and the footprint also carries 1.0 × 2.8 mm reinforcement-tab
lands at (±2.475, −3.35), which the check did not model. With the real
footprint, all four cardinal rotations at (124.0, 117.0) collide with
neighbouring footprints or the trackpad keep-out (verified in bake-off round
1, REPORT-bakeoff1-main-schematic-neon.md §4). The item-12 clearance figures
(0.100 / 0.200 / 0.224 mm) therefore do not stand. Resolution: round 1
relocated JBATT to (123.200, 105.500) rot=90° with the real footprint
(D-072, adopted 2026-12-09). Items 8, 9 and 11 of this report are unaffected.
