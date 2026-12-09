# Main JINT Via Relocation Pass — Verification & Closure Report

- **Date:** 2026-12-09
- **Branch:** `main-jint-via-relocation` (branched from `interface-overlap-solder` tip `e787b1c9e`, D-072 adopted, Wing boards complete)
- **Commits (local, not pushed):**
  - Milestone 1 (`JINT_R` East side, 4/4 inside vias relocated): `8cb7e3a43`
  - Milestone 2 (`JINT_L` West side, 14/14 inside + 3/3 near vias relocated/cleaned): `2041d3dd6`
  - Milestone 3 (Verification & Closure Report): this document
- **Board in scope:** `hardware/kicad/qualification/issue-292-wmain/wmain.kicad_pcb`
- **Files untouched (verified via `git diff --stat e787b1c9e..HEAD` & SHA-256):** `wmain.kicad_pro`, `wmain.kicad_sch`, `wmain.kicad_dru`, `wmain.kicad_sym`, `wmain.pretty/`, Wing boards (`issue-299-wwing/17R`, `17L`), and power-board files.
- **KiCad runtime:** `kicad-cli 9.0.9` / `pcbnew 9.0.9` (`~/workspace/projects/he-piantor-42/.issue129-runtime/kicad/usr`) with `shapely 2.2.0` + `numpy 2.5.5`.

---

## 1. Executive Summary

All **18** open (non-POFV) vias touching or inside Main's `JINT_L` (14) and `JINT_R` (4) overlap-solder pads — plus **3** additional pre-existing near-JINT vias found at `0.2012–0.2898 mm` (`< 0.30 mm`) on `JINT_L` during baseline re-measurement — have been **relocated or deleted (where redundant/dangling)** with **zero footprint moves**, **byte-identical `JINT_L`/`JINT_R` pad fields**, **byte-identical `Edge.Cuts` outline**, **unchanged `.kicad_pro` hash**, **0 pad-level opens**, **0 new sub-floor copper or hole clearance pairs**, **0 new containment CLOSE items**, **0 keep-out hits**, **0 ERC violations**, and **clean KiCad DRC** (`524–526` total vs `526–527` base; `unconnected = 0`, `shorting = 0`, `crossing = 0`, `track_dangling: 63 → 61`).

Across the entire Main board (all `303` vias, down from `309`), the **minimum copper-to-copper distance from any via to any `JINT_L`/`JINT_R` pad is `0.3177 mm`** (exceeding the `≥ 0.30 mm` target and exceeding Wing 17R's `0.3073 mm`), providing a **`0.3177 mm`** solder-mask dam at the board's `0.00 mm` mask expansion setting (or **`0.2177 mm`** worst-case even under conservative `0.05 mm` JLCPCB mask expansion on both pad and untented via — more than `2×` the `0.10 mm` fab minimum; board settings also enable front/back via tenting).

| Gate / Metric | Base (`e787b1c9e`) | Final (`2041d3dd6`) | Verdict |
|---|---:|---:|---|
| Open vias touching/inside `JINT_L` / `JINT_R` pads | `18` (`14` L + `4` R) | **`0`** (`0` L + `0` R) | **PASS** |
| Other vias with `0 < d_cu < 0.30 mm` to any `JINT` pad | `3` (all on `JINT_L`) | **`0`** | **PASS** |
| Min copper distance (any via ↔ any `JINT` pad) | `0.0000 mm` | **`0.3177 mm`** (`MUX_OUT_B @(84.250, 95.050)` ↔ `JINT_L.4`) | **PASS (≥ 0.30 mm)** |
| Min solder-mask dam (`0.00 mm` board / `0.05 mm` fab exp.) | `0.0000 mm` | **`0.3177 mm` / `0.2177 mm`** (`≥ 0.10 mm` fab min) | **PASS** |
| Total vias on Main board | `309` | **`303`** (`−6` net vias; dead/redundant stubs removed) | **IMPROVED** |
| New vias touching/inside non-JINT SMD pads | `0` (`46` base) | **`0`** (`46` unchanged) | **PASS** |
| Pad-level connectivity (`42/42` named nets, exact Shapely) | `42/42`, `0` opens | **`42/42`, `0` opens** | **PASS** |
| KiCad DRC `unconnected` / `shorting` / `crossing` | `0` / `0` / `0` | **`0` / `0` / `0`** | **PASS** |
| KiCad DRC total (`clearance` / `track_dangling` / `via_dangling`) | `526–527` (`398–399` / `63` / `14`) | **`524–526`** (`398–400`\* / `61` / `14`) | **PASS / IMPROVED** |
| KiCad ERC (`wmain.kicad_sch`) | `0` violations | **`0` violations** | **PASS** |
| Schematic ↔ PCB parity (`RefDes` & footprints) | `57/57`, `0` diffs | **`57/57`, `0` diffs** | **PASS** |
| Reviewer clearance census: Copper `< 0.20 mm` (outside MFF) | `222` | `222` (**NEW: `0`**, **WORSENED: `0`**) | **PASS** |
| Reviewer clearance census: Hole-to-Hole `< 0.25 mm` | `2` | `2` (**NEW: `0`**, **WORSENED: `0`**) | **PASS** |
| Reviewer clearance census: Hole-to-Foreign-Cu `< 0.25 mm` | `9` | `9` (**NEW: `0`**, **WORSENED: `0`**) | **PASS** |
| Copper containment (`checks/copper_containment.py`) | `PASS` (`0` cross, `0` touch, `31` CLOSE) | **`PASS`** (`0` cross, `0` touch, exact same `31` CLOSE) | **PASS** |
| Drill containment (crossing / `< 0.50 mm` CLOSE) | `0` / `0` | **`0` / `0`** | **PASS** |
| Keep-outs (`TRACKPAD`, `ANTENNA`, `MH21`, `HOLE_RESERVATION`) | `0` hits | **`0` hits** | **PASS** |
| `JINT_L` (`OVERLAP14M`) / `JINT_R` (`OVERLAP14`) blocks | Baseline | **Byte-identical** | **PASS** |
| `Edge.Cuts` (`12` graphic items) | Baseline | **Byte-identical** | **PASS** |
| Footprint moves | `0` | **`0`** | **PASS** |
| `In1.Cu` `GND` zone fill | `1` island (`2328.76 mm²`) | **`1` island (`2331.34 mm²`)**, all relocated `GND` vias landed | **PASS** |

### File SHA-256 Hashes (Installed Paths)

| File | Base (`e787b1c9e`) SHA-256 | Final (`2041d3dd6`) SHA-256 | Status |
|---|---|---|---|
| `wmain.kicad_pcb` | `3a053f8c37af5c7c74939b4ab754207c978cf149be474af1bc9aa6c606bbafe7` | `7d7a8c20ca749d2a7b3dca4bd631015358a360f8e62b38e481f72ab6f1205779` | Updated (`8cb7e3a43` → `2041d3dd6`) |
| `wmain.kicad_pro` | `39523b6f02ef0b83d93d9661fa86e729052b3c87a1ae1e4ec49d577483348f83` | `39523b6f02ef0b83d93d9661fa86e729052b3c87a1ae1e4ec49d577483348f83` | **Unchanged** |
| `wmain.kicad_sch` | `e4fdf32832527af3481aeb1c5adcae166d9fda1ff3b36b383569b0c8e42e9c0b` | `e4fdf32832527af3481aeb1c5adcae166d9fda1ff3b36b383569b0c8e42e9c0b` | **Untouched** |

---

## 2. Independent Baseline Re-Measurement (Verification Invariant 1)

Running exact Shapely polygon extraction (`pad.TransformShapeToPolygon` vs `0.60/0.30 mm` through-via copper circles) on base `wmain.kicad_pcb` (`3a053f8c…`) **confirmed 100%** of the Wing pass §6 inventory:

1. **18 open vias touching/inside `JINT_L` / `JINT_R` pads — CONFIRMED:**
   - **`JINT_L` (14 vias):** `GND` ×7 across 6 pads (`JINT_L.1` ×3, `.3`, `.5`, `.7`, `.11`, `.13`), `MUX_OUT_B` (`.4`), `MUX_EN0` (`.8`), `MUX_A2` (`.9`), `MUX_A1` (`.10`), `MUX_A0` (`.12`), `HALL_3V3` (`.14`). Every one had its drill center and copper barrel directly inside the pad (`d_ctr = 0.0000 mm`, `d_drl = 0.0000 mm`, copper overlap `0.1601–0.2827 mm²`).
   - **`JINT_R` (4 vias):** `MUX_OUT_C` (`.2`), `MUX_OUT_B` (`.4`), `MUX_OUT_A` (`.6`), `MUX_EN1` (`.8`). Every one had `d_ctr = 0.0000 mm`, `d_drl = 0.0000 mm`, copper overlap `0.1598–0.1745 mm²`. (All 6 `JINT_R` `GND` pads already exited west on `B.Cu` to clean outside vias at `d_cu = 1.806 mm`.)
2. **Additional finding — 3 pre-existing near-JINT vias with `0 < d_cu < 0.30 mm` (all on `JINT_L`):**
   - `HALL_3V3 @(84.175, 94.825)` at `d_cu = 0.2012 mm` from `JINT_L.4` — topological trace proved this via and the inside-`JINT_L.14` `HALL_3V3` via `@(84.600, 82.650)` formed an isolated 19-segment dead dangling stub (`F.Cu` 16 segs + `In2.Cu` 3 segs; `JINT_L.14` already routed out east on `B.Cu`).
   - `MUX_A2 @(85.525, 87.925)` at `d_cu = 0.2098 mm` from `JINT_L.10` — fed `JINT_L.9` `B.Cu` ↔ `In2.Cu` (going to `JINT_R.9`).
   - `MUX_A1 @(83.350, 99.425)` at `d_cu = 0.2898 mm` from `JINT_L.1` — `0.0102 mm` shy of the `0.30 mm` dam target.
3. **Topology audit of redundant inside vias:**
   - All 3 inside `JINT_L.1 [GND]` vias (`(81.050, 98.050)`, `(81.050, 98.700)`, `(82.709, 98.429)`) were redundant for `JINT_L.1` connectivity (`JINT_L.1` already connected east on `B.Cu` to existing outside `GND` vias `@(84.000, 97.400)` at `d_cu = 0.5207 mm` and `@(85.128, 99.059)` at `d_cu = 1.9446 mm`); their `F.Cu` (`14` segs to `JINT_L.7`) and `In2.Cu` (`4` segs to `JINT_L.3`) jumpers had zero pads attached.
   - `JINT_L.12 [MUX_A0]` already exited east on `B.Cu` to existing clean via `@(87.125, 84.675)` (`d_cu = 1.1733 mm`), so deleting its inside via `@(82.950, 84.925)` required only reconnecting `In2.Cu` directly into `@(87.125, 84.675)` (0 new vias).

---

## 3. Per-Via Disposition Table (All 18 Inside-JINT + 3 Near-JINT Vias)

All relocated and added vias use the board's standard `0.60 / 0.30 mm` (`VIATYPE_THROUGH`) geometry. Dam distances are reported both at the board's `0.00 mm` solder-mask expansion setting (`d_cu`, exact Shapely via-copper to nearest `JINT` pad) and under conservative `0.05 mm` JLCPCB mask expansion on both pad and via (`d_cu − 0.10 mm`, worst-case untented; board has `TentViasFront/Back = True`).

### 3.1 `JINT_R` (East Side — 4/4 Inside Vias Relocated, Commit `8cb7e3a43`)

| # | Pad | Net | Base Via (mm) | Base `d_cu` | Disposition | Final Via(s) (mm) | Final `d_cu` (Nearest Pad) | Dam (`0.00` / `0.05` exp.) | Routing Summary |
|---:|---|---|---|---:|---|---|---:|---:|---|
| 1 | `JINT_R.2` | `MUX_OUT_C` | `(120.600, 97.150)` | `0.0000` | **Relocated west + south drop** | `(115.350, 97.340)` + drop `(121.050, 101.000)` | **`1.1517 mm`** (`JINT_R.2`) / **`2.2395 mm`** (`JINT_R.1`) | `1.152 / 1.052 mm` | Placed on existing `JINT_R.2` `B.Cu` exit track; hops east/south on empty `F.Cu` to drop-via (`d_edge = 0.887 mm`) into `In2.Cu` `RFC.1` trunk. |
| 2 | `JINT_R.4` | `MUX_OUT_B` | `(117.700, 95.150)` | `0.0000` | **Relocated west + south drop** | `(115.650, 94.710)` + drop `(119.550, 100.250)` | **`0.3560 mm`** (`JINT_R.4`) / **`1.2171 mm`** (`JINT_R.1`) | `0.356 / 0.256 mm` | Placed on existing `JINT_R.4` `B.Cu` exit track; hops east/south on empty `F.Cu` to drop-via (`d_edge = 2.181 mm`) into `In2.Cu` `RFB.1` trunk. |
| 3 | `JINT_R.6` | `MUX_OUT_A` | `(117.000, 92.700)` | `0.0000` | **Relocated west** | `(114.950, 92.253)` | **`0.5740 mm`** (`JINT_R.6`) | `0.574 / 0.474 mm` | Placed on existing `JINT_R.6` `B.Cu` exit track; connects directly on `In2.Cu` to `(117.150, 97.400)` `RFA.1` trunk (0 extra vias). |
| 4 | `JINT_R.8` | `MUX_EN1` | `(116.375, 90.225)` | `0.0000` | **Relocated west** | `(114.650, 90.450)` *(old F→In2 via `(118.250, 101.250)` removed)* | **`0.5224 mm`** (`JINT_R.8`) | `0.522 / 0.422 mm` | Clean `B.Cu` exit west along pad axis to via; routes east/south on `In2.Cu` straight into existing `(118.250, 101.250)` `In2.Cu` trunk, freeing `F.Cu` over `JINT_R` (−1 net via). |

### 3.2 `JINT_L` (West Side — 14/14 Inside Vias + 3/3 Near Vias Resolved, Commit `2041d3dd6`)

| # | Pad | Net | Base Via (mm) | Base `d_cu` | Disposition | Final Via (mm) | Final `d_cu` (Nearest Pad) | Dam (`0.00` / `0.05` exp.) | Routing Summary |
|---:|---|---|---|---:|---|---|---:|---:|---|
| 5 | `JINT_L.1` | `GND` | `(81.050, 98.050)` | `0.0000` | **Deleted (redundant)** | Existing `(84.000, 97.400)` & `(85.128, 99.059)` | **`0.5207 mm`** (`JINT_L.2`) / **`1.9446 mm`** (`JINT_L.1`) | `0.521 / 0.421 mm` | Deleted inside via + dead `In2.Cu` jumper (`4` segs) & `F.Cu` jumper (`14` segs); clean `B.Cu` exit east to existing outside `GND` vias. |
| 6 | `JINT_L.1` | `GND` | `(81.050, 98.700)` | `0.0000` | **Deleted (redundant)** | Same existing outside `GND` vias | **`0.5207 mm`** / **`1.9446 mm`** | `0.521 / 0.421 mm` | Redundant duplicate inside `JINT_L.1`; removed with dead `F.Cu` jumper. |
| 7 | `JINT_L.1` | `GND` | `(82.709, 98.429)` | `0.0000` | **Deleted (redundant)** | Same existing outside `GND` vias | **`0.5207 mm`** / **`1.9446 mm`** | `0.521 / 0.421 mm` | Redundant duplicate inside `JINT_L.1`; replaced fragmented `B.Cu` staircase with crisp `0.20 mm` trunk. |
| 8 | `JINT_L.3` | `GND` | `(82.250, 95.900)` | `0.0000` | **Relocated east** | `(84.150, 96.050)` | **`0.4104 mm`** (`JINT_L.3`) | `0.410 / 0.310 mm` | `B.Cu` exit east to via landing solidly in `In1.Cu` `GND` plane; `MUX_OUT_C` (`B.Cu`) & `MUX_A1` (`In2.Cu`) routed cleanly through `0.758 mm` gap south of via. |
| 9 | `JINT_L.4` | `MUX_OUT_B` | `(82.275, 94.400)` | `0.0000` | **Relocated east** | `(84.250, 95.050)` | **`0.3177 mm`** (`JINT_L.4`) | `0.318 / 0.218 mm` | `B.Cu` exit east to via; `F.Cu` routed north-west of `JINT_L.5` `GND` via and north-east to existing `(88.450, 86.150)` (`≥ 0.22 mm` clearance to `LED_DRV_L`, `MUX_A2`, `MUX_OUT_C`). |
| 10 | `JINT_L.5` | `GND` | `(83.564, 94.031)` | `0.0000` | **Relocated east** | `(84.650, 93.500)` | **`0.4152 mm`** (`JINT_L.5`) | `0.415 / 0.315 mm` | `B.Cu` exit east to via landing in `In1.Cu` `GND` plane. |
| 11 | `JINT_L.7` | `GND` | `(81.400, 91.075)` | `0.0000` | **Relocated east** | `(85.200, 91.300)` | **`0.5348 mm`** (`JINT_L.7`) | `0.535 / 0.435 mm` | `B.Cu` exit east to via landing in `In1.Cu` `GND` plane (`MUX_OUT_A` `B.Cu` jog nudged east into open field to maintain `> 0.80 mm` clearance). |
| 12 | `JINT_L.8` | `MUX_EN0` | `(81.400, 89.800)` | `0.0000` | **Relocated east** | `(85.450, 90.050)` | **`0.5417 mm`** (`JINT_L.8`) | `0.542 / 0.442 mm` | `B.Cu` exit east to via; `F.Cu` routed west across `JINT_L.8` into existing `(80.750, 90.875)` trunk. |
| 13 | `JINT_L.9` | `MUX_A2` | `(82.025, 88.625)` | `0.0000` | **Merged & relocated east** | `(86.000, 88.450)` | **`0.7887 mm`** (`JINT_L.9`) | `0.789 / 0.689 mm` | Merged with pre-existing near-via `(85.525, 87.925)` into one clean via serving `B.Cu` (`JINT_L.9`), `In2.Cu` (`JINT_R.9`), and `F.Cu` (`U1.9`, passing south-east of `MUX_EN0` & `JINT_L.7` `GND` vias). |
| 14 | `JINT_L.10` | `MUX_A1` | `(83.200, 87.550)` | `0.0000` | **Relocated east** | `(85.950, 87.250)` | **`0.5007 mm`** (`JINT_L.10`) | `0.501 / 0.401 mm` | `B.Cu` exit east to via; `In2.Cu` straight west into existing `(83.200, 87.550)` trunk. |
| 15 | `JINT_L.11` | `GND` | `(83.607, 85.936)` | `0.0000` | **Relocated east** | `(86.350, 85.950)` | **`0.6539 mm`** (`JINT_L.11`) | `0.654 / 0.554 mm` | Deleted dead `1.15 mm` `F.Cu` stub (eliminating 1 DRC `track_dangling`); `B.Cu` exit east to via landing in `In1.Cu` `GND` plane. |
| 16 | `JINT_L.12` | `MUX_A0` | `(82.950, 84.925)` | `0.0000` | **Deleted; reused existing via** | Existing `(87.125, 84.675)` | **`1.1733 mm`** (`JINT_L.13`) | `1.173 / 1.073 mm` | `JINT_L.12` already connected on `B.Cu` to `(87.125, 84.675)`; connected `In2.Cu` `(81.975, 85.925)` directly east into `(87.125, 84.675)` (0 new vias). |
| 17 | `JINT_L.13` | `GND` | `(85.560, 83.764)` | `0.0000` | **Relocated east** | `(86.550, 83.850)` | **`0.4384 mm`** (`JINT_L.13`) | `0.438 / 0.338 mm` | Nudged `HALL_3V3` `B.Cu` jog slightly north to `y = 83.000` (`≥ 0.45 mm` clearance); `B.Cu` exit east to via landing in `In1.Cu` `GND` plane. |
| 18 | `JINT_L.14` | `HALL_3V3` | `(84.600, 82.650)` | `0.0000` | **Deleted (dead dangling stub)** | *(none needed; `B.Cu` exit intact)* | `> 4.4 mm` | N/A | Connected only to dead-end `In2.Cu`→`F.Cu` stub via `(84.175, 94.825)` (eliminated 19 dead segments + 1 DRC `track_dangling`). |
| N1 | *(near `L.4`)* | `HALL_3V3` | `(84.175, 94.825)` | `0.2012` | **Deleted (dead dangling stub)** | *(none needed)* | N/A | N/A | Pre-existing `< 0.30 mm` near-via; sole endpoint of dead 16-seg `F.Cu` + 3-seg `In2.Cu` stub from item 18. |
| N2 | *(near `L.10`)* | `MUX_A2` | `(85.525, 87.925)` | `0.2098` | **Merged into #13** | `(86.000, 88.450)` | **`0.7887 mm`** (`JINT_L.9`) | `0.789 / 0.689 mm` | Pre-existing `< 0.30 mm` near-via; merged cleanly into relocated `JINT_L.9` via #13 (−1 net via). |
| N3 | *(near `L.1`)* | `MUX_A1` | `(83.350, 99.425)` | `0.2898` | **Shifted `+0.025, +0.025 mm`** | `(83.375, 99.450)` | **`0.3234 mm`** (`JINT_L.1`) | `0.323 / 0.223 mm` | Pre-existing `< 0.30 mm` near-via; micro-shifted south-east with `LED_DRV_L` `F.Cu` adjusted to maintain `> 0.20 mm` clearance to both `MUX_A1` and `LED_DRV`. |

---

## 4. Full Main Gate Output (As-Saved Installed Board `7d7a8c20…`)

Verified directly from `hardware/kicad/qualification/issue-292-wmain/wmain.kicad_pcb` after `ZONE_FILLER` refill and git commit `2041d3dd6`:

```text
=== MAIN GATE VERIFICATION: hardware/kicad/qualification/issue-292-wmain/wmain.kicad_pcb ===
  PCB SHA-256: 7d7a8c20ca749d2a7b3dca4bd631015358a360f8e62b38e481f72ab6f1205779
  PRO SHA-256: 39523b6f02ef0b83d93d9661fa86e729052b3c87a1ae1e4ec49d577483348f83 (UNCHANGED)

[1] Invariants:
  JINT footprints: PASS ((footprint "OVERLAP14": BYTE-IDENTICAL; (footprint "OVERLAP14M": BYTE-IDENTICAL)
  Edge.Cuts (12 items): PASS (byte-identical)
  Footprint moves: 0 (PASS)
  Schematic<->PCB parity: 57/57 (PASS)

[2] Strict Pad-Level Connectivity:
  Named nets: 42, open groups: 0 (PASS)

[3] JINT Via Audit (total vias: 303, base: 309):
  Open vias touching/inside JINT_L or JINT_R: 0 (PASS)
  Other vias with 0 < d_cu < 0.30 mm to JINT: 0
  Min copper distance (any via <-> any JINT pad): 0.3177 mm ([MUX_OUT_B] @(84.250,95.050) <-> pad:JINT_L.4[MUX_OUT_B])
  New vias touching/inside non-JINT SMD pads: 0 (total board: 46, base: 46)

[4] Keep-Outs:
  ALL KEEP-OUTS CLEAN (0 hits): PASS

[5] Reviewer Clearance Census (exact STRtree vs base):
  Copper < 0.20 mm (outside MFF): 222 (base 222) | NEW: 0 | WORSENED: 0
  Hole-to-Hole < 0.25 mm:         2 (base 2) | NEW: 0 | WORSENED: 0
  Hole-to-Foreign-Cu < 0.25 mm:   9 (base 9) | NEW: 0 | WORSENED: 0

[6] Copper Containment (checks/copper_containment.py): rc=0
  scanned 3838 copper item-layer shapes on hardware/kicad/qualification/issue-292-wmain/wmain.kicad_pcb
  CROSSING: 0  TOUCHING: 0  CLOSE (<0.5mm): 31
  CONTAINMENT: PASS (zero crossings/touchings)
  Drill containment: CROSSING=0, CLOSE(<0.5mm)=0

[7] KiCad DRC:
  Total violations: 524–526 (524 / 526 across repeat runs on identical 7d7a8c20…), Unconnected items: 0
    annular_width: 1
    clearance: 398–400 (*KiCad 9.0.9 multithreaded RTree ±1–2 jitter on untouched U1 field; 0 DRC hits on any edited track/via)
    copper_edge_clearance: 30
    hole_clearance: 3
    hole_to_hole: 2
    items_not_allowed: 1
    silk_edge_clearance: 2
    silk_over_copper: 9
    silk_overlap: 2
    track_dangling: 61
    via_dangling: 14
    via_diameter: 1

[8] KiCad ERC: 0 violations
```

**Additional cross-checks performed (Verification Invariant 2):**
- **DRC window diff (`x ∈ [77, 90] ∪ [110, 123], y ∈ [80, 102]`):** `0` KiCad DRC violations of any kind on any newly added or modified track/via; window `track_dangling` dropped from `12 → 10` (removing the two dead `GND` / `HALL_3V3` stubs).
- **Containment CLOSE items:** Identical `31` items to base (`28` `JINT_L`/`JINT_R` pads at `0.0163–0.0191 mm` by design, `2` inherited `MUX_A0` `In2.Cu` segments at `0.3878 mm`, and `In1.Cu` `GND` zone island0 at `0.4981 mm`, `area = 2331.34 mm²`).
- **Mating reference:** Because `OVERLAP14` (`JINT_R`) and `OVERLAP14M` (`JINT_L`) S-expression blocks are byte-identical to base `e787b1c9e`, Wing `17R`/`17L` rigid-fit coincidence remains exact (`0.0000022 mm` max error).

---

## 5. PO Decision Points & Follow-Up Notes

1. **No stop-and-report / relaxation items on `JINT_L`/`JINT_R`:** All 18 inside-JINT vias and all 3 pre-existing near-JINT vias were cleanly resolved strictly within routing invariants (`0` footprint moves, `0` clearance relaxations, `min d_cu = 0.3177 mm ≥ 0.30 mm`).
2. **Pre-existing non-JINT SMD via-in-pad count (informational, out of scope):** Main retains `46` unchanged pre-existing vias touching/inside non-JINT SMD pads (primarily under `U1` ISP1807-LR LGA / `U2` QFN fanout); `0` new non-JINT SMD pad hits were introduced.
3. **Manufacturing outputs:** `hardware/kicad/qualification/issue-292-wmain/manufacturing/` (Gerbers, drill files, CPL) was not regenerated in this pass and should be regenerated before whole-set fabrication order.

---

## 6. Token / Usage Reporting

The Antigravity CLI agent runtime does not expose live input/output/cached token counters inside tool outputs during the session; exact session token usage is recorded by the harness in `.mainvias-runtime/result.json` upon completion.
