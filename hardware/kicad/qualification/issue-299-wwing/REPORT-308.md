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
