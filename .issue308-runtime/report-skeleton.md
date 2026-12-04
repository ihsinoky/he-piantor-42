# Board redesign report — ±11° layout basis (Issue #308)

Branch: `issue-308-board-redesign-11deg` (fresh worktree from origin/main
`831b13d41`; Wing directory checked out from `origin/issue-299-wwing-gndfix`).
Note: no fitting open issue existed for this redesign; number 308 is used per
the PMO brief.

## Bases used

| Board | Base | File | SHA-256 (base) |
|---|---|---|---|
| Main | D-063, origin/main | hardware/kicad/qualification/issue-292-wmain/wmain.kicad_pcb | 75db72bc…396b0d21 |
| Wing 17R | gndfix tip b2fc7ef2a | …/issue-299-wwing/17R/wwing-17r.kicad_pcb | 5e62589c… |
| Wing 17L | gndfix tip b2fc7ef2a | …/issue-299-wwing/17L/wwing-17l.kicad_pcb | a6aa72a1… |

Base states recorded before editing (DRC / census): [FILL from baseline/]

## Design basis

PO-approved 2026-12-02; geometry from the layout study
(`wing-angle-22-report.md` §R3, wingangle worktree). Symmetric ±11°
(total 22°, internal 158°, superseding D-001 geometry). Candidate A
connector placement. Outline is a free variable (PO instruction);
recorded Main positions maintained except J2/J3.

## Changes per board

### Wing 17R / 17L
- Outline replaced with the §R3 polygon (board frame). Study polygon
  reconstructed from the study's construction code (stored wa3 polygons
  were defective: 8,028 vs 7,827 mm²); verified area 7,827.3 mm².
- J_WING → west edge: R (40.80, 88.00) rot −90°; L (159.20, 88.00) rot +90°.
  Same part, same pinout/net function, back-side mounting as before.
- MUX strip → west edge: U_MUX_A/B/C R (49, 73/88/103) rot −90°;
  L (151, 73/88/103) rot +90°; C_MUX_x R (55.5, same y) rot 90°;
  L (144.5, same y).
- Mounting holes: R H1 → (44, 104) (+ its φ5 rule area follows);
  L H3 → (156, 104) (mirror swaps H1/H3); other holes unmoved.
- 15 test points re-placed inside the west strip by grid search
  (outline-eroded, clearance-checked).
- Invariant held: key matrix + TMAG5253 placement relative to keys +
  per-bank EN (D-049/D-054) untouched.
- Routing: [FILL — quadrant rebuild narrative + net order]

### Main
- Outline replaced with the §R3 polygon (DP-simplified ≈0.05 mm,
  1225 → 116 pts; area 3,057.6 → 3,057.8 mm² in the simplified loop).
- J3 → board (113.98, 86.64) rot +101°; J2 → board (83.71, 86.19)
  rot −101°. JPAD unmoved; RPU2 unmoved (clearance re-checked: [FILL]).
- SW1 populated: schematic value "TACT (bring-up)" → "TACT"; the
  DO-NOT-PLACE disposition is dropped in the regenerated BOM.
  Position (84.50, 134.50) rot 90 unchanged.
- Centre LEDs: three independently driven chains at pair centres
  x = 92/100/108, y = 83. Existing pair shifted +0.25 mm to the exact
  centre (DLED (98.25, 83), RLED (101.75, 83)) and keeps net LED_DRV
  (U1 P1.09). Added lands DLED_L (90.25, 83) / RLED_L (93.75, 83) and
  DLED_R (106.25, 83) / RLED_R (109.75, 83) (R_0603 clones).
- Routing: [FILL]

## Schematic deltas (complete list)

Sanctioned only:
1. Wing: connector relocation (J_WING), MUX strip relocation — no net
   function change. [Wing schematic untouched? FILL]
2. Main SW1: value change TACT (bring-up) → TACT (population).
3. Main centre LEDs: NEW nets LED_DRV_L (U1 pad 55 = P1.08), LED_A_L,
   LED_DRV_R (U1 pad 63 = P1.04), LED_A_R; new parts DLED_L, RLED_L,
   DLED_R, RLED_R (clones of the recorded DLED/RLED lands/values).
   ERC after: 0 violations.
No other schematic differences. [VERIFY with compare_census]

## Verification

[FILL: per-board DRC (Wing absolute; Main same-method delta vs the
707-violation / 2-unconnected baseline), pad-level census results,
net/pin equivalence vs base (compare_census output), outline/assembly
verification (verify_outline.py: clearances R 8.14 / L 7.43, channel
R 13.80 / L 11.45, spans R 20.87 / L 18.52 vs targets), trackpad
keepout census (0 pads inside r20 at board (100, 118)), .kicad_pro
integrity (hash-checked after every scripted save; never changed).]

## Not carried over / open items

- Wing 16L/16R: NOT redesigned in this pass (§R3 basis is 17-series
  only). Their outline basis is superseded by D-065; a separate pass
  must resolve them. PMO/PO decision needed.
- [FILL: any residual DRC items with reasons; manufacturing BOM/CPL
  regeneration state.]
