# REPORT — interface overlap-solder, Step 2 (Wing side)

Branch `interface-overlap-solder`. Boards: `issue-299-wwing/17R/wwing-17r.kicad_pcb`,
`issue-299-wwing/17L/wwing-17l.kicad_pcb`. Main board at tip `1e1753a39` untouched.
Renders: `render-wing17R-step2.png`, `render-wing17L-step2.png` (this step),
`render-assembly.png`, `render-joint-R.png`, `render-joint-L.png` (refreshed).

## 1. As-found audit (previous worker's uncommitted state)

Measured from the files themselves before any new work:

- **Phase A complete and sound on both Wings.** J_WING removed; JINT pad field placed
  (14 pads, F.Cu, 4.6×0.8 mm, lane nets correct with EN→WING_EN, footprint values
  OVERLAP14W / OVERLAP14WM, footprints present in `wwing.pretty/`); Edge.Cuts replaced
  by the derived 65-segment straight polygon (ring identical to the worker's
  `outline-17R.json` / `outline-17L.json`); copper zones recut to polygon inset 0.05;
  track counts unchanged vs import (R 1646, L 927), footprint count 110 = import 110.
- **Pad placement essentially exact:** worst centre error vs `targets.json` (targets
  computed from the as-saved Main JINT pads through the Stage-1 pose) =
  0.000037 mm (R) / 0.000048 mm (L).
- **`.kicad_pro` byte-identical to HEAD on both Wings** (sha256 `24bb6e0707…`).
- **Not done by the previous worker:** every lane connection (all 14 JINT pads isolated
  on both boards), edge census on the final state, renders, report.
- **Verdict: as-found state sound — completed from there, no restart.**

## 2. Placement / coincidence (final boards)

Worst JINT pad-centre deviation vs `targets.json` on the as-saved final boards:
**0.000040 mm (17R), 0.000048 mm (17L)** — same class as Stage 1 (≤0.00009 mm).
Assembly render script's own through-pose check: max err 8e-05 mm (L).

## 3. Per-lane connections

Lane order (JINT pad n, south→north): 1 GND, 2 MUX_OUT_C, 3 GND, 4 MUX_OUT_B, 5 GND,
6 MUX_OUT_A, 7 GND, 8 WING_EN, 9 MUX_A2, 10 MUX_A1, 11 GND, 12 MUX_A0, 13 GND, 14 HALL_3V3.
"Principal" = the net's main pad group (functional anchor group: MUX chip pins + test point,
or the pour group). All connections exact-verified (copper ≥0.20 mm for new lane copper,
hole ≥0.25, edge ≥0.50, rule areas avoided; zone pours treated as yielding, refilled after
each lane).

### 17R — 12 of 14 lanes connected

| pad | net | result | joined group |
|---|---|---|---|
| 1,3,5,7,11,13 | GND | via-on-pad (1 via each) | principal (79 pads) |
| 14 | HALL_3V3 | already in principal group (F pour contact) | principal (42 pads) |
| 4 | MUX_OUT_B | 1 trk F | principal |
| 6 | MUX_OUT_A | 5 trk / 1 via | principal |
| 8 | WING_EN | 9 trk / 3 via | principal (24 pads) |
| 12 | MUX_A0 | 32 trk / 7 via (long tour; strip exits are walled by the fanout) | principal |
| 2 | MUX_OUT_C | 8 trk / 1 via (two guided legs, southern F route) | principal |
| 9 | MUX_A2 | **not connected — stop-and-report §7.1** | — |
| 10 | MUX_A1 | **not connected — stop-and-report §7.1** | — |

### 17L — 14 of 14 lanes connected

| pad | net | result | joined group |
|---|---|---|---|
| 1,3,5,7,11,13 | GND | via-on-pad (1 via each) | principal (79 pads) |
| 14 | HALL_3V3 | already in principal group | principal (48 pads) |
| 4 | MUX_OUT_B | 1 trk / 1 via | principal |
| 6 | MUX_OUT_A | 1 trk / 1 via | principal |
| 8 | WING_EN | 2 trk / 1 via | principal (21 pads) |
| 12 | MUX_A0 | 1 trk / 1 via | principal |
| 9 | MUX_A2 | 6 trk / 3 via | principal (single group) |
| 10 | MUX_A1 | 2 trk / 3 via | principal (single group) |
| 2 | MUX_OUT_C | 1 trk / 1 via | principal |

## 4. Opens before / after

Two instruments, like-for-like (project caveat: KiCad DRC totals vary ±1 between runs).

| metric | 17R import → final | 17L import → final |
|---|---|---|
| conn2 pad-group opens Σ(g−1) | 23 → **22** | 23 → **18** |
| KiCad DRC `unconnected_items` | 23 → **29** | 32 → **26** |

The DRC increase on 17R is **not** pad-level disconnection (conn2 improves, and every
connected lane's pad sits in its principal group). It is zone-fill fragmentation
bookkeeping: GND +4 (2 zone-vs-zone island pairs, 1 F-fragment pair, 1 F-track pair —
the pocket around TP_W_GND_C, §7.2) and HALL_3V3 +2 (zone-vs-zone island pairs).
Fill island counts (saved `filled_polygon` blocks): 17R HALL 3→6, GND 28→32;
17L HALL 2→3, GND 24→22. This artefact class already existed on 17L import (7 zone
entries); 17R import had none, so the recut + routing refills created it there.
DRC `shorting_items`: **0 on both finals** (the phase-A state's 3 (R) / 1 (L)
pad-field shorts were eliminated by the repairs in §6). DRC clearance errors:
17R 1 new graze (§7.3); 17L 1, identical to import (pre-existing).
`copper_edge_clearance` +14 per board = the 14 JINT pads reaching the edge (by design).

## 5. Outline polygon vs arc version; edge census

Polygon (65 straight segments, both boards, area 9030.26 mm²) vs the arc-derived
natural outline (9029.91 mm²): the polygon cuts inside the arc version in ~40 sliver
regions totalling **0.294 mm² (R) / 0.296 mm² (L)**, max inward deviation
**0.0498 mm** (at tessellated offset curves); polygon adds ≈0.64 mm² elsewhere.

0.50 edge census on the as-saved finals (`edge_census.py`, NOTE-outline-natural method):
**no new sub-0.50 items** beyond NOTE's recorded residuals — 17R: via (40.46,115.72)
drill −0.156 / copper −0.006, two GND tracks grazing −0.000, one track at +0.257;
17L: via cluster (141.99,115.72) +0.077/+0.227, tracks +0.196 / −0.000, east tracks
+0.443/+0.444, via (162.45,84.55) +0.449. The 14 JINT pads per board measure −0.000
(edge-reaching mating surface, by design).

## 6. Repairs to pre-existing fanout (phase-A collisions)

The JINT field as placed overlaps pre-existing F.Cu fanout in the west strip
(present already in the phase-A state; import DRC had no such shorts because
J_WING's pins sat elsewhere). Repairs re-route the fanout at the board's native
0.10 mm clearance (the fanout's own rule; new JINT lane copper keeps the 0.20 gate):

- **17R H_B4_RAW:** F segment (37.45,87.65)→(39.85,104.75)→(41.35,106.15) crossed
  pads 4/6. Ripped and re-routed (30 trk / 4 via, worst 0.104 mm).
- **17R H_B6_RAW:** via (38.85,102.05) shorted pad 7; F segments crossed pads 3/6.
  Ripped via + 2 F segments; reconnected via a west B channel (2 trk, now a stub
  ending at (38.6,108.3)) and an east-side B/F weave (12 trk / 8 via, worst 0.100 mm)
  joining the net's eastern group at (48.55,98.05). The F goal chain
  (41.15,106.55)→… is reconnected through that group.
- **17L H_C3_RAW:** via (159.00,97.00) overlapped JINT pad 11. Via moved to
  (158.90,98.45) with B/F stubs re-joined (2 trk / 1 via, worst 0.102 mm).

## 7. Stop-and-report items

1. **17R MUX_A1 (pad 10) / MUX_A2 (pad 9) unconnected.** Flood diagnosis: no candidate
   group (any MUX chip pin or test point) is reachable from the JINT pad at the
   0.20 mm rules; reachable only with BOTH track clearance relaxed to 0.15 AND via
   clearances relaxed (0.45/0.35/0.35). Both nets were never connected in the
   original design either (J_WING.5/.6 were singletons in import; every pad of both
   nets is a singleton in import), so opens for these nets are unchanged. Connecting
   them needs a PO decision: a D-067-class relaxation for these two lanes, or a
   layout change (e.g. moving a GND via / reworking the strip fanout).
2. **17R GND/HALL pour fragmentation (DRC +6, §4).** The pocket group around
   TP_W_GND_C (F track (41.81,93.64), its two vias, the B island) lost its pour neck
   during recut/refill. Three stitch attempts (F link ×2 directions, B bridge) all
   failed at 0.20 mm — the corridor is crossed by the pre-existing MUX_OUT_B F track
   (41.05,89.65)→(41.35,105.25) and walled by EN's B track + GND vias. Pad-level
   connectivity is unaffected (conn2). Fix path if the PO wants it closed: widen a
   pour neck or place a stitch via in the pocket as a layout change.
3. **17R H_B4_RAW repair graze:** one B segment of the §6 repair measures
   0.0971 mm to C_MUX_A.2 in KiCad DRC vs the native 0.100 rule (shape-measured
   ≥0.100 during repair verification; 0.003 mm instrument difference).
4. Fabrication readiness unchanged: the Wings' other pre-existing opens (23/33
   baseline class) remain separate scope, as before Step 2.

## 8. Process note (provenance)

Mid-task, a VM reboot wiped `/tmp`, destroying the in-progress router and both
candidate boards. The router was rebuilt in-workspace
(`.issue308-runtime/redesign/iface/step2/recovery/route3.py`, `route_repair3.py`)
and all work redone from the committed import state; the reproduced measurements
(conn2 opens, lane outcomes, coincidence, census) match the pre-incident values.
`.kicad_pro` verified byte-identical to HEAD after every save (final sha256
`24bb6e0707…` on both boards).
