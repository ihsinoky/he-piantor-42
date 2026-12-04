# REPORT — Next Main revision: D-068 respin premises (2026-12-04)

Branch `main-redesign-d068`, base `b66628b3d` (issue-308-board-redesign-11deg tip).
Board: `hardware/kicad/qualification/issue-292-wmain/wmain.kicad_pcb`
Baseline SHA-256 `2eb03bc7…b7780e` → final SHA-256 `6fde4c50…a1892ef5`.
`wmain.kicad_pro` unchanged (SHA-256 `39523b6f…4f83` before and after every save).
Scratch/evidence: `.issue308-runtime/redesign/` in this worktree (scripts `stage*.py`,
`census*.json`, `drills-*.json`, `drc-base/`, `drc-final/`, intermediate boards).

## Verdict summary

| D-068 item | Pad-level state | Rule-clean? |
|---|---|---|
| (a) MUX_EN1 (J3.8) | **CLOSED** — 1 pad group {J3.8, RPD3.1, U1.19} | yes for this net |
| (b) LED_DRV_L | **CLOSED** — 1 pad group {U1.55, RLED_L.1} | **NO** — junction shorts (§4) |
| (b) LED_DRV_R | **CLOSED** — 1 pad group {U1.63, RLED_R.1} | **NO** — junction shorts (§4) |
| (c) GND island U1.14/16 | **CLOSED** — GND = 1 group of 61 pads, U1 at +0.65 mm east | yes for this net |
| North edge (PO 2026-12-04) | **NOT lowered** — measured obstruction (§7) | — |
| Other nets | BTN and VBAT_SENSE remain open (§5, measured stop-and-report) | — |
| Whole board | **NOT fabrication-ready, NOT rule-clean** — routing-overlap defects (§6) | **NO** |

All four D-068 opens are closed at pad level from the as-saved, zone-refilled board
(own shape-graph connectivity, `conn2.py`; cross-checked against KiCad DRC unconnected
items). The closures for (a) and (c) are clean. The (b) closures and several field
repairs carry copper-overlap (short) defects that pad-level connectivity cannot see;
they are enumerated in §6 with the remediation specification in §8. This report does
not claim the pass condition "unconnected = 0 with all invariants verified": two nets
remain open (§5) and the census invariant is not met (§6).

## 1. Approach

- **D-068(c) first, on scratch.** U1 shifted +0.65 mm east (one pad pitch) in a tight
  contour rip (71.0, 119.9)–(80.8, 126.9) around the pad field, keeping all original
  fanout outside the contour; short stubs re-routed against guides taken from the
  original in-contour copper (`stage1e.py` → board state `field5`). Scratch evidence
  before committing the move: GND became 1 group of 61 pads (island closed by the
  shift itself), census of that state was clean (1,876 pairs < 0.20; introduced
  minimum 0.0547; zero overlap pairs). The east landing therefore did **not** fail
  verification and the move was adopted. Final U1 position (75.750, 124.850),
  baseline (75.100, 124.850).
- **D-068(a).** J3 fan ripped and re-routed at the driver (western) end
  (nets GND, MUX_A0/A1/A2, MUX_EN1, MUX_OUT_A/B/C; HALL_3V3 kept as obstacle),
  producing a MUX_EN1 portal stub ending at (106.45, 88.90) on B; a w0.20 haul
  (20 segments, 2 vias) then joined the portal to the field-side MUX_EN1 tree.
  J3-side shifts were not retried (disproven, P-1).
- **D-068(b).** Per-pad exits at the field floor from U1.55 / U1.63 to field exits
  (77.80, 119.30) / (78.65, 119.25), then w0.10 hauls to RLED_L.1 / RLED_R.1,
  bridged at the exits with hand-placed vias. The hauls connect; the bridges are
  the defective part (§4, §6).
- **Repairs.** Collateral splits from the LED surgery (VBUS, VBAT_SENSE, PAD_EN)
  and the SE-field knot were repaired with guided legs (`stage5*`, `stage6*`).
  VBUS, PAD_EN, MUX_EN0, RESET_N re-closed; VBAT_SENSE did not (§5). These repair
  passes are the source of most §6 overlaps: several were committed against stale
  world snapshots, so later routes landed on earlier routes' grid lines.

## 2. Floor interpretation (stated per the brief)

Inside `MODULE_FIELD_FINE` the re-fanout follows the field's native class
(floor 0.05 mm, widths 0.05–0.10 as the base fanout uses): a literal 0.20 mm
inside the 0.25 mm-street pad grid is physically impossible, and D-068(c)
premises the re-fanout as the closing mechanism. Hole rules (drill-to-copper
and drill-to-drill) are flat 0.25 mm everywhere; vias stay 0.6/0.3; the FAN
region keeps its D-067 floor of 0.15 mm; everything outside FIELD+FAN keeps
0.20 mm. Census results below are reported split by region under this
interpretation.

## 3. Closure evidence (pad level, as-saved board, zones refilled)

- GND: **1 group, 61 pads** (baseline: main 59 + island {U1.14, U1.16}).
- MUX_EN1: **1 group {J3.8, RPD3.1, U1.19}** (baseline: {U1.19, RPD3.1} + {J3.8}).
- LED_DRV_L: **1 group {U1.55, RLED_L.1}**; LED_DRV_R: **1 group {U1.63, RLED_R.1}**
  (baseline: each a lone pad against a lone resistor pad).
- All other nets single-group except BTN and VBAT_SENSE (§5): 43 of 45 nets closed.

## 4. LED junction defects (the (b) closures are not rule-clean)

- LED_DRV_L bridge via (77.80, 119.30) overlaps PAD_EN's In2 stub
  (77.60, 119.10)→(77.75, 118.95) (copper distance 0.000) and sits 0.1031
  drill-edge from PAD_EN's via (77.40, 119.35) (< 0.25). LED_L's In2 exit track
  also crosses PAD_EN's In2 run along y ≈ 118.85 at (78.00, 118.85).
- LED_DRV_R bridge via (78.65, 119.25) sits on VBAT_GATE_M's F/B tracks at
  x = 78.65 (distance 0.000), grazes RESET_N's B tracks (0.000), and sits 0.1610
  drill-edge from PAD_SDA's via (79.10, 119.35) (< 0.25).
- Measured cause: the junction area (77.0–79.8, 118.5–120.0) contains **zero
  via-legal cells** for either LED net (drill + track fields of PAD_EN's via,
  VBAT_GATE_M's x = 78.65 web, RESET_N's tracks). The nearest legal dive sites
  are ≈ 2 mm south ((78.35, 117.30) pocket; a second pocket at
  (78.0–78.9, 116.7–116.8)); attempts to re-bridge through them closed one net
  only — each net's dive sterilises the other's pocket (drill-to-drill 0.42
  between the two candidate sites) and their F approaches cross. Remediation in §8.

## 5. Remaining opens — stop-and-report

- **BTN** — {U1.47} vs its tree. Pad (73.475, 121.80). F-passable cells exist
  around the pad but there is no via-legal cell anywhere near it (nearest via
  sites only in the west band x 70.35–70.55, y 121.15–124.15); the west exit
  crosses LED_DRV's F chain (3–4 soft-crossing cells), the south detour via
  (73.30, 123.40) reaches a dead-end pocket, the east detour crosses
  {RESET_N: 4, VBUS: 5, HALL_PWR_EN: 6, GND: 5} cells. BTN ⇄ LED_DRV cross
  planarily in the west field; one-net-at-a-time surgery oscillates between
  the two (each closure re-splits the other). A joint two-net re-route of the
  west field is the untried approach.
- **VBAT_SENSE** — {U1.40 (75.75, 121.15)} vs tree {CVS.1, RV1.2, RV2.1}
  (stub ends (78.35–79.00, 120.85–121.85)). Every F-planar path crosses the two
  LED exit tracks (soft crossings {LED_DRV_L: 8, LED_DRV_R: 5, GND: 3});
  via-legal cells: **0** in (74.5–79.5, 120.5–124.5) and 0 in the north strip
  (76.5–79.0, 119.9–120.7); the only nearby pocket (5 cells around
  (80.05, 120.60)) is reachable only by first crossing LED_DRV_R's vertical F
  segment (77.35, 120.35–121.45), and LED_DRV_R cannot jog east because
  VBAT_SENSE's own stub cluster occupies x 78.35–79.00. VBAT_SENSE was closed
  before the LED surgery; it is collateral of D-068(b), not a D-068 item.

## 6. Census (exact geometry, `census.py`; baseline reproduced E-5 exactly)

Copper pairs < 0.20 mm: baseline **1,992** → final **4,423**.
Attribution (`attribute.py`): inherited 1,246; introduced 3,177 =
FIELD 2,978 + FAN 187 + outside 12 (the outside set was item-checked: 1 real
inherited-geometry pair — original GND via (81.250, 125.900) ↔ ADC_C track,
0.1004 — plus signature-midpoint artefacts of long tracks crossing the field
window). FAN minimum introduced = **0.1410** (J3.7 GND pad ↔ MUX_EN1 track) —
0.009 below the FAN 0.15 floor, from the stage-2 EN1 leg.

**Overlap (distance ≈ 0.000) pairs — hard shorts.** 233 introduced pair-records
(58 further pairs in (0, 0.05)), concentrated in enumerable clusters
(pair-records by net pair / layer; via-involved pairs repeat per layer):

| Cluster | Pair-records ≈0 | Locus |
|---|---|---|
| ADC_A ↔ MUX_A2, In2 | 64 | both runs share the y = 124.30 street, x 75.30–76.90 |
| MUX_A1 ↔ MUX_A2, F (+In2/B/In1) | 44 | both exits share column x = 72.80, y 124.40–124.90; vias (72.65, 125.35)/(72.65, 125.25) |
| ADC_A ↔ ADC_B, F/In2/B | 53 | SW field crossings around (72.0–73.5, 120.3–121.5) and (79.0, 122.0) |
| MUX_A0 ↔ MUX_A1, F | 24 | A0 diagonal vs A1 via (71.10, 123.40) and F cluster (72.3–72.65, 123.65–123.90) |
| LED_DRV_R via ↔ VBAT_GATE_M / RESET_N / PAD_SDA | 21 | §4 |
| GND ↔ MUX_A0 / MUX_EN0, F | 17 | repair legs (71.65, 122.95)→(70.90, 122.95); (80.00, 124.70)→(80.65, 125.40) vs EN0 via (80.25, 125.05) |
| SWDIO / SYS_3V3 ↔ VBAT_GATE_M, F | 9 | VBAT_GATE_M vertical x = 79.75 (y 122.70–123.20); SYS_3V3 via (79.60, 123.50) |
| LED_DRV_L via ↔ PAD_EN, In2 | 6 | §4 |

KiCad DRC independently confirms: **shorting_items 199, tracks_crossing 24**
(baseline: none). Other DRC deltas vs baseline: clearance 501 → 501,
copper_edge_clearance 109 → 110, hole_clearance 109 → 201 (new vias near
foreign tracks in the SE knot), hole_to_hole 5 → 8, holes_co_located 4 → 2,
track_dangling 37 → 59, unconnected items 4 → 9 (the §5 opens plus dangling
ends). Pre-existing items unchanged: 5 × 0.45 vias (via_diameter/annular_width)
in the SE, drill_out_of_range 1, JSWD in TRACKPAD_KEEP_OUT 1.

## 7. Drill census (all drills, same-net pairs included)

296 drills / **9 pairs < 0.25** (E-4 baseline) → 319 drills / **10 pairs < 0.25**.

- **Eliminated (2):** MUX_A1 coincident pair (111.300, 85.500); BTN coincident
  pair (72.850, 119.350) — both touched by the rework, both gone.
- **Persisting baseline (7):** MUX_EN1 coincident (75.300, 119.350) — inside
  the rework contour but preserved by it; SYS_3V3 coincident (80.975, 107.025);
  PAD_SCL stacked pair (edge −0.2000); GND pair (129.543, 127.330)/(129.323,
  127.150) (edge −0.0157); GND stitching pairs at edges 0.1319 / 0.1500 / 0.1610.
- **Introduced (3):** MUX_A1 via (72.650, 125.350) ↔ MUX_A2 via (72.650, 125.250),
  edge −0.2000 (same cluster as §6 row 2 — move A2's via ≥ 0.45 with a stub
  re-leg); PAD_EN via (77.400, 119.350) ↔ LED_DRV_L bridge via, edge +0.1031 (§4);
  PAD_SDA via (79.100, 119.350) ↔ LED_DRV_R bridge via, edge +0.1610 (§4).

## 8. North edge — NOT lowered (PO instruction 2026-12-04)

Direction confirmed in assembly coordinates (assembly = board − (100, 70),
+Y = south; the Fly study places (153.84, −40) on the NE shoulder): the board's
min-y edge is the north edge. Outline bbox x [63.812, 136.166], y [74.988, 141.113].
The north profile is not straight: shoulders at y ≈ 81–82.8 with a central bump
rising to y = 74.988 (vertex (99.590, 74.988)). Measured blockers, in order:

1. **H1 mounting hole reservation**: HOLE_RESERVATION circle centre
   (100.000, 79.268), r 2.5 (forbids tracks/vias/pour) → the bump cannot go
   below y ≈ 76.77 in x 97.5–102.5 without moving H1 (a mounting position —
   invariant). The bump exists because the outline wraps this reservation;
   and even before that rim is reached, the bump-zone copper (item 4) caps
   any local drop at ≈ 0.25 mm (via at 0.751 from the edge, minus the 0.50
   edge rule) — not a usable lowering.
2. **J2/J3 mounting pads lie on the edge** (copper-to-edge 0.001, courtyards
   0.001) at the connector spans; connectors may not move.
3. **LED row**: DLED_R.2 pad is clipped by the outline itself (0.001);
   DLED_L.2 measures 0.027; RLED_R.1 0.001. The §R3 outline hugs the fan/LED row.
4. Bump-zone live copper needing the 0.50 edge rule: HALL_3V3 F tracks
   (98.66, 76.34)→(101.86, 76.64), LED_A F chain (99.16, 76.74)→(100.26, 76.64),
   HALL_3V3 via (98.66, 76.34) at 0.751 from the edge.

Conclusion: no compatible lowering exists — at the bump H1's reservation is
the limiting feature, at the shoulders the J2/J3 mounting pads and the LED row
are. Outline is unchanged in this revision.

## 9. Footprint / schematic / outline changes

- Footprints: **U1 position +0.65 mm east only** (D-068(c) itself). No
  footprint geometry changes; D-068(b) was realised by routing, not by a
  land-pattern change — the via-pocket variant proved unnecessary because the
  exits route at the field floor, and no pad geometry was altered.
- Schematic: none. Outline: none (§8). Connectors J2/J3/J4 and all mounting
  positions: unchanged. Rules in `wmain.kicad_pro`: unchanged (file hash
  identical to baseline).

## 10. Required follow-up (remediation specification)

1. Gated re-route of the §6 clusters, one net at a time, with a census gate
   after each commit (reject any commit introducing a distance-0 pair):
   A2's In2 street (shift off y = 124.30), A2's F column + via (off x = 72.80),
   ADC_A/ADC_B SW crossings, A0's diagonal vs A1's via, the two GND repair
   legs, VBAT_GATE_M's x = 79.75 vertical vs SWDIO/SYS_3V3.
2. Joint re-route of the SE knot (PAD_EN, VBAT_GATE_M, RESET_N, LED_DRV_L,
   LED_DRV_R, VBAT_SENSE) as one negotiated problem, with the LED dives placed
   in the measured southern pockets ((78.35, 117.30) and (78.0–78.9, 116.7–116.8),
   ≥ 0.55 apart) — this also closes VBAT_SENSE (§5).
3. Joint two-net re-route of BTN ⇄ LED_DRV in the west field (§5).
4. Nudge the FAN EN1 leg off the J3.7 pad (0.1410 → ≥ 0.15).
5. Re-run census + drill census + DRC; target: zero distance-0 introduced
   pairs, drill pairs back to the 7 persisting baseline pairs or fewer.

Method note for the follow-up: the contour base (`field5` state in scratch)
was census-clean; the overlaps entered during the subsequent repair lineage.
Rebuilding from that state with per-net census gates is the lowest-risk path.
