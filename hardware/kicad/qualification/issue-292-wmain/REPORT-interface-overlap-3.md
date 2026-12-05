# REPORT — Interface overlap-solder, Step 1 closure remediation (Main)

Branch: `interface-overlap-solder`. Base: Step-1 closure candidate
`wmain-step1-closure-candidate.kicad_pcb` (sha256 `c1c71f90…`), which connected
all 45 nets but failed the census gate on 17 sub-floor pairs in 6 clusters.
Input: `REPORT-interface-overlap-2.md` §5/§6 and the Codex second opinion
(session log `codex-clusterA-session-2026-12-05.log`, scratch
`.issue308-runtime/second-opinion/`), which refuted the report's
topological-block claim for cluster A and supplied corrected constructions.

**Result: GATE PASS.** The remediated board is installed as `wmain.kicad_pcb`
(sha256 `9ce79e6b…`). All Codex constructions were reproduced on the real
board and verified on the as-saved, zone-refilled geometry; where a
construction proved infeasible against the real board state (clusters C and
E), the replacement geometry actually applied is documented below.
`wmain.kicad_pro` is byte-identical after every save (sha256 `39523b6f…`).

## Per-cluster disposition (measured on as-saved boards, exact census)

| Cluster | Before (candidate) | Fix applied | After (installed board) |
|---|---|---|---|
| A — FIELD, U1 gate corner (5 pairs) | 0.0254–0.0285 | Codex's joint construction, verbatim: LED_DRV_R re-routed via (75.0195,122.8735)/(75.0735,122.8195); VBUS near-vertical reshaped to x = 75.1175–75.1265 with street rejoin via (75.1805,122.9265)/(75.6875,122.9025) | VBUS↔LED_DRV_R min **0.0516**; U1.61 pad↔VBUS min **0.0507** (all 5 pairs ≥ the 0.05 FIELD floor) |
| B — CVCC1.1 ↔ PAD_DR stub | 0.1406 | Codex's verified replacement (76.35,119.0)→(76.35,118.55)→(76.55,118.25), w=0.100 — *not* the report's +0.13 stub shift (capped at 0.187171) | **0.2253** |
| C — PAD_SDA diagonal/via ↔ VBAT_GATE_M web | 0.1191 / 0.1191 / 0.1102 | Joint re-lay (see below) | No SDA↔VBAT pair < 0.30; both nets 1 pad-group |
| D — VBAT_GATE_M ↔ ADC_C haul | 0.1504 ×2 | Haul deleted after load-free proof (see below) | Pairs eliminated; ADC_C pad group unchanged |
| E — ADC_B branch/staircase ↔ ADC_A (5 pairs) | 0.1078–0.1523 | Full re-lay of ADC_B's middle section + removal of ADC_A's dangling stub (see below) | All new pairs ≥ 0.20; both nets 1 pad-group |
| F — VBUS via (88.0,119.5) ↔ PAD_EN B.Cu | 0.1910 | Report §5 shortening: (87.7,119.05) → (87.55,119.05) | **0.2092** |

### Cluster C — what the joint re-lay required

Codex confirmed the SDA via cannot move alone (contradictory bounds
x ≥ 79.900 / x ≤ 79.750 with both VBAT webs fixed). Applied: via moved
(79.84,118.02) → **(79.78,118.10)**, diagonal redrawn from the fixed north
point (79.2947,119.0); every VBAT_GATE_M F.Cu segment within 0.205 of the new
SDA shapes was removed (19 items). A first candidate position (79.72,118.02)
was rejected by measurement: on In1 the via disc sits 0.1848 from a MUX_EN1
track — the final position clears all four layers (MUX_EN1 In1 edge 0.279,
In1 stub graze preserved, drill distances ≥ 1.29). The corridor cut orphaned
42 segments of the VBAT spur web (south blob 33, west cluster 7, two single
segments); the web is a single-necked spur off (80.625,119.65), so the
orphans were pad-less floating copper and were removed (precedent:
cluster D). The anchored web (52 segments incl. the neck) is intact;
VBAT_GATE_M remains 1 pad-group {RVG.1, U1.27}, PAD_SDA 1 pad-group
{JPAD.4, RPU2.2, U1.32}.

### Cluster D — dangling proof

KiCad DRC flags the ADC_C F.Cu haul (92.1,122.95)→(84.5,122.95) as
`track_dangling` at its east end. Shape-collision scan of all ADC_C items:
the haul touches exactly one item — the via at (92.4,123.1) — by a 0.0146 mm
cap graze (endpoint outside the via), and that via is independently
connected on In2 and B.Cu. Pad-group proof on the real board: ADC_C =
{CFC.1, RFC.2, U1.42}, 1 group, **identical before and after deletion**.

### Cluster E — why the re-lay leaves In2

The five failing pairs all involve the closure pass's new ADC_B branch
(84.5,120.812832)→(85.2,120.85) and ADC_A's shortened flat piece. Measured
constraints on the real board:

- Any *new* segment re-approaching the staircase junctions (85.2,120.85) or
  (85.5,121.0) inherits a 0.10–0.15 pair against ADC_A's staircase, whose
  baseline signatures cannot be reproduced by new geometry.
- Restoring the cleanup long segment (80.8,120.616372)→(85.2,120.85) verbatim
  fails at 0.1695 against the closure pass's new SYS_3V3 via (82.75,120.20).
- The southern In2 detour is blocked by the PAD_DR via (83.45,119.8) and the
  VBAT_SENSE web; B.Cu is crossed by a MUX_EN0 diagonal (84.95,120.4)→
  (85.8,121.25); In1 is the GND plane layer and was not used.

Applied instead: ADC_A's flat piece (84.5,121.05)→(85.05,121.05) — a dangling
stub in the candidate (nothing touches its west end on any layer) — was
deleted (connectivity-neutral, verified). ADC_B's branch/link/staircase
(28 segments) was removed and the net re-routed: In2 connector
(84.425,120.75)→(86.35,120.20), standard via (0.6/0.3), F.Cu run
(86.35,120.20)→(88.3,121.65), standard via into the existing In2 horizontal
at (88.3,121.65) — the exit geometry east of x = 86.000 included, as the
report's §5 box-clipped attempt could not reach 0.20. Corridor scans
(shapely, +0.25 margin, all layers for the via discs) were run before
applying; the nearest new pair is SYS_3V3 via (82.75,120.20) ↔ ADC_B In2 at
0.2001. ADC_B remains 1 pad-group {CFB.1, RFB.2, U1.46}.

## Extra findings from the candidate's full DRC — provenance

1. **Solder-mask bridge at U1.61 — candidate-INTRODUCED, FIXED.**
   Present once in the candidate's DRC (`solder_mask_bridge`: VBUS diagonal
   (75.1,123.1)→(75.2,122.9) vs the no-net U1.61 pad). Absent from the
   cleanup board's DRC (no `solder_mask_bridge` class at all) and from the
   Stage-1 final's DRC. The diagonal was laid by the Step-1 closure pass.
   The cluster A reshape removes it: final DRC count for the class is 0.
2. **VBUS → HALL_PWR_EN hole clearances 0.2243 vs the 0.25 rule — INHERITED,
   reported, not fixed.** The identical value and governing geometry (VBUS
   street end (75.1,123.55) vs HALL via (75.4,123.85)) appear in both the
   cleanup board's DRC and the Stage-1 final's DRC. The candidate only
   re-segmented the same copper (segment lengths changed, clearances did
   not). The items remain in the installed board's DRC; closing them needs a
   VBUS/HALL corner change that predates and is outside this pass's scope.

## Verification (as-saved, zone-refilled; fresh-session re-run included)

- Census gate (`mygate2.py` vs the Step A baseline): **PASS** — candidate
  pairs 1973, overlaps 0, drill pairs 5 (identities a subset of the cleanup
  board's known 9; 0 introduced). Re-run from a fresh session on the
  installed file: PASS again.
- Pad-level connectivity (`conn2.py`): **45/45 nets, every net 1 pad-group.**
- Full KiCad DRC (`kicad-cli`, identical procedure for all four boards):

| Board | Total | Unconnected | shorting / crossing | solder_mask_bridge |
|---|---|---|---|---|
| Cleanup (Step A base state) | 769 | — | 0 / 0 | 0 |
| Stage-1 final | 833 | 8 | 0 / 0 | 0 |
| Step-1 closure candidate | 854 | 0 | 0 / 0 | 1 |
| **Remediated (installed)** | **848** | **0** | **0 / 0** | **0** |

  (Codex's run counted the candidate at 857; totals are method-dependent at
  the ±3 level. Class counts, remediated vs candidate: clearance 502/501,
  copper_edge_clearance 121/121, hole_clearance 103/107,
  track_dangling 57/59 — no new classes; the residual classes are the
  board's standing baseline population, including the inherited 0.2243 hole
  items above.)
- Invariants held: no rule or floor relaxed; no component moved; no
  reduced-drill vias (both new vias are the standard 0.6/0.3); interface
  (JINT) geometry untouched; `.kicad_pro` sha256 `39523b6f…` identical
  throughout.

## Process notes

- This pcbnew build corrupts the track list if `GetTracks()` is called after
  `Remove()` in the same session; all edits used a single up-front snapshot
  and were verified on the saved file, never on session state.
- Remediation scratch (edit scripts, censuses, DRC runs) is under
  `.issue308-runtime/redesign/iface/remed/` (not committed).

Step 2 (Wings) is not started; it is dispatched separately after PMO review.
