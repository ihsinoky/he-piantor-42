# Issue #303 — Power-Board Contact Fix Pass (`pwr-row.kicad_pcb`)

**Status: COMPLETE 2026-12-07. DRAFT — NOT FOR ORDER.**
- **Branch:** `power-board-row-redesign` (from `fa6d92622`)
- **Decision of record:** `docs/decisions.md` **D-065** (PO adoption 2026-12-07 of round-2 study `STUDY-bakeoff2-contact-neon.md` Candidate 1; fin-less butt-contact configuration rejected 2026-12-07; D-064 left reserved)
- **Board file:** `hardware/kicad/qualification/issue-303-pwr/pwr-row.kicad_pcb` — SHA-256 `2f3b40581575b1c5f859a138f10c7df35bd7648256c4be1390623b16563a5785`
- **Project file:** `hardware/kicad/qualification/issue-303-pwr/pwr-row.kicad_pro` — SHA-256 `f0975d4a42fbc9fee5d6f6fc96207ce668bb676e140fca00a5d0bdacb854e071` (**byte-identical** before and after save; differs from `pwr.kicad_pro` in 1 line: `filename` field only)
- **Untouched baselines:** `pwr.kicad_sch` (`07c9f86dc019f8cb02d74bea66b982e645f7e2ecef99cea1020c35409d99b08b`, Stage 1 ERC 0 stands), `pwr.kicad_pcb` bay board (`8b5ca19f8bfbb3b30a448bbe20b062a02650f4ca32e7f1c74cb00c7b4548427a`)
- **Tooling:** `.issue303-runtime/build_row_board_contact_fix.py` (build), `.issue303-runtime/row_board_check.py` (checker), `.issue303-runtime/stack_check.py` (independent 1D/2D stack check), `.issue303-runtime/render_top.py` → `render-pwr-row-top.png`

---

## 1. Summary of Changes & Board-Side Embodiment Choices

All board invariants are preserved: outline **`176.00 × 15.40 × 0.80 mm`** (`asm = local + (−88.00, −62.20)`), pitch **`54.50 mm`**, cell centres `asm (−54.50, −54.50) / (0.00, −54.50) / (+54.50, −54.50)` (all `+` east / `−` west), Fin Slots 1–3 unchanged in `Edge.Cuts`, snap-tongue keep-outs (`local Y [0.00, 0.50]` and `[14.90, 15.40]`) pad/via-free, Z ceiling (`15.35 mm` shelf / `22.00 mm` keytop) and `0.00 mm` bottom protrusion unchanged.

### 1.1 Candidate 1 Contact Method Embodiment (Req 1)
- **Adopted arrangement (D-065):** **3× Keystone `209`** (snap-on negative leaf springs on Fins 1–3 through unchanged Slots 1–3) + **1× Keystone `228`** (snap-on positive button with built-in recessed location facility on new side-wall-supported case **East Fin 4**) + **two `~12 mm` `22 AWG` silicone-insulated outer-end jumper wires**. At inter-cell **Joints 1 and 2**, each `Keystone 209` acts as a monolithic spring-steel bridge (east leaf = next cell `−`; west back leg = prev cell `+` through a `0.80 mm` PETG `Ø6.5 mm` keying aperture closing audit item C8).
- **Removed under-cell copper (`0.00 mm` cell lift):** Deleted footprints `BT1` (`CELL_AA_CONTACT_PAIR_JE`), `BT2` (`CELL_AA_CONTACT_PAIR_JE`), `BT3` (`CELL_AA_CONTACT_PAIR`), and `F.Cu` bridge pours `BRIDGE_N` and `BRIDGE_S`. Retained all three cell silkscreen outlines (`local X [11.5, 55.5]`, `[66.0, 110.0]`, `[120.5, 164.5]` × `Y [0.6, 14.8]`) and `+` polarity marks (BT3 `+` shifted to `(166.0, 2.3)` clear of BT3 outline, Fin 4, and `F1`).
- **Outer-end wire pads (embodiment choice):** Added standalone footprint `pwr.pretty/CELL_AA_END_WIRE_PAD.kicad_mod` (`2.00 × 3.40 mm` rectangular `F.Cu` + `F.Mask`, **no `F.Paste`** because jumpers are hand-soldered after PCBA) and placed two instances in the cell-free outer ends:
  - `BT1_NEG_PAD` (`pad 1` → `PACK_NEG`) at `local (3.20, 9.60)` / `asm (−84.80, −52.60)` — `+1.15 mm` clear of Slot 1, `+2.20 mm` clear of W edge.
  - `BT3_POS_PAD` (`pad 1` → `PACK_POS_RAW`) at `local (171.80, 5.20)` / `asm (+83.80, −57.00)` — `+0.92 mm` clear of East Fin 4 max (`169.88`), `+0.67 mm` clear of Keystone `228` max (`170.13`), `+1.10 mm` clear of `J2.2`.
  - *Why separate `BT1_NEG_PAD` / `BT3_POS_PAD` references instead of reusing `BT1`/`BT3`:* Using one shared single-pad footprint (`pad "1"`) keeps the library uniform and makes explicit in the board netlist that inter-cell `BRIDGE_N` / `BRIDGE_S` are off-board mechanical clip bridges rather than PCB pads. `pwr.kicad_sch` remains byte-identical (preserving Stage 1 ERC 0 and the legacy bay-board pairing); align schematic footprints when the row board enters a schematic-driven flow.

### 1.2 F1 ↔ BT3 Overlap Resolution (Req 2)
- Previously `F1` (`PTC_1206`, `1206L050/24WR`) at `local (169.00, 3.40)` had pads `X [167.50, 170.50]` overlapping `BT3`'s IEC max cylinder (`X = 167.75`) by `0.25 mm` and colliding with East Fin 4 (`Y [3.20, 12.20]`).
- **Moved `F1` to `local (171.60, 1.65)` (`asm (+83.60, −60.55)`), rot `0°`** (part and electrical spec unchanged):
  - Pads `X [170.10, 173.10]`, `Y [1.05, 2.25]`; body `X [170.00, 173.20]`, `Y [0.85, 2.45]`.
  - Clears `BT3` cylinder (`167.75`) by **`+2.25 mm` body / `+2.35 mm` pad**; clears East Fin 4 max (`169.88, Y ≥ 3.20`) by **`+0.76 mm`**; clears north snap-tongue (`Y = 0.50`) by **`+0.35 mm` body / `+0.55 mm` pad**; clears `J2.1` by **`+0.70 mm` body / `+0.80 mm` pad**.

### 1.3 Real `BM02B-GHS-TBT` Footprint (`J1`, Carbon F-06, Req 4)
- Replaced Stage-1 `GH_2P` placeholder with **`pwr.pretty/JST_GH_BM02B-GHS-TBT.kicad_mod`**, authored directly from the official JST eGH datasheet (`JST-current-eGH.pdf` pp. 2–3, Top entry type):
  - Signal pads `1` and `2`: `0.60 × 1.70 mm` roundrect at `(−0.625, 0)` and `(+0.625, 0)` (`1.25 mm` pitch).
  - Reinforcement-tab anchor lands (`""`, unnumbered mechanical SMD pads, unassigned net): **`1.00 × 2.80 mm`** at **`(±2.475, −3.35)`** in the 0° Pin-1-west frame.
  - Asymmetric header housing (`F.Fab`): **`5.75 × 4.25 mm`** at `X [−2.875, +2.875]`, `Y [−4.45, −0.20]` (matching datasheet `(0.1)` X tab overhang, `(0.3)` Y tab overhang, `5.6 ± 0.1` total span, `3.9 ± 0.1` inner span, and `0.7` tail protrusion).
- **Placement & rotation choice — `local (171.03, 11.725)` (`asm (+83.03, −50.475)`), rot `−90°`:**
  - *Why `rot = −90°` is geometrically forced:* At `0°`, the real `BM02B-GHS-TBT` spans `5.95 mm` in X across its reinforcement tabs (`±2.975 mm`). Keeping `≥ 0.20 mm` copper clearance to the east board edge (`176.00`) pushes its west tab to `X = 169.85` and plastic body to `X = 169.95`, which physically collides with East Fin 4 (`169.88` max) and `Keystone 228` (`170.00` nom / `170.13` max). Rotating `−90°` puts the `5.60 mm` depth along X with signal pads west (`X [170.18, 171.88]`) and the asymmetric body + tabs extending east (`body X [171.23, 175.48], Y [8.85, 14.60]`; `tabs X [172.98, 175.78]`).
  - *Verified clearances (as-saved):* Tabs `+0.22 mm` clear of east edge (`176.00`), south tab `+0.20 mm` clear of south tongue (`14.90`, `+0.70 mm` from south edge), north tab `+1.30 mm` clear of `J2.2`; housing body `+1.35 mm` clear of East Fin 4 max, `+1.10 mm` clear of Keystone `228` max, `+0.52 mm` clear of east edge, `+0.30 mm` clear of south tongue (`+0.80 mm` from south edge); signal pads `+0.30 mm` clear of East Fin 4 max and `+0.18 mm` nom / `+0.05 mm` max clear of `228`'s back leg in 2D XY (with **`> 4.3 mm` vertical Z air gap**, since `228`'s `5.38 mm` back leg ends at `Z = +5.12 mm` above the `Z = +0.15 mm` PCB).
  - *Harness pin mapping preserved:* **`J1.1` = `VBAT_OUT`** (`local (171.03, 11.10)`, Pin-1 handedness verified against JST eGH p. 2 top-entry drawing), **`J1.2` = `PACK_NEG`** (`local (171.03, 12.35)`). `J2` shifted north by `3.05 mm` to `local (174.60, 4.65)` (`J2.1` fused `(174.60, 2.65)`, `J2.2` out `(174.60, 6.65)`) clearing `J1`'s north tab by `+1.30 mm` and `J1`'s body by `+1.40 mm`.
  - *Harness straight-line distances (as-saved):* `J1` origin → Main `JBATT (24.0, 47.0)` = **`114.0 mm`** (`J1.1`: `114.5 mm`; `0.4 mm` shorter than prior `114.4 mm`, still `125 mm` stock GH–GH class); `J2` centre → case switch `(0, −2.87)` = **`102.4 mm`** (`+1.8 mm` vs `100.6 mm`, still `110 mm` routed loop class).

### 1.4 Complete Component, Via & Pad→Net Map (As-Saved `pwr-row.kicad_pcb`)

| Ref | Footprint | Local (mm) | Asm (mm) | Rot | Pad → Net (as-saved) | Delta vs `fa6d92622` |
|---|---|---|---|---:|---|---|
| `BT1_NEG_PAD` | `CELL_AA_END_WIRE_PAD` | `(3.20, 9.60)` | `(−84.80, −52.60)` | `0°` | `1 → PACK_NEG` | **Added** (replaces under-cell `BT1` pads) |
| `BT3_POS_PAD` | `CELL_AA_END_WIRE_PAD` | `(171.80, 5.20)` | `(+83.80, −57.00)` | `0°` | `1 → PACK_POS_RAW` | **Added** (replaces under-cell `BT3` pads) |
| `BT1`/`BT2`/`BT3` | `CELL_AA_CONTACT_PAIR[_JE]` | — | — | — | *(removed from PCB)* | **Deleted** (`BRIDGE_N`/`BRIDGE_S` now off-board `209` clips) |
| `F1` | `PTC_1206` (`1206L050/24WR`) | `(171.60, 1.65)` | `(+83.60, −60.55)` | `0°` | `1 → PACK_POS_RAW`, `2 → PACK_POS_FUSED` | Moved `(+2.60, −1.75)` clear of `BT3` & Fin 4 |
| `J1` | `JST_GH_BM02B-GHS-TBT` | `(171.03, 11.725)` | `(+83.03, −50.475)` | `−90°` | `1 → VBAT_OUT`, `2 → PACK_NEG`, `"" ×2 → NC` (tabs) | Real GH footprint; moved `(−1.87, −0.575)`, rot `0° → −90°` |
| `J2` | `SW_PADS_2P` | `(174.60, 4.65)` | `(+86.60, −57.55)` | `0°` | `1 → PACK_POS_FUSED`, `2 → VBAT_OUT` | Moved `(+0.30, −3.05)` clear of real `J1` |
| `TP1` | `TESTPOINT` (`Ø2.00`) | `(168.95, 13.70)` | `(+80.95, −48.50)` | `0°` | `1 → PACK_POS_RAW` | Moved `(+2.45, +0.70)` — now probeable with cells fitted |
| `TP2` | `TESTPOINT` (`Ø2.00`) | `(2.90, 3.40)` | `(−85.10, −58.80)` | `0°` | `1 → PACK_NEG` | Unchanged |
| Vias (`6×`) | `0.60 / 0.30 mm` PTH | W: `(2.20,13.20)`, `(3.20,13.20)`, `(4.20,13.20)`, `(4.20,12.20)`<br>E: `(170.60,13.45)`, `(170.60,14.35)` | W: `(−85.8..−83.8, −50..−49)`<br>E: `(+82.60, −48.75/−47.85)` | — | All `PACK_NEG` | Upgraded `2×` → `4W + 2E` stitched arrays |

---

## 2. Recomputed `PACK_NEG` and Total PCB Copper Resistance (Req 3)

Computed **directly from the stored KiCad zone fill polygons and track segments** of the as-saved `pwr-row.kicad_pcb`, using the exact same `1 oz` (`35 µm`) copper sheet-resistance method as `study-neon-r2.md` ($\rho_{\text{Cu}}(20\,^\circ\text{C}) = 1.724 \times 10^{-8}\ \Omega\cdot\text{m} \Rightarrow R_{\square}(20\,^\circ\text{C}) = 0.4926\ \text{m}\Omega/\square$; $R_{\square}(50\,^\circ\text{C}) = 0.5506\ \text{m}\Omega/\square$; conservative via model $1.50\ \text{m}\Omega/\text{via}$ matching the baseline `87.8 mΩ` audit; physical $25\ \mu\text{m}$ plating $= 0.585\ \text{m}\Omega/\text{via}$):

- **`B.Cu` `PACK_NEG` return pour:** Spans `local X [1.50, 171.50], Y [1.20, 14.65]` (`0.25 mm` clearance around Slots 1–3). Direct `0.25 mm`-slice integration over the stored `B.Cu` fill polygon from west via centroid (`X = 3.45`) to east via centroid (`X = 170.60`, `L = 167.15 mm`):
  - Measured inter-slot pour width: **`13.45 mm`** (exceeds the `10.0 mm` target).
  - Measured combined N+S neck width across each slot cutout: **`4.05 mm`**.
  - Integrated sheet count: **`13.988 □`** → **`6.89 mΩ`** at `20 °C` (`7.70 mΩ` at `50 °C`).
  - *(Comparison to study's rough estimate: the study approximated the B.Cu pour as a uniform `10 mm` strip without integrating the three slot cutouts, estimating `~4.4 mΩ`; integrating the actual saved polygon including the three `4.05 mm` slot necks yields the true `6.89 mΩ`.)*

| Copper Segment (measured from as-saved `pwr-row.kicad_pcb`) | Baseline (`fa6d92622`, 20 °C) | **New as-saved (20 °C)** | **New as-saved (50 °C)** | Delta (20 °C) |
|---|---:|---:|---:|---:|
| `PACK_NEG` west `F.Cu` pour (`X [1.00, 4.90]`, `3.35/3.90 □`) | — | `0.42 mΩ` | `0.47 mΩ` | — |
| `PACK_NEG` `B.Cu` return (`13.988 □` integrated fill vs `167.8 × 1.00 mm`) | `82.65 mΩ` | **`6.89 mΩ`** | `7.70 mΩ` | `−75.76 mΩ` |
| `PACK_NEG` vias (`4W ∥ + 2E ∥` vs `1W + 1E`, conservative `1.5 mΩ/via`) | `3.00 mΩ` | **`1.12 mΩ`** *(0.44 phys)* | `1.26 mΩ` | `−1.88 mΩ` |
| `PACK_NEG` east `F.Cu` stub (`2.08 mm × 0.80 mm`, conservative full-sum) | `2.17 mΩ` | **`1.28 mΩ`** | `1.43 mΩ` | `−0.89 mΩ` |
| **`PACK_NEG` total** | **`87.8 mΩ`** | **`9.72 mΩ`** | **`10.87 mΩ`** | **`−78.1 mΩ`** |
| `PACK_POS_RAW` `F.Cu` (`4.03 mm × 1.00 mm`; excl. 0 mA `TP1` stub) | `0.0 mΩ` | `1.98 mΩ` | `2.22 mΩ` | `+1.98 mΩ` |
| `PACK_POS_FUSED` `F.Cu` (`3.05 mm × 0.80 mm`) | `4.1 mΩ` | `1.88 mΩ` | `2.10 mΩ` | `−2.22 mΩ` |
| `VBAT_OUT` `F.Cu` (`7.32 mm × 0.80 mm`) | `6.1 mΩ` | `4.51 mΩ` | `5.04 mΩ` | `−1.59 mΩ` |
| Inter-cell PCB bridges (`BRIDGE_N` + `BRIDGE_S`) | `1.7 mΩ` | `0.00 mΩ` *(off-board 209)* | `0.00 mΩ` | `−1.70 mΩ` |
| **Total PCB copper resistance** | **`99.7 mΩ`** | **`18.09 mΩ`** | **`20.22 mΩ`** | **`−81.6 mΩ` recovered** |

At `1.00 A` TPS63070 cold-start current, widening the `PACK_NEG` return recovers **`81.6 mV` at 20 °C (`91.3 mV` at 50 °C)** of series voltage drop for `$0`.

---

## 3. Verification Gate Results (As-Saved Board, Restored `.kicad_pro`)

| Gate | Command / Tool | Actual Result | Coverage Confirmed |
|---|---|---|---|
| **DRC** | `kicad-cli pcb drc --severity-all --units mm` (KiCad 9.0.9, `.issue303-runtime/drc-row.rpt`) | **0 violations / 0 unconnected pads / 0 footprint errors** (0 errors, 0 warnings) | Covers new `JST_GH_BM02B-GHS-TBT` tabs & silk, `CELL_AA_END_WIRE_PAD`, relocated `F1`/`J2`/`TP1`, 6 vias, and `B.Cu` zone fill |
| **Project checker** | `.issue303-runtime/row_board_check.py` | **304 PASS / 0 FAIL** | Asserts Candidate 1 pad→net map, `176×15.4` outline, 3 unchanged slots, zero under-cell pads/vias, `CELL_AA_END_WIRE_PAD` size & no-paste, `F1 ↔ BT3` clearance, real `BM02B-GHS-TBT` tab offsets/sizes/F.Fab body clearances, 6 stitched vias, `F.Cu` + `B.Cu` stored fills across inter-slot spans and all 6 slot necks, `0.80/0.71` thickness |
| **Stack self-check** | `.issue303-runtime/stack_check.py` | **51 PASS / 0 FAIL** | Derives slots/centres/pads from as-saved board; verifies `54.50` pitch, Candidate 1 monolithic 209 Joint 1 & 2 stacks, Bay 3 + East Fin 4 + `228` stack, `asm [−82.58, +82.13]` envelope inside `±85`, Z stack (`0.00` lift, `≤ 14.65`), topology, `.kicad_pro` 1-line diff, harness distances |
| **`.kicad_pro` integrity** | `sha256sum` before & after build | **`f0975d4a42fbc9fee5d6f6fc96207ce668bb676e140fca00a5d0bdacb854e071`** (byte-identical) | Build snapshots & restores `pwr-row.kicad_pro`; final DRC/checkers ran on restored pair |
| **ERC** | Schematic `pwr.kicad_sch` unchanged (`07c9f86d…`) | **0 violations** (Stage 1 ERC 0 stands) | Byte-identical |
| **Visual inspect** | `.issue303-runtime/render_top.py` → `render-pwr-row-top.png` | **Inspected** (full board + zoomed east end) | Confirmed `B.Cu` pour, slot carveouts, Fin 4 clearance, real `J1` body/tabs/Pin-1 triangle, clean track entries |

---

## 4. Records Corrected & Case Interface Spec Location (Req 5)

1. **`docs/decisions.md`** — Added **D-065** (skipping reserved **D-064** per explicit instruction) recording: Candidate 1 adoption (`3× Keystone 209 + 1× Keystone 228 + two ~12 mm 22 AWG jumpers`), PO adoption date `2026-12-07`, round-2b fin-less rejection (`momentary-open risk under desk-level shock vs the board's ~1 ms holdup, and loss of reverse-insertion keying`), Keystone `5231` datasheet correction, and open bench gate.
2. **Erratum in `hardware/kicad/qualification/issue-303-pwr/REPORT-power-board-row-correction.md` (line 116)** — Corrected Fin Slot 3 table entry from `[+22.35, +25.00]` to **`[+26.35, +29.00]`** (matching actual `Edge.Cuts` `local [114.35, 117.00]`).
3. **Keystone `5231` correction across all project records** (`Keystone 5231 / 5231TR` is an SMT leaf spring, `13.84 mm` tall, `7.62 × 5.08 mm` pad / `6.99 mm` tail, NOT a positive button with a keying recess — verified zero uncorrected `5231` claims remain):
   - `docs/decisions.md` (D-065)
   - `.issue303-runtime/design-note.md` (lines 59, 104–109, plus 2026-12-07 addendum)
   - `hardware/kicad/qualification/issue-303-pwr/REPORT-power-board-row-correction.md` (lines 40–47, 95–98, 226–232)
   - `hardware/kicad/qualification/issue-303-pwr/REPORT-power-board-row.md` (lines 43–48, 154–160)
   - `hardware/kicad/qualification/issue-303-pwr/REPORT.md` (lines 25–30)
   - `hardware/kicad/qualification/issue-303-pwr/manufacturing/FABRICATION.md` (line 83)
   - `.issue303-runtime/build_row_board.py` (line 21 docstring) and `.issue303-runtime/build_row_board_correction.py` (line 13 docstring)
   - `hardware/kicad/qualification/issue-303-pwr/pwr.pretty/CELL_AA_CONTACT_PAIR.kicad_mod`, `CELL_AA_CONTACT_PAIR_J.kicad_mod`, and `CELL_AA_CONTACT_PAIR_JE.kicad_mod` (retired footprint `descr` fields)
4. **Case Interface Specification location:** Written into **`.issue303-runtime/design-note.md` → `## Row contact-fix addendum & Case Interface Specification (D-065, 2026-12-07)`**, specifying exact local & assembly dimensions for:
   - **East Fin 4:** side-wall bridge (`NO 4th PCB slot`), `local X [168.10, 169.75]` nom (`1.52–1.78 mm`, max `169.88`), `Y [3.20, 12.20]`, `Z [+0.25, +10.50]` (`0.10 mm` above PCB top), carrying `Keystone 228` (`west face 167.85`, `back leg max 170.13`, `L_bay3 = 51.35 mm`).
   - **Keying apertures (Fins 2 & 3, closing C8):** `0.80 mm` thick PETG shroud flush against `209`'s west back leg with central `Ø6.5 mm` circular hole centered at `(local Y = 7.70, Z = +7.35 mm)` (`asm Y = −54.50, Z = +7.35 mm`).
   - **Outer-end jumper routing:** two `~12 mm` `22 AWG` silicone wires in cell-free west (`local X [1.50, 5.35], Y [7.50, 11.70], Z [0.15, 12.50]`) and east (`local X [170.13, 173.20], Y [3.20, 7.30], Z [0.15, 12.50]`) envelopes, plus vertical insertion clearance for `J1` (`Z ≤ 7.45 mm` mated).

---

## 5. Open Bench Gate — Recorded, Not Closed (Req 6)

- **Status: OPEN — NOT BENCH-VERIFIED.** Do **not** order parts or release manufacturing; parts ordering is a separate PO gate.
- **What must be verified on the bench with real `Keystone 209`, `Keystone 228`, a printed `0.80 mm` PETG `Ø6.5 mm` keying shroud, and real AA cells (eneloop `BK-3MCD` + IEC min-length `49.20 mm` gauge):**
  1. **209 back-leg contact & barb clearance through the `Ø6.5 mm` keying aperture:** Verify that the AA `+` pip seats cleanly on the center of `Keystone 209`'s `5.90 mm`-deep back leg without touching the side retention barbs, and measure 4-wire contact resistance across the full 3-cell stack (`acceptance: ≤ 100 mΩ typical` total contact assembly, i.e., `≤ 100 mV` drop at `1.00 A`).
  2. **Reverse-insertion keying (C8):** Verify open circuit (`> 1 MΩ`) when **any** single cell (`BT1`, `BT2`, or `BT3`) is inserted reversed.
  3. **Minimum-length AA preload & optional shim check (Study PO-1):** Verify positive retention force (`≥ 3 N`) and zero momentary opens under desk-drop shock on both nominal `50.2–50.4 mm` eneloops and a `49.20 mm` IEC-minimum cell; if `49.20 mm` preload is `< 3 N` in Bays 1 & 2 (`L_bay = 52.42–52.68 mm`), apply the study's `0.50 mm` flat Ni-plated shim on the west face of `209`'s back leg at Joints 1–2 (raises `49.20 mm` preload to `0.95–1.08 mm` while retaining `+0.97..+1.10 mm` bottom-out margin at `50.50 mm`).
  4. **Height & swap check:** Verify cell tops remain `≤ Z 14.65 mm` (`0.00 mm` lift) with a straightedge and hand-only cell swap clears the north tray cleanly.
