# Main redesign — tooling pass (INTERIM CHECKPOINT)

**Status: STOPPED 2026-12-05 by PO direction change.** The Main board
outline is left-right asymmetric (D-065 connector offsets o_e 13.544 /
o_w 15.900); the PO has ruled that the outline correction comes FIRST,
before further routing work on the current outline. The routing closure
will be re-briefed on the corrected outline. **No board changes are
committed by this pass** — the branch board file remains byte-identical
to tip `8f1db72e6` (sha256 `1b47931672bc…`), and `wmain.kicad_pro`
(sha256 `39523b6f02ef…`) is unchanged. What this pass established —
baseline reproductions, the repaired tooling and its verification, two
measured obstructions, and one proven closure (MUX_EN1, scratch only) —
is recorded below so the re-briefed closure can reuse it.

## 1. Reproduced baselines (STEP 1, own census / conn2 / drill census / KiCad DRC)

Both prior reports reproduce exactly.

| State | Pairs <0.20 | Overlaps | Sub-0.049 | Drills <0.25 | DRC short/cross/unconn | Pad groups |
|---|---|---|---|---|---|---|
| Cleanup (`5693f67c4`) | 1,923 | 0 | 2 (both inherited, outside FIELD) | 9, 0 introduced | 0 / 0 / 11 | 38/45; opens = MUX_EN1, LED_DRV_L, LED_DRV_R, SWDIO, MUX_EN0, BTN, ADC_B |
| Re-fanout (`8f1db72e6`) | 1,928 | 46 | 65 | 5, 0 introduced | 35 / 7 / 2 | 45/45 |

Component map of the cleanup board's open nets (union-find over exact
shapes, zone-refilled): ADC_B = {U1.46} + tree {CFB.1, RFB.2} + a
duplicated floating In2 stub (75.05–75.35, 119.90); BTN = {U1.47} +
tree {SW1.1} + a floating stub complex at (72.0–73.15, 119.05–119.95)
incl. a coincident duplicate via pair at (72.85, 119.35); MUX_EN1 =
{U1.19, RPD3.1} + {J3.8} + floating F fragment (76.45–76.85, 119.90);
MUX_EN0 = {U1.17} + {RPD2.1} + {J2.8}; SWDIO = {U1.28} + {JSWD.2};
LED_DRV_L/R = bare pads vs RLED pads, no copper at all.

## 2. Tooling built and verified (STEP 2)

All under `.issue308-runtime/redesign/tooling/` (scripts + baseline
census data committed with this checkpoint; stage boards are scratch
only).

- **`mygate.py`** — stage/final gate referenced to the *cleanup* census
  (the zero-defect base), not field5: overlaps = 0; no new or worsened
  outside pairs vs cleanup; FIELD pairs new vs cleanup must be
  ≥ 0.0504 and none may be < 0.049; FAN introduced (vs the D-068
  baseline census) ≥ 0.150; drill pairs ⊆ the cleanup board's 9.
  Verification: the cleanup board PASSes trivially; the re-fanout board
  FAILs, flagging exactly its 46 overlaps, 68 new outside pairs and 37
  FIELD violations, FAN introduced min 0.1504 — the gate independently
  reproduces the re-fanout report's defect census.
- **`xcheck.py`** — exact candidate-copper verifier ("census inside the
  loop"): SHAPE::Collide binary-search distances for candidate
  segments/vias against all foreign copper, with mygate's pair-region
  classification and floors (FIELD 0.05 / FAN 0.15 / outside 0.20), plus
  via drill-to-drill ≥ 0.25, hole-to-copper ≥ 0.25, and edge rules.
  Zone fills are excluded by design (the post-refill census is the fill
  arbiter; zone clearance ≥ 0.20 is verified by zero fill pairs < 0.20
  in both refilled baseline censuses). Equivalence test: LED_DRV_R's
  re-fanout copper, checked against the same board with that net
  removed, flags the §6.2 defect cluster (via (79.50, 116.73)
  overlapping PAD_DR tracks; conflict at LED_DRV_L's via
  (78.75, 117.10)) with distances agreeing with the census
  (e.g. LED_DRV_R↔ADC_C = 0.0502 by both).
- **Fine grid** — `gridworld.World` at cell 0.025 (south-field window
  (69–90, 115–130) builds in ~16 s). The distance fields are per-item
  exact; only the sampling was coarse. At 0.025 with MARGIN 0.004 the
  passability threshold inside a 0.25 mm pad-row gap is 0.104 against a
  centreline FL of 0.125 — the gaps are now visible to the router.
  `xroute.py` adds the region floor function (FIELD/FAN/outside) and
  per-layer corridor masks. Corridor reservation as implemented:
  priority-order routing with sequential commitment (each routed net's
  copper enters the world as a foreign obstacle at full floor before
  the next net routes), per-net xcheck before commit, mygate after
  each stage.
- **`components.py`** (copper component map), **`via_search.py`**
  (xcheck grid search for legal via points), **`file_delete_net.py`**,
  **`transplant_en1haul.py`**, **`session_west.py`** (see §3).

### Two measured findings that change the closure plan

1. **BTN's dive is blocked by copper, not by grid blindness.** On
   cleanup geometry the south dive at x≈73.45 is pinched by ADC_A's via
   disc at (73.20, 121.20): its east edge (x = 73.50 at y = 121.20)
   leaves a 0.10 mm free interval to ADC_B's pad (west edge 73.60),
   where a w0.10 track at the FIELD floor needs 0.20 mm. The inter-row
   channel west is likewise capped by the disc's north bulge (free
   height 0.10–0.14 mm for x < 73.38). The re-fanout pass's BTN dive
   only worked because it had re-laid ADC_A (via moved to
   (72.75, 120.40)) — ADC_A's via position is a prerequisite for BTN.
2. **ADC_B has no legal dive via at all on cleanup geometry.** An
   xcheck grid search over (72.55–74.85, 119.90–121.10) found zero
   legal via points south of U1.46. Blockers: MUX_A2's F serpentine
   (x 73.475–74.10, y 120.05–124.00) and its via (73.60, 120.05),
   ADC_C's B run (73.05–74.25, 120.50) and F west run, and
   HALL_PWR_EN's In2 wall (x 74.05–74.70). ADC_B therefore needs the
   joint re-lay (ADC_A + ADC_C + MUX_A2 move), not a solo route.

## 3. Closure stages completed — scratch only, NOT committed

Each stage was gated with mygate (PASS) before the next began. These
boards sit on the current (asymmetric) outline and are superseded by
the re-brief; they remain in the scratch directory for reference.

- **S0** (`tooling/s0.kicad_pcb`): deleted the two floating fragments
  (ADC_B's duplicated In2 stub; MUX_EN1's F fragment). Pairs
  1,923 → 1,913; gate PASS.
- **S1** (`tooling/s1c.kicad_pcb`): **MUX_EN1 closed rule-clean
  (D-068(a))**. The fan graft (`stage2_fan8.py` + `nudge_en1.py`
  (0, −0.05)) reproduced the verified rf1 state on this base (FAN
  introduced min 0.1504, drills 8/0 introduced, overlaps 0), and the
  rf2 haul transplanted verbatim (22 segments / 2 vias from portal
  (106.350, 89.000)) gives a single pad group {U1.19, J3.8, RPD3.1};
  gate PASS. The method is reusable verbatim on the corrected outline
  wherever the fan and south-field geometry are unchanged.
- **S2a** (`tooling/s2a.kicad_pcb`): BTN's floating stub complex
  deleted (8 blocks incl. the coincident duplicate via pair; drill
  pairs 8 → 7, still a subset of the baseline 9); gate PASS.
- **West-field joint session — designed, launched, aborted by the
  stop.** Plan (script `tooling/session_west.py`): rip ADC_A / ADC_C /
  MUX_A2 inside (72.9, 119.6)–(77.0, 124.7), then re-lay on the fine
  world in corridor-priority order BTN → ADC_B → ADC_A → ADC_C →
  MUX_A2, xcheck per net before commit. The run was halted before it
  produced any output; nothing from it is verified or usable.

## 4. State at the stop

- Branch `main-redesign-d068`: board file untouched (byte-identical to
  `8f1db72e6`); no board commits in this pass. Commits in this pass:
  the tooling scripts + baseline census data, and this note (separate
  commits). Not pushed.
- The 7 cleanup-base opens remain open on the branch. Proven reusable
  assets for the re-briefed closure: mygate/xcheck/fine-grid tooling
  (verified above), the EN1 graft+haul closure, and the two measured
  obstructions in §2 (BTN ← ADC_A via; ADC_B ← joint re-lay of
  ADC_A/ADC_C/MUX_A2).
