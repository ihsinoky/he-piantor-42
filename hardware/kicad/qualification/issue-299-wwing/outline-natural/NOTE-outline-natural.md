# Wing outline — natural (grid-derived) outline, outline-stage note

Scope: OUTLINE ONLY. The Edge.Cuts of `17R/wwing-17r.kicad_pcb` and
`17L/wwing-17l.kicad_pcb` were replaced with a natural keyboard outline derived
from the key grid, replacing the D-065 per-key minimal envelope (union of discs
at each key, which read as scalloped lobes). No routing was changed: every
footprint, track and via is byte-identical in position (verified below); the
only other edit is the two copper zones, whose outlines were recut to the new
outline inset 0.05 and refilled (the §R3 precedent). J_WING position/rotation
and all mounting-hole positions are unchanged (§R3 / D-065 invariants).

## Derivation rules (17R; 17L is its mirror)

1. Key cell: a 17.0 x 17.0 mm square centred on each key centre (the TMAG5253
   position = switch mounting-hole pair midpoint; pitch verified 17.0 mm).
   The 3 thumb keys' cells are rotated by the key rotation (-5 / +10 / +25 deg).
2. Core = union of the 21 key cells, plus each mounting hole's phi-5 rule disc
   (r2.5). Only H3's disc protrudes beyond the cell field; H1/H2/H4 discs fall
   inside the band/strip below.
3. Field = key cells offset outward by a uniform margin M = 2.0 mm, unioned
   with the rule discs offset by 0.6 mm (a disc already contains its hole with
   1.4 mm to spare; 0.6 gives the disc itself a 0.6 mm margin — this is the
   binding value at H2 and H3). Offset joins are bevel: convex corners are
   chamfered, concave corners stay sharp. The field is clipped at the north to
   y >= 48.4 so it cannot cross the settled north edge line (the northernmost
   key cell would otherwise reach y = 46.5).
4. Outline = field UNION north band rectangle (x 36.8..160.54, y 48.4..63.0)
   UNION west strip rectangle (x 36.8..58.34, y 48.4..110.0). The band and the
   strip keep their existing straight edges unchanged, so the J_WING / MUX
   corridor is untouched.
5. Interior voids enclosed by the offset field are filled — the outline is the
   exterior boundary only. (One void of 9.64 mm2 in the field/thumb saddle;
   the old board is solid there and tracks run through it.)
6. Minimum-channel closing: morphological close with r = 0.5 mm (dilate 0.5,
   erode 0.5), so no exterior channel is narrower than 1.0 mm (milling-bit
   scale). This sealed two ~0.3 mm pinches (thumb-cluster waist; SW bite
   mouth) and a 0.5 mm slit along the band's south edge east of x ~128.4,
   where the band rectangle and the east columns' cell offset did not meet.
7. The ±11 deg field edges need no special handling in board frame: the
   outline follows the (axis-aligned) key grid and the rotated thumb cells;
   the ±11 deg enters only through the assembly placement, as before.

Symmetry: 17L was derived as the exact mirror of 17R about board x = 100
(symmetric-difference area 0.000 mm2). The pair's placements were verified
mirror-exact before deriving (footprint position sets mirror-equal; the old
outlines were also mirror-exact).

## Areas

| | old | new | delta |
|---|---|---|---|
| 17R outline | 8,028.09 mm2 | 9,029.91 mm2 | +1,001.82 (+12.5 %) |
| 17L outline | 8,028.09 mm2 | 9,029.91 mm2 | +1,001.82 (+12.5 %) |

Added area 1,007.93 mm2 per board (scallop voids, the strip/field sliver and
most of the SW bite filled). Removed area 6.10 mm2 per board, in 2 regions,
both measured copper-free (intersection with all existing copper 0.0000 mm2):
the crescent north of H3 between the field's south step and the new boundary
(6.04 mm2, board x 94.4..98.7 / y 101.5..104.4 on 17R) and a hairline at the
band's east edge (0.06 mm2). Edge.Cuts segment count 128 -> 397 (arc
tessellation of the offset/closing curves).

## Edge-rule census (0.50 mm), exact geometry, on the AS-SAVED boards

Method: same exact-geometry census as REPORT-308 (every pad, drilled hole,
track and via measured against the outline; negative = outside). Items below
0.50 mm: 17R 40 -> 5, 17L 32 -> 7. All mounting-hole rule discs are inside
(margins: 17R H1 3.500 / H2 0.600 / H3 0.600 / H4 0.900; 17L mirrored;
hole-edge margins >= 2.000 everywhere). Every J_WING pad is >= 2.00 mm from
the new edge.

### Remaining items — 17R (5)

Pre-existing (4, all in the SW-bite GND stitch cluster; the via sat 3.31 mm
outside the OLD outline, in the bite the old envelope left open):

- GND via at (40.46, 115.72): copper -0.006 (6 um outside), drill -0.156
  (was -3.313 / -3.463 vs old). Still marginally uncontained — the one place
  where even the natural outline does not fully contain an existing
  placement. Containing it would need a local bulge not derivable from the
  grid; reported, not forced.
- GND tracks (40.46, 115.72)->(39.97, 122.72) and (47.533, 124.471)->
  (40.46, 115.72): -0.000 grazing (unchanged vs old).

Newly below 0.50 (1):

- GND track (96.951, 98.951)->(88.151, 106.951), B.Cu, in the field/thumb
  web: +0.257 (was 2.503 vs old). The track is fully on-board; only the
  0.50 edge margin is not met. It runs along the A6 cell's offset boundary.

### Remaining items — 17L (7, all pre-existing, none new)

- GND via cluster at (141.99, 115.72) (mirror of the 17R bite): via +0.075,
  drill +0.225, track ->(143.74, 123.22) +0.196 — all improved from
  -1.274 / -1.424 / -0.000 vs old; track (152.014, 124.26)->(141.99, 115.72)
  grazing at -0.000 (unchanged).
- East strip edge (unchanged vs old): tracks (162.706, 51.451)->
  (161.606, 91.851) +0.444 and (162.506, 50.651)->(162.706, 51.451) +0.444,
  via (162.45, 84.55) +0.450 (were 0.443 / 0.443 / 0.449).

## Routing-completion impact (17R 23 / 17L 33 opens remain, untouched)

- No corridor narrows: the north band and west strip are identical regions
  of the old and new outlines; the field interior only grows (+1,007.9 mm2).
- The removed 6.10 mm2 contains no copper and crosses no existing track.
- The field/thumb web is solid board in the new outline (the saddle void of
  the raw offset is filled). Sub-0.50 items fell from 40 to 5 on 17R and
  from 32 to 7 on 17L; the resolved ones are almost all web/scallop-edge
  items of the old lobed boundary.
- Nothing in the new outline makes completing the open nets harder; the
  added area is all routing-usable (subject to the case re-derivation).

## Zones

Copper zones recut to the new outline inset 0.05 and refilled (rule-area
zones untouched). Stored fill areas (KiCad `SHAPE_POLY_SET.Area`):
17R HALL_3V3 4,427.3 -> 6,465.8 mm2, GND 4,551.7 -> 6,565.3 mm2;
17L HALL_3V3 6,761.5 -> 8,083.5 mm2, GND 6,258.3 -> 7,306.2 mm2.
All fills lie inside the new outline by construction (zone outline = outline
inset 0.05).

## Verification (as-saved)

- KiCad reads each saved board's Edge.Cuts as a single closed outline of
  9,029.9 mm2; saved loop == design ring (symmetric difference 0.0000).
- Footprint sets identical before/after (110/110, positions + rotations);
  track/via counts identical (17R 1,646; 17L 927). Only the two .kicad_pcb
  files differ from the branch tip; .kicad_pro untouched.
- Census above was re-run against the saved files and reproduces the design
  census exactly.

## Files

- `render-outline-natural-keys.png` — both new outlines with key cells,
  key centres, mounting holes (hole + phi-5 rule disc) and J_WING, in
  assembly orientation (same frame as the case render: Wing R rotated
  -11 deg about its J_WING, Wing L +11 deg).
- `render-outline-old-vs-new.png` — old (dashed) vs new (solid) overlay,
  added area green, removed area orange.
