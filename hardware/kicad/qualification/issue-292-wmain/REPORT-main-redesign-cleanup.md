# REPORT — Next Main revision: D-068 cleanup pass (2026-12-05)

Branch `main-redesign-d068`. Board commit `5693f67c4` (this report is the
following commit). Board: `hardware/kicad/qualification/issue-292-wmain/wmain.kicad_pcb`
Committed (defective) board SHA-256 `6fde4c50…a1892ef5` → cleanup board
SHA-256 `779458c2…0902c6`. `wmain.kicad_pro` unchanged (SHA-256
`39523b6f…4f83`, verified after the repo copy).
Scratch/evidence: `.issue308-runtime/redesign/cleanup/` in this worktree
(`c*.kicad_pcb` chain, `gate.py`, `conn-*.txt`, `drc-final.json`).

This pass implements the remediation specified in §10 of
`REPORT-main-redesign.md`: rebuild from the verified-clean contour state
`field5`, gate every net with the exact-geometry census before committing
it, never commit routes computed against a stale snapshot.

## Verdict summary

| Item | State |
|---|---|
| Introduced overlap (≈0.000) pairs | **0** (committed board: 233) |
| KiCad DRC shorting_items / tracks_crossing | **0 / 0** (committed: 119 / 14, same invocation) |
| Copper census, introduced sub-0.20 outside FIELD+FAN | **0 new** vs field5 (outside set = field5's inherited 10 pairs, min 0.1004) |
| FAN introduced minimum | no introduced FAN pairs (fan is field5-verbatim; the committed board's 0.1410 defect is absent) |
| Drill census pairs < 0.25 | **9 = baseline, 0 introduced** (committed: 10, 3 introduced) |
| GND (D-068c) | **CLOSED, rule-clean** — 1 group, 61 pads, U1 at (75.750, 124.850) |
| MUX_EN1 (D-068a) | **OPEN** — {J3.8} vs {RPD3.1, U1.19}; stop-and-report (§4) |
| LED_DRV_L / LED_DRV_R (D-068b) | **OPEN** — stop-and-report (§4) |
| Other opens | ADC_B, BTN, MUX_EN0, SWDIO — stop-and-report (§4) |
| Unconnected (pad level) | 38 / 45 nets single-group; 7 nets open (§3) |

The rebuild removes every routing-overlap defect of the committed board
and closes 10 further nets against `field5` (MUX_A0, MUX_A1, MUX_A2,
SYS_3V3, VBAT_GATE_M, VBAT_SENSE, PAD_EN, RESET_N, PAD_SDA, plus the
GND-island closure by construction). It does **not** reach unconnected = 0:
seven nets remain open, each with measured obstructions in §4. No new
exception, floor change, or invariant move was adopted anywhere in this
pass; every closure below was verified on the as-saved, zone-refilled
board (`census.py --refill` + `conn2.py --refill`) and cross-checked with
KiCad DRC.

## 1. Reproduced baseline vs final

Defect state reproduced from the committed board before any change
(verification invariant), measured with the same tools as the final:

| Metric | Committed board (reproduced) | field5 (rebuild base) | Cleanup final |
|---|---|---|---|
| Copper pairs < 0.20 | 4,423 | 1,876 | 1,923 |
| Introduced vs D-068 baseline | 3,177 (FIELD 2,978 / FAN 187 / outside 12) | 576 (FIELD 563 / outside 13) | 712 (FIELD 702 / outside 10) |
| FIELD introduced min | 0.0000 | 0.0547 | 0.0504 |
| FAN introduced min | **0.1410** (defect) | — (no introduced FAN pairs) | — (no introduced FAN pairs) |
| Outside introduced min | 0.1004 | 0.1004 (inherited set) | 0.1004 (same set, minus 3 pairs of the deleted A2 stub fragment) |
| Overlap (≈0.000) pairs | **233** (+58 in (0, 0.05)) | 0 | **0** |
| Drills / pairs < 0.25 | 319 / 10 (3 introduced) | 296 / 9 | 296 / **9, 0 introduced** |
| KiCad DRC shorting_items | 119 | 0 | **0** |
| KiCad DRC tracks_crossing | 14 | 0 | **0** |
| KiCad DRC unconnected_items | 9 | 15 | 11 |
| Open nets (pad level) | BTN, VBAT_SENSE (+ EN1/L/R/GND short-closed) | 11 splits | 7 splits (§3) |

DRC anomaly classes that persist identically in field5 and the final
(via_diameter 5, annular_width 5, hole_to_hole 5, holes_co_located 4,
drill_out_of_range 1) are inherited from the base design; the drill
census — the governing check for this pass — shows 0 introduced pairs.
DRC invocation note: the absolute shorting count for the committed board
under this invocation is 119, not the 199 recorded in the previous
report (the board file behind its `drc-final/drc.json` no longer exists
in scratch); the cleanup target of 0 is met under either invocation.

The 13→10 outside-pair reduction is the deletion of one pad-less dead
fragment (the MUX_A2 F stub at (76.775, 117.875–119.35), a stage-1
leftover like the BTN island): its 3 inherited pairs (CVCC1.2, PAD_DR ×2)
disappear with it. Restoring its field5 endpoint (76.775, 119.35) instead
was attempted and rejected on measurement: that point lies inside
VBAT_SENSE's via disc at (76.80, 119.45), and this pcbnew build then
propagates the touching net onto the segment on load/save.

## 2. What was done

- **West field session** (window (70.3, 118.5)–(75.0, 127.5); rip
  {USB_DP, USB_DM, MUX_A1, MUX_A0, GND, LED_DRV}, PAD_SCL kept as
  obstacle, guides on DP/DM/A1): closes MUX_A0, MUX_A1, keeps GND at
  1 group / 61 pads. Preceded by a GND micro-surgery at
  (70.42–71.70, 122.95–124.05) and a USB_DM In2 jog (+0.30 at
  x∈[72.4, 73.1]) that opens MUX_A0's dive pocket.
- **SE knot, jointly** (window (73.0, 118.8)–(84.0, 127.0); rip
  {VBAT_GATE_M, PAD_EN, VBAT_SENSE, RESET_N, MUX_A2} with the first four
  guided): the re-lay unblocks MUX_A2, which then closes with a
  pad→tree leg (north slot at x=73.75 with exactly 0.05/0.05 clearances,
  east at y=121.50, B run at y=120.05 to the B trunk at (76.85, 116.75)).
  VBAT_GATE_M's in-window copper was afterwards restored verbatim from
  the pre-session state (its session re-lay changed boundary-segment
  signatures), plus a w0.05 bridge at y=123.25 joining its east mesh
  across its own diagonal (nearest foreign pair 0.225 vs ADC_C).
  PAD_SDA's original in-window copper was likewise restored verbatim
  (file-level) after a session re-route grazed the restored GATE_M mesh.
- **SYS_3V3** hand-placed from an extracted A* path (F stub → via
  (79.55, 123.60) → B → via (77.85, 120.55) → In2 chain to the stub at
  (74.90, 119.00)); the via was moved once after it collided with
  VBAT_GATE_M's original F mesh.
- **VBAT_SENSE, PAD_EN, RESET_N** closed by the knot re-lay and stayed
  closed through every later gate.

Every intermediate board was gated before the next step: zero overlaps,
no new outside-region sub-0.20 pair vs field5, FIELD min ≥ 0.049, drill
pairs ⊆ baseline set (gate script `cleanup/gate.py`). Two process
findings worth recording: (1) window-clipping a segment changes its
census signature, so an inherited pair can masquerade as "new" — the
fix is restoring the clipped endpoint, not loosening the gate;
(2) this pcbnew build corrupts the track list when `Remove()` is called
on session-added tracks, and propagates nets between touching items on
load — all deletions/restorations in this pass were therefore done at
the s-expression file level and re-verified by census.

## 3. Per-net closure table (final board, conn2 --refill)

Closed (38): ADC_A, ADC_C, ANT_LINK, CONV_PG, FB_3V3, GND (61 pads),
HALL_3V3, HALL_PWR_EN, LED_A, LED_A_L, LED_A_R, LED_DRV, MUX_A0
{J2.12, J3.12, U1.5}, MUX_A1, MUX_A2 {J2.9, J3.9, U1.9}, MUX_OUT_A,
MUX_OUT_B, MUX_OUT_C, PAD_DR, PAD_EN, PAD_SCL, PAD_SDA, PAD_3V3,
RESET_N, SWDCLK, SYS_3V3, USB_DM, USB_DP, VBAT_DRAIN, VBAT_GATE_M
{RVG.1, U1.27}, VBAT_SENSE {U1.40, …}, VBUS, VAUX, VIN_IN, and the
remaining power/aux nets as listed in `cleanup/conn-c18.txt`.

Open (7):

| Net | Groups | Split |
|---|---|---|
| ADC_B | 2 | {U1.46} vs {CFB.1, RFB.2} |
| BTN | 2 | {U1.47} vs {SW1.1} |
| LED_DRV_L | 2 | {U1.55} vs {RLED_L.1} |
| LED_DRV_R | 2 | {U1.63} vs {RLED_R.1} |
| MUX_EN0 | 3 | {U1.17} vs {RPD2.1} vs {J2.8} |
| MUX_EN1 | 2 | {U1.19, RPD3.1} vs {J3.8} |
| SWDIO | 2 | {U1.28} vs {JSWD.2} |

## 4. Stop-and-report items (obstruction measurements)

All coordinates mm, board frame as in the previous report. "Sealed"
means: every candidate via cell and track corridor was measured against
the exact geometry and violates the 0.05 FIELD floor (or the 0.20/0.25
rules outside it); the listed nets were attempted with joint sessions,
guided re-lays, hand-placed routes and geometry transplants, each gated
by census — the failures below are the surviving obstructions, not a
lack of attempts.

### MUX_EN1 — fan reweave tool fails on the clean base
- `stage2_fan.py` was re-run on field5 itself: EN1 portal succeeds
  (106.35, 89.00), but **GND pad chaining FAILs and MUX_OUT_C is
  unroutable in 8 rip-up rounds** (OUT_B left pending). The tool
  therefore cannot reproduce its previous-pass result from the
  verified-clean state; its output board breaks GND (8 pad-groups) and
  MUX_OUT_B/C, and was discarded.
- Hand-routing the J3.8 stub (112.95, 86.59)→(111.98, 86.82) westward on
  F is sealed: GND via (111.35, 87.00) + GND web y=87.15 + MUX_A2 web
  y=86.25–86.33 leave a 0.27 corridor at x=111.35 (needs 0.50 at w0.20,
  0.40 at w0.10, floor 0.15). Dive cells east of the stub are sealed by
  J3.7 GND pad, J3.9 MUX_A2 pad and the A2 stub endpoint (111.88, 86.33).
- Transplanting stage2's EN1 route onto the original fan conflicts with
  GND web + vias (109.20, 89.11), (111.35, 87.00), MUX_OUT_B's F diagonal
  (103.35, 84.25)→(111.85, 88.55), MUX_OUT_A's via (111.70, 87.80),
  MUX_OUT_C's In2 (106.10, 87.00)→(108.90, 89.70), MUX_A1's B diagonal —
  i.e. the fan genuinely needs the joint reweave that the tool
  currently fails to produce.

### LED_DRV_L / LED_DRV_R — escape sealed, haul has no legal corridor
- Pads U1.55 (74.125, 122.575) / U1.63 (74.125, 123.225) sit behind
  LED_DRV's F escape zigzag and RESET_N's fanout; single-net sessions
  in window (70.0, 81.0)–(94.0, 124.5) fail immediately (no A* path).
- The committed board's routes were transplanted as a test: they close
  both nets but introduce 182 sub-0.049 FIELD pairs against this
  board's re-laid west field (they were routed against the previous
  pass's field geometry) — rejected.
- A region-floor haul (0.05 in FIELD / 0.20 outside) from U1.55 to
  RLED_L.1 (92.925, 83.000) finds no path; the same haul at a flat
  0.05 floor "succeeds" only by grazing outside-field copper at
  0.066–0.19 (132 new outside pairs) — rejected.

### SWDIO — pad pocket sealed on all four layers
- Pad U1.28 (79.450, 122.900). F exits: VBAT_GATE_M mesh east/north
  (vertical x=79.75, run y=123.20 x∈[79.00, 82.95]), SWDCLK pad + via
  (79.40, 122.25) north-west, SYS_3V3 pad (79.45, 123.55) + via
  (79.55, 123.60) south, GND pad U1.31 west.
- In2: RESET_N fanout (y=123.20–123.25, x∈[79.30, 80.10]) and its
  diagonal (80.10, 123.20)→(80.55, 122.75), MUX_A1 diagonals
  (80.25, 123.30)→(80.65, 122.90) and (80.80, 122.90)→(81.175, 123.075),
  SWDCLK's In2 web (80.15–80.90, 122.05–122.20) seal every dive cell
  NE of the pad; B is sealed by SWDCLK's B vertical (80.85,
  122.65–123.95) and SYS_3V3's B diagonal (79.55, 123.60)→(78.95, 122.85).
- Joint sessions {SWDIO, VBAT_GATE_M} and {SWDIO, SWDCLK, VBAT_GATE_M}
  both fail (SWDCLK itself becomes unroutable in the second).

### MUX_EN0 — tree end ringed on F/In2/B
- Pad U1.17 (76.075, 124.000); the only verified-free F motion is the
  y=124.28 eastward run to x≈78.60 (VBUS's diagonal
  (78.35, 124.05)→(78.70, 124.40) blocks further east).
- The tree's In2 end (80.82, 125.07)/(81.00, 125.25) is ringed by GND's
  F chain (80.50–81.25, 125.25–125.90), VBAT_SENSE's B mesh
  (80.80–81.35, 124.80–125.40) and SWDIO's In2 staircase; the north
  band y=122.90 is VBUS's F run (75.10–77.05) + GND vertical x=78.45 +
  PAD_DR via (77.35, 122.55). A 17-overlap south route and a north
  route via (83.65, 122.05) were both measured and rejected; sessions
  {EN0}, {EN0, GND} (GND fragments into 6–8 groups in-window),
  {EN0, VBUS} and the full SE-knot session all fail on this net.

### BTN — no legal via cell; In2 south-east is a full web
- Pad U1.47 (73.475, 121.800). Via cells are sealed by ADC_A's via
  (73.20, 121.20, via-via copper needs ≥0.65 centre distance) and its
  In2 diagonal (73.20, 121.20)→(74.50, 122.50), LED_DRV's F zigzag
  (73.15, 122.00)→(72.85, 121.70), and the staggered 121.15/121.80 pad
  rows (the x∈[73.50, 73.60] north slot is 0.10 wide, needs 0.15).
- The pad-less north stub complex (72.00–72.85, 119.35–119.90) is a
  dead island (stage-1 rip leftover); the baseline's long In2 diagonal
  (71.35, 120.70)→(75.25, 124.60)→(79.95, 128.75) is now crossed by
  ADC_A's In2 staircase web, MUX_EN1's In2 chain (76.30, 123.40)→
  (76.70, 123.85), RESET_N's In2 (75.45–77.25, 124.30–124.90),
  HALL_PWR_EN's In2 diagonal and MUX_A1's In2 horizontal y=125.95.
  A B-layer detour around MUX_A1's horizontal was placed and still
  left the ADC_A web crossings; session {ADC_A guided, BTN} fails.

### ADC_B — HALL_PWR_EN In2 wall + via pocket sealed
- Pad U1.46 (73.800, 121.150); tree In2 stub (75.05, 119.90)→
  (75.35, 119.90). HALL_PWR_EN's In2 chain (74.15, 121.25)→(74.15,
  120.35)→(74.05, 120.25)→(74.05, 119.90)→(74.03, 118.97) is a
  continuous In2 barrier; the baseline threaded it east of (74.05,
  120.25) at y≈120.05–120.10, but the F-side dive has no legal cell:
  the candidate via (73.45, 120.95) overlaps U1.48 ADC_A pad and
  ADC_A's via (73.20, 121.20) (new drill pair, edge +0.0536), and a
  via inside U1.46's own rect at (73.85, 121.20) cannot exit east on
  In2 past HALL's vertical. Session attempts fail the same way.

## 5. Invariants held

- Board outline unchanged; J2/J3/J4 and all mounting positions
  unchanged; U1 at (75.750, 124.850); no schematic or footprint changes.
- `wmain.kicad_pro` SHA-256 `39523b6f…4f83` before and after.
- Rules 0.20/0.25/0.50 with only the existing D-066/D-067 exceptions;
  no new exception, floor change, or invariant move was adopted —
  the seven opens above are reported instead.
- Not pushed. GOAL.md and docs/decisions.md untouched; no Wing/case/
  power files touched.
