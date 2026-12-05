# REPORT — Main↔Wing overlap-solder interface redesign (D-069), Stage 1

Branch `interface-overlap-solder` (from `main-redesign-d068` @ 790e6f15d).
Main starts from the cleanup state (commit 5693f67c4, board sha256 779458c2…0902c6:
zero defects, 7 named opens). Wing boards 17L/17R imported unchanged from
`wing-outline-natural` @ 8326c3a4d (Step A, commit 231ce6096).

## 0. Outcome against the pass conditions

**Stage 1 (Main): PARTIAL — stop-and-report on full closure.**
The interface itself is implemented and verified: J2/J3 removed, both pad fields
placed and fully terminated, every interface net single-group at pad level, the
banked gate PASS against the re-derived Step A baseline, drill pairs not
increased, `.kicad_pro` sha256 unchanged (39523b6f02ef…). Four of the seven
cleanup opens are closed (MUX_EN1, MUX_EN0, BTN, ADC_B) and GND is closed
board-wide (61 pads, one group). Five nets remain open — SWDIO, SWDCLK,
SYS_3V3, LED_DRV_L, LED_DRV_R — each with measured blockers (§4). Two of the
five (SWDCLK, SYS_3V3) were closed in the cleanup state and were disturbed by
the SE-quadrant re-lay during this pass; they could not be re-closed against
the re-laid incumbents. This is recorded plainly in the closure table (§3).

**Stage 2 (Wings): NOT STARTED.** Per the staging rule, Stage 2 does not
proceed while Stage 1 is in a stop-and-report state. The Wing boards on this
branch are byte-identical to the imported natural-outline state (opens 17R 23 /
17L 33 per `NOTE-outline-natural.md`, untouched by this pass). The
Wing-focused final-outline renders required for Stage 2 are therefore
outstanding; renders of the Wings' current (imported) state are included for
the record (`render-wing17R-current.png`, `render-wing17L-current.png`).

## 1. Interface design as built (design v2, geometrically verified)

- **Pose:** Main-over (Main B.Cu faces Wing F.Cu). Wing pose = FFC-axis shift
  (gap + 4.0 mm lap) **plus an 8.5 mm slide north along the edge direction**,
  mirrored both sides (design.json v2: shift_r = (−18.781, −3.616),
  shift_l = (+16.474, −4.096) in assembly coords, on top of the anchor
  transform Wing R rot −11°, anchor board (40.80, 88.00) → asm (34.092, 11.098);
  Main asm = board + (−100, −70)).
- **Pad fields:** 14 pads per side, **0.8 × 4.6 mm, pitch 1.27**, edge-reaching,
  row centre u = 9.25 mm from each Main edge run's north end (NE run from board
  (115.97, 81.16), NW run from (81.72, 80.71)). Every pad's covered (contact)
  length is **3.94 mm on both sides**. Pad coincidence Main↔Wing verified
  ≤ 0.00009 mm on both sides (re-verified at render time, §6).
- **Lane order** (k=0 south → k=13 north; pad number = k+1):
  GND, MUX_OUT_C, GND, MUX_OUT_B, GND, MUX_OUT_A, GND, EN, MUX_A2, MUX_A1,
  GND, MUX_A0, GND, HALL_3V3 — identical to the J2/J3 pin order (EN = MUX_EN1
  on J3/R, MUX_EN0 on J2/L; Wing side names it WING_EN, pins reversed 15−n).
- **Footprints:** `OVERLAP14` (JINT_R at board (117.733, 90.241), file angle
  −79) and `OVERLAP14M` (JINT_L at (79.957, 89.791), file angle −101), both
  B.Cu, in `wmain.pretty/`. (Format note: pad `(at x y rot)` stores absolute
  orientation — JINT pads carry explicit rotation 281 (R) / 259 (L); pad shape
  bboxes verified 4.668 × 1.662 mm, not just centres.)
- **GND at the joint:** the In1 plane does not connect B.Cu pads; each JINT
  GND pad is stitched by a short B.Cu track (~2.05 mm inward) to a 0.6/0.3 via
  into In1. All five GND pads per side are in the single board-wide GND group.

## 2. Deviations from the brief's literal recipes (measured grounds)

- **Main outline UNCHANGED; the R1 shoulder retreat was not made.** The
  study's full-lobe retreat was never pad-accurate: the lobe contains the
  whole HALL_3V3 SE passive field (R) and U1+CVCC pads (L) — components on
  Main F.Cu, i.e. on the far side of the joint, hence harmless in the stack.
- **U1 (ISP1807) NOT moved; the L1 relocation was not made.** The 8.5 mm
  slide — a degree of freedom the study itself left open — moves the joint
  band clear of the module: at slide 8.5, all Wing drilled pads are outside
  Main, U_HC6∩Main = 0 on both sides, Wing↔Wing distance 9.98 mm. **Antenna
  verification:** U1's placement and its antenna keep-out are exactly as in
  the cleanup state (no component moved, keep-out unmodified), so the
  keep-out verification of the base design carries over unchanged; the
  D-068 (c) east-landing question does not arise because the module did not
  move. The L1 premise is closed as unnecessary at this geometry.
- **One residual protrusion:** Wing-L MH_21_2 hole centre lands inside Main
  at board (72.31, 114.92), nearest pad 2.45 mm away. Handled by a B.Cu
  keepout rule-area zone `MH21_L_CLEARANCE` (disc r 1.60 at that centre;
  nearest copper ≥ 1.35 from centre) instead of an outline notch (a notch
  would have cut CVCC2's north pad). No notch was needed on R (MH_21_1 is
  0.15 mm outside Main).

## 3. Closure table (pad-level, as-saved zone-refilled board)

Final Main board sha256 14ef57f5ec4a… (this branch). Gate: **PASS**
(overlaps 0; outside pairs ⊆ Step A baseline by exact item signature;
drill pairs 7, none introduced — cleanup baseline 9, Step A baseline 7).

| Net | Cleanup state | Final state |
|---|---|---|
| MUX_EN1 | open (named) | **closed** {JINT_R.8, RPD3.1, U1.19} |
| MUX_EN0 | open (named) | **closed** {JINT_L.8, RPD2.1, U1.17} via stepping-stone via (76.4, 125.4) |
| BTN | open (named) | **closed** (west-field joint re-lay) |
| ADC_B | open (named) | **closed** (west-field joint re-lay) |
| GND | closed | **closed** — 61 pads, 1 group (cluster of 8 U1 pads re-closed via restored cleanup vias (78.25, 125.05) + (80.5, 125.25) and the restored north chain) |
| All 14 interface lanes ×2 sides | at J2/J3 | **closed** — terminated at JINT_L/JINT_R, single-group |
| VBAT_GATE_M | closed | **closed** (restored to cleanup geometry by transplant) |
| SWDIO | open (named) | **open** — {JSWD.2} vs {U1.28} (§4.1) |
| SWDCLK | closed | **open** — {JSWD.4} vs {U1.30} (§4.2) — disturbed by this pass's SE re-lay |
| SYS_3V3 | closed | **open** — main 15 pads vs {U1.26} (§4.3) — disturbed by this pass's SE re-lay |
| LED_DRV_L | open (named) | **open** — {U1.55} vs {RLED_L.1} (§4.4) |
| LED_DRV_R | open (named) | **open** — {U1.63} vs {RLED_R.1} (§4.4) |

Board-wide census on the final file: exactly these 5 nets have 2 pad-groups;
every other net is single-group.

Several joins were accepted at the banked session margin 0.0 where the
measured values meet the board floors themselves (copper 0.2003 ≥ 0.20,
hole/drill 0.2503–0.2504 ≥ 0.25, FIELD 0.0502 ≥ 0.05). No floor was relaxed;
the gate census is the independent arbiter and passes.

## 4. Stop-and-report items — measured blockers and minimum unblocking changes

All five remaining opens are fenced by incumbent routes in the U1 fan field
that were laid by independent passes (cleanup, west re-lay, SE re-lay, EN0
haul, transplants); each incumbent is individually legal, but jointly they
consume the slack the last nets need. ~21 hand plans for SWDIO and repeated
session-router attempts (widths 0.10 and 0.05) all failed exact verification.
**No rule relaxation is requested or needed.** The minimum unblocking change
for §4.1–§4.3 is a **joint re-lay of the SE field quadrant**: rip
{ADC_A, RESET_N, VBAT_GATE_M, SWDIO, SWDCLK, SYS_3V3} in rect
(78.9, 121.3)–(84.3, 128.3) and re-lay in priority order
SWDCLK → SWDIO → SYS_3V3 → RESET_N → VBAT_GATE_M → ADC_A with corridor
reservation (the pattern that closed the west field). For §4.4, bridge the
five measured fragment gaps or re-lay the NE haul corridor.

### 4.1 SWDIO — {U1.28 (79.45, 122.9)} vs the JSWD.2 component
Cleanup itself carried SWDIO as a named open; its intended haul is the In2
staircase + highway already present in the JSWD.2 component. One escape from
U1.28 is missing. Measured fences: F east is walled by VBAT_GATE_M's web
(vertical x=79.75, diagonal (79.72, 122.53)→(80.25, 122.0), horizontal
y=123.2 x 79.0–82.95); the only F slot is ~0.05 of play at w0.05 centred
y=123.325 and its entry segment grazes U1.26's pad at 0.0144. A standard
0.6/0.3 via in/at the pad is excluded by mutually exclusive hole-copper
constraints (U1.30's pad needs centre y ≥ 122.85; VBAT's horizontal needs
y ≤ 122.775). On In2, RESET_N's staircase is one continuous barrier from
(75.45, 124.9) to (80.97, 122.67) and MUX_A1's In2 web fences the south; on
B, ADC_B's and ADC_C's webs fence every dive point tried. A reduced-drill
via (0.45/0.2) at the pad would clear the F fences but was **not** adopted —
it is a process change, not taken unilaterally.

### 4.2 SWDCLK — {U1.30} vs {JSWD.4}
The cleanup escape chain is restored and present (In2 chain
(79.4, 122.25)→(80.35, 122.05), B chain, via (80.65, 124.35), F stubs, the
restored exact diagonal (80.8, 124.55)→(88.9, 132.65)); two links are
missing. (a) The pad via is geometrically impossible at 0.6/0.3: ADC_A's
In2 web requires via centre x ≥ 79.45 (hole-copper 0.25), VBAT_GATE_M's F
web requires x ≤ 79.35 (FIELD copper 0.05) — the feasible window is empty
by 0.10 mm; the ADC_A↔VBAT wedge also closes the north escape. (b) The east
via (80.9, 122.05) is blocked by ADC_B's B diagonal
(81.0, 121.35)→(80.45, 121.9) at hole-copper 0.2244 (0.026 short); every
grid pocket in (80.8–81.05, 121.9–122.25) and (81.1–82.7, 121.85–122.4)
failed, and the In2 eastward extension is blocked by MUX_A2's via
(81.7, 122.125).

### 4.3 SYS_3V3 — {U1.26 (79.45, 123.55)} vs main (15 pads)
Cleanup's via (79.55, 123.6) is rejected against RESET_N's SE In2 web at
d ≈ 0–0.047. Eight micro-shift candidates — (79.45, 123.65), (79.4, 123.6),
(79.5, 123.7), (79.42, 123.55), (79.45, 123.3), (79.55, 123.35),
(79.35, 123.4), (79.6, 123.45) — all failed (RESET_N In2 knot, SWDIO's pad
U1.28, GND pad U1.25).

### 4.4 LED_DRV_L / LED_DRV_R — long hauls U1.55/U1.63 → RLED_L.1/RLED_R.1
Session-router joins failed at widths 0.10 and 0.05 (windows up to
(70, 80)–(95, 130)). A transplant of the Pass-3 re-fanout routes landed as
fragments (the re-fanout's approach geometry conflicts with the new NE
interface haul — e.g. LED_DRV_L's In2 approach rejected vs MUX_OUT_C's In2
track at 0.0622/0.0978 vs the 0.20 floor). LED_DRV_L fragment map
(bboxes, board coords): U1.55 pad (73.92–74.33, 122.38–122.78); stub
(75.7–76.05, 120.7–121.0); main web (78.45–89.95, 100.4–117.4); web
(89.85–98.55, 97.6–100.5); web (92.9–98.55, 87.95–97.7); RLED_L.1 local web
(90.15–93.33, 82.53–87.65) — five gaps, the first at U1.55's own escape
(fenced on F by the staggered pad grid, on In2 by ADC_A's web, on B by
BTN's web). LED_DRV_R retains only its F stub (74.12, 123.22)→(74.45, 122.9).

## 5. Schematic-divergence record (for later reconciliation)

Board-only changes in this pass; **no schematic file was edited**:
- Main board: footprints J2, J3 **removed**; JINT_R (`OVERLAP14`) and
  JINT_L (`OVERLAP14M`) **added** — the schematic still shows J2/J3 (FH12)
  and has no JINT symbols.
- Wing boards: J_WING still present (Stage 2 not run); schematics unchanged.
- Net names are unchanged everywhere (EN is MUX_EN1 on the R side,
  MUX_EN0 on the L side, WING_EN on the Wings — as before).

## 6. Renders (this directory)

- `render-assembly.png` — Main (final Stage-1 state) + both Wings (as
  imported) in the design-v2 pose; joint bands visible at both shoulders.
  Pad coincidence re-verified from design.json at render time: max error
  0.00009 mm (R), 0.00008 mm (L).
- `render-joint-R.png`, `render-joint-L.png` — joint-band zooms: Wing pad
  rows (edge-reaching) under the Main pad fields.
- `render-wing17R-current.png`, `render-wing17L-current.png` — Wing top
  views of the imported state (Stage 2 starting point; **not** the
  Stage 2 final-outline deliverables, which remain outstanding).

## 7. Case-phase inputs (study §11, updated with as-designed numbers)

- **Pose/bands:** slide 8.5 mm; lap 4.0 mm; contact length 3.94 mm/pad.
- **Battery-bay coverage:** Wing∩bay rect [−24.25..24.25]×[−64.37..−8.37]
  (asm) = R 447 mm² / L 394 mm² at this pose. Wing north tips at asm
  y −54.24 (R) / −54.72 (L). (The study's bay rectangle could not be
  reproduced from the case inputs; these are the as-designed numbers.)
- **Z step / absorption:** unchanged from the study — step ≈ 1.30 mm
  (board 1.20 + standoff ~0.10), Main-over, absorbed at the case seat
  (floor stack 2.00 mm). No case input changes from Stage 1.
- **Key-cell ↔ trackpad-disc clearance:** could not be reproduced from the
  case `inputs.json` (metric mismatch vs the study's 7.74/10.00 at d=4) —
  reported as **unverified**, not asserted.

## 8. Provenance

Working files and scripts: `.issue308-runtime/redesign/iface/` on this
branch (design.json v2, geom1–geom11 verification scripts, session logs).
Verification tooling: `conn2.py` (pad-level connectivity on as-saved,
zone-refilled files), `mygate2.py` (banked gate re-referenced to the
Step A census `census-stepA.json`), `xcheck.py` (exact candidate verifier;
floors FIELD 0.05 / FAN 0.15 / outside 0.20, hole-to-copper ≥ 0.25,
drill-to-drill ≥ 0.25).
