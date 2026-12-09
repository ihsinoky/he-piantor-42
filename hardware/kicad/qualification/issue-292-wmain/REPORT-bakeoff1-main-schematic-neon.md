# Bake-Off Round 1 — Main Schematic & Circuit Correction Pass Report (Neon)

- **Branch / Worktree:** `bakeoff1-main-neon` (based on `interface-overlap-solder` tip `c8bde0a6c`)
- **Date:** 2026-12-09
- **Scope:** Carbon overall-design review findings **F-01, F-02, F-03, F-06, F-11 (board part)** + canonical `docs/decisions.md` backfill (`D-062`, amendments to `D-048`/`D-059`/`D-060`, draft `D-072`; reserved `D-064` untouched)
- **Installed Board Artifacts:**
  - `wmain.kicad_pcb` SHA-256: `3a053f8c37af5c7c74939b4ab754207c978cf149be474af1bc9aa6c606bbafe7`
  - `wmain.kicad_pro` SHA-256: `39523b6f02ef0b83d93d9661fa86e729052b3c87a1ae1e4ec49d577483348f83` (**byte-identical to base `c8bde0a6c`**)
  - `erc.json`: **0 violations** (`errors: 0`, `warnings: 0`)
  - New footprints: `wmain.pretty/JST_GH_BM02B-GHS-TBT.kicad_mod`, `wmain.pretty/LED_0603.kicad_mod`
  - Updated BOM: `manufacturing/BOM-jlcpcb.csv` (57/57 components matched 1-to-1 with schematic & PCB)

---

## Executive Summary

All five technical findings (**F-01, F-02, F-03, F-06, F-11**) were independently verified against the repository files and primary component datasheets before modifying any design file. Every claim in Carbon's review was checked and resolved:

| Finding | Verdict on Carbon's Claims | Resolution Implemented | Gate / Spec Status |
|---|---|---|---|
| **F-01** (`U2 PS/SYNC`) | **Confirmed** (+ 3 additional mislabelled pins found: `6=FB2`, `10=PGND`, `15=VSEL`) | Renamed `TPS63070` pins; reconnected `U2.1 (PS/SYNC)` from `GND` → `VIN_IN` (PFM power-save enabled, `I_Q ≈ 50 µA` typ) | **PASS** (ERC 0, 0 vias added) |
| **F-02** (`VBAT_SENSE`) | **All 3 claims confirmed** (`1.65 V < 2.5 V` gate drive; `> 3.60 V` pin overvoltage when `Q1` OFF; `D2` leakage lifts `VBAT+` to `3.5–4.8 V` on USB-only) | Replaced `Q1`/`RVG`/`RVPD` with always-on `1 MΩ + 1 MΩ` (`±1%`) divider (`RV2.2 → GND`, `U1.27` NC) + paired with F-03 `D2 → Q_OR` (eliminates USB-only reverse leakage) | **PASS** (`1.425–2.400 V ≤ 3.60 V`, `1.80 µA` @ `3.60 V`, `0 ms` enable wait) |
| **F-03** (Cold-start budget) | **Confirmed & sharpened** (+ discovered `~297 mΩ` on Main's `0.100 mm` battery tracks) | Proved `D2 (PMEG4020ER)` cannot cold-start at `3.15 V` even at `10 mA`; replaced `D2` with **`Q_OR (AO3401A)` + `R_OR (10 kΩ)`** and widened `VBAT+`/`VIN_IN` to `0.30 mm` (`89.4 mΩ` @ 20 °C). Cold-start `V_OCV` drops from `3.39–3.50 V` → **`3.084 V` nominal** @ `100 mA` | **PASS** (**PO topology decision point flagged**) |
| **F-06** (`JBATT` footprint) | **Confirmed** (and disproved v6 report's centered-box check: **all 4 rotations at `(124.0, 117.0)` collide** with real asymmetric footprint + tabs, even with `RFB` at v6 `(126.6, 120.55)`) | Installed verified JST `eGH` `JST_GH_BM02B-GHS-TBT` footprint (with `1.0 × 2.8 mm` reinforcement tabs); relocated `JBATT` into vacated `RVG/RVPD` north east-band pocket at `(123.200, 105.500) rot=90°`; harness shortened `114.0 → 104.74 mm` | **PASS** (`d_edge(cu)≈1.07 mm`, `d_disc≈0.85 mm`, `d_fp=1.20 mm`) |
| **F-11** (Centre LEDs) | **Confirmed** (`R_0603`, no polarity/paste, `−1.75 mm` off `x = 100`) | Authored `LED_0603.kicad_mod` (cathode `F.SilkS` U-bracket + bar, `F.Paste`); placed `DLED_L/DLED/DLED_R` symmetrically at `x = 92.0 / 100.0 / 108.0, y = 83.0` (`rot = 180°`) | **PASS** (0.000 mm symmetry error about `x = 100`) |
| **Decisions** | `D-062` missing from `docs/decisions.md`; `D-059`/`D-060` still stated 4 cells | Backfilled canonical `D-062` from `c6c0cd532`/`e4cfe79d6`; added supersession notes to `D-048`, `D-059`, `D-060`; drafted **`D-072`** (`D-064` untouched) | **PASS** |

All standing layout-correction invariants hold on the installed board: **ERC = 0**, **Schematic↔PCB 57/57 components & 42/42 named nets (0 diffs)**, **Connectivity 42/42 single-group (0 unconnected)**, **KiCad DRC shorting=0 / crossing=0 / unconnected=0 / lib_footprint=0** (total `526`, down from `569`), **Containment PASS (`0` crossing/touching)**, **Reviewer clearance census `0` genuinely new sub-0.20 copper pairs and `0` new sub-0.25 hole pairs**, **all keep-outs clear**, **`JINT_L`/`JINT_R` pad fields byte-identical**, **`.kicad_pro` hash unchanged**, **outline & symmetry unchanged**, and **all 6 new vias non-POFV**.

---

## 1. F-01 — TPS63070 `PS/SYNC` (`U2`)

### 1.1 Claim Verification (Measured vs TI `SLVSC58` Datasheet)
- **Claim 1: `U2` pin 1 (`PS/SYNC`) is tied to `GND` (forced PWM) on the base schematic and PCB.**
  - **CONFIRMED.** In `c8bde0a6c`: `wmain.kicad_sch` wired `U2.1` to `GND`, and `wmain.kicad_pcb` tied `U2.1` directly to the local `GND` island.
  - Per TI `TPS63070` datasheet (`SLVSC58`, Pin Functions & Electrical Characteristics):
    - Pin 1 is `PS/SYNC` (digital input, `V_IL ≤ 0.4 V`, `V_IH ≥ 1.2 V`, abs max `20 V`).
    - `PS/SYNC = LOW` forces continuous 2.4 MHz PWM across all loads (multi-mA no-load quiescent drain, typically ~5–15 mA in buck-boost mode → 120–360 mAh/day even in MCU System OFF, draining 3× Eneloop cells past `2.85 V` in days).
    - `PS/SYNC = HIGH` enables Power Save Mode (PFM) at light loads (`I_Q = 50 µA` typ from `VIN`, no switching at sleep).
- **Claim 2: Custom symbol `TPS63070` pin 1 is mislabelled `"GND"`.**
  - **CONFIRMED — plus three additional mislabelled pins discovered during full pinout audit against `SLVSC58` (VQFN-15 `RNM`):**

| Pin | Base `wmain.kicad_sym` | TI `SLVSC58` Official Name | Updated `wmain.kicad_sym` | Net on `wmain` |
|---:|---|---|---|---|
| 1 | `GND` | **`PS/SYNC`** | `PS/SYNC` | `VIN_IN` (changed from `GND`) |
| 6 | `GND` | **`FB2`** | `FB2` | `GND` (datasheet permits GND or open when unused) |
| 10 | `GND` | **`PGND`** | `PGND` | `GND` |
| 15 | `GND` | **`VSEL`** | `VSEL` | `GND` (selects primary `FB` resistor divider) |

All other 11 pins (`2=PG`, `3=VAUX`, `4=GND`, `5=FB`, `7/8=VOUT`, `9=L2`, `11=L1`, `12/13=VIN`, `14=EN`) matched `SLVSC58` exactly.

### 1.2 Chosen Design & Rationale
- **Schematic & symbol:** Updated `TPS63070` in `wmain.kicad_sym` and embedded `wmain.kicad_sch` symbols with the four corrected pin names. Reconnected `U2.1` (`PS/SYNC`) to `VIN_IN`.
- **PCB implementation:** Disconnected `U2.1` from the `GND` stub at `U2.15`, routed `U2.1` directly on `F.Cu` (`0.15 mm`) to adjacent `U2.14 (EN = VIN_IN)` in **0 vias**, and thinned/jogged the `U2.15 (VSEL)` `GND` tie (`0.10 mm` via `(88.49, 96.25)`) to maintain `> 0.21 mm` clearance to `U2.1`.
- **Datasheet series-resistor nuance (explicitly disclosed):** TI `SLVSC58` §9.2 recommends a `1 kΩ–1 MΩ` series resistor when tying `PS/SYNC` to `VIN` for high-voltage (`≤ 16 V`) input transient protection (which can be shared with `EN`). On `wmain`, `U2.14 (EN)` is already tied directly to `VIN_IN` without a series resistor, `VIN_IN` is strictly bounded to `≤ 5.25 V` (vs `20 V` abs max on `PS/SYNC` and `EN`), and `VIN_IN` is heavily damped by `44 µF` bulk capacitance (`CIN1 + CIN2`). No `F.Cu` `0603` footprint site exists within `6.3 mm` of `U2.1` without moving existing power-stage components. Direct connection to `U2.14 (VIN_IN)` is therefore electrically safe and preserves the layout; adding a shared `10 kΩ` resistor for `EN + PS/SYNC` is noted as an optional clean-up for any future full respin.
- **Post-fix System OFF quiescent current (`VIN_IN ≈ 3.6 V`, `SYS_3V3 = 3.30 V`, PFM active):**
  - `U2` (`TPS63070` PFM `I_Q`): `~50 µA` typ
  - `RFB1 (49.9 kΩ) + RFB2 (16.0 kΩ)` feedback divider (`3.30 V / 65.9 kΩ`): `50.1 µA`
  - `RV1 (1 MΩ) + RV2 (1 MΩ)` battery divider (F-02): `1.8 µA`
  - `U1` (`nRF52840` System OFF) + `U3/U4` disabled (`TPS22919` `I_SD ≈ 0.01 µA` each) + `D1` reverse leakage: `~2 µA`
  - **Total sleep/cutoff drain:** **`~104 µA`** (`~2.5 mAh/day` vs `120–360 mAh/day` in forced PWM — a **50–140× reduction**). Note: as Carbon's F-01 also observes, TPS63070 still regulates `3.3 V` in System OFF until the physical power switch is opened, so the `104 µA` floor gives > 30 days of reserve even if left in firmware cutoff without flipping the slide switch.

---

## 2. F-02 — `VBAT_SENSE` (`U1.40` `P0.02/AIN0`)

### 2.1 Claim Verification (Measured vs Schematic & Datasheets)
All three claims in Carbon's F-02 analysis were verified against `c8bde0a6c` and primary datasheets:

1. **`Q1 (2N7002)` gate divider `RVG/RVPD (100 kΩ / 100 kΩ)` yields only `1.65 V` vs `V_GS(th) max = 2.5 V` → `Q1` may never turn on.**
   - **CONFIRMED.** `U1.27 (P0.17)` drives `3.30 V` into `RVG (100 kΩ)` → `VBAT_GATE` → `RVPD (100 kΩ)` → `GND`, giving `V_GS = 3.30 × 100 / (100 + 100) = 1.65 V`.
   - Per JSCJ `2N7002` (`LCSC C8545`) datasheet: `V_GS(th) = 1.0 V min / 2.5 V max` at `I_D = 250 µA`. Any unit in the upper half of its threshold bin (`V_GS(th) > 1.65 V`) stays OFF or barely sub-threshold, keeping `VBAT_SENSE` pinned near `VBAT+` and preventing the `3.15 V` warning and `2.85 V` cutoff from ever firing.
2. **With `Q1` OFF, full `VBAT+` leaks through `RV1 (1 MΩ)` into `U1.40 (P0.02/AIN0)`, violating nRF52840 `VDD + 0.3 V = 3.60 V` abs max (and charging `CVS = 10 nF`).**
   - **CONFIRMED.** Per Nordic `nRF52840` PS v1.11 (§6.1 Absolute Maximum Ratings): I/O pin max is `VDD + 0.3 V` (`3.60 V` at `VDD = 3.30 V`; `0.3 V` when `VDD = 0 V`). With `Q1` OFF, `RV2` floats; `VBAT+` (`4.20–4.45 V` fresh NiMH; `4.80 V` fresh alkaline) drives `U1.40` directly through `RV1 (1 MΩ)` into the ESD clamp diode (`~0.85–1.20 µA` continuous clamp injection while `Q1` is OFF). In addition, `CVS (10 nF)` charges up to `~3.6 V`, so even if `Q1` did turn on, `VBAT_SENSE` has time constant `τ = (RV1 ∥ RV2) × CVS = 500 kΩ × 10 nF = 5.0 ms` and requires `≥ 4.6τ = 23 ms` (`1%`) to `6.9τ = 35 ms` (`0.1%`) to settle after enabling `Q1`.
3. **`D2 (PMEG4020ER)` reverse leakage lifts `VBAT+` to `~4.5–4.8 V` on USB-only power, causing false "full battery" detection.**
   - **CONFIRMED.** Per Nexperia `PMEG4020ER` datasheet: `I_R = 25 µA` typ / `100 µA` max at `V_R = 40 V, T_j = 25 °C`; from the `I_R(V_R, T_j)` curves at `V_R ≈ 4.6 V`, `I_R ≈ 1–5 µA` at `25 °C` and **`15–50+ µA` at `50–85 °C`**. Across even an always-on `2 MΩ` divider (`RV1 + RV2`), just `2.5 µA` develops `5.0 V` — clamping `VBAT+` to `VIN_IN − V_drop ≈ 4.5–4.7 V` on USB-only power (and with `Q1` OFF, an open `VBAT+` node floats immediately to `~4.7 V`). Thus an always-on divider alone does **not** solve Claim 3 while `D2` remains a Schottky diode.

### 2.2 Chosen Design & Rationale
We adopt an **always-on `1 MΩ + 1 MΩ` (`±1%`, `C22935`) resistive divider** (`RV2.2 → GND`; `Q1`, `RVG`, `RVPD` deleted; `U1.27 P0.17` marked `no_connect`), **combined with F-03's replacement of `D2` (`PMEG4020ER`) by P-channel MOSFET `Q_OR` (`AO3401A`) + `R_OR (10 kΩ)`**:

- **Why this beats all alternatives:**
  1. **Zero active switching elements in the sense path:** Eliminates `Q1` threshold-voltage failure, `Q1` `R_DS(on)` error, firmware GPIO sequencing, and settling-time bugs.
  2. **Solves Claim 3 completely:** When powered on USB only (`VBUS ≈ 5.0 V`, `VIN_IN ≈ 4.65 V`), `Q_OR` gate is pulled to `VBUS` (`V_GS = +0.35 V`, firmly OFF) and its body diode faces `VBAT+ → VIN_IN` (reverse-biased). `AO3401A` zero-gate-voltage drain leakage `I_DSS` is `< 50 nA` typ (`≤ 1 µA` max at `−30 V, 25 °C`; `≪ 100 nA` at `−4.6 V`). Across the `2 MΩ` divider (`RV1 + RV2`), `50 nA × 2 MΩ = 0.10 V` typ (`VBAT_SENSE ≈ 0.05 V` typ; even at a conservative `200 nA` warm corner, `VBAT+ ≈ 0.40 V`, unmistakably "no battery" vs `≥ 2.85 V`).
  3. **Reuses `Q1`'s vacated SOT-23 land (`(108.0, 96.0)`) for `Q_OR`**, avoiding extra board area and reducing total part count by 2 (`−4` deleted `D2/Q1/RVG/RVPD`, `+2` added `Q_OR/R_OR`).

### 2.3 Full Voltage Safety & Accuracy Matrix (All 4 Power States)

| Power State | `VBAT+` (V) | `VDD` (`SYS_3V3`) (V) | `VBAT_SENSE` (`U1.40`) (V) | `U1.40` Abs Max (`VDD+0.3 V`) | Margin / Verdict |
|---|---:|---:|---:|---:|---|
| **Cells only — critical cutoff** | `2.85` | `3.30` | **`1.425`** | `3.60` | **+2.175 V margin (PASS)** |
| **Cells only — low warning** | `3.15` | `3.30` | **`1.575`** | `3.60` | **+2.025 V margin (PASS)** |
| **Cells only — nominal NiMH** | `3.60` | `3.30` | **`1.800`** | `3.60` | **+1.800 V margin (PASS)** |
| **Cells only — fresh NiMH** | `4.45` | `3.30` | **`2.225`** | `3.60` | **+1.375 V margin (PASS)** |
| **Cells only — fresh alkaline** | `4.80` | `3.30` | **`2.400`** | `3.60` | **+1.200 V margin (PASS)** |
| **USB only (cells absent/OFF)** | `< 0.10` typ | `3.30` | **`< 0.05`** typ | `3.60` | **+3.55 V margin; unambiguous "no battery" (PASS)** |
| **USB + cells simultaneously** | `2.85–4.80` | `3.30` | **`1.425–2.400`** | `3.60` | **+1.200 V min margin; reads true open-circuit cell voltage while USB powers `VIN_IN` (PASS)** |
| **Neither (switch OFF, USB unplugged)** | `0.00` | `0.00` | **`0.000`** | `0.30` | **+0.300 V margin (PASS)** |
| *Fault corner: dead pack (`< 3.0 V`) switched ON (`U2` not started)* | `2.50–2.95` | `0.00` | clamped `~0.3 V` | `0.30` | *Benign: `RV1 = 1 MΩ` limits ESD diode current to `(2.95 − 0.30)/1 MΩ = 2.65 µA` (`≪ 1 mA` latch-up/clamp rating); disclosed explicitly.* |

- **SAADC compatibility (`nRF52840` PS v1.11 §6.23):**
  - Thevenin source resistance: `R_th = RV1 ∥ RV2 = 500 kΩ`. At `T_ACQ = 40 µs`, nRF52840 allows `R_source ≤ 800 kΩ` — **`500 kΩ ≤ 800 kΩ` (PASS)**.
  - Charge-sharing droop with `CVS = 10 nF` and `C_sample ≈ 2.5 pF`: `2.5 pF / 10 nF = 0.025%` (`< 1 LSB` at 12-bit) — **PASS**.
  - Recommended SAADC config: internal `0.6 V` reference, `GAIN = 1/6` (`FS = 3.60 V`, covers up to `VBAT+ = 7.20 V`, resolution `0.879 mV/LSB` at `VBAT_SENSE` = `1.76 mV/LSB` at `VBAT+`), `T_ACQ = 40 µs`, `BURST` or single-shot at `≤ 1 Hz`.
  - Worst-case resistor tolerance (`±1%` each on `RV1`, `RV2`): `±1.0%` on ratio → `±31.5 mV` at `3.15 V` (`±28.5 mV` at `2.85 V`), well inside NiMH knee tolerance.

### 2.4 Quiescent Current & Settling Time Budget
- **Quiescent current (`RV1 + RV2 = 2.00 MΩ`):**
  - At `3.60 V` nominal NiMH: **`1.80 µA`** (`1.43 µA` at `2.85 V`, `2.23 µA` at `4.45 V`, `2.40 µA` at `4.80 V`).
  - Daily capacity cost: `1.80 µA × 24 h = 0.0432 mAh/day` = **`0.00227%/day`** of `1,900 mAh`.
  - Impact on `12.2-day` runtime model (`1,900 mAh / 12.2 d = 155.7 mAh/day`, `I_avg ≈ 6.49 mA`): `1.80 µA / 6,490 µA = 0.0277%` → **`−0.0034 days` (~4.9 minutes over 12.2 days)**. Negligible.
- **Settling time:**
  - **Firmware enable wait: `0 ms`** (divider is always-on; no GPIO toggle or stabilization delay required before triggering SAADC).
  - Cold-boot RC time constant after closing the battery switch: `τ = 500 kΩ × 10 nF = 5.0 ms`; `5τ = 25 ms` settles to `< 0.7%`, completing well before nRF52840 boot + ZMK initialization finishes.

---

## 3. F-03 — Cold-Start Voltage Budget

### 3.1 Claim Verification & Newly Discovered Main PCB Copper Drop
- **TI `TPS63070` (`SLVSC58`) cold-start specification:**
  - Guaranteed minimum `VIN` for start-up (`VOUT < 3.0 V` at start): **`3.00 V`** (rising UVLO `2.7 V` typ; falling UVLO `1.85 V` typ, `1.70–1.95 V` min/max; once started, regulates down to `2.00 V`).
  - Soft-start timing (`SLVSC58` §7.3.1 & Fig. 39): enable delay `t_delay ≈ 70 µs`, output ramp `t_SS ≈ 850 µs` (`3.0 V → 3.3 V` into `250 mA`), startup input current limit `~1.0 A` typ.
  - Charging `wmain`'s `SYS_3V3` output capacitance (`COUT1 22 µF + COUT2 22 µF + CVCC1 1 µF + CVCC2 0.1 µF + CHIN 1 µF ≈ 46 µF`, derated ~30–35 µF at 3.3 V) over `850 µs` draws `I_cap ≈ 46 µF × 3.3 V / 850 µs ≈ 178 mA` peak (`~100–120 mA` average from `VIN_IN` accounting for `~85%` boost efficiency + `~10–20 mA` MCU boot load; `CIN1 + CIN2 = 44 µF` buffers fast microsecond edges, while steady `~100–150 mA` sustained over `~1 ms` passes through the battery series path).
- **Newly discovered bottleneck on base `wmain.kicad_pcb` (`c8bde0a6c`):**
  - Auditing the installed `c8bde0a6c` copper revealed that both `VBAT+` (`JBATT.1 → D2.2`) and `VIN_IN` (`D2.1 → CIN1/U2.12-13`) were routed at **`0.100 mm` signal trace width** on `1 oz` copper (`~16.4 mΩ/cm` at 20 °C), adding **`~297 mΩ`** of Main PCB copper resistance on top of the upstream harness/PTC path!
  - Re-routing `VBAT+` and `VIN_IN` at **`0.300 mm` width** in this pass cut Main PCB battery-path copper resistance to **`89.4 mΩ` (`20 °C`) / `99.2 mΩ` (`50 °C`)** (`VBAT+`: `L = 20.45 mm`, `33.6 mΩ` Cu + `3.0 mΩ` 2 vias = `36.6 mΩ`; `VIN_IN`: `L = 30.32 mm`, `49.8 mΩ` Cu + `3.0 mΩ` 2 vias = `52.8 mΩ`) — recovering **`~208 mΩ`** on the Main board alone.

### 3.2 Complete Series Resistance & Voltage-Drop Budget

Using primary datasheets, the updated north-row power-board copper from `e834bde68` (`REPORT-power-board-contact-fix.md`: `18.1 mΩ` @ 20 °C / `20.2 mΩ` @ 50 °C, down from `99.7 mΩ` pre-fix), and our measured Main PCB copper:

| Series Element | Source / Spec | Best (`20 °C`) | Nominal (`25 °C`) | Worst (`50 °C` / aged) |
|---|---|---:|---:|---:|
| 3× Eneloop `BK-3MCD` internal `R_int` | Panasonic (`~25 / 40 / 80 mΩ` per cell near `1.05 V`) | `75.0 mΩ` | `120.0 mΩ` | `240.0 mΩ` |
| 6× battery spring contacts (`3× 209 + 1× 228`) | Keystone + D-065 bench gate `≤ 100 mΩ` | `40.0 mΩ` | `70.0 mΩ` | `100.0 mΩ` |
| 2× `12 mm` `22 AWG` cell-link jumpers | `52.9 mΩ/m` | `1.3 mΩ` | `1.3 mΩ` | `1.5 mΩ` |
| Power-board copper (`e834bde68` row board) | Measured `18.1 mΩ` (`20 °C`) / `20.2 mΩ` (`50 °C`) | `18.1 mΩ` | `18.1 mΩ` | `20.2 mΩ` |
| PTC `F1` (`1206L050/24WR`, `0.50 A` hold / `1.00 A` trip) | Littelfuse (`R_min = 0.15 Ω`, `R_1max = 0.75 Ω`) | `150.0 mΩ` | `300.0 mΩ` | `750.0 mΩ` |
| Power slide switch + `2× 110 mm` `26 AWG` loop | Contact `15–70 mΩ` + `29.5 mΩ` wire | `45.0 mΩ` | `70.0 mΩ` | `120.0 mΩ` |
| `JBATT` GH harness (`2× 125 mm` `28 AWG` + 4 contacts) | `53 mΩ` wire + `40–120 mΩ` contacts (JST `≤ 30 mΩ`/contact) | `93.0 mΩ` | `115.0 mΩ` | `180.0 mΩ` |
| **Upstream Subtotal (Power Board + Harness)** | | **`422.4 mΩ`** | **`694.4 mΩ`** | **`1,411.7 mΩ`** |
| Main PCB `VBAT+` + `VIN_IN` Cu (`c8bde0a6c` `0.10 mm`) | *Baseline (for comparison)* | *`297.0 mΩ`* | *`297.0 mΩ`* | *`332.0 mΩ`* |
| **Main PCB `VBAT+` + `VIN_IN` Cu (this pass `0.30 mm`)** | Measured `50.77 mm` @ `0.30 mm` + 4 series vias | **`89.4 mΩ`** | **`91.2 mΩ`** | **`99.2 mΩ`** |
| **OR-ing Element (`Q_OR` `AO3401A` @ `V_GS = −3.0 V`)** | `R_DS(on)` `55 / 60 / 85 mΩ` (`@ −2.5 V` max `85 mΩ`) | **`55.0 mΩ`** | **`60.0 mΩ`** | **`85.0 mΩ`** |
| **Total Path `R_total` (New: `Q_OR + 0.30 mm Cu`)** | | **`566.8 mΩ`** | **`845.6 mΩ`** | **`1,595.9 mΩ`** |

### 3.3 Proof of `D2` Incompatibility vs `Q_OR` Cold-Start Floor (`VIN_IN ≥ 3.00 V`)

Required open-circuit battery voltage `V_OCV_min = 3.00 V + V_OR(I) + I × R_path`:

| Load Current `I_start` | Old (`D2` `PMEG4020ER` + `0.10 mm` Cu) Best / **Nom** / Worst | `D2` + `0.30 mm` Cu (for isolation) **Nom** | **New (`Q_OR` `AO3401A` + `0.30 mm` Cu)** Best / **Nom** / Worst | Margin vs `3.15 V` Warning (New Nom) |
|---|---:|---:|---:|---:|
| **`10 mA`** (UVLO sense check) | `3.197` / **`3.210`** / `3.237 V` (**FAIL**) | `3.208 V` (**FAIL**) | `3.006` / **`3.008`** / `3.016 V` (**PASS**) | **`+142 mV` PASS** |
| **`100 mA`** (realistic `46 µF` soft-start avg) | `3.367` / **`3.414`** / `3.504 V` (**FAIL**) | `3.393 V` (**FAIL**) | `3.057` / **`3.084`** / `3.160 V` (**PASS** nom) | **`+66 mV` PASS** |
| **`150 mA`** (elevated soft-start) | `3.413` / **`3.479`** / `3.606 V` (**FAIL**) | `3.448 V` (**FAIL**) | `3.085` / **`3.127`** / `3.239 V` (**PASS** nom) | **`+23 mV` PASS** |
| **`250 mA`** (`SLVSC58` Fig. 39 heavy load) | `3.500` / **`3.598`** / `3.796 V` (**FAIL**) | `3.546 V` (**FAIL**) | `3.142` / **`3.211`** / `3.399 V` | `−61 mV` (heavy load) |
| **`500 mA`** (stress transient) | `3.710` / **`3.886`** / `4.262 V` | `3.783 V` | `3.283` / **`3.423`** / `3.798 V` | (stress only; `CIN` buffers `<1 ms`) |

**Key conclusions:**
1. **With `D2` (`PMEG4020ER`), consistency with `3.15 V` is mathematically impossible:** even at `I = 10 mA` with zero series resistance, `V_F(PMEG4020ER) ≈ 190–220 mV` puts `V_OCV_min ≥ 3.20 V > 3.15 V`; at realistic `100 mA` soft-start, `V_OCV_min = 3.41 V` nominal (`3.50 V` worst).
2. **With `Q_OR` (`AO3401A`, `C15127`, JLCPCB Basic) + `R_OR` (`10 kΩ`, `C25804`, `VBUS → GND`) + `0.30 mm` Cu:**
   - On battery only (`VBUS = 0 V` via `R_OR`), `Q_OR` starts through its body diode (`VBAT+ → VIN_IN`), then as `V_S` rises above `|V_GS(th)|` (`0.5–1.3 V`, well below `2.85 V`), the P-MOSFET channel turns hard ON (`V_GS ≈ −3.0 V` → `R_DS(on) ≈ 60 mΩ` typ / `85 mΩ` max), dropping only **`6.0 mV` at `100 mA`** (vs `315 mV` for `D2`).
   - On USB (`VBUS = 5.0 V`, `VIN_IN ≈ 4.65 V` after `D1`), `V_GS = +0.35 V` turns `Q_OR` firmly OFF (`I_DSS < 50 nA` typ), blocking USB back-feed into the NiMH pack and fixing F-02 Claim 3 simultaneously.
   - `R_OR = 10 kΩ` draws **`0.00 µA` on battery**, `0.50 mA` on USB, and holds `VBUS ≤ 0.25 V` even if `D1` leaks `25 µA` at `50 °C` (`V_GS` stays `≤ −2.75 V` at `3.00 V` pack).
   - Cold-start `V_OCV_min` is **`3.084 V` nominal** at `100 mA` (`+66 mV` below `3.15 V`; still `< 3.15 V` up to `177 mA` nominal), and `3.160 V` even with a post-trip `0.75 Ω` worst-case PTC.
3. **Residual D-062 boundary explicitly disclosed:** Because TPS63070's intrinsic datasheet start-up minimum is `3.00 V` (while running minimum is `2.00 V`), **no passive or ideal-diode OR-ing topology can cold-start a pack whose OCV is already at `2.85 V`** (`150 mV` below `3.00 V`). In normal operation, a pack running continuously discharges cleanly through `3.15 V` (warning) down to `2.85 V` (firmware cutoff) because `U2` regulates down to `2.0 V` once started; if the user switches the keyboard OFF *after* ignoring the `3.15 V` warning and letting the pack drop below `~3.08 V`, it will not cold-restart until cells are swapped or USB is connected. This is physically fundamental to TPS63070 and is consistent with `3.15 V` being the user-actionable swap warning.

### 3.4 Explicit PO Decision Point (`D2 → Q_OR` Topology Change)
Because changing `D2` to `Q_OR + R_OR` alters the power OR-ing topology (while keeping the D-062 `3.15 V / 2.85 V` thresholds unchanged), it is flagged as an explicit PO decision in draft **D-072**:
- **Option A (Implemented & Recommended):** Adopt `Q_OR (AO3401A, C15127)` + `R_OR (10 kΩ, C25804)` + `0.30 mm` power traces. Preserves D-062 `3.15 V / 2.85 V` thresholds, achieves cold-start down to `3.084 V` nom @ `100 mA`, eliminates F-02 USB-only reverse leakage (`< 0.1 V` vs `4.5–4.8 V`), adds hardware reverse-polarity protection on `JBATT`, uses JLCPCB Basic parts (`−2` net parts vs base).
- **Option B:** Keep `D2 (PMEG4020ER)` and raise the D-062 low-battery warning threshold from `3.15 V` to `≥ 3.50 V` (and accept USB-only `VBAT+` false-full reading unless a separate USB-present sense or MOSFET is added; reduces usable NiMH capacity significantly since Eneloop plateau sits near `3.60 V` under load).
- **Option C:** Keep `D2` and `3.15 V / 2.85 V` and accept a `~0.25–0.35 V` dead zone (`3.15–3.50 V`) where a healthy pack above the low-battery warning fails to cold-start after power-cycling.

---

## 4. F-06 — `JBATT` Real `BM02B-GHS-TBT` Footprint

### 4.1 Claim Verification & Re-Audit of `REPORT-main-correction-v6.md`
- **Claim 1: `GH2.kicad_mod` is a placeholder missing reinforcement tabs and body asymmetry.**
  - **CONFIRMED.** In `c8bde0a6c`, `wmain.pretty/GH2.kicad_mod` had only 2 signal pads (`0.6 × 1.7 mm` at `(±0.625, 0)`) and a symmetric silkscreen box `X [-2.95, +2.95]`, `Y [-2.20, +2.20]`.
  - Per JST `eGH` datasheet (`BM02B-GHS-TBT(LF)(SN)`, 2-circuit top-entry, `B = 5.75 mm`, verified identically in power-board commit `e834bde68:pwr.pretty/JST_GH_BM02B-GHS-TBT.kicad_mod`):
    - Signal pads `1` and `2`: `0.60 × 1.70 mm` at `(-0.625, 0)` and `(+0.625, 0)`.
    - Mechanical reinforcement-tab pads (unnumbered `""`): **`1.00 × 2.80 mm`** at **`(±2.475, -3.35)`**.
    - Asymmetric plastic body (`F.Fab`): `X [-2.875, +2.875]` (`5.75 mm`), **`Y [-4.45, -0.20]`** (`4.25 mm`, extending `4.45 mm` toward the latch/tab side from the signal-pad row).
- **Claim 2: Placement at `(124.0, 117.0)` collides with neighbors — checking the update from `REPORT-main-correction-v6.md`.**
  - **COLLISION CONFIRMED IN ALL 4 CARDINAL ROTATIONS** even after `REPORT-main-correction-v6.md` moved `RFB` to `(126.6, 120.55)` and `RPD1` to `(128.2, 114.2)`:
  - `REPORT-main-correction-v6.md` checked a **centered** `5.75 × 4.25 mm` rectangle (`y = 114.875–119.125`) without the asymmetric `−4.45 mm` offset or the `1.0 × 2.8 mm` reinforcement-tab pads. Placing the real `JST_GH_BM02B-GHS-TBT` at `(124.0, 117.0)` yields:
    - `rot = 0°`: reinforcement tabs & body (`Y [112.55, 116.80]`) collide directly with `U3 (124.5, 112.0)`, `RPD2/RPD3 (120.8/122.3, 113.3)`, and `RPD1 (128.2, 114.2)`.
    - `rot = 180°`: reinforcement tabs & body (`Y [117.20, 121.45]`) collide directly with `RFA (120.55, 119.5)` and `RFB (126.6, 120.55)`.
    - `rot = 90°`: body/tabs (`X [119.55, 123.80]`) intrude into `TRACKPAD_KEEP_OUT` and collide with `RFA` / `RPD2` / `RPD3`.
    - `rot = -90°`: body/tabs (`X [124.20, 128.45]`) collide directly with `CFC (128.2, 116.3)`, `RFC (128.2, 119.5)`, `RFB (126.6, 120.55)`, and `RPD1 (128.2, 114.2)`.

### 4.2 Chosen Design & Relocation
- **Footprint:** Reused the verified JST `eGH` footprint `JST_GH_BM02B-GHS-TBT.kicad_mod` from power-board commit `e834bde68` into `hardware/kicad/qualification/issue-292-wmain/wmain.pretty/JST_GH_BM02B-GHS-TBT.kicad_mod` (exact JST dimensions, Pin-1 silkscreen triangle, courtyard `0.25 mm`).
- **Relocation:** Deleting `RVG (125.5, 108.0)` and `RVPD (121.5, 108.0)` under F-02 opened a clean, unencumbered pocket at the north end of the east band (`x ≈ 119–127, y ≈ 102–109`). `JBATT` was moved from `(124.0, 117.0) rot=0°` to **`(123.200, 105.500) rot=90°`**:
  - **Zero other east-band components moved** (`RFA`, `RFB`, `RFC`, `RPD1/2/3`, `U3`, `U4`, `CHIN`, `CHOUT`, `CFC`, `CFA`, `CFB`, `TP3` all remain at their exact `c8bde0a6c` coordinates).
  - **Measured clearances at `(123.200, 105.500) rot=90°`:**
    - Copper to `Edge.Cuts`: **`1.07 mm`** (`≥ 0.50 mm` rule).
    - Courtyard to `TRACKPAD_KEEP_OUT` disc: **`0.85 mm`** (`0` intrusion).
    - Nearest neighboring footprint (`U4.1`): **`1.20 mm`**.
    - All 4 pads (`1=VBAT+`, `2=GND`, 2 mechanical tabs) completely clear of all existing copper, vias, and keep-outs.
  - **Pin mapping preserved:** `Pin 1 = VBAT+` (`(123.200, 106.125)`), `Pin 2 = GND` (`(123.200, 104.875)`).
  - **Harness benefit:** Moving `JBATT` 11.5 mm north moves it directly toward the D-071 north-row power board `J1` (assembly `(+83.03, -50.475)`), shortening the straight-line harness span from **`114.0 mm` → `104.74 mm`**. (Downstream case pass should update the `JBATT` harness channel entry to board `(123.2, 105.5)`.)

### 4.3 Pin-1 / Pin-2 Reversal Risk with Commodity 2-Pin GH Cables & Mitigations
- **The hazard:** Both the north-row power board (`J1`, `BM02B-GHS-TBT`) and Main (`JBATT`, `BM02B-GHS-TBT`) use identical 2-pin top-entry `BM02B-GHS-TBT` headers with `Pin 1 = VBAT+` and `Pin 2 = GND`. Most commodity pre-crimped `GHR-02V-S` ↔ `GHR-02V-S` jumper cables are wired **straight-through (latch-side parallel)**, which **swaps Pin 1 ↔ Pin 2** when both ends plug into matching top-entry headers (same polarity trap as cross-board GH cables). Plugging an inverted cable applies **`−4.45 V`** (up to `−4.8 V` alkaline) across `JBATT`.
- **Three-layer mitigation:**
  1. **Hardware reverse-polarity protection (native to `Q_OR` at `$0` extra cost):** With `Q_OR` (`AO3401A`, `1=G→VBUS=0 V`, `2=S→VIN_IN`, `3=D→VBAT+`), reversing `VBAT+` to `−4.8 V` puts `Q_OR`'s body diode (`D → S`) in **reverse bias** and keeps `V_GS = 0 V` (`Q_OR` stays OFF). `VIN_IN` stays at `0 V` and `U2`/`U1`/`U3`/`U4` see zero reverse voltage (`V_DS = +4.8 V` vs `−30 V` rating). On the `VBAT_SENSE` branch, `RV1 (1 MΩ)` limits reverse clamp current into `U1.40` to `4.5 V / 1 MΩ = 4.5 µA` (`≪ 1 mA` ESD clamp rating). **Result: accidental cable reversal causes zero hardware damage** (keyboard simply fails to power on until the pins are corrected).
  2. **Procurement / assembly control:** Specify a **Pin-1-to-Pin-1 (crossed-latch) 2-pin GH harness** (`Red = Pin 1 = VBAT+` on both ends, `Black = Pin 2 = GND` on both ends) in the harness build sheet. With `GHR-02V-S` housings, converting a commodity straight cable takes 10 seconds with tweezers (lift the two housing lances on one plug and swap wires) followed by a multimeter continuity/polarity check before first power-on (same bring-up gate as D-035 `J4`).
  3. **Visual poka-yoke:** Both `JST_GH_BM02B-GHS-TBT` footprints carry an explicit `F.SilkS` Pin-1 triangle marker adjacent to Pin 1 (`VBAT+`). (Using a 3-pin keyed header with symmetric `GND / VBAT+ / GND` is noted as a heavier mechanical option for a future respin, unnecessary here given hardware immunity + 2-pin harness check.)

---

## 5. F-11 (Board Part) — Centre LEDs (`DLED_L`, `DLED`, `DLED_R`)

### 5.1 Claim Verification
- **Claim 1: `DLED_L`, `DLED`, `DLED_R` use `R_0603` footprints with no polarity mark.**
  - **CONFIRMED.** In `c8bde0a6c`, all three LEDs referenced `wmain:R_0603` (zero polarity graphics on `F.SilkS` or `F.Fab`; additionally, `R_0603.kicad_mod` omitted `F.Paste` on its pads).
- **Claim 2: Centres sit at `x = 90.25 / 98.25 / 106.25` (`−1.75 mm` off `x = 100`).**
  - **CONFIRMED.** Exact measured `c8bde0a6c` coordinates: `DLED_L (90.25, 83.0)`, `DLED (98.25, 83.0)`, `DLED_R (106.25, 83.0)` — `8.00 mm` spacing, shifted `−1.75 mm` west of the board symmetry axis `x = 100.000`.

### 5.2 Chosen Design & Implementation
- **New footprint `wmain.pretty/LED_0603.kicad_mod`:**
  - Sized for `KENTO KT-0603G` (`LCSC C12624`, `1.60 × 0.80 mm` 0603 chip LED): pads `0.80 × 0.95 mm` at `x = ±0.825 mm` (`F.Cu`, `F.Paste`, `F.Mask`).
  - **Pinout convention:** Pad `1` = **Anode** (`−0.825, 0`), Pad `2` = **Cathode** (`+0.825, 0`), matching the schematic `LED` symbol (`1=A`, `2=K`) and `BOM-jlcpcb.csv`.
  - **Polarity markings:** `F.SilkS` thick cathode bar (`0.20 mm` stroke) + cathode-side U-bracket (`≥ 0.22 mm` clearance from pad copper, 0 `silk_over_copper` violations); `F.Fab` body outline + diode triangle + cathode bar; `F.CrtYd` `0.25 mm` margin.
- **Symmetric placement (`x = 92.0 / 100.0 / 108.0, y = 83.0`):**
  - `DLED_L`: **`(92.000, 83.000) rot=180°`** (`−8.000 mm` from `x = 100`)
  - `DLED`: **`(100.000, 83.000) rot=180°`** (`0.000 mm` from `x = 100`)
  - `DLED_R`: **`(108.000, 83.000) rot=180°`** (`+8.000 mm` from `x = 100`)
  - Uniform `rot = 180°` puts all three cathode silk bars consistently on the west side (`x − 0.825`) and all three anodes on the east side (`x + 0.825`) facing their series resistors for zero-via `LED_A*` links and unmistakable optical/visual inspection.
  - Companion resistors shifted locally to stay adjacent without violating any clearances: `RLED_L (95.800, 83.000) rot=180°`, `RLED (103.000, 82.300) rot=90°` (cleared the existing `HALL_3V3` `F.Cu` track south of `y = 83`), `RLED_R (111.300, 83.000) rot=180°`.
  - **CPL note:** Verify JLCPCB library pin-1 orientation for `C12624` (`KENTO KT-0603G`) at quote preview and adjust CPL rotation by `180°` if JLCPCB defines `0°` with cathode west.

---

## 6. Decisions Record (`docs/decisions.md`)

1. **`D-062` canonical entry backfilled:** Extracted the verbatim substance of the adopted 2026-11-21 3-cell decision from branch `issue-296-centre3` commits `c6c0cd532` and `e4cfe79d6` (NiMH AA `×3`, `1,900 mAh` Eneloop `BK-3MCD`, `3.15 V` warning / `2.85 V` critical cutoff, `12.2-day` runtime model, `TPS63070` buck-boost, power-board contact/PTC requirements) and inserted it in numerical order between `D-061` and `D-063`, with a forward pointer to `D-071`'s return to a north 3-cell row.
2. **Supersession amendments added:** Added explicit supersession pointers under **`D-048`**, **`D-059`**, and **`D-060`** wherever 4-cell pack counts or superseded bay geometries remained unannotated.
3. **Reserved number respected:** Confirmed **`D-064` is NOT created or used** (remains reserved).
4. **Draft `D-072` appended:** Recorded this Main schematic/circuit correction pass under the next free number (**`D-072`**), including hashes, verification results, and the explicit PO sign-off gate on `D2 → Q_OR`.

---

## 7. Complete Board Delta & Verification Gate Results

### 7.1 Exhaustive Footprint Delta Table (vs `c8bde0a6c`)

Every single component change on `wmain.kicad_pcb` is itemized below; all other **46** footprints (including `U1`, `U2`, `U3`, `U4`, `J4`, `JINT_L`, `JINT_R`, `JPAD`, `JSWD`, `SW1`, `H1–H3`, `D1`, `L1`, `CIN*`, `COUT*`, `RFB*`, `RFA/B/C`, `RPD*`, `TP*`) are **100% untouched**:

| Change Type | RefDes | Base (`c8bde0a6c`) | New (`bakeoff1-main-neon`) | Reason |
|---|---|---|---|---|
| **Deleted** | `D2` | `SOD-123` @ `(121.500, 124.800)` | — | F-03 / F-02 (`D2 → Q_OR`) |
| **Deleted** | `Q1` | `SOT-23` @ `(108.000, 96.000)` | — | F-02 (always-on divider) |
| **Deleted** | `RVG` | `R_0603` @ `(125.500, 108.000)` | — | F-02 (always-on divider) |
| **Deleted** | `RVPD` | `R_0603` @ `(121.500, 108.000)` | — | F-02 (always-on divider) |
| **Added** | `Q_OR` | — | `SOT-23` (`AO3401A`) @ `(108.000, 96.000) rot=0°` | F-03 / F-02 (reuses vacated `Q1` land) |
| **Added** | `R_OR` | — | `R_0603` (`10k`) @ `(113.600, 89.300) rot=90°` | F-03 (`Q_OR` `VBUS` pull-down) |
| **Replaced + Moved** | `JBATT` | `GH2` @ `(124.000, 117.000) rot=0°` | `JST_GH_BM02B-GHS-TBT` @ `(123.200, 105.500) rot=90°` | F-06 (real footprint; all 4 rotations collided at old site) |
| **Replaced + Moved** | `DLED_L` | `R_0603` @ `(90.250, 83.000) rot=0°` | `LED_0603` @ `(92.000, 83.000) rot=180°` | F-11 (polarity footprint + symmetric `x = 92`) |
| **Replaced + Moved** | `DLED` | `R_0603` @ `(98.250, 83.000) rot=0°` | `LED_0603` @ `(100.000, 83.000) rot=180°` | F-11 (polarity footprint + symmetric `x = 100`) |
| **Replaced + Moved** | `DLED_R` | `R_0603` @ `(106.250, 83.000) rot=0°` | `LED_0603` @ `(108.000, 83.000) rot=180°` | F-11 (polarity footprint + symmetric `x = 108`) |
| **Moved (companion)** | `RLED_L` | `R_0603` @ `(93.750, 83.000) rot=0°` | `R_0603` @ `(95.800, 83.000) rot=180°` | F-11 (stays adjacent to `DLED_L`) |
| **Moved (companion)** | `RLED` | `R_0603` @ `(101.750, 83.000) rot=0°` | `R_0603` @ `(103.000, 82.300) rot=90°` | F-11 (stays adjacent to `DLED`, clears `HALL_3V3`) |
| **Moved (companion)** | `RLED_R` | `R_0603` @ `(109.750, 83.000) rot=0°` | `R_0603` @ `(111.300, 83.000) rot=180°` | F-11 (stays adjacent to `DLED_R`) |

*(Schematic-only reconciliation: `J2/J3` stale `FH12` symbols in `wmain.kicad_sch` were updated to `JINT_L` (`OVERLAP14M`) / `JINT_R` (`OVERLAP14`) to match the already-installed D-069 PCB pad fields 1-to-1; PCB `JINT_L`/`JINT_R` footprints were not touched.)*

### 7.2 Gate Verification Matrix (Measured on Installed Files)

| Gate / Invariant | Base (`c8bde0a6c`) | Installed (`bakeoff1-main-neon`) | Verdict |
|---|---:|---:|---|
| **KiCad ERC (`erc.json`)** | — | **`0` errors, `0` warnings** | **PASS** |
| **Schematic ↔ PCB Parity** | Stale (`J2/J3` mismatch) | **`57/57` components, `42/42` named nets, `0` diffs** | **PASS** |
| **BOM (`BOM-jlcpcb.csv`) ↔ PCB Parity** | Stale (`55` rows) | **`57/57` RefDes & footprint exact match, `0` diffs** | **PASS** |
| **Connectivity (Pad-Level Single-Group)** | `45/45`, `0` unconnected | **`42/42` named nets single-group, `0` ratsnest unconnected** *(3 obsolete F-02 nets deleted)* | **PASS** |
| **KiCad DRC (`shorting_items`)** | `0` | **`0`** | **PASS** |
| **KiCad DRC (`tracks_crossing`)** | `0` | **`0`** | **PASS** |
| **KiCad DRC (`unconnected_items`)** | `0` | **`0`** | **PASS** |
| **KiCad DRC (`lib_footprint_issues`)** | `0` | **`0`** | **PASS** |
| **KiCad DRC (Total / Breakdown)** | `569` (`clearance 433`, `silk_over_copper 14`, `track_dangling 66`, `via_dangling 14`, `copper_edge 30`, `hole_clearance 3`, `hole_to_hole 2`, `items_not_allowed 1`, `annular 1`, `via_diam 1`, `silk_edge 2`, `silk_overlap 2`) | **`526`** (**−43 improved**: `clearance 398`, `silk_over_copper 9`, `track_dangling 63`, all others unchanged) | **PASS** |
| **Copper Containment (`copper_containment.py`)** | PASS (`0` crossing, `0` touching, `31` CLOSE) | **PASS** (`3,990` shapes, `0` crossing, `0` touching, exact same `31` CLOSE: `28` JINT + `2` inherited `MUX_A0` In2.Cu + `GND` In1.Cu island at `0.4981 mm`) | **PASS** |
| **Reviewer Clearance Census — Copper (`< 0.20 mm`)** | `213` pairs | **`182` pairs (`0` genuinely new)** *(1 string-unmatched pair `(0.175 mm, F.Cu, ('GND','PAD_SCL') @ (106.338, 92.725))` proven identical to baseline `RV2.2 ↔ trk:PAD_SCL:(106.2,91.6)-(106.2,93.9)` at `0.1750 mm` after F-02 renamed `RV2.2` net `VBAT_DRAIN → GND`)* | **PASS** |
| **Reviewer Clearance Census — Holes (`< 0.25 mm`)** | `11` pairs | **`11` pairs (`0` unmatched / `0` new)** | **PASS** |
| **Keep-Outs (`TRACKPAD`, `ANTENNA`, `MH21`, `HOLE_RESERVATION`)** | `0` new hits | **`0` pad hits on `TRACKPAD_KEEP_OUT` (`disc.py new []`), `0` on `ANTENNA`, `0` on `MH21`, `0` on `HOLE_RESERVATION`** | **PASS** |
| **`JINT_L` / `JINT_R` Pad Fields** | Baseline | **100% byte-identical** in geometry, coordinates, layers, shapes, rotations, and net names *(only KiCad sequential net-code integers shifted by −3 due to deleting 3 F-02 nets)* | **PASS** |
| **`.kicad_pro` Integrity** | `39523b6f…483348f83` | **`39523b6f02ef0b83d93d9661fa86e729052b3c87a1ae1e4ec49d577483348f83`** (exact match) | **PASS** |
| **`Edge.Cuts` Outline & Symmetry** | `12` items, `3,126.663 mm²`, `symdiff = 0.1000 mm²` | **`12` items identical, `3,126.663 mm²`, `symdiff = 0.1000 mm²`** | **PASS** |
| **Non-POFV Via Audit (new vias)** | — | **All 6 new `GND` vias clear of every SMD pad (`d = 0.90–3.16 mm`), solidly inside `In1.Cu` `GND` zone** | **PASS** |

---

## 8. Summary of PO Decision Points & Downstream Follow-Ups

1. **PO Decision — Power OR-ing Topology (`D2 → Q_OR + R_OR`, Draft `D-072`):** Approve Option A (implemented: `AO3401A + 10 kΩ`, preserves D-062 `3.15 V / 2.85 V`, cold-starts at `3.084 V` nom, fixes F-02 USB-only reverse leakage, adds reverse-polarity immunity) vs Option B (keep `D2`, raise low-battery warning to `≥ 3.50 V`) vs Option C (keep `D2` and accept `3.15–3.50 V` cold-start dead zone).
2. **PO Acknowledgement — `2.85 V < 3.00 V` Cold-Start Boundary:** Confirm acceptance of the intrinsic TPS63070 behavior below the `3.15 V` warning threshold (continuous discharge runs cleanly to `2.85 V`; cold-restart after manual switch-OFF requires `≥ 3.08 V` nom or USB).
3. **Downstream Case & Harness Pass:** Update the internal `JBATT` harness route entry to board `(123.2, 105.5)` (shorter straight-line span `104.74 mm` to north-row power board `J1`), and enforce Pin-1-to-Pin-1 verified wiring on the 2-pin `GHR-02V-S` battery harness.
4. **Pre-Order Assembly Checks:** Verify JLCPCB CPL orientation for `LED_0603` (`DLED_L/DLED/DLED_R`, `C12624`) and `Q_OR` (`AO3401A`, `C15127`) at quote preview; keep the inherited D-070/D-071 note that the pre-existing U1-field pairs at `0.0505–0.0516 mm` require fabricator sign-off prior to fabrication release. Optional respin item: add a shared `10 kΩ` transient series resistor on `U2.1 (PS/SYNC)` + `U2.14 (EN)` if `U2` is ever re-laid.

---

## 9. Token / Usage Self-Report

- **Tool-reported token/usage figures:** This Antigravity CLI agent harness does **not** expose live input/output/cached token counters or billing telemetry to the agent inside the session (the conversation underwent one automatic context compaction during execution). Therefore no synthetic or estimated token counts are invented here; the **PMO's before/after usage snapshot** is the authoritative usage record for this run.
- **Session scope summary (factual):** Read all required inputs (`brief.md`, `REVIEW-overall-carbon.md`, `REPORT-main-correction-v6.md`, `e834bde68` power-board footprint/report, `c6c0cd532`/`e4cfe79d6` D-062 history) + datasheet checks, authored 2 footprints (`JST_GH_BM02B-GHS-TBT.kicad_mod`, `LED_0603.kicad_mod`), updated schematic/symbols/PCB/BOM/`docs/decisions.md`, and executed the full KiCad + reviewer verification suite on the installed board files.
