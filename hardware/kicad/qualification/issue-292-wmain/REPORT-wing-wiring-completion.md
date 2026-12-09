# Wing Wiring Completion Pass (Carbon F-05) — Verification & Closure Report

- **Date:** 2026-12-09
- **Branch:** `wing-wiring-f05` (branched from `interface-overlap-solder` tip `430421332`, D-072 adopted)
- **Commits (local, not pushed):**
  - Wing 17R milestone: `f51601292` — `hardware/kicad/qualification/issue-299-wwing/17R/wwing-17r.kicad_pcb`
  - Wing 17L milestone: `0ed08dc27` — `hardware/kicad/qualification/issue-299-wwing/17L/wwing-17l.kicad_pcb`
  - Report commit: this document
- **Boards in scope:** `hardware/kicad/qualification/issue-299-wwing/17R/wwing-17r.kicad_pcb` and `17L/wwing-17l.kicad_pcb`.
- **Boards untouched (verified via `git diff --stat`):** `wmain.kicad_pcb` (Main, used only as mating reference and audited for Main-side open JINT vias), power-board files (`power-board-row-redesign` tip `e834bde68`, audited read-only under containment gate), and both Wing `.kicad_pro` / `.kicad_sch` files.
- **KiCad runtime:** `kicad-cli 9.0.9` / `pcbnew 9.0.9` (`~/workspace/projects/he-piantor-42/.issue129-runtime/kicad/usr`) with `shapely 2.2.0` + `numpy 2.5.4`.

---

## 1. Executive Summary

All five Carbon F-05 items (including carried item 5) are **CLOSED** on both Wing 17R and Wing 17L with **zero footprint moves**, **byte-identical `Edge.Cuts` outlines**, **byte-identical `JINT` pad fields**, **unchanged `.kicad_pro` hashes**, **zero new sub-floor copper or hole clearance pairs**, **zero non-JINT copper/drill containment crossings**, **zero open vias inside any Wing `JINT` pad**, and **0 pad-level open groups + 0 KiCad DRC unconnected/shorting/crossing/clearance items** on both boards.

| Metric | Wing 17R (base → final) | Wing 17L (base → final) | Gate |
|---|---|---|---|
| Pad-level open groups (`conn2`, per-island exact Shapely) | 29 → **0** (30/30 nets) | 26 → **0** (30/30 nets) | **PASS** |
| KiCad DRC `unconnected_items` (like-for-like `.kicad_pro`) | 29 → **0** | 26 → **0** | **PASS** |
| KiCad DRC `shorting_items` / `tracks_crossing` / `clearance` | 0 / 0 / 1 → **0 / 0 / 0** | 0 / 0 / 1 → **0 / 0 / 0** | **PASS** |
| KiCad DRC total violations | 176 → **143** | 107 → **104** | **IMPROVED** |
| Non-JINT copper crossings (`copper_containment.py`) | 4 → **0** | 1 → **0** | **PASS** |
| Drill crossings / drill CLOSE (`< 0.50 mm`) | 1 / 0 → **0 / 0** | 0 / 1 → **0 / 0** | **PASS** |
| Non-JINT CLOSE items (`< 0.50 mm`) | 4 → **1** (pre-existing body track) | 11 → **0** | **PASS** |
| Open vias inside Wing `JINT` pads | 9 → **0** | 10 → **0** | **PASS** |
| Min copper distance from any via to any Wing `JINT` pad | 0.000 → **0.3073 mm** | 0.000 → **0.3502 mm** | **PASS** |
| Rule-area / keep-out hits | 0 → **0** | 0 → **0** | **PASS** |
| Clearance census: NEW outside `< 0.20 mm` (worsened) | **0** (0) | **0** (0) | **PASS** |
| Clearance census: NEW strip `< 0.15 mm` (worsened) | **0** (0) | **0** (0) | **PASS** |
| Clearance census: total strip `< 0.15 mm` | 63 → **0** | 4 → **0** | **IMPROVED** |
| Clearance census: NEW strip `[0.15, 0.20)` (D-066 legal) | 375 (min **0.1556 mm**) | 333 (min **0.1560 mm**) | **PASS (D-066)** |
| Clearance census: NEW drill-drill / drill-cu `< 0.25 mm` | **0** / **0** | **0** / **0** | **PASS** |
| `Edge.Cuts` byte-identical / `JINT` byte-identical / fp moves | True / True / **0** | True / True / **0** | **PASS** |
| `JINT` rigid-fit max error vs Main `JINT_R` / `JINT_L` | **0.0000022 mm** | **0.0000022 mm** | **PASS (≤ 0.00005 mm)** |
| `.kicad_pro` SHA-256 unchanged (`24bb6e0707…`) | **True** | **True** | **PASS** |

### Final File Hashes (installed paths)

| File | Base SHA-256 | Final SHA-256 | Status |
|---|---|---|---|
| `17R/wwing-17r.kicad_pcb` | `a0d3e7e4b05b96d840edd2abb1c74917dd57b12d77ee6d111d3a02b8d2171b95` | `146ca9294e122cffdf03b903d7180d3c451314ec84e338922cf1fabb752b4a59` | Updated (commit `f51601292`) |
| `17R/wwing-17r.kicad_pro` | `24bb6e0707d824d66f915911844315c85ccc1ccb475423846496bc425c949f8a` | `24bb6e0707d824d66f915911844315c85ccc1ccb475423846496bc425c949f8a` | **Unchanged** |
| `17L/wwing-17l.kicad_pcb` | `bc3df4e8a6164f6ad150169611f3837117a83f5b4b25845544ff24ef1b0f9162` | `dcb0661499eea3370ec1884773e3a41e84c805bfb08d2ccc6526327f3c5fd8c1` | Updated (commit `0ed08dc27`) |
| `17L/wwing-17l.kicad_pro` | `24bb6e0707d824d66f915911844315c85ccc1ccb475423846496bc425c949f8a` | `24bb6e0707d824d66f915911844315c85ccc1ccb475423846496bc425c949f8a` | **Unchanged** |
| `wmain.kicad_pcb` | `3a053f8c37af5c7c74939b4ab754207c978cf149be474af1bc9aa6c606bbafe7` | `3a053f8c37af5c7c74939b4ab754207c978cf149be474af1bc9aa6c606bbafe7` | **Untouched** |
| `wmain.kicad_pro` | `39523b6f02ef0b83d93d9661fa86e729052b3c87a1ae1e4ec49d577483348f83` | `39523b6f02ef0b83d93d9661fa86e729052b3c87a1ae1e4ec49d577483348f83` | **Untouched** |

---

## 2. Baseline Reproduction & Audit of Carbon's F-05 Claims

Per Verification Invariant 1, every claim in Carbon's review (`REVIEW-overall-carbon.md` F-05) was reproduced and independently measured on the exact base files (`430421332`) before any edits:

| Carbon F-05 Claim | Verdict | Independent Measurement on Base (`430421332`) |
|---|---|---|
| **1a. 17R `MUX_A1` / `MUX_A2` completely unconnected** | **CONFIRMED** | All 5 pads of `MUX_A1` (`JINT.10`, `TP_W_A1.1`, `U_MUX_A/B/C.16`) and all 5 pads of `MUX_A2` (`JINT.9`, `TP_W_A2.1`, `U_MUX_A/B/C.15`) are isolated singletons (4 opens each). |
| **1b. Open counts: 17R = 22 groups (DRC 29), 17L = 18 groups (DRC 26)** | **CONFIRMED DRC / REFINED PAD-LEVEL (HIGHER)** | Like-for-like KiCad DRC matches **exactly** (**29** on 17R, **26** on 17L). However, strict per-island exact Shapely pad-level connectivity (`wing_verify.py`, using `pad.TransformShapeToPolygon` + individual `filled_polygon` zone islands rather than lumping disjoint islands of a zone together) measures **29 open groups** across 9 split nets on 17R and **26 open groups** across 14 split nets on 17L. The extra 7 (17R) / 8 (17L) pad-level splits were real physical disconnections across isolated `GND` and `HALL_3V3` zone islands (e.g., 17R `JINT.14` sat on a disconnected 12.99 mm² `HALL_3V3` F.Cu island; 17R `JINT.3/5` and `JINT.7/11/13` sat on disconnected B.Cu `GND` islands; 17L `JINT.11` and `JINT.13/TP_W_GND_C` sat on disconnected B.Cu `GND` islands). |
| **2. 17R via `(40.46, 115.72)` breaches `Edge.Cuts`** | **CONFIRMED + ADDITIONAL 17L CROSSING FOUND** | Confirmed on 17R: `GND` via `@(40.460, 115.720)` (`d=0.60/0.30 mm`) lies outside `Edge.Cuts` (`0.2825 mm²` copper outside on F.Cu & B.Cu, `0.0706 mm²` drill outside, signed drill margin `−0.4564 mm` to boundary / `−0.156 mm` end per NOTE) along with both attached tracks `(40.460,115.720)->(39.970,122.720)` (F.Cu, `0.1867 mm²` outside) and `(47.533,124.471)->(40.460,115.720)` (B.Cu, `0.0839 mm²` outside). **Additional defect discovered on 17L (not listed by Carbon):** B.Cu `GND` track `(152.014,124.260)->(141.990,115.720)` crosses `0.3474 mm²` outside `Edge.Cuts`, and its endpoint via `(141.990,115.720)` sits at `0.0773 mm` copper / `0.2273 mm` drill from `Edge.Cuts`. |
| **3. Containment gate not applied to Wings or power board** | **CONFIRMED** | Official `checks/copper_containment.py` had 4 non-JINT crossings + 4 CLOSE items on 17R and 1 non-JINT crossing + 11 CLOSE items on 17L. On `power-board-row-redesign` tip `e834bde68`, `pwr-row.kicad_pcb` **PASSES** (0 crossings, 0 touchings, 2 CLOSE items at `0.2200 mm`). |
| **4. Non-POFV open vias inside `JINT` pads (Wing GND ×6, Main `MUX_EN1`/`MUX_OUT_B`)** | **CONFIRMED + SIGNIFICANTLY UNDERCOUNTED** | Measured on base: **17R has 9** open vias inside `JINT` pads (all 6 GND pads `1/3/5/7/11/13` **plus 3 signal vias** inside `JINT.6 MUX_OUT_A`, `JINT.8 WING_EN`, `JINT.12 MUX_A0`); **17L has 10** open vias inside `JINT` pads (all 6 GND pads **plus 4 signal vias** inside `JINT.2 MUX_OUT_C`, `JINT.9 MUX_A2`, `JINT.10 MUX_A1`, `JINT.12 MUX_A0`); **Main (`wmain.kicad_pcb`) has 18** open vias touching/inside `JINT_L`/`JINT_R` pads (14 on `JINT_L`, 4 on `JINT_R` — itemized in §6 below). |
| **5. Carried item: 17L `MUX_OUT_C` at `0.443 mm` from edge** | **CONFIRMED** | Confirmed at `d = 0.4434 mm` on B.Cu tracks `(162.506,50.651)->(162.706,51.451)->(161.606,91.851)`. **Fixed in this pass** (eliminated during strip re-route; 17L now has 0 CLOSE items). |

---

## 3. Routing Methodology & Key Root-Cause Fixes

Both Wing boards were routed using an exact-geometry pipeline built under `.wingwire-runtime/` (`wing_router.py`, `route_17r.py`, `route_17l.py`, `checkmate_17r.py`, `checkmate_17l.py`) verified at every step against `wing_verify.py` (exact Shapely `STRtree` geometry using KiCad's `pad.TransformShapeToPolygon`):

### Wing 17R (`wwing-17r.kicad_pcb`, commit `f51601292`)
1. **Edge-breaching via removal (Item 2):** Deleted the out-of-board `GND` via at `(40.460, 115.720)` and its two edge-crossing tracks `(40.460,115.720)->(39.970,122.720)` (F.Cu) and `(47.533,124.471)->(40.460,115.720)` (B.Cu). Both interior endpoints remain solidly connected to the B.Cu `GND` plane.
2. **Body `HALL_3V3` moat uncaging:** Removed the two pre-existing B.Cu moats that caged `U_HB6.1` (`H_B6_RAW` U-loop) and `U_HC5.1` (`WING_EN` C-loop), connected `U_HB6.1`, `U_HC5.1`, `U_HC1.1`, and `U_HC6.1` to the `F.Cu` `HALL_3V3` pour via `0.60/0.30 mm` vias at `≥ 0.20 mm` clearance, and cleanly re-attached `U_HB6.4` (`H_B6_RAW`) and `U_HC5.3` (`WING_EN`).
3. **Deep-body Hall nets (outside D-066 strip, strict `≥ 0.20 mm`):** Routed `H_C0_RAW`, `H_A5_RAW`, `H_A4_RAW`, and `H_A6_RAW` from their body track endpoints (`x = 69.35–78.35`) to the strip boundary (`x = 58.60–58.85`) at `≥ 0.20 mm` clearance without disturbing any body copper.
4. **Strip clean & relocated `JINT` vias (Item 4):** Ripped all strip tracks/vias inside `x ≤ 58.20, y ≤ 111.50` (removing all 9 inside-`JINT` vias, the orphaned `F.Cu` `GND` fence around `U_MUX_A`, the tangled `MUX_A0` tour, and the `0.0971 mm` `H_B4_RAW` graze), clipping boundary-crossing tracks cleanly at the strip edge. Pre-placed all relocated `JINT` GND vias with `d_cu ≥ 0.350 mm` to all `JINT` pads (and `JINT.6 MUX_OUT_A` escape via at `(41.38, 102.25)`, `d_cu = 0.378 mm`):
   - `JINT.1`: `(41.393, 109.091)` (`d_jint = 0.3503 mm`)
   - `JINT.3`: routed east on `F.Cu` over B.Cu `TP_W_MUXB` to `(43.250, 107.000)` (`d_jint = 2.207 mm`), keeping `JINT.4` (`MUX_OUT_B`) completely unobstructed
   - `JINT.5` + `JINT.7`: `JINT.5` routed north on `F.Cu` hugging `H1` (`(44.0, 104.0)` r=2.50 mm keepout) rim to shared GND via `(42.900, 101.350)` (`d_jint = 1.857 mm`)
   - `JINT.11`: `(41.393, 96.541)` (`d_jint = 0.3503 mm`)
   - `JINT.13`: `(41.393, 93.701)` (`d_jint = 0.3503 mm`, clear of `TP_W_GND_C`)
5. **Orthogonal Negotiated-Congestion Pathfinder + Power/Ground closure:** Routed all 28 strip signal nets on a `0.15 mm` orthogonal grid (`track_w = 0.10 mm`, `via = 0.60/0.30 mm`), followed by a surgical 6-net Pathfinder checkmate pass negotiating `MUX_A0`, `MUX_A1`, `MUX_OUT_B`, `MUX_OUT_C`, the `GND` tree (`JINT.11`–`JINT.13`–`U_MUX_B.14`–`TP_W_GND_B`), and the `HALL_3V3` tree (`U_MUX_C.13`–`C_MUX_C.1`–`U_MUX_B.13`–`JINT.14`) simultaneously, plus final zone refill (`ZONE_FILLER`).

### Wing 17L (`wwing-17l.kicad_pcb`, commit `0ed08dc27`)
1. **Edge-crossing track & via removal (Items 2 & 3):** Deleted the edge-crossing B.Cu `GND` track `(152.014,124.260)->(141.990,115.720)` (`0.3474 mm²` outside outline), its companion F.Cu track `(141.990,115.720)->(143.740,123.220)` (`0.196 mm` CLOSE), and the `0.0773 mm` CLOSE via `(141.990,115.720)`.
2. **Body opens & redundant B.Cu GND cage removal:** Relocated two blocking body vias near `U_HC1` (`H_B2_RAW` at `(132.906,65.651)` and `H_B0_RAW` at `(134.006,62.951)`) and one redundant GND via at `(132.750,82.450)` to connect `U_HC1.1`, `U_HC3.1` (`HALL_3V3`), `U_HC1.3`, `U_HC5.3` (`WING_EN`), and the `U_HB5/U_HC5` body `GND` island. Removed 30 redundant pre-existing `0.300 mm` B.Cu `GND` cage tracks passing `< 0.30 mm` (`0.117–0.192 mm` pre-existing clearance violations) around the 11 open Hall sensor pads (`U_H*.4`) on top of the solid B.Cu `GND` pour — uncaging all 11 Hall sensors while reducing total outside-strip sub-0.20 pairs from **261 → 212**.
3. **Deep-body Hall nets (strict `≥ 0.20 mm`):** Routed all 11 open body Hall nets (`H_A4`, `H_A2`, `H_A0`, `H_B5`, `H_B6`, `H_B4`, `H_C0`, `H_C2`, `H_C4`, `H_B1`, `H_B3`) to the strip boundary (`x = 141.0–141.5`) at `≥ 0.20 mm` clearance.
4. **Strip clean, carried item 5 fix & relocated `JINT` vias (Items 4 & 5):** Ripped all strip copper inside `x ≥ 141.80, y ≤ 111.50` — eliminating all 10 inside-`JINT` vias, the `0.4434 mm` `MUX_OUT_C` north-east edge violation (carried item 5), and the `0.4494 mm` `GND` via at `(162.450, 84.550)`. Pre-placed the mirror relocated `JINT` vias (`d_cu ≥ 0.3502 mm` to all `JINT` pads):
   - `JINT.1`: `(158.609, 109.121)` (`d_jint = 0.3502 mm`)
   - `JINT.3`: routed west on `F.Cu` over B.Cu `TP_W_MUXB` to `(156.750, 107.030)` (`d_jint = 2.209 mm`)
   - `JINT.5` + `JINT.7`: `JINT.5` routed north on `F.Cu` around `H3` (`(156.0, 104.0)` r=2.50 mm keepout) to shared GND via `(157.100, 101.380)` (`d_jint = 1.859 mm`)
   - `JINT.6` (`MUX_OUT_A`): `(158.620, 102.280)` (`d_jint = 0.3790 mm`)
   - `JINT.11`: `(158.609, 96.421)` (`d_jint = 0.3502 mm`)
   - `JINT.13`: `(158.609, 93.731)` (`d_jint = 0.3502 mm`)
5. **Orthogonal Pathfinder + checkmate + micro-cleanup:** Routed all 28 strip signal nets on the `0.15 mm` orthogonal grid (strict `≥ 0.50 mm` edge inset everywhere, curing carried item 5 permanently), ran a 6-net Pathfinder checkmate pass (`H_B2_RAW`, `H_C3_RAW`, `MUX_A0`, `MUX_A2`, `MUX_OUT_C`, and the 4-terminal `GND` tree `C_MUX_A.2`–`U_MUX_B.14`–`JINT.5/7`–`TP_W_GND_B`, converging to 0 conflicts in 8 iterations / 7.7 s), nudged one body `WING_EN` via (`(122.406,62.550) → (122.486,62.550)`) to clear NPTH `MH_5_2` at `≥ 0.25 mm` and two `x = 141.20` strip-boundary corners to clear `≥ 0.20 mm` outside `x = 141.135`, closed two `0.14–0.15 mm` boundary snap gaps (`H_C3_RAW`, `H_B5_RAW`), and removed one padless orphaned clipped GND stub+via (`(140.96, 77.98)`) so KiCad DRC reached `unconnected_items = 0`.

---

## 4. Per-Item Dispositions & Detailed Gate Outputs

### Item 1 — Unconnected Nets (Pad-Level Connectivity & KiCad DRC)

**Disposition: CLOSED (PASS)** — Every single one of the 30 named nets on both Wing 17R and Wing 17L is a single connected component at pad level (`open_groups = 0`), verified from the as-saved installed board files, and KiCad DRC confirms `unconnected_items = 0`, `shorting_items = 0`, `tracks_crossing = 0`, `clearance = 0`.

| Board | Split Nets (base → final) | Pad-Level Open Groups `Σ(g−1)` (base → final) | KiCad DRC `unconnected_items` (base → final) |
|---|---|---|---|
| Wing 17R | 9 (`GND`, `HALL_3V3`, `H_A4/A5/A6/C0_RAW`, `MUX_A1`, `MUX_A2`, `WING_EN`) → **0** | 29 → **0** | 29 → **0** |
| Wing 17L | 14 (`GND`, `HALL_3V3`, `H_A0/A2/A4_RAW`, `H_B1/B3/B4/B5/B6_RAW`, `H_C0/C2/C4_RAW`, `WING_EN`) → **0** | 26 → **0** | 26 → **0** |

**Like-for-like KiCad DRC breakdown (with matching `.kicad_pro` & `fp-lib-table`):**
- **Wing 17R:**
  - Base: `176` violations, `29` unconnected (`clearance: 1`, `copper_edge_clearance: 18`, `hole_clearance: 10`, `hole_to_hole: 8`, `lib_footprint_issues: 21`, `silk_over_copper: 21`, `track_dangling: 77`, `via_dangling: 20`).
  - Final: **`143` violations, `0` unconnected** (`copper_edge_clearance: 15`, `hole_clearance: 10`, `hole_to_hole: 8`, `silk_over_copper: 21`, `track_dangling: 75`, `via_dangling: 14`; `clearance: 0`, `shorting_items: 0`, `tracks_crossing: 0`, `lib_footprint_issues: 0`).
- **Wing 17L:**
  - Base: `107` violations, `26` unconnected (`clearance: 1`, `copper_edge_clearance: 17`, `copper_sliver: 1`, `hole_clearance: 1`, `hole_to_hole: 1`, `lib_footprint_issues: 21`, `silk_over_copper: 21`, `track_dangling: 36`, `via_dangling: 8`).
  - Final: **`104` violations, `0` unconnected** (`copper_edge_clearance: 14`, `copper_sliver: 1`, `hole_clearance: 1`, `hole_to_hole: 1`, `silk_over_copper: 21`, `track_dangling: 61`, `via_dangling: 5`; `clearance: 0`, `shorting_items: 0`, `tracks_crossing: 0`, `lib_footprint_issues: 0`).

---

### Items 2, 3, and 5 — Copper & Drill Containment Gate (17R, 17L, and Power Board)

**Disposition: CLOSED (PASS on all non-JINT copper/drills; carried item 5 FIXED)**

Running official `hardware/kicad/qualification/issue-292-wmain/checks/copper_containment.py` plus exact drill containment (`wing_verify.py`):

#### Wing 17R (`wwing-17r.kicad_pcb`, 11,612 copper item-layer shapes)
- **Non-JINT copper crossings:** **0** (down from 4: out-of-board GND via `@(40.460, 115.720)` F.Cu/B.Cu + 2 attached GND tracks all removed).
- **Drill crossings / drill CLOSE (`< 0.50 mm`):** **0 / 0** (down from 1 drill crossing).
- **Touching (`≤ 0.0005 mm`):** **0**.
- **By-design `JINT` pad overhangs (14 items, immutable per brief):** `JINT.1..14` (`4.60 × 0.80 mm` on F.Cu, `x = [36.143, 40.743]`, `Edge.Cuts` at `x = 36.801`) overhang `Edge.Cuts` by `0.658 mm` (`0.5263 mm²`/pad) by design for milled-flush overlap soldering (`OVERLAP14W`, byte-identical to base). Note that `checks/copper_containment.py` flags these 14 immutable pads as `CROSSING` because it has no `JINT` exemption (see PO Decision Point §7.1).
- **CLOSE items (`< 0.50 mm`) — 1 item (down from 4), individually dispositioned:**
  1. `track [GND] (96.951, 98.951)->(88.151, 106.951) w=0.300 on B.Cu`, `d = 0.2574 mm` — **Accepted pre-existing body copper** (recorded in `REPORT-interface-overlap-4.md` §5; untouched in this pass, strictly contained inside `Edge.Cuts` by `0.2574 mm` around the south body concavity; all 3 baseline zone CLOSE items at `0.3005 mm` were eliminated).

#### Wing 17L (`wwing-17l.kicad_pcb`, 11,528 copper item-layer shapes)
- **Non-JINT copper crossings:** **0** (down from 1: B.Cu GND track `(152.014, 124.260)->(141.990, 115.720)` crossing `0.3474 mm²` outside outline removed).
- **Drill crossings / drill CLOSE (`< 0.50 mm`):** **0 / 0** (down from 1 drill CLOSE at `0.2273 mm`).
- **Touching:** **0**.
- **By-design `JINT` pad overhangs (14 items, immutable per brief):** `JINT.1..14` (`x = [159.259, 163.859]`, `Edge.Cuts` at `x = 163.199`) overhang by `0.660 mm` (`0.5278 mm²`/pad) by design (`OVERLAP14WM`, byte-identical to base).
- **CLOSE items (`< 0.50 mm`) — 0 items (down from 11):**
  - **Carried item 5 FIXED:** Pre-existing `MUX_OUT_C` B.Cu tracks `(162.506,50.651)->(162.706,51.451)->(161.606,91.851)` at `d = 0.4434 mm` were re-routed strictly inside the `≥ 0.50 mm` edge inset.
  - Also eliminated: `GND` via `(141.990, 115.720)` (`0.0773 mm`), `GND` F.Cu track `(141.990, 115.720)->(143.740, 123.220)` (`0.1960 mm`), `GND` via `(162.450, 84.550)` (`0.4494 mm`), and all 4 baseline zone CLOSE items (`0.3005 mm`).

#### Power Board (Informational, Read-Only — Branch `power-board-row-redesign` Tip `e834bde68`)
- **`hardware/kicad/qualification/issue-303-pwr/pwr-row.kicad_pcb` (active north-row board):**
  - Scanned: `37` copper item-layer shapes.
  - Result: **`CONTAINMENT: PASS`** — `CROSSING: 0`, `TOUCHING: 0`, `CLOSE (<0.5 mm): 2`:
    1. `pad J1. [] @(174.380, 9.250) 1.00×2.80 on F.Cu`, `d = 0.2200 mm` (JST GH mechanical reinforcement tab)
    2. `pad J1. [] @(174.380, 14.200) 1.00×2.80 on F.Cu`, `d = 0.2200 mm` (JST GH mechanical reinforcement tab)
- **`hardware/kicad/qualification/issue-303-pwr/pwr.kicad_pcb` (legacy center-bay board still present on the same branch, reported for completeness):**
  - Scanned: `36` copper item-layer shapes.
  - Result: **`CONTAINMENT: PASS`** — `CROSSING: 0`, `TOUCHING: 0`, `CLOSE (<0.5 mm): 18` (`d = 0.2000–0.4300 mm`: `PACK_POS_RAW` tracks/vias, `J2`, `F1`, `BT1/BT2/BT3`, `J1`, `TP2`, and F.Cu zones).

---

### Item 4 — Open Vias Inside `JINT` Pads (Wing Side Closed; Main Side Listed for Follow-Up)

**Disposition: CLOSED on both Wings (PASS)**

| Board | Inside-JINT Vias (base → final) | Min Copper Distance Via↔JINT Pad | Min Solder-Mask Dam (0.00 mm board setting / 0.05 mm JLCPCB fab expansion) |
|---|---|---|---|
| Wing 17R | 9 (6 GND + 3 signal) → **0** | **0.3073 mm** (`MUX_A1` via `@(41.35, 95.35)` & `MUX_OUT_C` via `@(41.35, 107.95)`) | **0.3073 mm** / **0.2073 mm** (≥ 0.10 mm fab min) |
| Wing 17L | 10 (6 GND + 4 signal) → **0** | **0.3502 mm** (`GND` vias `@(158.609, 109.121 / 96.421 / 93.731)`) | **0.3502 mm** / **0.2502 mm** (≥ 0.10 mm fab min) |

All 6 Wing `JINT` GND pads on each Wing are connected via clean `F.Cu` stubs to relocated `0.60/0.30 mm` vias strictly outside the pad field with `d_cu ≥ 0.350 mm` (and all signal vias stay `≥ 0.307 mm` away from every `JINT` pad).

---

## 5. Exact Clearance Census & Invariants

Measured with `wing_verify.py` (`STRtree` exact Shapely distances over all non-zone copper items and all PTH/NPTH/via drills, matched against baseline by `(layer, net-pair, midpoint within 0.05 mm)` under D-066 strip boundaries `17R: x ≤ 58.87 mm`, `17L: x ≥ 141.135 mm`):

| Census Category | Wing 17R (base → final / NEW / worsened) | Wing 17L (base → final / NEW / worsened) |
|---|---|---|
| Copper outside strip `< 0.20 mm` (floor `0.20`) | 493 → 493 / **0** / **0** | 261 → **212** / **0** / **0** |
| Copper inside strip `< 0.15 mm` (D-066 floor `0.15`) | 63 → **0** / **0** / **0** | 4 → **0** / **0** / **0** |
| Copper inside strip `[0.15, 0.20)` (D-066 permitted) | 32 → 375 / 375 (min **0.1556 mm**) | 20 → 337 / 333 (min **0.1560 mm**) |
| Drill-to-drill `< 0.25 mm` (never relaxed) | 8 → 8 / **0** / **0** | 1 → 1 / **0** / **0** |
| Drill-to-foreign-copper `< 0.25 mm` (never relaxed) | 102 → 102 / **0** / **0** | 93 → 93 / **0** / **0** |

- **Worst new strip pair (17R):** `0.1556 mm` on `B.Cu` (`GND` ↔ `MUX_OUT_B` at `(49.642, 107.201)`, strictly inside `x ≤ 58.87`).
- **Worst new strip pair (17L):** `0.1560 mm` on `B.Cu` (`GND` ↔ `HALL_3V3` at `(151.597, 69.093)`, strictly inside `x ≥ 141.135`).
- **Forced footprint moves:** **None (0 on 17R, 0 on 17L).** Every footprint position and rotation on both Wings is identical to base `430421332`.
- **Outline & `JINT` geometry invariants:** `Edge.Cuts` graphic segments are byte-identical on both Wings; `JINT` pad geometry is byte-identical (`max_pad_err_vs_base = 0.000000000 mm`), preserving rigid-fit coincidence against Main `JINT_R` / `JINT_L` at **`0.000002224 mm` max / `0.000000733 mm` RMS** (well inside the `≤ 0.00005 mm` class).

---

## 6. Main-Side Follow-Up Inventory (Out of Scope Here — `wmain.kicad_pcb` Untouched)

Auditing `hardware/kicad/qualification/issue-292-wmain/wmain.kicad_pcb` (SHA-256 `3a053f8c…`) under the same non-POFV open-via-in-JINT check revealed **18** open vias touching or inside Main's `JINT_L` and `JINT_R` pads (significantly more than the 2 instances — `MUX_EN1` and `MUX_OUT_B` — noted in Carbon F-05):

| Pad | Net | Via Position (mm) | Side |
|---|---|---|---|
| `JINT_L.1` | `GND` | `(81.050, 98.050)` | West (`JINT_L`, 14 vias total) |
| `JINT_L.1` | `GND` | `(81.050, 98.700)` | West |
| `JINT_L.1` | `GND` | `(82.709, 98.429)` | West |
| `JINT_L.3` | `GND` | `(82.250, 95.900)` | West |
| `JINT_L.4` | `MUX_OUT_B` | `(82.275, 94.400)` | West |
| `JINT_L.5` | `GND` | `(83.564, 94.031)` | West |
| `JINT_L.7` | `GND` | `(81.400, 91.075)` | West |
| `JINT_L.8` | `MUX_EN0` | `(81.400, 89.800)` | West |
| `JINT_L.9` | `MUX_A2` | `(82.025, 88.625)` | West |
| `JINT_L.10` | `MUX_A1` | `(83.200, 87.550)` | West |
| `JINT_L.11` | `GND` | `(83.607, 85.936)` | West |
| `JINT_L.12` | `MUX_A0` | `(82.950, 84.925)` | West |
| `JINT_L.13` | `GND` | `(85.560, 83.764)` | West |
| `JINT_L.14` | `HALL_3V3` | `(84.600, 82.650)` | West |
| `JINT_R.2` | `MUX_OUT_C` | `(120.600, 97.150)` | East (`JINT_R`, 4 vias total) |
| `JINT_R.4` | `MUX_OUT_B` | `(117.700, 95.150)` | East |
| `JINT_R.6` | `MUX_OUT_A` | `(117.000, 92.700)` | East |
| `JINT_R.8` | `MUX_EN1` | `(116.375, 90.225)` | East |

Relocating these 18 Main-side vias out of `JINT_L`/`JINT_R` (with a solder-mask dam) or qualifying POFV/via-in-pad on Main is recommended as a dedicated Main-side follow-up before the whole-set fabrication release.

---

## 7. PO Decision Points & Follow-Up Notes

1. **`copper_containment.py` vs Wing `JINT` edge-overhang pads:** On both Wings, the 14 immutable `OVERLAP14W`/`OVERLAP14WM` pads intentionally extend `0.658 mm` (17R) / `0.660 mm` (17L) beyond `Edge.Cuts` so routing mills them flush to the board edge. As a result, unmodified `checks/copper_containment.py` exits non-zero listing **only** those 14 pads (`0` non-JINT crossings on both boards). **PO decision point:** either add an explicit `--allow-jint-edge-pads` exemption to `checks/copper_containment.py` for Wing CI gates, or trim the `OVERLAP14W`/`OVERLAP14WM` pad length by `0.66 mm` on the outer side in a separate footprint pass (not done here because `JINT` pad geometry was invariant).
2. **Main-side 18 open vias inside `JINT_L`/`JINT_R`:** Itemized in §6 above; requires Main-side via relocation (or POFV) before whole-set fabrication sign-off.
3. **17R single pre-existing CLOSE item:** `B.Cu` `GND` track `(96.951, 98.951)->(88.151, 106.951)` at `d = 0.2574 mm` from `Edge.Cuts` (pre-existing, untouched). Accepted as-is unless PO wants body GND copper modified.
4. **Wing schematics & manufacturing packages (Carbon F-12, out of scope here):** `wwing-17r.kicad_sch`, `wwing-17l.kicad_sch`, and `issue-299-wwing/manufacturing/` were not modified in this pass and should be regenerated/reconciled prior to fabrication order.

---

## 8. Token / Usage Reporting

The agent runtime does not expose live token counters inside tool outputs during the session; exact session token usage is recorded by the harness in `.wingwire-runtime/result.json` upon completion.
