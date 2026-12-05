# REPORT — Overlap-solder interface redesign, Step 1 closure attempt (D-069)

Branch `interface-overlap-solder`, continuation of REPORT-interface-overlap.md
(Stage 1). Starting point: Main cleanup board `5693f67c4` lineage via the
Stage-1 final board (sha256 `14ef57f5…`), with the 5 nets left open by
Stage 1: SWDIO, SWDCLK, SYS_3V3, LED_DRV_L, LED_DRV_R.

## 1. Outcome — connectivity closed; census gate not passed

**All Main nets are single-group at pad level** on the as-saved,
zone-refilled candidate board
`wmain-step1-closure-candidate.kicad_pcb` (sha256 `c1c71f90…`).
The candidate is **not** installed over `wmain.kicad_pcb` (still the
Stage-1 final, sha `14ef57f5…`), because the exact-geometry census gate
(mygate2, referenced to the Step A baseline) does not pass: 17 sub-floor
pairs remain, in 6 clusters (§4, §5). Per the brief's stop-and-report
rule, Step 2 (Wings) was **not** started.

Measured acceptance items on the candidate:

| Item | Result |
|---|---|
| Pad-level connectivity (conn2, as-saved + refilled) | **all nets 1 group** |
| Overlap pairs (exact census) | **0** (Step A baseline had 16) |
| Drill pairs < 0.25 | **5, all within the cleanup board's known 9 — 0 introduced** |
| KiCad DRC shorting / crossing | **0 / 0** |
| KiCad DRC unconnected items | **0** |
| `.kicad_pro` sha256 | `39523b6f…` — unchanged after every save |
| Interface geometry (pad fields, pose, outline, U1 position) | frozen as Stage 1 left them |
| mygate2 vs Step A census | **FAIL** — 5 FIELD pairs + 12 outside pairs (§4/§5) |

The 0.45/0.2 reduced-drill via was never used. No floor was relaxed.

## 2. Closure table

Prescribed nets (Stage-1 opens):

| Net | Method | Result |
|---|---|---|
| SWDCLK | SE-quadrant joint re-lay (prescribed rect/priority), 17 segs / 0 vias | closed |
| SWDIO | same session, via the (79.475, 122.950) pad via (hole-copper 0.2503 ≥ 0.25) | closed |
| SYS_3V3 | same session, 23 segs / 2 vias | closed |
| LED_DRV_L | joint field re-lay with the LED nets first in priority (166 segs / 5 vias @ w0.10 in the first successful configuration; geometry retained through later sessions) | closed |
| LED_DRV_R | joint re-lay; final geometry = router route (55 segs / 1 via) with the pad-gate corner as in §4 | closed |

Collateral nets disturbed by the closure sessions and re-closed:
ADC_A, ADC_B, ADC_C, RESET_N, VBAT_GATE_M (SE six, re-laid in the
prescribed priority in a replica of the prescribed session);
BTN, MUX_EN0, MUX_EN1, PAD_EN, PAD_SDA, PAD_DR, VBUS, HALL_PWR_EN,
VBAT_SENSE (field sessions / transplants below).

Two closures were made by **geometry transplant** from the cleanup
board, verified item-by-item with the exact verifier (xcheck) before
commit:

- HALL_PWR_EN: cleanup's 8 segments + 1 via (via at (75.400, 123.850))
  restored after its conflicting incumbents (VBUS street, ADC_C via at
  (73.925, 120.075)) were ripped; ADC_C then re-routed around it.
- VBUS: cleanup's 14 missing segments restored, 3 of them shifted
  0.025 mm west at the gate (x 75.100 → 75.075) to clear HALL's via
  (resulting pair 0.057 ≥ 0.05 FIELD floor).

One boundary defect was found by KiCad DRC after the final session and
repaired: MUX_EN1's two B.Cu fragments clipped at the rip-rect edge
(y = 119.0) did not touch; a 0.169 mm B.Cu bridge segment
(75.531, 119.000)→(75.700, 119.000) joins them (DRC unconnected 1 → 0).
Deleting the fragments instead was tried first and is **wrong** — the
south-east fragment is load-bearing (MUX_EN1 split when it was removed).

## 3. How the closure was reached (summary)

1. The prescribed SE-quadrant re-lay closed SWDCLK / SWDIO / SYS_3V3
   (plus RESET_N, VBAT_GATE_M, ADC_A) exactly as REPORT-interface-overlap
   §4 prescribed, at session margin 0 with the gate as arbiter.
2. The LED nets required the joint re-lay pattern of Stage 1's west
   field: rip the fencing field, route the LEDs first, then re-lay the
   field. The {ADC_C, VBAT_SENSE, ADC_A} trio and the
   {LED_R, VBUS, HALL_PWR_EN} triangle are mutually contended — in
   sequential routing, whichever net is laid last of each set fails;
   the sets were resolved by the transplant + rip-order combinations
   recorded in §2.
3. One process error is recorded for the record: an intermediate
   hand-shift of LED_DRV_R's dive from x = 75.10 to x = 74.90 (to clear
   VBUS's vertical) put the dive through U1.54's pad
   (74.575–74.975 × 122.375–122.775). It was caught by the census gate
   (overlaps 3) and reverted to the router's x = 75.10 dive; the final
   candidate carries the router dive.

## 4. Cluster A — the U1 gate corner (5 FIELD pairs, blocking)

All 5 remaining FIELD violations sit in one 1 × 1 mm corner of the U1
fanout field, between pads U1.54 (74.775, 122.575), U1.61
(75.425, 123.225), HALL_PWR_EN's via (75.400, 123.850), VBUS's gate
vertical (x = 75.10, y 122.90–123.55) and LED_DRV_R's dive
(x = 75.10, y 122.325–122.825) + street (y = 122.90):

- VBUS diagonal (75.100, 123.100)→(75.200, 122.900) vs U1.61 pad: 0.0285
- the same diagonal vs LED_DRV_R dive / diagonal: 0.0254 ×2
- VBUS street (75.200, 122.900)→(77.050, 122.900) vs LED_DRV_R dive /
  diagonal: 0.0254 ×2

(FIELD floor 0.05; values are exact-census edge-to-edge distances.)

**Measured impossibility (F layer).** LED_DRV_R must cross from its
dive column to its west street past two fixed obstacles:
VBUS's vertical bottom point (75.100, 122.900) — a w0.1 track end;
clearance to it requires LED_R centrelines ≥ 0.1494 away
(0.05 FIELD + 2 × 0.05 half-widths, to also escape the gate's
[0.049, 0.0504) signature band) — and U1.54's north-east pad corner
(74.975, 122.775), requiring centrelines ≥ 0.1004 away. The two
exclusion discs' centres are 0.177 mm apart, less than the sum of
their radii (0.2498): the discs overlap, so **no F-layer path exists**
for LED_DRV_R past the corner while VBUS's vertical stands at
x = 75.10. VBUS's vertical cannot move: the next gap east
(x ≈ 75.75, between U1.61 and U1.62) is unreachable — any F street
west from it at y = 123.55/123.50/123.45 grazes HALL's via disc
(d ≤ 0.05, measured −0.05…0.05) or the pad row (y-band
123.025–123.425); and no legal 0.6/0.3 via site exists within reach
of the gate on any layer (disc-clearance tested against every
neighbouring pad/via; the router's exhaustive searches in 6+
configurations agree). The candidate's jog diagonal is the measured
least-bad crossing (0.0254–0.0285).

Router evidence for the triangle {LED_R, VBUS, HALL_PWR_EN}: in every
sequential session, two of the three close and the third fails
(LED_R→VBUS ✗, LED_R→HALL→VBUS ✗, HALL→VBUS→LED_R ✗,
VBUS→HALL→LED_R ✗, and the five-net variant with MUX_EN0/EN1 ripped).
The transplant pair {HALL, VBUS} + router LED_R and the pair
{LED_R, HALL} + transplant VBUS fail at the same corner.

## 5. Outside clusters B–F (12 pairs, all with measured fixes)

| # | Pair | d | Cause / candidate fix |
|---|---|---|---|
| B | SYS_3V3 pad CVCC1.1 (75.675, 118.300; pad spans x ≤ 76.075, y ≤ 118.775) vs PAD_DR stub (76.150, 119.000)→(76.150, 118.950) | 0.1406 | Re-stub PAD_DR ≥ +0.13 east; the stub's north endpoint (76.150, 119.000) is itself 0.187 from the pad corner, so the junction item north of it must move too — local re-lay, not a pure nudge |
| C | VBAT_GATE_M web vs PAD_SDA diagonal (79.295, 119.000)→(79.840, 118.020) and its via (79.840, 118.020) | 0.1191 ×2, 0.1102 | The two webs converge at (79.3, 118.5–119.0); joint local re-lay of both webs in (78.5, 117.5)–(80.5, 119.5) |
| D | VBAT_GATE_M haul y = 123.20 vs ADC_C haul y = 122.95 (x 84.5–92.1) | 0.1504 ×2 | Shift ADC_C's single-segment haul to y = 122.90 (+ two 0.05 connector stubs at its ends) → d = 0.2004, pair leaves the census |
| E | ADC_B In2 web vs ADC_A In2 staircase at (84.5–85.9, 120.8–121.5) | 0.1078–0.1523 (5 pairs) | Joint local re-lay of the two In2 staircases in (84.0, 120.5)–(86.0, 121.5) |
| F | VBUS via (88.000, 119.500) vs PAD_EN B.Cu track (84.500, 119.097)→(87.700, 119.050) | 0.1910 | Shorten the B track to end at (87.550, 119.050) and lengthen its diagonal to (87.750, 119.000) → d ≈ 0.286 |

None of B–F is applied in the candidate (they do not change the
verdict while cluster A stands); D and F are single-segment edits,
B/C/E are bounded local re-lays.

## 6. Decision items (for PMO / PO)

Step 1's connectivity work is complete and verified; fabrication-rule
closure is blocked at one measured point. Options, smallest first:

1. **Scoped exception (D-066/D-067 style):** accept the 5 FIELD pairs
   of cluster A (0.0254–0.0285, inside the U1 fanout field only) as a
   recorded exception, and apply the §5 fixes for B–F (D/F trivial;
   B/C/E local re-lays). No component moves; candidate geometry
   otherwise unchanged.
2. **Component-level change:** re-site one of the gate's owners —
   e.g. U3 (HALL power switch; its route owns the (75.400, 123.850)
   via) or RLED_R — to open a legal via/street site at the corner.
   This is a placement change (D-067 last rung; stop-and-report
   applies) and re-opens part of the field re-lay.
3. **Process change (not authorised in this run):** a smaller via
   (e.g. 0.45/0.2) for HALL_PWR_EN at the gate would shrink the
   exclusion disc; it is a fabrication-process decision.

Step 2 (Wing interface + polygon outlines) was not started: its
precondition is a passed Step 1. The Wing boards are untouched.

## 7. Files

- Candidate board: `wmain-step1-closure-candidate.kicad_pcb`
  (sha256 `c1c71f90…`) in this directory — **not** the board of
  record; `wmain.kicad_pcb` remains the Stage-1 final (`14ef57f5…`).
- Session/tooling scratch: `.issue308-runtime/redesign/iface/`
  (work-finalN9.kicad_pcb is the candidate's source; final*.log are
  the session logs; census-finalN3.json is the candidate's census
  before the MUX_EN1 bridge fix).
