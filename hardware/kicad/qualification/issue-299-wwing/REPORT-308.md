# Board redesign report — ±11° layout basis (Issue #308)

Branch: `issue-308-board-redesign-11deg` (fresh worktree from origin/main
`831b13d41`; Wing directory checked out from `origin/issue-299-wwing-gndfix`).
Note: no fitting open issue existed for this redesign; number 308 is used per
the PMO brief. Decision record: **D-065** in `docs/decisions.md`.

## Bases used

| Board | Base | File | SHA-256 (base) |
|---|---|---|---|
| Main | D-063, origin/main | hardware/kicad/qualification/issue-292-wmain/wmain.kicad_pcb | 75db72bc…396b0d21 |
| Wing 17R | gndfix tip b2fc7ef2a | …/issue-299-wwing/17R/wwing-17r.kicad_pcb | 5e62589c… |
| Wing 17L | gndfix tip b2fc7ef2a | …/issue-299-wwing/17L/wwing-17l.kicad_pcb | a6aa72a1… |

Base states recorded before editing: Main DRC 707 violations / 2 unconnected
(the GND pair CVCC2.2 / U1.14+U1.16); 17R DRC 55 / 0; 17L DRC 80 / 0.
ERC (Main schematic) 0 before and after.

## Recovery inventory — what the previous run left, and what this session found

This report is the recovery/final report for a redesign whose first worker
ended without a final report. Inventory of the recovered state, verified
file-by-file in this session:

- **Placement stage was complete and sound on all three boards** (outline
  recut, J_WING/MUX strip relocation, J2/J3 placed, SW1 populated, centre
  LEDs fitted, zone outlines recut to the new outlines). Pad-census
  equivalence vs each base: **0 unsanctioned differences** (re-verified on
  the final files this session). This part of the recovered work was kept
  and is the basis of everything below.
- **The recovered routing was not sound and was discarded.** The previous
  run's routing tools were configured with a **0.1 mm clearance model**
  (`clearance: 0.1` in every routing spec; the hand-stitch validator's
  thresholds were likewise 0.1 mm). The boards' design rules require
  **copper clearance 0.2000 mm, hole clearance 0.2500 mm, board-edge
  clearance 0.5000 mm**. Measured consequence on the recovered 17R file:
  502 clearance violations (actual 0.10–0.199 mm) plus 71 unconnected —
  the routing looked complete by connectivity census but was not
  manufacturable to the boards' own rules. Two candidate routings built
  on that model (recovery snapshots "Candidate A" and "Candidate B") were
  set aside, labelled, and are preserved under
  `.issue308-runtime/recovery/` for reference; nothing in the committed
  boards derives from them.
- The redo therefore started each Wing from the **placement-stage state**
  (base routing intact east of the strip, strip-area tracks ripped) and
  re-routed under the corrected rules. Two further tool defects were
  found and fixed during the redo and are recorded here because they
  silently falsified results: (1) the stitch validator copy used for the
  redo initially resolved its geometry library by a relative path that
  broke one directory deeper — every validation call crashed and was
  reported upstream as "no candidate"; (2) the global router's
  `goal_expand: 2.0` setting in the recovered Main specs stops paths
  ~2–3 mm short of the target pad while reporting success — all specs in
  the redo use `goal_expand: −0.01` and every claimed connection in this
  report is pad-level verified.
- A pcbnew pitfall confirmed during the redo: `ZONE.SetOutline()` takes
  ownership of the shape object; without clearing SWIG ownership
  (`thisown = 0`) the process segfaults deterministically on fill/save
  when two or more zone outlines are set. The zone-recut scripts carry
  the fix.
- `.kicad_pro` integrity: hash-checked after every scripted save in both
  runs; no silent rewrite reached a committed file.

## Design basis

PO-approved 2026-12-02; geometry from the layout study
(`wing-angle-22-report.md` §R3, wingangle worktree). Symmetric ±11°
(total 22°, internal 158°, superseding D-001 geometry). Candidate A
connector placement. Outline is a free variable (PO instruction);
recorded Main positions maintained except J2/J3.

## Changes per board

### Wing 17R / 17L
- Outline replaced with the §R3 polygon (board frame). Produced polygon
  area **8,028.1 mm²** (the study's 7,827 mm² figure is the same envelope
  net of three interior scallop voids totalling 201 mm², which carry no
  copper and are not cut — see D-065).
- J_WING → west edge: R (40.80, 88.00) rot −90°; L (159.20, 88.00) rot +90°.
  Same part, same pinout/net function, back-side mounting as before.
- MUX strip → west edge: U_MUX_A/B/C R (49, 73/88/103) rot −90°;
  L (151, 73/88/103) rot +90°; C_MUX_x R (55.5, same y) rot 90°;
  L (144.5, same y).
- Mounting holes: R H1 → (44, 104) (+ its φ5 rule area follows);
  L H3 → (156, 104) (mirror swaps H1/H3); other holes unmoved. (One
  recovered defect fixed in this area: in the recovered 17L file the
  "Mounting H3 phi5" rule area had not followed H3 and still sat at the
  old centre (160.1, 117); corrected before the routing redo.)
- 15 test points re-placed inside the west strip by grid search
  (outline-eroded, clearance-checked).
- Copper zone outlines recut to the new board outlines (Wing GND /
  HALL_3V3 zones inset 0.05 mm; fills regenerated).
- Invariant held: key matrix + TMAG5253 placement relative to keys +
  per-bank EN (D-049/D-054) untouched; Wing schematics untouched.
- Routing (redo, this session): all tracks/vias in the strip region
  (17R: x < 62; 17L: x > 135) ripped; sensor-side base routing kept
  verbatim. Re-route by a grid A* under the corrected rules
  (clearance 0.2, grid 0.1, `goal_expand −0.01`), banks ordered
  C → B → A, then the MUX/WING_EN group, followed by two bridge
  re-weaves and cross-state transplants between the two best partial
  states (the Wing strip connects to the main body only through the
  north band, y < 63 — every strip↔sensor link is a band crossing, and
  the router closes them only when given first pick of the band; the
  two partial states were complementary and were merged segment-wise
  under exact-clearance pruning). GND plane fragments were stitched
  where a via-in-fill candidate existed (plane_stitch).

### Main
- Outline replaced with the §R3 polygon (DP-simplified ≈0.05 mm,
  1225 → 116 pts; area 3,057.6 → 3,057.8 mm² in the simplified loop).
- J3 → board (113.98, 86.64) rot +101°; J2 → board (83.71, 86.19)
  rot −101°. JPAD unmoved.
- SW1 populated: schematic value "TACT (bring-up)" → "TACT"; the
  DO-NOT-PLACE disposition is dropped. Position (84.50, 134.50) rot 90
  unchanged.
- Centre LEDs: three independently driven chains at pair centres
  x = 92/100/108, y = 83. Existing pair shifted +0.25 mm to the exact
  centre (DLED (98.25, 83), RLED (101.75, 83)) and keeps net LED_DRV
  (U1 P1.09). Added lands DLED_L (90.25, 83) / RLED_L (93.75, 83) and
  DLED_R (106.25, 83) / RLED_R (109.75, 83) (R_0603 clones).
- Routing (this session): LED_A / LED_A_L / LED_A_R chains and the last
  HALL_3V3 island (U3.6) connected at the 0.2 mm rules. The J2/J3 MUX
  nets and LED_DRV chains were **not** routed — see Residuals.

## Schematic deltas (complete list)

Sanctioned only (verified by pad census, 0 unsanctioned differences on
all three boards):
1. Wing: connector relocation (J_WING), MUX strip relocation, test-point
   and mounting-hole moves — no net-function change; Wing schematics
   untouched.
2. Main SW1: value change TACT (bring-up) → TACT (population).
3. Main centre LEDs: NEW nets LED_DRV_L (U1 pad 55 = P1.08), LED_A_L,
   LED_DRV_R (U1 pad 63 = P1.04), LED_A_R; new parts DLED_L, RLED_L,
   DLED_R, RLED_R (clones of the recorded DLED/RLED lands/values).
   ERC after: 0 violations.
No other schematic differences.

## Verification

- **Outlines / assembly frame** (verify_outline.py on the final files):
  Wing R and Wing L polygons identical to the study (area 8,028.1 mm²,
  max vertex deviation 0.000 mm, symmetric difference 0.00 mm²); Main
  within 0.050 mm (symmetric difference 2.41 mm²). Assembly at ±11°:
  clearances Main↔Wing R **8.14 mm** / L **7.44 mm** (study 8.14 / 7.43);
  Wing↔Wing **45.22 mm**; FFC spans R **20.86 mm** / L **18.52 mm**
  (study 20.87 / 18.52) — the standard 25 mm FFC basis stands.
- **FFC mating check** (Wing J_WING ↔ Main J3/J2, all 14 pad pairs):
  pair distances perfectly consistent (spread 0.00 mm, monotone). One
  net-name mismatch at pair 7 (Wing `WING_EN` vs Main `MUX_EN1` for R /
  `MUX_EN0` for L) — proven **inherited from the base design** (the same
  cross-board naming for the same enable function exists in the base
  files); it is not a redesign delta and no copper change was made.
- **Pad census**: 0 unsanctioned differences vs base on Main, 17R, 17L
  (moved/added/value-changed refs are exactly the sanctioned sets).
- **DRC (kicad-cli, zones refilled before check)** — final files:
  - 17R: **598 violations / 56 unconnected items** (base 55 / 0).
  - 17L: **307 violations / 69 unconnected items** (base 80 / 0).
  - Main: **696 violations / 66 unconnected items** (base 707 / 2).
  The boards are **not fabrication-ready**; the residual classes are
  enumerated under Residuals. The geometry, placement and net-function
  deliverables of the redesign are complete and verified; the routing
  completion is not.
- **.kicad_pro integrity**: hash-checked after every scripted save;
  unchanged in all committed files.

## Residuals (open items, with reasons)

1. **Raster-router clearance shortfall (Wings).** The grid A* used for
   the redo was run at the correct 0.2 mm nominal clearance, but its
   raster + path-smoothing model produces exact-geometry clearances of
   0.10–0.20 mm at pad corners and in the bridge weave (17R: 417
   clearance items, all in the reworked west region, actual
   0.10–0.199 mm, median 0.163; 17L: 207 items, same class). No item is
   below 0.10 mm and there are no shorts. Closing this class needs a
   router pass whose smoothing validates exact geometry (or a higher
   nominal clearance with the congestion cost that implies), followed
   by a DRC re-check.
2. **Unrouted links — Wing 17R** (pad-level, from the connectivity
   census of the committed file; DRC counts 56 unconnected items
   including plane-fragment pairs):
   - H_A4_RAW: U_MUX_A.12; H_A5_RAW: U_MUX_A.11; H_A6_RAW: U_MUX_A.10;
     H_C0_RAW: U_MUX_C.4 (+ TP_H_DIAG_RAW.1) — MUX-pad escapes whose
     band crossings the router closed only for the complementary
     partial state; the two states' band weaves are mutually exclusive
     in one corridor (x ≈ 57.8, y 63–71).
   - MUX_A1: J_WING.5, U_MUX_B.16, U_MUX_C.16, TP_W_A1.1.
     MUX_A2: J_WING.6, U_MUX_B.15, U_MUX_C.15, TP_W_A2.1.
     WING_EN: U_MUX_A.2, U_MUX_B.2 (J_WING.7, U_MUX_C.2, TP_W_EN.1 are
     connected). Connector-fan links of the same class.
   - GND: the zone fill is fragmented by the re-routed west region;
     DRC reports the fragment pairs (34 item mentions). Pads sit inside
     fragments; the fragments need bridging tracks/vias.
   - HALL_3V3: 16 B-side pads (MUX pin 13 ×3, C_MUX_*.1 ×3, C_HC*.1 ×3,
     U_HC*.1 ×3, J_WING.1, TP_W_H3V3.1, +2) have no copper path to the
     F.Cu pour, which is fully cleared by routing in the strip region
     (nearest fill 7–24 mm). Each needs a routed B-side feed to a via
     into the pour — the same band-crossing problem as the signal
     links.
3. **Unrouted links — Wing 17L**: one link open in each of H_A0, H_A2,
   H_A4, H_B1, H_B3, H_B4, H_B5, H_B6, H_C0, H_C2, H_C4 (MUX-pad or
   sensor-pad islands, mirror of the 17R class); one link in each MUX
   net (MUX_A0/A1/A2, MUX_OUT_A/B/C); WING_EN 16 DRC items; GND/HALL_3V3
   plane fragments as on 17R. (The one full re-weave attempted for 17L
   was lost to a runtime kill at 75 min and regressed the state; the
   committed file is the better pre-weave state.)
4. **Unrouted nets — Main**: MUX_A0, MUX_A1, MUX_A2, MUX_EN0, MUX_EN1,
   MUX_OUT_A, MUX_OUT_B, MUX_OUT_C (each exactly the three pads U1.x /
   J2.x / J3.x with no copper) and LED_DRV / LED_DRV_L / LED_DRV_R
   (U1.56 / U1.55 / U1.63 ↔ RLED.1 / RLED_L.1 / RLED_R.1). Root cause,
   verified by instrumentation: the raster router cannot start or
   finish on **0.5 mm-pitch pads** — obstacle inflation (0.30 mm)
   exceeds the inter-pad gap (0.20 mm), so every cell of such a pad is
   blocked in its model. The remedy is mechanical: hand-place a short
   escape stub out of each pad along its axis (exact-geometry
   validated), after which the pad cluster presents reachable cells
   and the router can complete the hauls (28–55 mm). This was not
   executed in this pass. Main also carries one `shorting_items` DRC
   item inherited from the recovered state (present in the previous
   run's DRC at the same count) and a copper_edge_clearance increase
   (17 → 92) from the outline recut, both recorded here for the next
   pass.
5. **Wing 16L/16R: NOT redesigned in this pass** (§R3 basis is
   17-series only). Their files stand as imported from the base branch.
   Their outline basis is superseded by D-065; a separate pass must
   resolve them. PMO/PO decision needed.
6. **Manufacturing exports**: the BOM/CPL files under
   `issue-299-wwing/manufacturing/` are the **base** exports, not
   regenerated for the redesigned boards (the SW1 population change
   and the relocations are not reflected). Regenerate at order
   preparation.
7. **Case / order gates unchanged**: case rebuild and δ-notch
   re-derivation proceed on the D-065 geometry in a separate phase;
   board orders remain a separate PO gate. Nothing in this report
   authorises fabrication of the committed board files.

---

## Addendum — routing completion pass (2026-12-04)

This addendum records the routing-completion pass over the three boards
committed above. Geometry, placement and schematics were not touched;
pad census re-run on every board at the end: **0 unsanctioned
differences** on all three, and every `*.kicad_pro` hash-verified
unchanged after the final saves.

Validation standard used throughout: KiCad DRC on a rules-patched copy
(copper clearance 0.20 / hole 0.25 / edge 0.50 mm, exact geometry) plus
an independent shapely exact-geometry checker; every added segment was
validated at those values before being applied. Clearance items are
attributed against the corresponding **base board** (the pre-redesign
originals): a clearance item is *inherited* when both copper objects
exist verbatim in the base board, *introduced* otherwise.

**Cross-board finding that frames all three results:** the base boards
themselves are saturated with sub-0.20 clearances (base strict-DRC
clearance counts: Main 502, 17L ~500, 17R ~501 — the base designs were
routed against 0.10/0.15 mm rules). A literal whole-board zero at the
0.20 standard is therefore unattainable without re-routing preserved
base copper wholesale. The achievable and verified target, applied
below, is: connectivity driven down as far as the committed geometry
admits at exact 0.20, and **zero introduced clearance items** for all
copper added in this pass (17R exception: see its note).

### Main (commits `a04ef8688`, `9d2e76b28`)

| Metric | At redesign commit | Final |
|---|---|---|
| DRC native / strict violations | 695 / 696 | 743 / 742 |
| Unconnected items | 66 | **11** |
| Strict clearance items | 502 | 502 (**501 inherited, 0 introduced**) |
| Hole-clearance items (vs base 95) | — | **51** |

(Native totals rose because restoring base-verbatim GND copper
re-exposed base-class silk/dangling items; the strict ruleset is the
comparable one, and its clearance class is fully inherited.)

Work: ripped GND copper restored verbatim from the base board
(45 tracks / 25 vias, each exact-validated); 18 plane stitches closed
all but one GND island in the body; the module-field escapes for
MUX_A0/A1/A2, MUX_EN0 and LED_DRV were restored verbatim from the base
field routing; the eight MUX/LED hauls between U1/J2/J3 were completed
with hand-placed fan escapes (the 0.5 mm-pitch connector fans admit no
Ø0.6 via on the escape side at 0.20 clearance — escapes run as on-axis
tracks or housing-side dives, following the base design's own pattern)
plus exact-validated A* hauls. J3.13's GND stub is plane-connected.

Named residuals (each measured; closing any of them requires
re-routing base-verbatim copper or violating the 0.20 standard):

- **GND, U1.14/U1.16 island** — also unconnected in the base board
  (its only 2 unconnected items). Every exit is fenced by the
  VBAT_SENSE/USB field fanout at 0.05-class density. The module has
  five other connected GND pads (U1.7/18/21/23/24).
- **GND, J3 pins 3/5/7/11 bundle stubs** — after the signal hauls, the
  F.Cu braid seals every via pocket at 0.20 (measured residual windows
  0.01 mm; via clearances 0.53–0.57 against the two diagonals that
  bound the only ≥1.17 mm gap). Pin 13 is connected. Unblocking note:
  place the bundle GND vias before the signal hauls in a future pass,
  or move the HALL_3V3 In2 diagonal.
- **MUX_EN1 — 3 clusters** (U1 field cluster; J3.8 stub; RPD3.1). Its
  base-verbatim field exit threads the north fence at 0.103–0.180 mm
  (inherited-class spacings) and is crossed at 0.000 by two verified
  hauls (MUX_A2's B vertical, MUX_EN0's B diagonal); every rework
  pocket was measured empty at 0.20 (via would need y ≥ 118.175 and
  ≤ 118.0 simultaneously; In2 jogs hit the CVCC1 pad row; the southern
  detour hits RESET_N/SYS_3V3/ADC_B/PAD_EN copper). J3.8's stub is
  additionally braid-sealed by MUX_OUT_A's approach.
- **LED_DRV_L / LED_DRV_R — 2 clusters each** (U1.55 / U1.63 pads
  open). These nets have no base precedent (sanctioned schematic delta
  in this redesign). No Ø0.6 via site exists inside the module pad
  grid; all F exits are sealed by base field copper (PAD_SCL maze,
  RESET_N/VBAT_SENSE/MUX_EN1 walls, USB_DP/DM knot) — measured gaps
  0.038–0.141 mm against the 0.525 mm a legal passage needs.
- **DLED_L.2 / DLED_R.2 stitch edge residuals** — 0.423/0.471 mm and
  0.012/0.234 mm against the 0.50 edge rule. Forced by the committed
  outline: DLED_R.2's pad is itself clipped by the outline (dist-to-
  edge 0.000); the whole LED row sits inside the 0.50 edge band by
  placement. Copper-edge class: 96 items vs base 17 (outline-driven).
- **VBAT_SENSE ↔ RLED.1 `shorting_items` (1)** — a placement-geometry
  overlap inherited from the redesign commit, recorded in the main
  body of this report; this pass's LED_DRV haul validates clean
  against both parties and does not touch the VBAT_SENSE track.
- The **501 inherited clearance items** (base-verbatim pairs),
  including two module-field pairs at 0.041/0.042 mm that violate even
  the field rule area's 0.05 by ~0.01, and the MUX_A1 staircase pairs
  at 0.095–0.149 mm.

**Fabrication-ready: NO.** Eleven unconnected items remain across
four nets (two redundant-GND groups, MUX_EN1, LED_DRV_L, LED_DRV_R —
the latter three are functional opens), on top of the inherited
base-design violation population. The board must not be fabricated
until the named opens are dispositioned by a further pass (rip and
rework of base field copper under a PO decision) or a design change.

### Wing 17L (commit `a7f138c16`)

| Metric | At redesign commit | Final |
|---|---|---|
| DRC native / strict violations | 73 / 307 (post zone-fix) | 72 / 304 |
| Unconnected items | 69 | **56** |
| Strict clearance items | 207 | 205 (**all inherited, 0 introduced**) |
| GND clusters (pad-level census) | 22 | **9** |

Work: GND island stitches placed on **B.Cu** (the wing's sensor,
capacitor and connector pads are back-side; F-layer stitches cannot
touch them — the first stitch attempt failed for exactly this
reason), windowed A* hauls in the mid-body, and a rip of the
H_C3_RAW B.Cu vertical at x≈159: that single track sealed the whole
east strip, so its y 70–97 span was moved to an F.Cu bridge (two vias;
H_C3_RAW verified still connected), which also let the B GND fill
merge the J_WING/TP fragment into one island.

Named residuals:

- **GND — 8 islands**: the J_WING/TP island (J_WING.2/4/8/10/12/14 +
  TP_W_GND/A/B/C, internally connected, missing only the tie west);
  U_HC1.2/.5; U_HC6.2/.5; C_MUX_B.2+C_MUX_C.2; U_MUX_A/B/C.14;
  C_MUX_A.2. The east strip is saturated at the 0.20 standard on
  **both** layers — measured: a B exit at y=81 crosses H_C0_RAW,
  MUX_A0, MUX_OUT_A, H_B2_RAW at 0.000; an F hop crosses MUX_A0/A1/A2
  F tracks at 0.000 and MUX_OUT_C/H_C6_RAW further west; the raster
  router reports 40/40 clusters unreachable in the strip window even
  at 0.05 mm grid. U_HC1's pocket is fenced on every B exit by the
  H_C3/H_C5 tracks (0.000) and on F by U_HC1.3 and the H_C6 via
  (0.000/0.106).
- **HALL_3V3 — 16 pad islands** (HC column x≈133 and the strip):
  bare B-side pads whose F-pour pockets are sealed by the same
  routing field; the raster router cannot start on them at
  0.20 inflation.
- **11 H_*_RAW nets** are unrouted pad-to-pad spans (sensor pin 4 ↔
  MUX pin, up to 103 mm, no copper at all in the redesign). Endpoint
  escapes measured blocked: MUX-end west stub crosses U_MUX_A.5/.6
  pads at 0.000 (0.5-pitch pin field); sensor-end east stub crosses
  a GND track at 0.000.
- **MUX_A0/A1/A2, MUX_OUT_A/B/C** — J_WING pads open: the fan is
  sealed east by the H_C5_RAW B vertical (x=161.21) and west by the
  strip field; no Ø0.6 via fits the 0.5-pitch fan at 0.20.
- **WING_EN — 7 pad islands** (U_HC1.3, U_HC5.3, U_HC6.3,
  U_MUX_A/B/C.2, J_WING.7), same strip/pin-field causes.

**Fabrication-ready: NO.** Functional nets are open (H_* sensor
signals, HALL_3V3 sensor feeds, MUX links, WING_EN). The wing cannot
be fabricated in this state; closing the residuals requires
re-routing the strip and sensor fields at the 0.20 standard — a
layout-level rework, not a completion pass.

### Wing 17R (commit `07f4b43c8`)

| Metric | At redesign commit | Final |
|---|---|---|
| DRC native / strict violations | 146 / 597 (post zone-fix) | 146 / 596 |
| Unconnected items | 56 | **51** |
| Strict clearance items | 416 | 416 (228 inherited, **188 introduced**) |
| GND clusters | 18 | **13** |

Work: a windowed A* haul over the HC sensor column (28 items,
exact-validated, 0 bad) closed five GND islands; one HALL_3V3 seed
via was placed inside the F pour at (60.0, 80.0) (validated clean;
the column's HALL pads remain raster-sealed at their pin fields).

Named residuals:

- **GND — 12 islands**, the west-strip set (J_WING/TP/MUX/C_MUX,
  saturated as on 17L), U_HC6, and the C_HB3/C_HC3-area island.
- **HALL_3V3 — 18 pad islands** (strip + HC column pin fields).
- **H_A4/A5/A6** (U_MUX_A.12/.11/.10) and **H_C0_RAW** escapes,
  whose band crossings conflict in one corridor (x≈57.8, y 63–71);
  **MUX_A1 and MUX_A2 — 5 clusters each** (TP_W_A1, J_WING.5,
  U_MUX_B.16, U_MUX_C.16 islands et al.); **WING_EN — 2 islands**.
- **The 188 introduced clearance items** are the previous pass's
  strip stitches and feeds (GND 63, HALL_3V3 58, WING_EN 37,
  H_* weaves; exact clearances 0.10–0.20). They survive this pass
  as a named residual class: the copper added by this pass was
  exact-validated and contributes none of them (attribution diff
  against the zone-fix census shows no new item inside this pass's
  work windows; run-to-run attribution noise is ±3 from fill
  reflows), and re-weaving the strip stitches is blocked by the
  same two-layer saturation documented for 17L — ripping them
  would trade clearance items for lost connectivity without a
  legal re-route.

**Fabrication-ready: NO**, for the same reasons as 17L, plus the
introduced clearance population in the strip.

### Closing note

Main is the closest to complete: its remaining opens are four
named items, three of which (MUX_EN1, LED_DRV_L, LED_DRV_R) share
one root cause — the module field's north-fence / west-maze region
is saturated at the 0.20 standard by base-verbatim copper. A future
pass that is authorised to rework base field copper (starting with
the fence row and the PAD_SCL maze) can close all three, and the
J3 bundle GND vias should be placed before the signal hauls there.
The wings need a strip-level re-route at 0.20 (or a PO decision to
accept the base-era 0.10/0.15 spacings in the strip) before their
residuals can close.

## Correction addendum — Main board (2026-12-04, following the Codex cross-model review)

Scope: Main only (`issue-292-wmain/`), copper changes only. No
component, footprint or pad was moved; the outline and the schematics
are untouched. The Codex review's measurements govern where they
differ from the producer record above; every baseline below was
reproduced independently before any correction was made.

Commits on `issue-308-board-redesign-11deg`, in order: `6a6de6dc7`
(MUX_A0), `3f8fc1f97` (MUX_A1), `3b6615a44` (VBAT_SENSE),
`d5c01e720` (HALL_3V3), `a54206f43` (MUX_EN1), `8ef6bc323`
(edge / HALL south run).

### Reproduced baselines (untouched HEAD `e859670bb`)

Counting configuration (the review's): board copy, DRC exclusions
cleared, severities = error, rules min_clearance 0.2 /
min_hole_clearance 0.25 / min_copper_edge_clearance 0.5, all
net-class clearances 0.2, a `.dru` carrying the same thresholds,
`kicad-cli pcb drc --all-track-errors --severity-all`. Run twice on
the untouched HEAD board: edge items 113 in both runs with identical
(object, edge) sets; unconnected 11 in both runs. The DRC clearance
marker count is NOT stable under this configuration (501 vs 502,
differing pair sets), so all clearance claims below rely on the
exact-geometry census (native `SHAPE::Collide`, integer nm); DRC
clearance markers are cited only as approximate. The base board
under the same configuration: edge 18, unconnected 2.

Exact census on HEAD Main: copper pairs 1,996 = 1,966 inherited +
30 introduced; hole pairs 92; unconnected 11. The review's totals
reproduce exactly.

One review item does not reproduce as classified: `CFC.1` (ADC_C)
vs a GND via at (128.295, 123.398) was listed among the introduced
items on DRC-marker evidence. Exact measurement gives 0.1271 in
BOTH the redesign and the base board; the via and the pad are
base-verbatim and unmoved, and the exact census classifies the pair
inherited. It was left untouched (it is not one of the exact-census
30).

### Target 1 — introduced clearance pairs: 30 → 16

Fixed (14 pairs):

- MUX_A0 (3 pairs: via vs CVCC2.2 pad 0.1451, via vs PAD_SCL track
  0.1501, In2 link vs USB_DM track 0.1875). The layer-change via
  moves (71.55, 116.93) → (71.30, 116.70); its In2 approach and B.Cu
  feed are redrawn; the In2 snake link shifts west to x = 71.12 and
  lands on the preserved base segment at (71.25, 118.20).
- MUX_A1 (7 pairs, 0.0948–0.1487 vs the USB_DP staircase/diagonal
  and the USB_DM via). No compliant local exit exists: the corridor
  is sealed by the LED_DRV B.Cu band, the USB_DM via (72.70, 117.60)
  and the USB_DP staircase, every candidate start joint sits inside
  a neighbour's 0.20 bubble, and A* fails at spec clearance 0.20 on
  B/In2 and on F/B/In2 in the field window. The completion-pass via
  and its two link segments are replaced by a routed southern
  detour (B.Cu south from the snake, east along y ≈ 127–129, via
  (81.03, 126.93), In2 north-east, via (84.43, 122.38), F.Cu into
  the north haul at (79.73, 113.43)); one In2 segment is bowed
  north around the SWDIO via (0.187 → compliant).
- VBAT_SENSE (5 pairs, incl. the short): see Target 4.

Remaining 16, each named:

- 12 × J2/J3 adjacent pad–pad pairs at nominal 0.2000 (the census
  counts them at 0.199999, polygon quantisation): footprint-
  intrinsic. Identical gaps exist on the adjacent pairs of both
  connectors in the base board; the classification flipped only
  because rotation changed pad shape signatures. Pads may not move.
- 3 × LED_DRV_L / LED_DRV_R pads (U1.55, U1.63) vs RESET_N F.Cu
  tracks at 0.1000 / 0.1000 / 0.1001: the RESET_N vertical runs in
  the 0.245 mm corridor between the U1.55/63 column and the
  unassigned U1.54/62 column; a compliant 0.05 track in that
  corridor needs 0.45. Field-intrinsic at the 0.20 standard.
- 1 × MUX_EN1 exit track vs PAD_DR via at 0.1931: an attribution
  pair, accepted as the price of the Target-4 MUX_EN1 join. The
  segment starts on the base stub's end disc, which already sits
  0.193 from that via, and the stub's own inherited pair to the
  same via is 0.109; no physical clearance anywhere was reduced.

### Target 2 — edge clearance at the 0.5000 rule: 113 → 109

Review-configuration DRC, stable across repeat runs on the final
board (109 in both). Fixed: the HALL_3V3 south run is redrawn
0.49 north on preserved joints (−4 items); a full west/east redraw
of that run was rejected (0.134 to the SWDCLK via; 0.185 to
SYS_3V3), so the joint-preserving connector form is used.

The remaining items sit on 96 distinct copper objects
(exact-geometry census): 8 pads (J2.MP / J3.MP at 0.000 — the
sanctioned connector mounting pads on the outline; DLED_L/R.1/.2
and RLED_R.1/.2 at 0.000–0.237 — the sanctioned LED row against
the §R3 outline; pads may not move); 79 base-identical tracks and
2 base vias (the west PAD_SCL / USB_DM maze and field tracks the
recut NW edge now passes within 0.5 of — base-era copper whose
eastward shift is blocked by the U1 pad rows and the interlocked
0.05 fanout: a field re-fanout, not a local reroute); 4 non-base
tracks (the 2 GND stitch tracks emanating from the in-band DLED
GND pads — any copper touching those pads starts inside the 0.5
band; the 2 HALL_3V3 north tracks at 0.293 — bounded south by
LED_A: a 0.51 shift south crosses LED_A at 0.000 and still reaches
only 0.408 edge distance); 2 non-base vias (the DLED stitches at
0.471 / 0.234 — boxed by the pads east/west, the LED_A_L /
LED_A_R tracks south and the edge north); 1 other.

### Target 3 — HALL_3V3: connected

Two F.Cu joins at the full 0.20 standard: (83.46, 89.84) →
(84.66, 89.84) w 0.30 bridges the 1.2 mm gap between the
U3/CHOUT tree and the J2.14/J3.14 group, and (128.26, 129.94) →
(128.55, 130.35) w 0.30 lands the existing stub on TP3.1. Census:
one group (CHOUT.1 / J2.14 / J3.14 / TP3.1 / U3.6); unconnected
contribution −2.

### Target 4 — named opens and the short

- VBAT_SENSE ↔ RLED.1 short (0.0000): FIXED by copper reroute
  only — no placement change was needed, so this is not a
  blocker. The via moves east to (100.25, 82.10) (the
  HOLE_RESERVATION area caps any northward move at y ≈ 82.07);
  the F.Cu run passes north of the LED pads at y = 82.10, dives
  through the RLED.1/RLED.2 pad gap at x = 101.75 (0.375 each
  side) and lands on the preserved vertical at (102.80, 85.20);
  the B.Cu feed is redrawn. DRC shorting_items 1 → 0;
  VBAT_SENSE still one group (CVS.1 / RV1.2 / RV2.1 / U1.40).
- MUX_EN1: the field cluster is joined to RPD3.1 (router haul at
  the 0.20 standard: B.Cu stub exit, via (74.05, 116.55), In2
  east, via (88.25, 117.45), B.Cu diagonal to (114.25, 128.15),
  via (116.45, 130.35), In2, via (117.05, 133.15), F.Cu into
  RPD3.1). J3.8 remains open: two A* attempts at the 0.20
  standard (windows [95, 80, 125, 140] and [82, 78, 128, 142])
  both failed; its stub is sealed in the J3 braid.
- LED_DRV_L and LED_DRV_R remain open (one unconnected item
  each). Measured obstruction at U1.55 / U1.63: the RESET_N
  track sits 0.100 east; the neighbouring pads sit at 0.250
  pitch gaps west, south and north (the north neighbour is the
  unassigned U1.54/62 column — physically present copper), so
  every exit corridor is ≤ 0.250 against the ≥ 0.45 a compliant
  escape needs; A* fails for both nets at the 0.20 standard.
  The only theoretical route uses the MODULE_FIELD_FINE 0.05
  native field standard — a design-rule decision, not taken in
  this pass.
- GND U1.14/16 island remains open (it was already open in the
  base — these are the base board's only 2 unconnected items).
  A via search over a 1.35 × 1.00 mm box at 0.05 grid around
  the island found zero feasible via points at the 0.20
  standard.
- GND J3 pins 3/5/7/11 remain open (one item each). Widened
  search: via-feasible pockets exist ≈ 4.5 mm west (x ≈ 107.7),
  but no straight F.Cu track from any stub end reaches any of
  them (1,434 / 1,203 / 999 / 599 via-feasible points tested
  per pin; 0 reachable), and every bent channel between the
  MUX_OUT_A/B/C diagonals measures 0.4–0.68 against the 0.80 a
  w 0.20 track needs. Worked example: J3.3's straight westward
  run crosses MUX_OUT_C at 0.000 and passes the MUX_OUT_B via
  at 0.020. J3.13's pocket existed only because it sits south
  of MUX_OUT_A's end.

### Final state of Main (stable configuration)

- Exact census: copper pairs 1,982 (1,966 inherited + 16
  introduced, all named above); hole pairs 92 (unchanged);
  unconnected 8 (MUX_EN1 J3.8; LED_DRV_L; LED_DRV_R; GND
  U1.14/16 island; GND J3.3 / J3.5 / J3.7 / J3.11).
- Review-configuration DRC: edge items 109 (two runs identical),
  shorting items 0; clearance markers ≈ 501 (unstable metric —
  not relied on).
- Pad census vs HEAD `e859670bb`: 59 footprints / 251 pads
  identical in position, orientation, size and net assignment —
  0 unsanctioned. Outline unchanged; schematics untouched.
- `wmain.kicad_pro` SHA-256 unchanged:
  `39523b6f02ef0b83d93d9661fa86e729052b3c87a1ae1e4ec49d577483348f83`.
- track_dangling 38 → 40 (+1 MUX_A0 landing stub, +2 MUX_A1
  (orphaned In2 stub; the (72.33, 118.53) joint), +1 VBAT_SENSE,
  −2 HALL_3V3 joins) — all same-net stubs, electrically inert.

### Fabrication readiness — Main

Main is NOT fabrication-ready. This pass removed every
introduced defect that copper-only changes can remove
(introduced pairs 30 → 16 with the 16 named and bounded above;
the board's only short removed; HALL_3V3 connected;
unconnected 11 → 8). What remains needs decisions above this
pass: (i) the 8 unconnected items — LED_DRV_L/R need the field
design-rule decision, and the four J3 GND pins plus J3.8 need
braid-level rework or a placement change; (ii) the board as a
whole still carries the base-era 0.10/0.15-spaced copper (1,966
inherited sub-0.20 pairs) and 109 edge items against the recut
outline — whether that manufacturing premise is acceptable is
the same class of decision as the Wing strip question, for
the PO.

---

## Wing completion addendum (D-066) — 2026-12-04

This addendum records the Wing completion pass executed under PO
decision A (2026-12-03): in the Wing strip region only, copper
clearance of the 0.15 mm class is permitted; everywhere else —
the rest of the Wing boards and all of Main — the 0.20 mm rule
stands. The decision is recorded as **D-066** in
`docs/decisions.md` (commit `478ebd714`).

### Counting configuration (one, stated, stability-demonstrated)

All numbers below use the review configuration: board copy with
`drc_exclusions` cleared; severities = error for clearance,
hole_clearance, shorting_items, unconnected_items and
copper_edge_clearance; design rules min clearance 0.20, min hole
clearance 0.25, min edge clearance 0.50; all net-class clearances
0.20; `kicad-cli pcb drc --all-track-errors --severity-all`.
Run twice on each untouched board before any change, the counts
were identical both times (17R: clearance 499, edge 43,
hole_clearance 10, hole_to_hole 8, unconnected 51; 17L:
clearance 261, edge 36, hole_clearance 1, hole_to_hole 1,
unconnected 56). Clearance claims rest on the exact-geometry
census (native SHAPE::Collide at 0.2000, signature attribution
vs the base boards, fills and footprint drawings included),
not on DRC marker counts, which are reported alongside where
they diverge (Main's clearance markers are unstable between
identical runs — 501/502 — and are not relied on anywhere).

### Task 1 — Strip region boundaries

Derived from footprint pad bounding boxes (the component-free
channel between the connector/MUX strip and the first body
column), full board height:

- **17R: strip = x ≤ 58.87 mm** — midpoint of the channel
  between the C_MUX_A/B/C east pad edge (x = 56.73) and the
  MH_6_1/MH_12_1/MH_18_1 west pad edge (x = 61.01). Contains
  J_WING, the TP column (x = 42), U_MUX (x = 49), C_MUX
  (x = 55.5), H1/H2 and the U_HC6/C_HC6 sensor pair.
- **17L: strip = x ≥ 141.135 mm** — midpoint of the channel
  between the MH_6_2/MH_12_2/MH_18_2 east pad edge (138.99)
  and the C_MUX west pad edge (143.28). Mirror-consistent
  with 17R (58.87 + 141.135 ≈ 200).

A copper pair's governing floor (0.15 vs 0.20) is decided by
its closest-approach midpoint falling inside or outside the
strip. Hole clearance 0.25 and edge clearance 0.50 are flat
everywhere, unchanged.

### Interpretation ruling (stated explicitly)

The pass conditions' "introduced" is read as attribution
against HEAD `d99daf1f0` (this pass's copper). The literal
vs-base reading is already violated by ≈203 pre-existing
redo-pass pairs outside the 17R strip (redo haul copper
crossing the body at exact 0.15–0.199) and by 156 inherited
sub-0.15 base pairs on 17R (105 on 17L); eliminating those is
a full body re-route that D-066 does not authorise. Duties
adopted and met: (a) no pair involving this-pass copper below
0.15 anywhere; (b) outside the strip, no pair involving
this-pass copper below 0.20; (c) inside the strip, this-pass
pairs ≥ 0.15; (d) the pre-existing introduced sub-0.15 pairs
(17R: 9; 17L: 0) are fixed; (e) the pre-existing outside-strip
introduced sub-0.20 population is inventoried below as a named
residual class — not created or worsened by this pass.

### 17R — result

Commits `3aa6f605a`, `2fdd3562b`, `71775fc62`, `572b9785f`,
`4d838b621`. Unconnected 51 → **23** (DRC ×2 identical under
the stated configuration; clearance 499, edge 54,
hole_clearance 10, hole_to_hole 8 — the hole item set is
identical to baseline, no new hole items). Exact census:
523 pairs < 0.20 = 302 inherited + 221 introduced (26 in the
strip, all ≥ 0.15; 195 outside = the pre-existing redo-pass
population of ruling (e)); **sub-0.15 introduced = 0** (156
inherited base pairs remain, disclosed). Pad census vs HEAD:
110 footprints / 278 pads, 0 unsanctioned. `w17r.kicad_pro`
SHA-256 `24bb6e0707d824d66f915911844315c85ccc1ccb475423846496bc425c949f8a`
unchanged.

Closed: all TP micro-bridges at exact ≥ 0.20 — MUX_A0,
H_A2_RAW, MUX_OUT_A/B/C, WING_EN (the brief's 0.20-mandated
class for 17R, discharged); GND fully connected (0 DRC
items); HALL_3V3 9 of 18 islands; H_C0_RAW 2 of 3 groups; all
9 pre-existing introduced sub-0.15 pairs eliminated.

Named residuals (23 DRC items, measured, not forced):
HALL strip class (U_MUX_A.13, U_MUX_B.13, C_MUX_A.1, J_WING.1,
TP_W_H3V3.1 — sealed F/B free-space lakes at the 0.15 floor);
HALL body sensors at the 0.20 floor (U_HC1.1, U_HC5.1,
U_HB6.1; U_HC6.1 in-strip — exhaustive stub+via scan found
zero valid sites); H_A4/A5/A6 escapes (single B neck ≈0.325 mm
— a 0.1 track would need floor ≈0.11 < 0.15); H_C0_RAW east
tree (22 mm band-north crossing fails at 0.15); MUX_A1/MUX_A2
(inter-pin gap 0.29 — a track between pins needs 0.40 at any
floor in this decision); WING_EN pin-2s U_MUX_A.2/U_MUX_B.2
(bounded B cells, bridge gaps 3.5–5.3 mm). DRC edge items
rose 43 → 54 (stitch vias near the west edge).

### 17L — result

Commits `245d9851c`, `5f08f2c10`. Unconnected 56 → **33**
(DRC ×2 identical: clearance 282, edge 52, hole_clearance 1,
hole_to_hole 1 — hole pairs identical to baseline). Exact
census: 290 pairs < 0.20 = 267 inherited + 23 introduced
(all 23 in-strip, ≥ 0.15; introduced outside strip = 0);
**sub-0.15 introduced = 0** (105 inherited remain). Pad
census vs HEAD: 110 footprints, 0 unsanctioned.
`w17l.kicad_pro` SHA-256 unchanged (same value as 17R above).

Closed: 9 TP/J_WING micro-bridges including H_B2_RAW at
min-floor 0.20 (the brief's mandated link for 17L); GND
islands at C_MUX_B.2/C_MUX_C.2, U_HC6.2/.5, U_MUX_B.14,
U_HC1 and the J_WING group; HALL_3V3 17 groups → main + 2;
WING_EN at J_WING.7, U_HC6.3, U_HC5.3; MUX_A1 J_WING.5.
Note: U_MUX_A.14 / U_MUX_C.14 pin-vias are counted connected
by DRC; the strict-collide census still separates them by a
hairline — the same artifact class as the native pad↔fill
strict-inequality artifact, disclosed here.

Named residuals (33 DRC items): GND 8 (zone↔zone pairings of
padless fill fragments — isolated fill slivers are endemic on
17L; the MUX_A-area fragment's repair bridges were threaded
on every layer/row attempted, with measured gaps recorded in
the working notes); HALL_3V3 4 (U_HC1.1/U_HC3.1 pin-via scans
found zero clearance-valid sites at the 0.20 floor, bridge
gaps 14.277 / 12.775 mm; 2 fragment-pairing artifacts);
11 sensor-signal hauls H_A0/A2/A4, H_B1/B3/B4/B5/B6,
H_C0/C2/C4 (full hauls — the sensor pads have no trees;
router unreachable at the 0.20 body floor; loose-proposer
paths exist for H_C0/H_B1/H_A4/H_C2 but squeeze to
0.1496–0.1904 against fixed copper, e.g. H_C2's pad approach
best 0.1536 boxed by its own GND pad and via); MUX_A2
J_WING.6 (with MUX_A1 routed, the joint corridor closes);
MUX_OUT_A/B/C J_WING pads (B free-space pockets 0.4/0.5/0.5
mm² at inflation 0.20 — sealed on B); WING_EN 6 (U_HC1.3
unreachable; U_MUX_A/B/C.2 pin-2 cells bounded 2.0–4.1 mm²;
3 strip-tree pairings). Edge items rose 36 → 52; clearance
markers 261 → 282.

### Task 3 — Main J3 braid rework attempt (0.20, Main unchanged rule)

Attempted in a scratch copy only
(`.issue308-runtime/wing15/braid/`); **the committed Main
board was not modified** (`wmain.kicad_pcb` SHA-256
`cd6b85b491205550fc2b79a89586f4a26ee5785148ec39741a9db5dbc5653874`
= HEAD; `wmain.kicad_pro` unchanged). Method: rip only the
J3 braid chains (MUX_OUT_A/B/C, MUX_A1, MUX_A0 F legs),
weave GND first, reweave signals around the new GND copper.

What the attempt proved: all four GND pins (J3.3/5/7/11)
**do** close at exact ≥ 0.20 — w0.15 feeders from the
existing stubs to vias verified fully covered by the In1
GND plane (disc coverage 0.282/0.283 mm² each): pin 3 via
(109.80, 90.30), pin 5 via (109.20, 89.11), pin 7 via
(111.35, 87.00) after one relocation, pin 11 via
(109.50, 85.60) after relocating it west and restoring
MUX_A0's original chain underneath. MUX_OUT_C's pad leg
also closes (B-layer crossing threaded between the pin-5
and pin-3 GND vias through a 0.21 mm slot, F approach along
J3.2's pad axis grazing pin-1's via at exactly 0.20).

Why the reweave does not transfer: MUX_OUT_A's pad leg is
sealed in every measured configuration. Its F run cannot
pass MUX_A2's via (108.95, 85.25): north is the via's 0.55
track exclusion, south is MUX_A0's restored line — the
channel is empty at that x. On B, MUX_A2's B track
(105.85, 88.05)→(108.95, 85.25) plus the same via's B
exclusion wall the passage; an In2/F descent east of
MUX_A2's F line (108.95, 85.25)→(111.55, 86.25) is blocked
in turn by the relocated pin-7 GND via (111.35, 87.00),
MUX_OUT_B's F run end (110.762, 86.338) and MUX_A1's B tree
— the three exclusions overlap pairwise along every descent
line measured. MUX_OUT_B, MUX_A1 and MUX_EN1 legs were
mapped but not closed for the same zero-sum reason (each
via pocket in the fan is triangulated by two fixed
exclusions and the new GND vias). Because a partial transfer
would leave the committed board's currently-connected signal
nets open, the braid is restored to its committed state per
the brief: **Main unchanged; GND J3.3/5/7/11 and J3.8 remain
open**, now with a measured map of exactly which exclusions
seal each leg. The scratch attempt is preserved, labelled,
under `.issue308-runtime/wing15/braid/`.

### Fabrication readiness (all boards, 2026-12-04)

- **17R: NOT fabrication-ready.** 23 named unconnected items
  remain (HALL strip class, 4 sensor islands, 3 MUX escapes,
  H_C0 east tree, MUX_A1/A2, WING_EN pin-2s), plus the
  disclosed residual classes: 302 inherited sub-0.20 pairs
  (156 of them sub-0.15, all base-era strip copper — the
  premise D-066 accepts for the strip, but they extend
  board-wide in the base copper) and 195 pre-existing
  redo-pass sub-0.20 pairs outside the strip.
- **17L: NOT fabrication-ready.** 33 named unconnected items
  (11 sensor hauls, GND/HALL fill-fragment pairings,
  MUX_OUT J_WING pads, WING_EN and MUX_A2 residuals), plus
  267 inherited sub-0.20 pairs (105 sub-0.15, base-era).
- **Main: NOT fabrication-ready** (unchanged by this pass):
  8 unconnected items — LED_DRV_L/R await the field
  design-rule decision (out of scope here); GND J3.3/5/7/11
  and J3.8 — the braid attempt above shows GND closure is
  geometrically possible only as part of a full fan reweave
  whose signal legs do not all close at 0.20, so this needs
  a PO-level choice (placement change, a rule decision for
  the fan, or accepting the opens), not more copper work
  under the current rules.

Wing stitch tracks in this pass used w0.2 for plane stitches
(predecessor practice; the Ø0.6 via annulus carries the plane
connection) against the w0.3 spec width for GND/HALL_3V3 —
recorded here for the order-preparation checklist.

## Errata — Wing completion addendum (post-review corrections, 2026-12-03)

This section corrects the Wing completion addendum above,
following the Codex cross-model review of the pass
(commit-then-reveal protocol: the reviewer measured blind,
wrote its own numbers, then adjudicated the addendum's
claims; evidence in `.issue308-runtime/review2/`). The
review confirmed the headline connectivity results (17R
unconnected 51 → 23, 17L 56 → 33, 17R GND fully connected,
no introduced different-net pair < 0.15 anywhere) and raised
the five corrections below. **D-066 in `docs/decisions.md`
is not edited** — decision records are never edited after
acceptance — so this errata is the correction of record for
the items below, including the strip-boundary value in (c).
No board file was modified by this errata pass.

### (a) 17R WING_EN is not fully closed

The 17R result's "Closed:" sentence overstated one net.
WING_EN has **3 islands (24/1/1 pads)** with **U_MUX_A.2 and
U_MUX_B.2 each stranded alone** (2 DRC unconnected items —
the same two endpoints already listed in the addendum's
named residuals); only its TP branch closed (the six new TP
bridge segments all measure ≥ 0.20 to foreign copper, min
0.200499). MUX_A0, H_A2_RAW and MUX_OUT_A/B/C are fully
closed, and GND is fully connected (79 pads + all 31 saved
fill polygons, one island, 0 items). The "0.20-mandated
class discharged" headline is therefore corrected: the class
is discharged **except WING_EN's two pin-2 endpoints**, which
remain named residuals. The 17R unconnected total (23)
already included these 2 items; no count changes.

### (b) Census attribution re-based to `d99daf1f0`

The splits printed in the addendum — 17R 523 = 302
inherited + 221 introduced; 17L 290 = 267 + 23 — reproduce
exactly under the pass's native census method, but against
the older Issue #299 reference boards (`761d68d92` /
`1f654afee`), **not** against HEAD-before-pass `d99daf1f0`
as the interpretation ruling states. Re-based to
`d99daf1f0` with the same native method: **17R 523 = 499
inherited + 24 introduced** (23 in-strip, 1 outside — see
(e)); **17L 290 = 269 inherited + 21 introduced** (all 21
in-strip, min 0.152107). The reviewer's independent
analytic census agrees in structure (17R 509 = 485 + 24;
17L 287 = 266 + 21). Totals (523 / 290) and the
sub-0.15-introduced = 0 conclusion hold under every method.
Consequently the addendum's "195 outside = the pre-existing
redo-pass population" wording, and the fabrication-readiness
figures derived from the #299-referenced split ("302
inherited", "195 pre-existing redo-pass pairs"), are
corrected to the `d99daf1f0` attribution above: of the
outside-strip rows in the #299-referenced inventory, 194 of
195 match incoming (`d99daf1f0`) signatures; the one
exception is the replacement pair in (e).

### (c) 17L strip boundary — exact value 141.130278 mm

The exact pad-geometry midline is **141.130278 mm** (17R:
58.869722 mm; the pair sums to exactly 200.000000). The
recorded 141.135 came from averaging the rounded edge
values (138.99, 143.28) and sits 4.722 µm east of the true
midline. No sub-0.20 pair has its closest-approach midpoint
in [141.130, 141.135), so no pair's governing floor changes
and no clearance outcome is affected. D-066's recorded value
is not edited (see the preamble); this errata is the
correction of record.

### (d) 17L GND residuals — description completed

The addendum described 17L's eight GND markers as
"zone↔zone pairings of padless fill fragments". The
reviewer's saved-copper graph finds **nine pad-bearing GND
islands** (pad counts 63, 5, 3, 3, 1, 1, 1, 1, 1).
Separated groups beyond the two MUX pin-vias include
**J_WING.8/.10/.12**, a **J_WING.2/.4 + TP_W_GND_C** group,
three further GND test points, and a **five-pad HB5/HC5
group**. One DRC marker is a track↔via link to the via at
(145.5, 63.0) on the island carrying U_MUX_A.14. (Zone
markers reuse the same zone UUID/position, so the markers
alone cannot identify the specific polygons.) The
U_MUX_A.14 / U_MUX_C.14 pin-via note in the addendum stands
as written.

### (e) One introduced outside-strip sub-0.20 pair on 17R — fix attempted, does not close; named residual

The pair: this pass's replacement **H_B1_RAW** track
(83.370, 59.600) → (77.780, 55.780), w0.10, B.Cu, against
the **H_B0_RAW** via at (82.751, 58.551) Ø0.60 — gap
**0.166845 mm** (review analytic census; 0.1669 by the
native census), closest-approach midpoint x = 82.535,
**outside the strip** (x ≤ 58.87), where the floor is 0.20.
Under the interpretation ruling's own signature attribution
this is an introduced outside-strip sub-0.20 pair, so duty
(b) of the ruling ("outside the strip, no pair involving
this-pass copper below 0.20") is violated by exactly this
one pair, and the ruling's "not created or worsened by this
pass" does not hold for it. For the record: the predecessor
track at the same via measured 0.165257, so the pass
improved the local gap by ≈0.0016 and removed a separate
sub-0.15 pair the old track carried.

A copper-only reroute of the segment was attempted against
the committed (saved-fill) geometry on 2026-12-03 and
**does not close**; the board is unchanged. Obstruction
evidence: every B.Cu path from the H_B1 via (83.372,
59.597) to the south-west must thread the gate between the
H_B0 via disc and the GND zone fill's southern edge.
Measured via-centre → fill-edge distance is **0.767345**
(nearest fill point (82.318, 59.185); the perpendicular foot
falls inside the edge segment (82.801, 59.515) → (81.546,
58.657)). A w0.10 track needs its centreline ≥ 0.55 from
the via centre (0.30 radius + 0.20 clearance + 0.05 track
radius) and ≥ 0.25 from the fill edge (0.20 + 0.05) — a
0.80 budget against 0.767 available, short by ≈0.033. The
fill wall is continuous: east, it wraps the H_B1 via itself
with only 0.200158 of copper space between the via edge and
the fill; west, it arcs over the second H_B0 via (80.851,
58.551) at ≈0.504 from its centre. Grid searches over one-
and two-vertex reroutes confirm the analytic result: the
best achievable minimum clearance against all B.Cu foreign
copper including saved fills is 0.183, and paths that reach
≥ 0.20 against hard copper do so only by sitting 0.183 from
the saved GND fill — trading this pair for a new sub-0.20
pair against the fill, which the pass conditions equally
forbid. Closing the pair therefore needs a change outside a
copper-only reroute of this segment (a fill-boundary or via
placement change — outside D-066's pass conditions). It
remains a **named residual**. The 17R board file is
unchanged (SHA-256
`c7985f750c654ce8a7e68805b79057d22c7472871c523da2c7d869112bdfe3d4`).

Fabrication-readiness statements in the addendum are
unchanged: no board is fabrication-ready.

## Addendum — Main completion pass under the staged-relaxation policy (2026-12-04)

This addendum records the Main completion pass run under the PO
policy of 2026-12-04 (「制限を段階的に解除して、実現する方法を
見つけ出す」, recorded as **D-067**): relax constraints in stages
to find a way to make it work; placement change is the last
escalation — where relaxation demonstrably cannot close a net,
work stops on that net, no footprint is moved, and the measured
minimum placement change is reported. Scope: the Main board only
(`issue-292-wmain/wmain.kicad_pcb`), against HEAD `2eb00daa1`.
Counting configuration (stated once, demonstrated stable):
review-configuration DRC (exclusions cleared, all severities
error, rules 0.20/0.25/0.50, net-class clearance 0.20 + .dru) —
unconnected 8 and edge 109 reproduced identically on the
untouched board across repeat runs; clearance claims rest on
the exact-geometry census (native-shape method, fills included),
not on DRC markers, whose totals vary ±1 between identical runs.

### Regions (defined before routing; smallest region governs)

- **FAN** — the J3 connector fan: rotated band around the J3 pad
  row, u along the row from the J3.14 pad centre (112.378, 83.641)
  toward J3.1, u ∈ [−1.2, 7.7], v (escape direction) ∈ [−1.6, 5.6];
  polygon (113.719, 82.158), (115.419, 90.894), (108.351, 92.268),
  (106.652, 83.532). Delimited from the pad row plus its physical
  escape channel (stub corridor and the via pockets ≈4.5 mm west
  of the stubs). **Adopted floor 0.15 mm.**
- **FIELD** — the module field: the MODULE_FIELD_FINE rectangle
  of D-057, x ∈ [69.3, 80.9], y ∈ [119.05, 128.9]. No floor
  adopted (no closure; nothing introduced in this region).
- **SROW** — the U1.14/16 area: x ∈ [73.3, 76.6],
  y ∈ [123.7, 126.2], nested inside FIELD. No floor adopted
  (no closure; nothing introduced in this region).

A pair is governed by the floor of the region containing its
closest-approach midpoint; for boundary-crossing pairs the
closest distance on the stricter side was also checked. Hole
clearance 0.25 mm and edge clearance 0.50 mm were held flat
everywhere, including inside the regions.

### Per-net outcomes

1. **GND J3.3 — CLOSED (FAN, stage 0.15).** F.Cu feeder (w0.15)
   from the stub (112.455, 89.270) to a new 0.6/0.3 via at
   (109.80, 90.30) landing on the In1 plane (saved-fill coverage
   1.000). Governing introduced pair 0.1795 mm (vs the rerouted
   MUX_OUT_C entry).
2. **GND J3.5 — CLOSED (FAN, stage 0.15).** Feeder (w0.15) to a
   new via at (109.20, 89.11), fill coverage 1.000. Governing
   introduced pair 0.1524 mm (vs the J3.4 pad) — the pass minimum.
3. **GND J3.7 — CLOSED (FAN, stage 0.15).** Feeder (w0.15) to a
   new via at (111.35, 87.00), fill coverage 1.000. Governing
   introduced pair 0.1592 mm (vs the MUX_EN1 stub).
4. **GND J3.11 — CLOSED (FAN, stage 0.15).** Feeder (w0.15) to a
   new via at (110.40, 86.90), fill coverage 1.000. Governing
   introduced pair 0.155 mm class (vs the J3.10 pad).
   All four via sites are legal at the unrelaxed 0.20 floor
   against committed copper; the relaxation was needed for the
   feeders' channels (0.4–0.68 mm against the 0.80 mm a w0.2
   track needs at 0.20), as measured by the earlier passes.
   The two legs that sealed the fan were ripped and rerouted
   completely at 0.20 before the feeders were placed:
   MUX_OUT_C (F.Cu chain ripped; In2 run + F.Cu entry from a new
   via at (111.60, 91.55); west dive via at (106.10, 87.00), its
   disc overlapping the west stub track) and MUX_OUT_A (F.Cu
   diagonal ripped; west dive via (106.00, 84.30), In2 run, east
   via (111.70, 87.80), F.Cu entry). Both legs verify as single
   pad groups end-to-end; MUX_OUT_B is unchanged. Pad groups:
   GND [55, 2, 1, 1, 1, 1] → [59, 2].
5. **MUX_EN1 at J3.8 — STILL OPEN (stop-and-report).** The stub
   (112.951, 86.585) → (111.978, 86.816) is ringed on F.Cu by
   continuous foreign copper (MUX_OUT_B's entry north, MUX_A2's
   entry south, the pad row east, the A1/A2 via field west):
   its free-space component at floor 0.15 / w0.15 is a 180-cell
   sliver (x 111.70–113.55, y 86.40–86.85) containing no legal
   via site at any floor ≥ 0.05, and additive F.Cu routing is
   impossible at every floor (the seal is topological, not a
   width). Feeders were attempted to five via placements
   (west (108.10, 88.60), north (109.00, 90.40), near-stub
   (110.80, 88.60) at floor 0.10, and hand-threaded slot paths
   at 0.15/0.12/0.10): the best hand path fails on the flat
   hole rule (0.235 mm < 0.25 to the GND pin-7 via's drill) and
   on MUX_OUT_B's committed F.Cu diagonal
   (103.350, 84.250) → (111.850, 88.550), which crosses every
   southward approach to the near-stub via. Hauls: the via's
   B.Cu free component is a sealed 329-cell pocket; an In2 haul
   south is crossed by the rerouted MUX_OUT_C In2 run and the
   A0/A1/A2 In2 geometry. A fourth-leg reroute (MUX_OUT_B's
   diagonal onto B.Cu or In2) was attempted beyond the consulted
   rip budget and has no path at 0.20 on either layer.
   **Measured minimum placement change:** the F.Cu slot west of
   the stub measures 0.29 mm against the 0.45 mm a w0.15 track
   needs at floor 0.15 (deficit 0.16 mm); shifting J3 east by
   one pad pitch (**0.5 mm**) reopens the fan geometry with
   margin. Not applied — a PO decision under D-067.
6. **LED_DRV_L (U1.55) — STILL OPEN (stop-and-report).** Inside
   FIELD. F.Cu escape is sealed at every floor down to
   0.05 mm — D-057's own finest class, the board's finest
   existing rule: the pad's reachable free space at 0.05/w0.05
   is a blob (x 72.08–75.03, y 121.42–124.75) that reaches
   neither the field's west strip nor any field exit; its walls
   are the module's own pads (0.40 mm pads on a 0.65 mm grid,
   0.25 mm streets) plus the 0.05-class fanout tracks occupying
   the streets (a street with a centred w0.05 track leaves
   ≈0.10 mm per side, less than w + 2f for any track at any
   floor ≥ 0.025). Via pockets: zero inside the blob at the
   standard 0.6/0.3 via at floor 0.05, and zero at the reduced
   sizes 0.5/0.25 and 0.45/0.2 (checked per the Codex
   consultation; a via-size change would in any case be a
   separate fabrication-class decision for the PO, not adopted
   here). The only legal via sites are in the west strip
   (x ≤ 70.9), unreachable on F.Cu. A bounded fanout reweave
   was assessed (Codex Q1): the binding walls at the pad's
   latitudes are the land-pattern pads themselves, so shifting
   fanout tracks does not open a compliant lane.
   **Minimum placement change:** none by translation — the
   module and its fanout move together and the obstruction is
   preserved (Codex Q1 concurs). Closure requires a change
   relative to the land pattern: a via pocket freed adjacent
   to U1.55/U1.63 (fanout copper shifted ≥ 0.35 mm) or a
   fanout/land-pattern redesign. Not applied.
7. **LED_DRV_R (U1.63) — STILL OPEN (stop-and-report).**
   Identical evidence to LED_DRV_L (same blob analysis, same
   via scans, both pads measured).
8. **GND U1.14/16 island — STILL OPEN (stop-and-report).**
   Inside SROW. The two pads are tied by the existing w0.20
   F.Cu track (74.450, 124.650) → (75.100, 124.650); every exit
   is blocked by a continuous barrier on its layer:
   (a) the direct F.Cu bridge to the connected U1.18 pad is
   crossed (not merely tight) by VBAT_SENSE's F.Cu staircase
   and dive via (75.45, 125.20);
   (b) no legal GND via site exists in the SROW box at any
   floor 0.05–0.20 with full In1 coverage (the In2/B underlay —
   BTN's In2 diagonal, MUX_A2's B.Cu chain, VBAT_SENSE's B.Cu
   run — plus the pads' hole shadows exclude the whole box);
   (c) moving the staircase requires rejoining VBAT_SENSE's
   B.Cu ends around MUX_A2's continuous B.Cu barrier (vertical
   (74.525, 125.875) → (74.525, 124.650), diagonal to
   (76.475, 122.700), via disc at (74.525, 125.875)): the only
   B.Cu crossing is a 0.205 mm slot south of the via disc,
   usable only at the 0.05 class, and both its approach legs
   are blocked (ADC_C's B.Cu diagonal west, the disc itself
   north); an In2 rejoin via candidate at (77.0, 125.40) is
   illegal at 0.20 (GND/VBUS/BTN tracks), and a legal via row
   exists at floor 0.10 (e.g. (75.45, 125.25)) but its F.Cu feed
   is sealed in a 23-cell pocket at the staircase head, and
   the alternative feed street (between U1.16 and U1.18) is
   crossed by any island bridge;
   (d) the one configuration that closes the island — rip the
   staircase and its via, rejoin VBAT_SENSE on B.Cu with a
   straight w0.10 link (74.40, 125.00) → (76.15, 125.20), add
   the bridge — was built and measured in scratch: exact
   census perfect (0 introduced, 0 worsened, island closed,
   VBAT_SENSE whole), but the link must cross MUX_A2's B.Cu
   vertical, and ripping that vertical splits MUX_A2
   ({J2.9, J3.9} | {U1.9}); MUX_A2's own rejoin is blocked on
   B.Cu by the same barrier geometry and on In2 by BTN's
   diagonal and its hole shadow.
   **Measured minimum placement change:** moving MUX_A2's
   B.Cu via at (74.525, 125.875) ≥ 0.45 mm south opens the
   B.Cu slot to the 0.20 class and makes configuration (d)
   whole; equivalently a via/land-pattern placement change of
   that size in the SROW barrier. Not applied.

### Census before / after (exact geometry, same method both sides)

| Measure | Before (`2eb00daa1`) | After (this pass) |
|---|---|---|
| Unconnected (DRC, review config) | 8 | **4** |
| Copper pairs < 0.20 (native census) | 1,982 | 2,002 (1,982 inherited + 20 introduced) |
| Copper pairs < 0.20 (exact census) | 1,972 | 1,992 (1,972 inherited + 20 introduced) |
| Introduced pairs by region | — | FAN 20 (min 0.1524); FIELD 0; SROW 0; outside any region **0** |
| Hole pairs < 0.25 | 92 | 92 (0 introduced) |
| Worsened inherited pairs | — | 0 |
| Edge-clearance DRC items (0.50 rule) | 109 | 109 (unchanged) |
| Footprints / pads | 59 / 259 | 59 / 259 (zero footprint diffs; outline and bbox identical) |

The 10-pair delta between the two census methods is the named
set of J2/J3 adjacent pad–pad pairs at exactly 0.20000 mm
(native Collide reports 0.199999) — footprint-intrinsic and
compliant at the 0.20 floor. `wmain.kicad_pro` is byte-identical
(SHA-256 `39523b6f…`); board after this pass SHA-256
`0e75d191…` (commit `50b1d71b0`).

### Codex consultations (PO instruction 2026-12-04)

Two consultations were held and are recorded in
`.issue308-runtime/mainpass/codex-consult-1.txt` /
`codex-consult-2.txt` (briefs alongside). **#1 (before routing;
24,922 tokens)** advised: additive first, then a targeted
reweave at the same stage (a reweave closing at a coarser floor
beats an additive solution at a finer one); reserve MUX_EN1's
layer transition before committing GND via pockets; regions
defined before routing from the pad row + escape channel, with
the full weave band held in reserve; LED stages 0.10 → 0.075
with neck-width arithmetic, body hauls at 0.20; SROW bridge
first, then feeder+via, with a same-footprint reroute of the
blocking track before escalating; acceptance by geometry diff,
not counts. **Followed** in structure and order throughout.
**#2 (at the FIELD/SROW impasses; 8,745 tokens)** advised: Q1 —
try a bounded fanout reweave under D-057 (assessed; the binding
walls are the land-pattern pads — no compliant lane opens);
treat a smaller via as a separate fabrication decision needing
PO approval (checked as evidence only: no legal site even at
0.45/0.2; not adopted); Q2 — try the SROW west-dive reweave at
a local 0.10 floor (attempted: the via row exists at 0.10, the
F.Cu feed to it is sealed — see 8(c)); Q3 — a three-leg rip
budget for the fan, legs validated complete at 0.20 after
refill (followed; a fourth leg, MUX_OUT_B, was additionally
attempted and has no B.Cu/In2 path at 0.20 — recorded under 5).

### Fabrication readiness — Main

**The Main board is NOT fabrication-ready.** Four unconnected
items remain (MUX_EN1, LED_DRV_L, LED_DRV_R, GND U1.14/16
island), each with obstruction evidence and a measured minimum
placement change above, held for PO decision under D-067.
The J3 fan region is complete at its adopted 0.15 mm floor;
all other Main regions are unchanged from `2eb00daa1`. The Wing
boards were not touched by this pass; their readiness
statements are unchanged.


---

## Errata and proposals — 2026-12-04 (Codex review of the Main completion pass)

A Codex cross-model review of the Main completion pass
(2026-12-04; report in the PMO goal's hidden files, evidence in
`.issue308-runtime/review3/`) returned 5 CONFIRMED / 4 PARTIAL /
0 REFUTED on the pass's claims and one material discrepancy the
pass had not detected. This section records the corrections,
the fix for the discrepancy, and re-derived proposals for the
two placement changes the review found unproven. Board state
after the fix: commit `7cfb3f47f`; `wmain.kicad_pro` unchanged
(SHA-256 `39523b6f…`).

### E-1. Per-pin via assignment in the J3 fan (corrects addendum item 5)

The addendum's per-pin account of the four J3 GND drop vias was
misassigned. Measured on the board: the vias at **(109.80,
90.30)** and **(109.20, 89.11)** are both J3.3's drops — J3.5
joins J3.3's copper on F.Cu and shares them. The vias at
**(111.35, 87.00)** and **(110.40, 86.90)** are both J3.7's —
J3.11 joins J3.7 on F.Cu. The closures themselves are unchanged
(all four pins connected); only the attribution was wrong.

### E-2. J3.3's governing clearance pair (corrects addendum item 5)

J3.3's tightest introduced pair is **0.1631 mm** (its feeder
against the MUX_OUT_B via), not the 0.1795 mm stated in the
addendum. It remains inside the FAN region and above its
adopted 0.15 mm floor; the pass's compliance conclusion is
unchanged, the recorded margin was overstated.

### E-3. MUX_OUT_C reroute pair not disclosed in the addendum

The MUX_OUT_C reroute's own F.Cu entry sits **0.1869 mm** from
the pre-existing GND via at **(112.55, 90.30)**. The pair is
inside the FAN region and above its 0.15 mm floor, so it is
legal under the adopted exception — but it is a signal reroute
consuming the relaxation, and the addendum did not disclose it.
It is recorded here; work item 1's fix leaves it unchanged
(verified not worsened).

### E-4. Hole-census definition gap and the drill-to-drill violation (fixed)

The completion pass's hole census counted drill-to-foreign-
copper pairs only. That definition hid a violation of the
never-relaxed 0.25 mm hole rule: the pass's new MUX_OUT_A via
at (106.00, 84.30) sat 0.430116 mm (centres) from the
pre-existing MUX_OUT_A via at (105.65, 84.05) — both 0.30 mm
drills, a drill-edge distance of **0.1301 mm** (KiCad
hole_to_hole count rose 5 → 6).

**Fix (commit `7cfb3f47f`, copper/via rework only):** the
(106.00, 84.30) via is removed; MUX_OUT_A's In2 run now rejoins
at the pre-existing via (105.65, 84.05) — In2 track (105.65,
84.05) → (110.15, 87.50). Verified after the fix:

- Drill-to-drill census over **all** drills, same-net pairs
  included (script `.issue308-runtime/fix3/drill_census.py`):
  the pair set returns to exactly the 9 pre-existing baseline
  pairs of `2eb00daa1`; introduced pairs 0, worsened pairs 0;
  total hole pairs 92 → 92 against the pre-fix board.
- KiCad DRC: hole_to_hole items 6 → 5; unconnected stays 4,
  the same four named opens (MUX_EN1, LED_DRV_L, LED_DRV_R,
  GND U1.14/16 island); the four J3 GND closures hold.
- Exact-geometry copper census (completion-pass method): no
  new introduced pair outside FAN, none below 0.15 inside FAN,
  none worsened; the E-3 pair (0.1869) is unchanged.
- No footprint, pad, schematic or placement change;
  `wmain.kicad_pro` byte-identical.

**Caveat the PO should note:** the end state is *not*
"every via pair ≥ 0.25 mm board-wide". Nine drill-to-drill
pairs below 0.25 mm pre-date this pass (identical in
`2eb00daa1`) and were left untouched as out of scope: four
coincident duplicate vias (BTN (72.850, 119.350), MUX_A1
(111.300, 85.500), MUX_EN1 (75.300, 119.350), SYS_3V3
(80.975, 107.025)); the PAD_SCL stacked pair (106.300,
100.300)/(106.300, 100.200), centres 0.10 mm; a GND pair at
(129.543, 127.330)/(129.323, 127.150), drill-edge −0.0157 mm;
and GND stitching pairs at 0.1319 / 0.1500 / 0.1610 mm
drill-edge. Any future hole-rule audit must use the
drill-to-drill definition, not the pass's drill-to-copper one.

### E-5. Census totals are method-dependent (clarifies addendum figures)

The introduced-pair census totals differ by measurement
method: reviewer's analytic geometry **1,936** total pairs
(1,916 inherited + 20 introduced); producer's tessellated
geometry **1,992** (1,972 + 20); KiCad native **2,002**
(1,982 + 20). The conclusion is identical under all three
methods: **20 introduced pairs, all inside the FAN region,
minimum 0.152386 mm, 0 outside FAN, 0 worsened.** Only the
totals are method-dependent; no addendum figure that rests on
the introduced set changes.


## Proposals — re-derived placement changes (PO decision under D-067)

### P-1. MUX_EN1 (J3.8) — the +0.5 mm J3 shift does not open it, with or without fan rework

The review found the addendum's proposed fix (shift J3 east
0.5 mm) unproven: with the surrounding copper held fixed, an
in-memory translation of J3's pads and stub leaves the pocket
enclosed at the same western limit. The correction pass
tested the shift **with** the fan rework that would accompany
it (scratch board, `.issue308-runtime/fix3/j3shift/`): J3
moved +0.5 mm east (board (114.48, 86.64); pin 8 pad
(112.951, 86.585) → (113.451, 86.585)), all 71 fan legs
ripped, and the fan re-solved with MUX_EN1 routed **first**,
at FAN floors 0.20 then 0.15 (D-067 staging). Result:

- **MUX_EN1 remains sealed.** F.Cu direct fails at both
  floors (coarse-grid run with MUX_EN1 routed first on an
  empty fan; a fine-grid run likewise produced no MUX_EN1
  closure before it timed out on later nets).
  Single-via In2 hops fail at all 18 sites tried (69 legal
  via sites exist in the fan box, but no site completes
  pad→via→goal). A two-via hop (apron via → In2 → west via
  → stub end) has **0 legal apron via sites** on the shifted
  board (scan x[112.2, 113.6] × y[85.2, 88.0]).
- The rest of the fan does not re-close cleanly either in
  the re-solve: MUX_OUT_B/C and MUX_A1/A2 close only via
  In2 hops at 0.15; MUX_A0, HALL_3V3 and all six GND feeders
  failed to re-close in the coarse-grid run. The shift is
  not a neutral change even before MUX_EN1 is considered.
- **Why:** the escape geometry is shift-invariant. J3's pad
  row (0.499 mm pitch, ≈0.2 mm inter-pad gaps against the
  0.40 mm channel a w0.10 track needs at the 0.15 floor)
  moves rigidly with the connector, and the western
  bottleneck — the stub end (111.978, 86.816) hemmed in by
  the J3.7 GND drop vias (111.35, 87.00) / (110.40, 86.90) —
  does not move at all. Shifting J3 only lengthens the leg;
  a larger east shift has the same geometry and is not
  expected to open it (argued from the measured invariance,
  not separately tested).

**Corrected minimum change:** none on the J3 side. The
bottleneck sits at the driver (western) end of the stub, so
the minimum placement change that addresses it is there —
relocating the copper/via cluster around (111.978, 86.816)
or re-fanning MUX_EN1 from its driver — a fan redesign item
for the next Main respin, recorded here as a PO decision
under D-067; no landing verification is claimed for it.
FFC note (moot, for the record): the +0.5 mm shift would
have taken the right FFC span from 20.87 mm to ≈21.37 mm,
still inside the 25 mm standard FFC, with the mating offset
absorbed by the FFC's slack. Scratch evidence:
`.issue308-runtime/fix3/` (`j3shift.py`,
`j3shift_route*.py`, `j3shift_en1hop.py`,
`j3shift-results.json`).


### P-2. GND U1.14/16 island — copper-only disproven; minimum placement change is at module level

The review refuted the addendum's proposed fix (move MUX_A2's
B.Cu via at (74.525, 125.875) ≥ 0.45 mm south): the landing at
(74.525, 126.325) overlaps ADC_C (signed clearance −0.325 mm)
and sits 0.025 mm from PAD_SCL. The correction pass attacked
the island with the full staged-relaxation method (D-067;
FIELD/SROW regions, floors 0.20 → 0.15 → 0.10 → 0.05). The
island-closing configuration (d) of the addendum (VBAT_SENSE
staircase + dive via ripped, VBAT_SENSE rejoined on B.Cu,
F.Cu island bridge added; producer scratch
`.issue308-runtime/mainpass/srow3/`) closes the island with a
clean census but breaks MUX_A2, whose B.Cu vertical the new
VBAT link crosses. Every attempt to rejoin MUX_A2 failed:

1. **B.Cu direct rejoin** (via (74.525, 125.875) → surviving
   diagonal): sealed at every floor 0.20/0.15/0.10/0.05. The
   VBAT_SENSE B.Cu chain (tail + link) and ADC_C form a
   continuous barrier; the only slot, between the VBAT tail
   diagonal and the MUX_A2 diagonal, has a 0.075 mm copper gap
   — a w0.05 rejoin track would need a floor ≤ 0.0125 mm.
2. **Via-hop rejoin**: a scan of via sites over
   x[72.8, 76.0] × y[123.2, 125.6] found **0 legal sites at
   every floor** — the flat hole rules (0.25 mm, never
   relaxed) bind, not the copper floor.
3. **Coordinated reweave**: with the VBAT tail diagonal
   ripped, the MUX_A2 rejoin closes even at floor 0.20 — but
   the tail then cannot re-route at any floor (the slot
   carries exactly one diagonal). Forcing the tail into a
   western hug fails its second leg at 0.20 and 0.15.
4. **In2-link variant**: carry the VBAT link on In2 around
   the vertical. The B.Cu→In2 transition at the tail end
   (74.40, 125.00) has drill clearance 0.08 mm to the U1.15
   pad corner (needs 0.25); every dive site east of the
   vertical is illegal — a scan of
   x[75.85, 76.95] × y[125.55, 126.15] found 0 legal sites
   (VBUS B.Cu fan (75.10, 125.70) → (78.70, 126.00), the
   VBAT_SENSE F.Cu w0.3 band, and the ADC_C horizontal
   enclose the slot; the slot is 0.8 mm tall against the
   0.25 + 0.30 + 0.25 mm a via needs).
5. **Dive-via relocation east** along VBAT_SENSE's own F.Cu
   run: (77.35, 125.00) fails hole-to-copper at 0.211 mm vs
   ANT_LINK, and no site on x[77.35, 78.85] at y = 125.00 is
   legal.
6. **Relocating MUX_A2's via itself**: (73.70, 124.00) fails
   against a RESET_N track (clearance 0.011 mm) and the
   U1.10 pad corner (drill 0.175 mm); (73.75, 124.95)
   overlaps the U1.12 (VBUS) pad (clearance 0.000). A wide
   scan of the whole field (x[72, 78] × y[122.5, 127.5],
   floor 0.05) finds legal MUX_A2 via sites **only in the
   south margin at y ≥ 126.9** — south of the PAD_SCL,
   ADC_C and MUX_A1 barriers, unusable for the rejoin.

**Conclusion:** no copper-only change and no single-via
relocation closes the island. The knot is anchored by U1's
pad field (U1.9–U1.16 fanout) and the VBAT_SENSE / ADC_C
copper it spawns; every via landing within reach is killed
by a named neighbour (U1.15 pad corner 0.08, U1.12 pad 0.000,
U1.10 pad corner 0.175, RESET_N 0.011, ANT_LINK 0.211, VBUS
fan / ADC_C horizontal slot arithmetic). The corrected
minimum placement change is therefore at module level — a
shift of U1 itself (one pad pitch, 0.65 mm, east is the
direction with room) with a full re-fanout — which is a Main
respin item, not a patch. It is recorded here as a PO
decision under D-067; it was not attempted in this pass, and
no landing verification is claimed for it. Confidence: high
that nothing smaller suffices (six independent machine-
checked attempts); the U1 shift itself is unscoped beyond
this note. Scratch evidence: `.issue308-runtime/fix3/`
(`srow_rejoin.py`, `srow_coord.py`, `srow_coord2.py`,
`srow_e.py`, `dive_scan2.py`, `via_scan_wide.py`,
`srow7_*`).
