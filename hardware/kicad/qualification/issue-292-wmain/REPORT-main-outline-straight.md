# Main outline straightening — REPORT

PO instruction 2026-12-05 (extending the Wing rule): the Main board outline
is to be composed of straight segments only. Branch
`interface-overlap-solder`; board
`hardware/kicad/qualification/issue-292-wmain/wmain.kicad_pcb`.
Pre-change board sha256 `9ce79e6bf06c…` (the gate-passing remediation
state, REPORT-interface-overlap-3.md); post-change sha256
`fc5c793af0b6…`. `.kicad_pro` sha256 `39523b6f…` identical before/after.

## What the "arcs" were

The pre-change file contains **no arc objects at all** (0 `gr_arc`): the
original design's arcs survive as sampled polylines — 115 Edge.Cuts
segments, most of them short (0.4–2.4 mm) runs with steady small turning
angles. A recursive circle-fit segmentation of the closed outline loop
recovers the design arcs exactly (fit residuals ≤ 0.0113 mm over each
run; centres/radii land on round design values: R 4.300 three times,
R ≈ 9.0 six times). Each recovered arc was replaced by chords **on its
fitted circle**, endpoints kept at the existing junction vertices,
interior vertices at equal angular steps with sagitta ≤ 0.045 mm.
Every non-arc segment (42, including both JINT band edges and every
long straight) is preserved byte-identical; nothing else on the board
was touched — no routing, no footprint moves, mounting holes unchanged.

## Per-arc disposition

| Arc (loop vertices) | Region | Centre | R | Span | Segs → chords | Sagitta |
|---|---|---|---|---|---|---|
| v21..v32 | south edge, west half | (95.007, 146.004) | 9.000 | +82.4° | 11 → 8 | 0.0363 |
| v41..v49 | SE corner | (131.893, 134.400) | 4.299 | −109.4° | 8 → 7 | 0.0399 |
| v54..v59 | east edge, upper | (140.762, 119.262) | 9.167 | +40.6° | 5 → 4 | 0.0359 |
| v64..v70 | NE shoulder curve | (126.819, 106.683) | 8.992 | +42.4° | 6 → 4 | 0.0385 |
| v73..v76 | north-bump east flank | (113.119, 77.284) | 8.968 | +23.6° | 3 → 3 | 0.0211 |
| v77..v87 | **north bump** | (100.000, 79.268) | 4.300 | −118.7° | 10 → 8 | 0.0360 |
| v88..v91 | NW descent | (87.567, 70.173) | 11.158 | +22.9° | 3 → 3 | 0.0249 |
| v95..v101 | west curve (below JINT_L) | (69.340, 105.670) | 9.120 | +44.4° | 6 → 4 | 0.0428 |
| v107..v111 | SW edge | (58.409, 125.312) | 8.991 | +35.7° | 4 → 4 | 0.0272 |
| v112..v9 | SW corner | (68.107, 134.400) | 4.300 | −145.7° | 12 → 9 | 0.0428 |
| v12..v17 | south edge, SW half | (74.176, 146.324) | 9.101 | +51.3° | 5 → 5 | 0.0365 |

Total: **115 → 101 segments** (arc runs 73 sampled segments → 59
chords; 42 non-arc segments unchanged). No stretch required a
stop-and-report: every arc held the deviation and copper constraints
with plain chords.

## Deviation (measured, dense sampling both directions)

- Max **inward** (material removed): **0.0426 mm** at (66.540, 138.404)
  — SW corner R 4.300 arc.
- Max **outward** (material added): **0.0457 mm** at (73.643, 113.715)
  — west curve.
- Max new→old distance: **0.0451 mm** at (73.628, 113.671).
- All ≤ the 0.05 mm target. Outline area 3057.781 → 3057.892 mm²
  (+0.112 mm² net; concave-arc slivers slightly outweigh convex cuts).

## Copper impact (0.50 edge census, NOTE-outline-natural method)

Full census recomputed on the as-saved board against the pre-change
board (watch band extended to 0.65 mm so threshold crossings either way
are visible):

- Sub-0.50 items: **177 → 176; zero new items; zero sign flips**
  (no contained item became protruding or vice versa).
- One item **resolved**: USB_DM track (72.250,114.850)→(72.250,117.000),
  edge distance 0.4900 → 0.5020 (west-curve chords moved the edge
  slightly away from it).
- Exactly **one** item in the whole census got closer to the edge:
  DLED_R pad 1, +0.0383 → +0.0346 (−0.0037, bump-arc chords; same item,
  no threshold crossed). Every other changed item moved **away** from
  the edge (largest +0.0158, an already-outside PAD_SCL track west of
  the JINT_L diagonal).
- The north pinch itself is untouched: **DLED_R pad 2 −0.000 → −0.000**
  (its governing boundary is the NE shoulder straight
  (115.967,81.158)→(106.248,83.047) and the preserved vertex
  (106.248,83.047); the bump-flank chords stay ≥ 0.42 mm from the pad).
  **DLED_L pad 2 +0.027 → +0.027** (governed by the preserved vertex
  (90.927,82.498)). The HALL_3V3 tracks under the bump (0.293/0.294)
  changed by < 0.005.

## Interface freeze

Both JINT band edge stretches were already single straight segments
and are **byte-identical in the as-saved board** (verified at nm
precision): east (122.072,112.571)→(115.967,81.158) and west
(81.721,80.709)→(75.615,112.121). No arc touched a band stretch, so
the Wing pad coincidence (≤ 0.00005 mm) and the 3.94 mm contact length
stand as verified in REPORT-interface-overlap-4.md.

## Verification (as-saved board, fresh sessions)

- Connectivity (conn2, zone-refilled): **45/45 nets, every net
  1 pad-group**.
- Census gate (`mygate2.py` vs the Step A baseline): **PASS** —
  candidate pairs 1973, overlaps 0, drill pairs 5 (0 introduced).
- Edge census: as above — no new sub-0.50 items vs the pre-change
  board.
- Full DRC (`kicad-cli`, JSON; identical procedure on standalone
  copies of each board, since totals are procedure-sensitive):

  | Board | Total | clearance | hole_clearance | copper_edge_clearance | unconnected |
  |---|---|---|---|---|---|
  | pre-change (as committed) | 836 | 501 | 92 | 121 | 0 |
  | pre-change, pcbnew save round-trip (control) | 846 | 502 | 101 | 121 | 0 |
  | **new outline (installed)** | **846** | **501** | **103** | **120** | **0** |

  The save round-trip alone shifts the totals (+10), so the control is
  the honest baseline: against it the new board is level overall.
  `copper_edge_clearance` drops by exactly the one explained item
  (the USB_DM track above). `hole_clearance` wobbles ±2 between
  identical runs of the same file (104 vs 102 items on the scratch
  board; the class is refill-nondeterministic) — the installed board's
  103 sits inside that band, and the only scratch-only pairs sit
  mid-board (78.6,120.4) and (100.1,103.1), > 10 mm from any moved
  edge. The inherited VBUS→HALL_PWR_EN **0.2243 hole items are present
  unchanged (9 mentions) in the pre-change, control and new runs**.

## Renders

- `render-main-outline-straight.png` — new outline top view (JINT pads,
  DLED pinch pair, mounting holes, north bump marked).
- `render-main-outline-old-vs-new.png` — old/new overlay, full board +
  north-bump zoom (the two outlines are indistinguishable at full-board
  scale, as the ≤ 0.046 mm deviation implies).

Scratch (segmentation, generation, censuses, DRC runs) is under
`.issue308-runtime/redesign/iface/straight/` (not committed).
