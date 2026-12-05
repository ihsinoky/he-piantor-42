# Main outline as a true polygon — REPORT

PO review 2026-12-06 (P1): in the case top render the Main outline still
read as curves. The previous pass (REPORT-main-outline-straight.md) had
replaced the design arcs with fine chords (sagitta ≤ 0.045 mm), i.e. it
preserved the curved SHAPE. This pass redesigns the shape itself as a
genuine straight-line polygon. Branch `interface-overlap-solder`; board
`hardware/kicad/qualification/issue-292-wmain/wmain.kicad_pcb`.
Pre-change sha256 `fc5c793af0b6…` → post-change `b3721d1e41eb…`.
`.kicad_pro` sha256 `39523b6f…` identical before/after.

## Step 0 — diagnosis

**What the render drew.** The case build's `inputs.json` `main_outline`
(102 pts) was extracted from this board at `interface-overlap-solder`
tip `29803a898` (the fine-chord state) — the render faithfully drew the
current board; the board itself was the problem.

**Character of the pre-change outline (101 segments).** 63 of the 101
segments were short chords (1.1–1.8 mm each) inside the 11 fitted design
arcs; only 5 segments in the whole loop were ≥ 8 mm; median segment
length 1.45 mm. Per region:

| Region | Arc | Span | Chord segs | Seg length |
|---|---|---|---|---|
| north bump | R 4.300 | −118.7° | 8 | 1.11 mm |
| bump E flank | R 8.968 | +23.6° | 3 | 1.23 mm |
| NW descent | R 11.158 | +22.9° | 3 | 1.49 mm |
| NE shoulder curve | R 8.992 | +42.4° | 4 | 1.66 mm |
| east edge, upper | R 9.167 | +40.6° | 4 | 1.62 mm |
| SE corner | R 4.299 | −109.4° | 7 | 1.17 mm |
| south scallop E | R 9.000 | +82.4° | 10 | 1.25–2.17 mm |
| south scallop W | R 9.101 | +51.3° | 7 | 1.16–1.63 mm |
| SW corner | R 4.300 | −145.7° | 8 | 1.21 mm |
| SW edge | R 8.991 | +35.7° | 5 | 1.40 mm |
| west curve (below JINT_L) | R 9.120 | +44.4° | 4 | 1.76 mm |

Two further gentle chains of original straight segments (south-east
edge, 6 segs; east-mid edge, 4 segs; turns 6–10° per vertex) also read
as shallow curves and were faceted in this pass.

## Step 1 — the polygon

Every arc run was replaced by long straight facets between the SAME
junction vertices; all non-arc segments (including both JINT band edges
and the small step features) are preserved byte-identical. Facet count
per region (before → after):

| Region | Before | After | Treatment |
|---|---|---|---|
| north bump | 8 | **3** | circumscribed facets (see below) |
| bump E flank | 3 | **1** | single straight |
| NW descent | 3 | **1** | single straight |
| NE shoulder curve | 4 | **1** | single straight |
| east edge, upper | 4 | **1** | single straight |
| east-mid gentle chain | 4 | **1** | single straight |
| SE corner | 7 | **2** | one on-arc chamfer vertex |
| south-east gentle chain | 6 | **1** | single straight |
| south scallop E | 10 | **1** | single straight (scallop filled) |
| south scallop W | 7 | **1** | single straight (scallop filled) |
| SW corner | 8 | **2** | one on-arc chamfer vertex |
| SW edge | 5 | **1** | single straight |
| west curve | 4 | **2** | one on-arc vertex (≈ existing mid vertex) |

**Total: 101 → 46 segments.** No chorded curves remain: the longest
facet runs are 32.0 mm (the two JINT bands), 14.9 / 14.3 / 14.2 mm
(south edge), 9.9 / 9.4 mm (shoulders).

**North bump treatment.** The bump wraps H1 (Ø2.2 hole at the arc
centre) with LED_A / HALL_3V3 tracks running 0.29–0.95 mm inside the
arc. Inscribed facets fail: k=1 touches 11 items, k=2 creates 6 new
sub-0.50 items, k=3 still cuts the crown HALL_3V3 track by 0.23 mm.
The bump therefore uses 3 **circumscribed** facets (edges tangent to
the design circle, vertices outside it): no copper item in the bump
area loses more than 0.118 mm of edge distance, and the outline grows
outward by at most 0.30 mm at the two facet vertices — under the
trackpad island, Z-separated from it (case pass verifies 0
interference).

**Deviation vs the fine-chord outline** (dense sampling): max inward
(material removed) **0.829 mm** at the SW corner chamfer; max outward
(material added) **3.435 mm** at the east south scallop (the filled
scallop); outline area 3057.892 → **3114.065 mm²** (+56.17, almost all
of it the two filled south scallops).

## Copper impact (0.50 edge census, NOTE-outline-natural method)

Full census on the as-saved board vs the pre-change board (watch band
0.65 mm), cross-checked with an all-items in-process census:

- Sub-0.50 items: **176 → 175; zero new items; zero sign flips; zero
  items touched.**
- One item **resolved**: USB_DM track (72.300,114.800)→(72.250,114.850),
  which leaves the sub-0.50 set (west-curve facet moved the edge away).
- The north pinch is untouched: **DLED_R pad 2 −0.000 → −0.000**,
  **DLED_L pad 2 +0.027 → +0.027** (both governed by the preserved
  shoulder straights/vertices). DLED_R pad 1 improves +0.0346 → +0.1262.
- Largest decreases anywhere: H2 hole/pad −0.797 (3.157 → 2.360, SW
  corner chamfer) and H3 hole/pad −0.440 (3.160 → 2.720, SE corner
  chamfer) — both mounting holes keep > 2.3 mm of edge material.
  Every other changed item moves by ≤ 0.118 mm or improves.

## Interface freeze

Both JINT band edge stretches are **byte-identical single segments** in
the as-saved board — east (122.072,112.571)→(115.967,81.158), west
(81.721,80.709)→(75.615,112.121) — verified in the new vertex list, so
the Wing pad coincidence (≤ 0.00005 mm) and 3.94 mm contact length of
REPORT-interface-overlap-4.md stand.

## Verification (as-saved board, fresh sessions)

- Connectivity (conn2, zone-refilled): **45/45 nets, every net
  1 pad-group**.
- Census gate (`mygate2.py` vs the Step A baseline): **PASS** —
  candidate pairs 1973, overlaps 0, drill pairs 5 (0 introduced).
- Edge census: as above.
- Full DRC (kicad-cli, same procedure as the straightening pass):
  total **847** vs 846 for the previous board's save round-trip
  control; `copper_edge_clearance` 121 vs 120 — the +1 sits in the
  west-curve USB_DM/PAD_SCL cluster, where DRC's per-item values
  reshuffled upward toward 0.50 (the exact census shows that cluster
  improved or held, with one USB_DM track leaving the sub-0.50 set);
  `hole_clearance` 102, inside the ±2 refill-wobble band demonstrated
  in the previous pass; unconnected **0**; the inherited
  VBUS→HALL_PWR_EN 0.2243 hole items are unchanged.

## Renders

- `render-main-outline-polygon.png` — the new 46-segment polygon
  (JINT pads, DLED pinch pair, mounting holes marked).
- `render-main-outline-polygon-overlay.png` — fine-chord outline vs
  the polygon.

Scratch (evaluation, censuses, DRC) is under
`.issue308-runtime/redesign/iface/polygon/` (not committed). No stretch
required a stop-and-report: every faceted stretch held the copper
constraints.
