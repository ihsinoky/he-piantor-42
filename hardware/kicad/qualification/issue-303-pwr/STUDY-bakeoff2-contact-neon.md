# Bake-off Round 2 Study — Power Board Cell-Contact Connection Method (`neon`)

- **Worker:** `neon` (Gemini 4 Neon)
- **Date:** 2026-12-07
- **Branch / Base commit:** `bakeoff2-contact-neon` (branched from `power-board-row-redesign` @ `fa6d92622`)
- **Scope:** STUDY ONLY — `pwr.kicad_pcb`, `pwr-row.kicad_pcb`, and `pwr.kicad_sch` are unmodified. One standalone draft footprint (`pwr.pretty/CELL_AA_END_WIRE_PAD.kicad_mod`) is added to specify the recommended outer-end wire termination pad.
- **Coordinate conventions:** Board-local frame has origin at the NW corner (`X ∈ [0, 176.0]`, `+X` east; `Y ∈ [0, 15.4]`, `+Y` south). Assembly transform verified from `pwr-row.kicad_pcb`: `asm = local + (−88.00, −62.20)`. Board bottom `Z = −0.65`, board top `Z = +0.15`.

---

## Executive Summary

Direct verification of `pwr-row.kicad_pcb` (`fa6d92622`) and the official Keystone Electronics engineering drawings confirmed **finding F-07** and uncovered **three additional blocking discrepancies** in the current power-board records:

1. **Keystone 5231 datasheet mismatch (new showstopper):** Project records (`design-note.md`, `FABRICATION.md`, `REPORT-power-board-row-correction.md`) treat Keystone `5231` as a positive solid button with a recessed "location facility" fitting inside a `0.75 mm` working span on a `3.80 × 5.00 mm` pad. Official Keystone drawing `5231` / `5231TR` shows it is actually a **Surface Mount (SMT) leaf-spring contact** (`13.84 mm` tall, `0.25 mm` spring steel, `7.62 × 5.08 mm` minimum pad behind the contact face, `6.99 mm` base depth, `60.45 mm` AA pair span, no positive location facility). It cannot fit on `CELL_AA_CONTACT_PAIR_JE` pad 1 or inside the `4.00 mm` inter-cell gap. Any viable solution must close **both** the negative (`209`) and positive (`5231`) interfaces.
2. **Keystone 209 open connection & under-cell ear land (F-07 confirmed):** Keystone `209` (`11.77–12.09 mm` tall, `7.92 mm` wide, `0.30 mm` Ni-plated spring steel, `5.90 mm` inner back-leg channel, clips on `1.52–1.78 mm` fin) has its solder ear near the top (`Z ≈ 10.5–11.5 mm`) and no bottom terminal. All three pad-2 "ear lands" (`local Y [5.20, 10.20]`) lie 100% beneath each cell cylinder (`0.00 mm` clearance on centerline `Y = 7.70`, `0.445 mm` at pad edges `Y = 5.20/10.20`), so any wire or solder blob there lifts cells `1.0–1.5 mm` into the `Z = 15.35 mm` case shelf ceiling.
3. **Report table typo on Slot 3:** `REPORT-power-board-row-correction.md` (and the brief) lists Fin Slot 3 as `asm X [+22.35, +25.00]`; actual `Edge.Cuts` in `pwr-row.kicad_pcb` is `local X [114.35, 117.00]` = **`asm X [+26.35, +29.00]`** (4.00 mm stale entry from the superseded 50.5 mm-pitch build).
4. **East-end crowding & high B.Cu return resistance:** `F1` (`local X [167.50, 170.50], Y [2.80, 4.00]`) starts `0.25 mm` inside `BT3`'s `50.50 mm` cylinder span (`167.75`) and collides with any vertical east-end contact at `BT3+`. Meanwhile `PACK_NEG` returns `167.8 mm` on `B.Cu` as a `1.00 mm` trace (`87.8 mΩ` of `99.7 mΩ` total PCB copper resistance) across an otherwise empty bottom copper layer.

**Recommendation — Candidate 1 (Retained Fin-Clip Monolithic-Bridge Architecture):**
- **Parts:** **3× Keystone `209`** (existing negative snap-on leaf spring on Fins 1–3) + **1× Keystone `228`** (companion positive snap-on button with location facility, `11.43 mm` tall, `0.25 mm` Ni-plated steel, clips on the same `1.52–1.78 mm` wall thickness on a new side-supported East Fin 4 at `BT3+`) + two `~12 mm` `22 AWG` silicone-insulated outer-end jumper wires. **Total contact BOM: `$1.14`** (Qty 1 DigiKey, 2026-12-07).
- **Why it wins:**
  - Because `BRIDGE_N` (`BT1+ ↔ BT2−`) and `BRIDGE_S` (`BT2+ ↔ BT3−`) connect to **no other component** in `pwr.kicad_sch`, each joint's `Keystone 209` acts as a **single monolithic `0.30 mm` spring-steel bridge** (east leaf spring contacts `BT2−`/`BT3−`; west `5.90 mm`-deep back leg contacts `BT1+`/`BT2+` through a `0.80 mm` PETG `Ø6.5 mm` reverse-insertion keying aperture). That eliminates **all four inter-cell PCB solder joints** and **all under-cell copper/wires**.
  - Electrical connection to `pwr-row.kicad_pcb` happens **only at the two cell-free outer ends** (`BT1−` west pad at local `(3.20, 9.60)`, `BT3+` east pad at local `(171.80, 5.70)`), with `0.00 mm` cell lift, `0.00 mm` protrusion below `Z = −0.65` (zero case floor pockets), and `Z_max = 12.24 mm` (`+2.41 mm` below cell top `14.65 mm`, `+3.11 mm` below shelf ceiling `15.35 mm`).
  - **Lowest contact resistance (`~82 mΩ` typical / `~160 mΩ` aged)** because leaf springs have `~1.1 mΩ` bulk steel resistance (vs `~65 mΩ` each for `Ø0.50 mm` music-wire conical coils in Candidate 2): contact drop is **`41 mV` @ `0.50 A`** (`13.7%` of `0.30 V`) and **`82 mV` @ `1.00 A`** (`27.3%` of `0.30 V` / `18.2%` of `0.45 V`). Widening the `B.Cu` `PACK_NEG` trace to a `10.0 mm` pour recovers **`83 mΩ` (`83 mV` @ `1.00 A`)** for `$0`.
  - **Lowest backtracking:** Keeps all three existing fin slots (`Slots 1–3`), keeps `54.50 mm` pitch and `176.0 × 15.4 × 0.80 mm` board outline, keeps `Keystone 209`, and closes C8 reverse-insertion keying.

---

## 1. Verified Current State

### 1.1 Measured Board Geometry (`pwr-row.kicad_pcb`, commit `fa6d92622`)

Parsed directly from `hardware/kicad/qualification/issue-303-pwr/pwr-row.kicad_pcb` (not taken from report tables):

| Feature | Local coords (mm) | Assembly coords (mm) | Notes / Verification |
|---|---|---|---|
| Board outline (`Edge.Cuts`) | `X [0.00, 176.00]`, `Y [0.00, 15.40]` | `X [−88.00, +88.00]`, `Y [−62.20, −46.80]` | `0.80 mm` thick (0.01 mask / 0.035 Cu / 0.71 FR4 / 0.035 Cu / 0.01 mask); `Z ∈ [−0.65, +0.15]` |
| Snap-tongue keep-outs | `Y [0.00, 0.50]` & `[14.90, 15.40]` | `Y [−62.20, −61.70]` & `[−47.30, −46.80]` | Usable interior width `14.40 mm` (`Y ∈ [0.50, 14.90]`) |
| Cell centres (`BT1` / `BT2` / `BT3`) | `(33.50, 7.70)` / `(88.00, 7.70)` / `(142.50, 7.70)` | `(−54.50, −54.50)` / `(0.00, −54.50)` / `(+54.50, −54.50)` | Pitch `54.50 mm`; all `+` east / `−` west |
| Cell cylinders (IEC max `50.50 × Ø14.50`) | `BT1 [8.25, 58.75]`; `BT2 [62.75, 113.25]`; `BT3 [117.25, 167.75]` | `BT1 [−79.75, −29.25]`; `BT2 [−25.25, +25.25]`; `BT3 [+29.25, +79.75]` | Bottom `Z = 0.15`, top `Z = 14.65` (shelf ceiling `Z = 15.35` → `0.70 mm` headroom) |
| Inter-cell axial gaps (`50.50` max cell) | Joint 1 `[58.75, 62.75]`; Joint 2 `[113.25, 117.25]` | Joint 1 `[−29.25, −25.25]`; Joint 2 `[+25.25, +29.25]` | **`4.00 mm`** each |
| Outer end spans (to board edge) | West `[0.00, 8.25]`; East `[167.75, 176.00]` | West `[−88.00, −79.75]`; East `[+79.75, +88.00]` | **`8.25 mm`** each (East shared with `F1`, `J1`, `J2`) |
| Fin Slot 1 (`BT1−`) | `X [5.35, 8.00]`, `Y [3.20, 12.20]` | `X [−82.65, −80.00]`, `Y [−59.00, −50.00]` | Fin east face `local 7.50` (`asm −80.50`) |
| Fin Slot 2 (`BT2−`) | `X [59.85, 62.50]`, `Y [3.20, 12.20]` | `X [−28.15, −25.50]`, `Y [−59.00, −50.00]` | Fin east face `local 62.00` (`asm −26.00`) |
| **Fin Slot 3 (`BT3−`)** | **`X [114.35, 117.00]`**, `Y [3.20, 12.20]` | **`X [+26.35, +29.00]`**, `Y [−59.00, −50.00]` | **Discrepancy:** Correction report table & brief stated `[+22.35, +25.00]` (4.00 mm stale typo) |
| Pad 2 "ear lands" (`BT1.2` / `BT2.2` / `BT3.2`) | `[8.25, 11.20]` / `[62.75, 65.70]` / `[117.25, 120.20]` × `Y [5.20, 10.20]` | `[−79.75, −76.80]` / `[−25.25, −22.30]` / `[+29.25, +32.20]` | **100% underneath each cell's cylinder** (`2.95 × 5.00 mm`) |
| Pad 1 "+ lands" (`BT1.1` JE / `BT2.1` JE / `BT3.1` full) | `[55.80, 59.60]` / `[110.30, 114.10]` / `[164.80, 170.20]` × `Y [5.20, 10.20]` | `[−32.20, −28.40]` / `[+22.30, +26.10]` / `[+76.80, +82.20]` | Extend `2.95 mm` underneath each cell's cylinder (`3.80 × 5.00` JE; `5.40 × 5.00` full) |
| `F1` (`PTC_1206`, `1206L050/24WR`) | ctr `(169.00, 3.40)`, pads `X [167.50, 170.50]`, `Y [2.80, 4.00]` | ctr `(+81.00, −58.80)` | **Overlaps `BT3`'s `50.50` end (`167.75`) by `0.25 mm` and blocks any vertical `BT3+` contact** |
| `J1` (`GH_2P`, `BM02B-GHS-TBT`) | ctr `(172.90, 12.30)`, rot `0°`, body `~5.75 × 4.32 mm` (`X [170.025, 175.775]`) | ctr `(+84.90, −49.90)` | Pin 1 `VBAT_OUT` `(172.275, 12.30)`, Pin 2 `PACK_NEG` `(173.525, 12.30)` |
| `J2` (`SW_PADS_2P`) | ctr `(174.30, 7.70)`, rot `0°`, pads `(174.30, 5.70)` & `(174.30, 9.70)` | ctr `(+86.30, −54.50)` | `1.40 × 1.60 mm` pads at `4.00 mm` N–S pitch |
| `TP1` / `TP2` (`Ø2.00 mm`) | `TP1 (166.50, 13.00)` (`PACK_POS_RAW`); `TP2 (2.90, 3.40)` (`PACK_NEG`) | `TP1 (+78.50, −49.20)`; `TP2 (−85.10, −58.80)` | `TP1` sits under `BT3` corner (unprobeable when populated) |
| `PACK_NEG` B.Cu return | `167.80 mm × 1.00 mm` at `Y = 14.30`; vias `(4.20, 14.30)` & `(172.00, 14.30)` | `Y = −47.90` | **`87.8 mΩ` at 20 °C** (single `0.60/0.30` via at each end) |

### 1.2 Cylinder Under-Clearance Proof (Why Pad 2 Lifts Cells)

For an IEC max AA cylinder (`Ø14.50 mm`, `R = 7.25 mm`; Panasonic eneloop `BK-3MCD` max `Ø14.35 mm`, `R = 7.175 mm`) resting on `Z = 0.15` along `Y = 7.70`, the vertical gap between board top and cylinder surface at transverse offset `|dy| = |Y − 7.70|` is $z_{\text{clear}} = R - \sqrt{R^2 - dy^2}$:

| Offset `|dy|` (mm) | Local `Y` (mm) | IEC max (`Ø14.50`) `z_clear` (mm) | Eneloop max (`Ø14.35`) `z_clear` (mm) | Feature at this `Y` |
|---:|---:|---:|---:|---|
| `0.0` | `7.70` | **`0.000`** | **`0.000`** | Center of pad 1 & pad 2 (cylinder tangent line) |
| `2.5` | `5.20` / `10.20` | **`0.445`** | **`0.450`** | Outer N/S edges of pad 1 & pad 2 (`5.00 mm` wide) |
| `4.5` | `3.20` / `12.20` | `1.566` | `1.587` | N/S edges of fin slots (`9.00 mm` wide) |
| `5.4` | `2.30` / `13.10` | `2.412` | `2.451` | N/S edges of `10.80 mm` plates (`5202`/`5224`) |
| `6.0` | `1.70` / `13.70` | `3.180` | `3.240` | Outer margin inside snap-tongue keep-out (`0.50 mm`) |

Because pad 2 spans `|dy| ≤ 2.5 mm` (`z_clear ≤ 0.445 mm`), **any wire lead (`24–22 AWG`, Ø1.0–1.5 mm insulated / Ø0.5–0.65 mm bare) plus solder meniscus (`0.5–0.8 mm`) landing on pad 2 physically lifts the cell by `1.0–1.5 mm`**, pushing cell tops to `Z = 15.65–16.15 mm` directly into the `Z = 15.35 mm` case shelf ceiling.

### 1.3 Verified Datasheet Audit of Current Parts (`Keystone 209` and `Keystone 5231`)

| Part | Project record assumption | Official Keystone drawing / datasheet reality | Engineering verdict |
|---|---|---|---|
| **Keystone `209`** | Leaf spring (`−` ends), clips on `1.52–1.78 mm` fin, "tail soldered to ear land beside slot", height `≈11.4 mm` | `0.30 mm` (`0.012"`) Ni-plated spring steel; width **`7.92 mm`** (`0.312"`); overall height **`11.77–12.09 mm`** (`0.463"`/`0.476"`); inner back-leg channel depth **`5.90 mm`** (`0.232"`); side retention barbs grip **`1.52–1.78 mm`** (`0.060"`–`0.070"`) wall; **solder ear (`~3.81 mm` tab, `~1.27–1.52 mm` hole) is at top/back (`Z ≈ 10.5–11.5 mm`) — NO bottom terminal**. Keystone catalog p.42 Fig. 2 rates a `209+209` AA pair at `L = 57.4 mm` (`3.45 mm` deflection/spring at `50.5 mm`, free reach `~3.8–4.2 mm`, flat compressed `~0.45 mm`). | **Usable mechanically**, but electrical path from top ear to PCB was never designed, and pad 2 under the cell is unusable. |
| **Keystone `5231`** | "Button contact, positive, with solder tab, AA (recessed button = D-059 location facility)", works in `0.75 mm` span west of `+26.00`, nothing east of face plane | **NOT a positive button.** Official Keystone `5231` (`5231TR`) is an **SMT leaf-spring contact**: `0.25 mm` (`0.010"`) annealed spring steel, Tin-Nickel plated; height **`13.84 mm`** (`0.545"`); body width `11.04 mm` (`0.435"`); SMT foot sits **behind** the contact face requiring minimum pad **`7.62 × 5.08 mm`** (`0.300" × 0.200"`) with `Ø2.49 mm` (`0.098"`) anchor hole and `6.99 mm` (`0.275"`) footprint depth (`60.45 mm` / `2.380"` AA pair spacing); **NO recessed positive button / location facility**. | **DISQUALIFIED.** Does not fit `3.80 × 5.00 mm` pad 1, collides with `4.00 mm` inter-cell gap & fin, and does not provide reverse-insertion keying. Must be replaced. |

### 1.4 Series Topology Fact (`pwr.kicad_sch`)

Verified from `hardware/kicad/qualification/issue-303-pwr/pwr.kicad_sch`:
- `PACK_NEG`: `J1.2` ↔ `TP2` ↔ `BT1−`
- `BRIDGE_N`: `BT1+` ↔ `BT2−` (**no other component connects to this net**)
- `BRIDGE_S`: `BT2+` ↔ `BT3−` (**no other component connects to this net**)
- `PACK_POS_RAW`: `BT3+` ↔ `TP1` ↔ `F1.1`
- `PACK_POS_FUSED`: `F1.2` ↔ `J2.1`
- `VBAT_OUT`: `J2.2` ↔ `J1.1`

**Architectural consequence:** The PCB **only** needs electrical access to the cell stack at the **two outer pack ends** (`BT1−` west and `BT3+` east), where `8.25 mm` of cell-free end zones exist. Inter-cell junctions `BRIDGE_N` and `BRIDGE_S` do not need to route down to the PCB and back up if bridged directly at cell-axis height (`Z ≈ 7.35 mm`).

---

## 2. Design Current and Series Voltage-Drop Budget

Derived from the wireless power tree records (`docs/decisions.md` D-049/D-052/D-053/D-058, `.issue280-runtime/aa-sizing.md`, `.issue284-runtime/mcu-power.md`, `.issue292-runtime/wmain-design.md`, and TI **TPS63070** `SLVSC58` datasheet + Littelfuse **1206L050/24WR** datasheet):

### 2.1 Pack & Converter Envelope
- **Cells:** 3× AA NiMH (Panasonic eneloop `BK-3MCD`, `2000 mAh` typ / `1900 mAh` min, `R_cell ≈ 25 mΩ` fresh @ 1 kHz, rising to `~50 mΩ` near EOD).
  - Open-circuit pack voltage: **4.35 V** fresh (`1.45 V`/cell), **3.60 V** nominal plateau (`1.20 V`/cell), **3.00 V** EOD (`1.00 V`/cell).
- **Converter (`U2` on Wireless Main):** TI **TPS63070RNMR** (`SYS_3V3 = 3.30 V`, PFM/PSM enabled):
  - Operating `V_IN`: **2.0–16.0 V** (falling UVLO `1.85 V` typ).
  - **Cold-start threshold** into discharged output: **`V_IN ≥ 3.00 V`**.
  - **Soft-start / inrush input current limit:** **`1.00 A` typ** (switch peak current limit `3.6 A` typ / `3.1 A` min).
- **Series protection (`F1`):** Littelfuse **1206L050/24WR** PPTC (`I_hold = 0.50 A`, `I_trip = 1.00 A`, `R_min = 0.15 Ω`, post-trip `R_1max = 0.75 Ω`; typical initial `~0.25 Ω`).

### 2.2 Operating & Design Currents Used
1. **`I_typing = 0.10 A`** (actual wireless continuous-typing peak): 7× `TMAG5253BA3` per-bank (`18.2–35 mA`) + `ISP1807-LR` nRF52840 active/TX (`~15 mA`) + Cirque `TM040040` active (`~5 mA`) ≈ `55–70 mA` @ `3.3 V` (`~0.23 W`) → at `3.0 V` pack and `η = 0.85`: `0.090–0.10 A`.
2. **`I_hold = 0.50 A`** (continuous steady-state ceiling set by `F1` PTC hold rating and `SS-12D10` `0.5 A` slide switch rating; also bounds legacy high-load typing `1.42 W` at `3.0 V`).
3. **`I_design = 1.00 A`** (**binding design current** for drop-budget evaluation): TPS63070 cold-start soft-start inrush limit (`~1.0 A` typ, brief ms-class charging of Main's `SYS_3V3` bulk caps — below `F1`'s thermal trip time) and `F1`'s trip floor. At nominal `3.60 V` (or partially discharged `3.45 V` swap), total drop must stay within the **`0.30–0.45 V`** budget so `V_IN` stays `≥ 3.00 V` during cold start!
4. **`I_surge = 1.50 A`** (stress-check for brief sub-ms low-voltage boost peak prior to input decoupling).

### 2.3 Baseline Non-Contact Series Resistance Already in the Chain

| Series element (excluding cell contacts) | Min (mΩ) | Typical (mΩ) | Worst / Post-trip (mΩ) | Source / Calculation |
|---|---:|---:|---:|---|
| `F1` PTC (`1206L050/24WR`) | 150 | 250 | 750 | Littelfuse datasheet (`R_min = 0.15 Ω`, `R_1max = 0.75 Ω`) |
| Off-board switch `SS-12D10` + `220 mm` 26 AWG loop | 50 | 60 | 80 | Switch `30–50 mΩ` + `0.22 m × 133.8 mΩ/m = 29.4 mΩ` |
| `J1` + `JBATT` (4× JST GH contacts) + `250 mm` 28 AWG cable | 93 | 113 | 173 | `4 × 10–30 mΩ` + `0.25 m × 212.9 mΩ/m = 53.2 mΩ` |
| `pwr-row` PCB copper (current `1.00 mm` `B.Cu` `PACK_NEG`, 1 oz @ 20 °C) | 99.7 | 99.7 | 111.5 (@50 °C) | `PACK_NEG` `87.8` + `POS_FUSED` `4.1` + `VBAT_OUT` `6.1` + bridges `1.7 mΩ` |
| **Subtotal (board + harness + F1, current PCB)** | **392.7** | **522.7** | **1,114.5** | Already `523 mV` @ `1.0 A` (and `261 mV` @ `0.5 A`)! |
| **Subtotal with upgraded `10.0 mm` `B.Cu` `PACK_NEG` pour (`16.3 mΩ` PCB)** | **309.3** | **439.3** | **1,021.2** | **Saves `83.4 mΩ` (`83 mV` @ `1.0 A`) for `$0`!** |
| *(Ref: 3× eneloop AA internal `R_i`)* | *(60)* | *(75)* | *(150)* | *`3 × 25 mΩ` fresh (`BK-3MCD` datasheet)* |

**Critical budget conclusion:** Because `F1`, the switch loop, and the GH harness already consume `~423 mΩ` typical (leaving almost zero slack at `1.0 A` cold start), the **total cell-contact assembly resistance across all 6 cell interfaces must stay `≤ 100 mΩ` typical** (contributing `≤ 100 mV` @ `1.0 A`, i.e., `≤ 22–33%` of the `0.30–0.45 V` budget, and `≤ 50 mV` @ `0.5 A`), **and** `PACK_NEG` on `B.Cu` should be widened to a `10.0 mm` pour.

---

## 3. Candidate Connection Methods

Four architecturally distinct connection methods were engineered and audited against the verified physical, electrical, assembly, and procurement constraints.

### Candidate 1 (RECOMMENDED) — Retained Fin-Clip Monolithic-Bridge (`Keystone 209` ×3 + `Keystone 228` ×1 + Relocated Outer-End Wire Pads)

#### Architecture
- **West end (`BT1−`, `PACK_NEG`):** Existing Fin 1 (`1.52–1.78 mm`, nominal `1.65 mm`) rises through unchanged **Slot 1** (`local X [5.35, 8.00]`). A `Keystone 209` clips onto Fin 1 with its leaf spring facing east (`BT1−`) and its top solder ear facing west into the cell-free west end zone. A `~12 mm` `22 AWG` silicone-insulated stranded wire drops cleanly down the west face of Fin 1 to a relocated `2.00 × 3.40 mm` SMT pad at `local (3.20, 9.60)` — `100%` clear of `BT1`.
- **Inter-cell joints (`Joint 1: BT1+ ↔ BT2−` and `Joint 2: BT2+ ↔ BT3−`):** Existing Fins 2 and 3 (`1.52–1.78 mm`, nominal `1.65 mm`, top `Z = 10.50 mm`) rise through unchanged **Slot 2** (`local X [59.85, 62.50]`) and **Slot 3** (`local X [114.35, 117.00]`). One `Keystone 209` clips onto each joint fin:
  - Its **east leaf spring** contacts `BT2−` / `BT3−`.
  - Its **west back leg** (`0.30 mm` Ni-plated spring steel, `7.92 mm` wide `Y ∈ [3.74, 11.66]`, `5.90 mm` deep `Z ∈ [4.60, 10.50]` — side barbs only, clear of center) serves **directly** as the positive contact face for `BT1+` / `BT2+` (`Ø5.0–5.5 mm` pip centered at `Y = 7.70, Z = 7.30–7.40 mm`).
  - **Zero wires, zero solder joints, and zero PCB copper pads** are needed at Joint 1 and Joint 2: current bridges directly across the single monolithic `0.30 mm` spring-steel U-clip!
  - **Mechanical reverse-insertion keying (C8):** A `0.80 mm` thick PETG keying wall on the west face of Fins 2 and 3 with a `Ø6.5 mm` central circular aperture centered at `(Y = 7.70, Z = 7.35 mm)` passes the protruding AA `+` pip (`≥ 1.00 mm` tall, `Ø5.0–5.5 mm`) cleanly while blocking any reversed flat `−` cell base `0.80 mm` short of the metal clip. Because the `0.80 mm` keying wall nests around the `+` pip (inside the cell's `≥ 1.00 mm` pip-to-shoulder setback), it adds **`0.00 mm`** beyond the IEC `50.50 mm` tip-to-base length.
- **East end (`BT3+`, `PACK_POS_RAW`):** A new side-wall-supported case **Fin 4** (`1.65 mm` nom / `1.52–1.78 mm`, `Z = 0.25..10.50 mm`, clearing the board top by `0.10 mm` — **no 4th PCB slot required**) at `local X [168.10, 169.75]` (`max 169.88`) carries one **Keystone `228`** (companion positive snap-on contact with built-in location facility, `0.25 mm` Ni-plated spring steel, `11.43 mm` tall, `7.92 mm` wide, clips over `1.52–1.78 mm` wall). Its top/back solder ear connects via a `~12 mm` `22 AWG` silicone wire down the east face of Fin 4 to a relocated `2.00 × 3.40 mm` SMT pad at `local (171.80, 5.70)`. `J1` rotates `90°` to `(173.50, 11.75)` and `F1` shifts to `(172.25, 1.60)` to give `≥ 0.29 mm` clearance everywhere.

#### Fit Numbers (Axial & Z Envelopes)
- **Joint 1 & Joint 2 axial stack (`54.50 mm` pitch, `4.00 mm` inter-cell gap):**
  - Solid stack = `t_fin (1.52..1.78)` + `t_209_back (0.30)` = **`1.82–2.08 mm`** → Bay 1 & Bay 2 inside length `L_bay = 54.50 − (1.82..2.08) = ` **`52.42–52.68 mm`**.
  - Spring working gap at IEC max cell (`50.50 mm`): **`1.92–2.18 mm`** (`+1.47 to +1.73 mm` bottom-out margin over `209`'s `0.45 mm` flat compressed thickness; `+1.17 to +1.43 mm` over the `0.75 mm` Stage-1 datum).
  - Spring working gap at eneloop typ (`50.20 mm`): **`2.22–2.48 mm`** → `~1.32–1.58 mm` compression preload against `~3.80 mm` conservative free leaf reach.
  - Spring working gap at IEC min cell (`49.20 mm`): **`3.22–3.48 mm`** → `~0.32–0.58 mm` minimum preload (adequate for eneloop; **optional `0.50 mm` nickel-plated brass/steel shim** on `209`'s west face raises IEC-min preload to **`0.95–1.08 mm`** while keeping **`+0.97..+1.10 mm`** bottom-out margin at `50.50 mm` — flagged as PO Decision Point #1).
- **Bay 3 east-end axial stack:** Fin 3 east face `116.50` to `Keystone 228` west contact face `167.85` → `L_bay3 = ` **`51.35 mm`**. Spring working gap = **`0.85 mm`** @ `50.50 mm` (`+0.40 mm` bottom-out margin), **`0.95 mm`** @ eneloop max `50.40 mm`, **`2.15 mm`** @ IEC min `49.20 mm` (`1.65 mm` preload). Total east hardware extent (`Fin 4 + 228 back leg` at max fin `1.78 mm`) = `local X ≤ 170.13` (`asm +82.13`, well inside `±85 mm`).
- **Z envelope:**
  - Board bottom: `Z = −0.65 mm` (**`0.00 mm` protrusion below board — zero floor pockets**).
  - Cell bottom: `Z = +0.15 mm` (**`0.00 mm` cell lift** — zero copper/solder/wire under cells).
  - Max contact height: `Keystone 209` `12.09 mm` → `Z = 12.24 mm` (`+2.41 mm` below cell top `14.65 mm`, `+3.11 mm` below shelf ceiling `15.35 mm`); `Keystone 228` `11.43 mm` → `Z = 11.58 mm` (`+3.07 mm` below cell top). Outer-end wire loop stays `≤ Z 12.5 mm` and lies completely outside the cell shelf span. Overall keyboard height stays **`≤ 22.00 mm`**.

#### Contact Resistance & Drop Budget Share
- Bulk resistance per `Keystone 209` leaf (`0.30 × 7.92 mm`, `L ≈ 15 mm`, spring steel `ρ ≈ 1.7×10⁻⁷ Ω·m`): **`1.1 mΩ`**.
- Bulk resistance of `Keystone 228` (`0.25 × 7.92 mm`, `L ≈ 10 mm`): **`0.9 mΩ`**.
- Interface constriction resistance (Ni-on-Ni wiping contact at `≥ 3–5 N`): **`12 mΩ` typ** / **`25 mΩ` aged** per cell terminal (×6 interfaces = `72 mΩ` typ / `150 mΩ` aged).
- Two `12 mm` `22 AWG` copper leads (`53 mΩ/m × 0.024 m`): **`1.3 mΩ`**, plus 4 solder joints (`4 × 1.0 mΩ = 4.0 mΩ`).
- **Total contact assembly resistance:** **`81.5 mΩ` typical** (`~160 mΩ` aged worst-case).
  - At `0.10 A` (typing): **`8.2 mV`** (`2.7%` of `0.30 V` / `1.8%` of `0.45 V`)
  - At `0.50 A` (PTC hold): **`40.8 mV`** (`13.6%` of `0.30 V` / `9.1%` of `0.45 V`)
  - At `1.00 A` (TPS63070 cold-start): **`81.5 mV`** (`27.2%` of `0.30 V` / `18.1%` of `0.45 V`; aged `160 mV` = `35.6%` of `0.45 V`)
  - At `1.50 A` (surge stress): **`122.3 mV`** (`40.8%` of `0.30 V` / `27.2%` of `0.45 V`)

#### Cell-Swap Procedure & Cycle Tolerance
- **Swap procedure (hand-only, zero tools):** Press cell slightly west against its `209` leaf spring (`~1.5 mm`), lift the `+` (east) end straight up out of the open-top north tray, and slide out. Insert fresh cell `−` end first against the `209` leaf, compress `~1.5 mm`, and drop the `+` end down until the `+` pip seats into the keying aperture / `228` button.
- **Cycle life & shock retention:** Heat-treated `0.30 mm` spring steel (`209`) + `0.25 mm` stainless/spring steel (`228`) with matched Ni-on-Ni plating (matching eneloop's Ni-plated steel cans, eliminating galvanic corrosion) survives `> 500–1,000` swap cycles without taking permanent set (`~30+` years at 1 swap every 2 weeks). All insertion forces load the PETG case fins directly — **zero mechanical stress on any PCB solder joint**.

#### Hand Assembly Steps (7 Countable Steps)
1. Receive PCBA (`F1` + `J1` machine-placed on revised `pwr-row.kicad_pcb`).
2. Cut two `14 mm` lengths of `22 AWG` silicone-insulated stranded wire; strip `2.5 mm` both ends and pre-tin.
3. On the workbench, hook and solder one wire into `Keystone 209` #1's solder ear (west end) and the second wire into `Keystone 228`'s solder ear (east end); inspect fillets.
4. Snap `pwr-row.kicad_pcb` down onto the case channel floor beneath the N/S snap tongues (Fins 1–3 rise cleanly through Slots 1–3).
5. Push `Keystone 209` #2 and #3 straight down onto Joint Fins 2 and 3 (leaf springs facing east, barbs biting plastic); push wired `Keystone 209` #1 onto Fin 1 (spring east, wire west) and wired `Keystone 228` onto East Fin 4 (button west, wire east).
6. Dress the two `12 mm` end wires down the outer faces of Fin 1 and Fin 4 and hand-solder flat onto `BT1_NEG_PAD` (`local (3.20, 9.60)`) and `BT3_POS_PAD` (`local (171.80, 5.70)`); solder `J2` switch loop wires.
7. Verify open-circuit voltage across `TP1`/`TP2` (`~3.6–4.35 V` with 3 cells inserted), verify zero continuity with any single cell reversed, and verify cell-top Z `≤ 14.65 mm` with a straightedge.

---

### Candidate 2 (Runner-Up) — Back-to-Back Slide-In Steel Plates (`Keystone 5202` Conical Coil ×3 + `Keystone 5224` Positive Button ×3)

#### Architecture
- Replaces both `209` and `5231` with Keystone's matched `10.80 × 11.30 × 0.50 mm` Ni-plated steel plate pair: **`5202`** (`Ø0.50 mm` Ni-plated music-wire conical coil spring, `8.48 mm` free / `0.50–0.70 mm` nested flat) and **`5224`** (`Ø2.29 mm` positive button dimple, `1.50 mm` height).
- **Eliminates all 3 PCB fin slots** (`pwr-row.kicad_pcb` becomes a continuous, unslotted `176.0 × 15.4 × 0.80 mm` floor strip). Case channel walls instead provide 4 vertical open-top retention grooves (`1.2–2.2 mm` wide) holding the plates by their N/S edges against axial cell forces.
- **Joints 1 & 2:** One `5224` (`+` west) + one `5202` (`−` east) are sweat-soldered back-to-back along their perimeter (with `5202`'s central spring anchor nesting inside `5224`'s hollow back dimple pocket) to form a rigid double-sided series bridge dropped into each joint wall groove — zero PCB pads under cells.
- **Outer ends (`BT1−`, `BT3+`):** One `5202` (west groove) and one `5224` (east groove) connect via `~10 mm` `22 AWG` wires through their existing `Ø1.40 mm` mounting holes to relocated outer-end SMT pads (same cell-free zones as Candidate 1).

#### Fit Numbers (Axial & Z Envelopes)
- **Axial stack in `4.00 mm` inter-cell gap (`54.50 mm` pitch):**
  - Nominal (`5224` `1.50 mm` total + `5202` plate `0.50 mm` = `2.00 mm` solid): spring space = **`2.00 mm`** @ `50.50 mm` max cell (`+1.30 mm` over `0.70 mm` nested coil!) and **`3.30 mm`** @ `49.20 mm` min cell (`5.18 mm` preload from `8.48 mm` free length!).
  - Conservative (`+0.50 mm` back-wire clearance = `2.50 mm` solid): spring space = **`1.50 mm`** @ `50.50 mm` (`+0.80 mm` bottom-out margin) and **`2.80 mm`** @ `49.20 mm` (`5.68 mm` preload).
  - Worst-case (`5224` `2.00` + `0.50` back wire + `0.15` solder + `0.50` plate = `3.15 mm` solid): spring space = **`0.85 mm`** @ `50.50 mm` (`+0.15 mm` margin).
  - **Best mechanical length-tolerance compliance of all candidates** (huge `8.48 mm` conical spring travel).
- **Z envelope:** Plate height `11.30 mm` → `Z = 11.45 mm` (`+3.20 mm` below cell top `14.65 mm`, `+3.90 mm` below shelf ceiling `15.35 mm`). `0.00 mm` cell lift; `0.00 mm` bottom protrusion below `Z = −0.65`.
- **Reverse-insertion keying caveat:** Because `5224` has a protruding `1.50 mm` dimple, mechanical reverse-insertion keying requires flanking plastic keying ribs protruding `> 1.50 mm` from the plate (which consumes `> 0.5 mm` of axial space if not carefully pocketed around the `Ø5.5 mm` `+` pip).

#### Contact Resistance & Drop Budget Share (Critical Physics Finding!)
- **Bulk resistance of `Keystone 5202` conical music-wire coil:** `Ø0.50 mm` (`0.020"`) music wire has cross-sectional area `A = 0.196 mm²` and resistivity `ρ ≈ 1.7×10⁻⁷ Ω·m` → **`0.87 mΩ/mm`**. A 4.5–5 turn conical spring (`Ø10→4 mm`, mean `Ø7 mm`) has `~100 mm` wire length; even with partial base-turn contact under compression, ~75–100 mm of active helical wire path gives **`~65 mΩ` typical (`50–85 mΩ`) PER SPRING** → **`~195 mΩ` across 3 springs**!
- Plus 6× Ni-on-Ni interfaces (`72 mΩ` typ / `150 mΩ` aged) + 3× `5224` plates (`2.4 mΩ`) + 2× outer leads & solder (`5.3 mΩ`) = **`~275 mΩ` typical** (`~355 mΩ` aged)!
  - At `0.10 A` (typing): `27.5 mV` (`9.2%` of `0.30 V`) — fine for normal typing.
  - At `0.50 A` (PTC hold): **`137.5 mV`** (`45.8%` of `0.30 V` / `30.6%` of `0.45 V`).
  - At `1.00 A` (TPS63070 cold-start): **`275 mV`** (**`91.7%` of `0.30 V` / `61.1%` of `0.45 V`** — combined with `439 mΩ` board/F1/harness = **`714 mV` total drop**, dragging a `3.60 V` nominal pack to **`2.89 V < 3.00 V` cold-start floor!**).
  - *Mitigation:* Hand-soldering a flexible `26 AWG` copper-braid bypass shunt inside each of the 3 coil springs cuts bulk spring resistance to `< 5 mΩ` (`~85 mΩ` total contact assembly, matching Candidate 1), at the cost of 6 extra delicate solder joints and lower fatigue predictability.

#### Cell-Swap Procedure, Cycle Tolerance & Assembly Steps
- **Swap procedure:** Identical hand-only compress-and-drop operation; conical coil spring offers gentler force ramp and extreme tolerance to cell-length variation (`> 1,000` cycles).
- **Hand assembly (9 steps unshunted / 12 steps shunted):** (1) PCBA received; (2–3) flux & sweat-solder two `5224`+`5202` back-to-back joint assemblies in a flat clamp; (4–5) prep & solder `22 AWG` leads through `Ø1.40 mm` holes on outer `5202` and `5224`; (6) snap unslotted PCB into case floor; (7) drop 4 plate assemblies into case wall grooves; (8) solder 2 outer leads to relocated SMT pads + `J2` wires; (9) voltage/keying/height QC. (Plus 3 steps if adding copper-braid spring shunts.)

---

### Candidate 3 — Direct Through-Hole PCB-Mount Contacts (`Keystone 590` Leaf Spring ×3 + `Keystone 596` Positive Button ×3)

#### Architecture
- Eliminates all flying wires and all case fins/grooves: 3× `Keystone 590` (`−` leaf spring, `0.30 mm` Tin-Nickel spring steel, `11.43 mm` tall, `10.56 mm` wide, 3× `Ø1.40 mm` snap-in PC pins) + 3× `Keystone 596` (`+` button, same `11.43 mm` height and 3-pin snap-in base) solder directly into plated through-holes on `pwr-row.kicad_pcb`.

#### Fit Numbers (Axial & Z Envelopes — TWO Hard Constraint Failures at Current Envelope!)
- **Axial stack failure (`4.00 mm` gap / `176.0 mm` cap):**
  - Keystone's official AA layout (`590` + `596`) specifies `L = 52.58 mm` (`2.070"`) per cell, and each part's 3-pin triangular snap-in footprint (`0.350" = 8.89 mm` transverse pin pair + rear locking pin offset `0.120" = 3.05 mm`, `~4.32 mm` body depth) requires **`~8.0–8.6 mm` axially** when `596` and `590` stand back-to-back (respecting pad clearance on `Ø1.40 mm` drills with `Ø2.30 mm` pads).
  - **Violates the `4.00 mm` inter-cell gap by `+4.0 to +4.6 mm` per joint**, forcing cell pitch from `54.50 mm` → **`~58.5 mm`** and total board length from `176.0 mm` → **`~184–188 mm`** (breaking the PO's `176.0 mm` cap and `±85 mm` hardware envelope by `8–12 mm`, and invalidating the case channel!).
  - *(Using a single `590` alone as a double-sided inter-cell bridge still spans `~4.32 mm > 4.00 mm`, exposes the rear gusset leg to `BT1+`, and loses positive-end keying.)*
- **Z envelope failure (bottom protrusion into `2.0 mm` case floor slab):**
  - Top height: `11.43 mm` → `Z = 11.58 mm` (**PASS**, `+3.07 mm` below `14.65 mm`).
  - **Bottom pin protrusion:** `590`/`596` PC pins extend **`3.17 mm`** (`0.125"`) below the component base (designed for `1.57–2.36 mm` thick boards). On our **`0.80 mm`** PCB, pins protrude **`2.37 mm`** below `Z = −0.65` — **piercing completely through the `2.00 mm` case floor slab**! Even after hand flush-cutting all 18 hardened spring-steel pins, `0.5–0.8 mm` of pin stub + solder fillet remains below `Z = −0.65`, **requiring 18 local `1.0–1.2 mm` deep floor pockets** (thinning the `2.0 mm` case floor locally to `0.8–1.0 mm` — a priced case-recess decision point per Constraint 2).
- **Mechanical fatigue risk:** Without case-wall backing, repeated `10–15 N` axial cell-insertion forces apply `~109 N·mm` cantilevered bending moments directly into thin `0.80 mm` FR4 PTH barrels/pads.

#### Contact Resistance, Cycle Tolerance & Assembly Steps
- **Resistance:** `3 × 1.1 mΩ` (`590` leaf) + `3 × 1.0 mΩ` (`596` button) + `6 × 12 mΩ` (interfaces typ; `25 mΩ` aged) + `6 × 1.0 mΩ` (PTH solder joints) = **`~84 mΩ` typ** (`~162 mΩ` aged) → **`42 mV` @ `0.50 A`** / **`84 mV` @ `1.00 A`** (`28.0%` of `0.30 V`).
- **Cycle tolerance:** Spring steel itself handles `> 500` cycles, but cantilevered PTH solder joints on `0.80 mm` FR4 without plastic backing risk pad lifting / solder cracking over long-term swaps.
- **Hand assembly (7 steps, high physical effort):** (1) PCBA received; (2) insert 6 contacts into 18 PTH holes; (3) hand-solder 18 large thermal-mass steel pins; (4) flush-cut all 18 `0.30 mm` hardened spring-steel pins (risk of mechanical shock to solder fillets); (5) inspect bottom protrusion `≤ 0.8 mm`; (6) seat PCB into pocketed case floor + solder `J2`; (7) QC.

---

### Candidate 4 (Evaluated & Disqualified) — Pure SMT Board-Mount Contacts (`Keystone 5231`, `Keystone 53`, `MPD BK-57`)

Evaluated to test whether zero-hand-solder / zero-bottom-protrusion pick-and-place SMT contacts can close the gap:

| Part | Type | Height (Z top) | Width vs `14.40 mm` usable Y | Axial depth / Joint pair vs `4.00 mm` gap | Disqualification reason |
|---|---|---|---|---|---|
| **Keystone `5231` / `5231TR`** | SMT leaf spring | `13.84 mm` (`Z 13.99`, PASS) | `11.04 mm` body / `7.62 mm` pad (PASS) | `6.99 mm` base behind face (`60.45 mm` AA span) → **`~14 mm`/joint** | **FAILS `4.00 mm` gap** (board `> 196 mm`); no positive keying; high SMT pad peel risk on `0.80 mm` FR4. |
| **Keystone `53`** | SMT cylindrical end clip | `14.45 mm` (`Z 14.60`, marginal) | **`16.81 mm` base** (`0.662"`) | `9.11 mm`/clip → **`~18.2 mm`/joint** | **FAILS board width (`16.81 > 15.40 mm`) AND `4.00 mm` gap.** |
| **MPD `BK-57-TR`** | SMT cylindrical end clip (Phos Bronze) | `11.68 mm` (`Z 11.83`, PASS) | **`15.57 mm` span** (`0.613"`) | `6.35 mm`/clip → **`~12.7 mm`/joint** | **FAILS board width (`15.57 > 15.40 mm`) AND `4.00 mm` gap.** |
| **Open AA holders** (`Keystone 1024`/`2460`, `MPD BA1AAPC`) | Plastic cradle + contacts | `≥ 15.88 mm` (adds `1.0–1.5 mm` bottom wall) | `≥ 16 mm` | Exceeds `4.00 mm` gap | **FAILS Z shelf ceiling (`Z ≥ 15.65 > 15.35 mm`) AND width.** |

---

## 4. Mandatory Availability & Cost Scan (Verified 2026-12-07)

All candidate parts were checked across **≥ 2 authorized distributors** (`DigiKey`, `Mouser`, plus `Newark`/`TME` where available) on **2026-12-07**:

| Mfr / Part | Role | Lifecycle | Distributor 1 (Stock & Price, USD) | Distributor 2 (Stock & Price, USD) | Distributor 3 (optional) | Qty/board | Extended BOM @ Qty 1 |
|---|---|---|---|---|---|---:|---:|
| **Keystone `209`** | Cand 1 `−` leaf spring (snap-on `1.52–1.78` wall) | **Active** | **DigiKey** `36-209-ND`: **54,400+ in stock**; **$0.30 @1** / $0.25 @10 | **Mouser** `534-209`: **In stock**; **~$0.27 @1** / ~$0.13 @100 | **Newark** `95F3294`: 23,265 in stock @ $0.25; **TME** `KEYS209`: 3,119 @ $0.28 | 3 | **$0.90** |
| **Keystone `228`** | Cand 1 `BT3+` button w/ location facility (snap-on `1.52–1.78` wall) | **Active** | **DigiKey** `36-228-ND`: **160,000+ in stock**; **$0.24 @1** | **Mouser** `534-228`: **130,000+ in stock**; **~$0.24 @1** | Newark / RS stocked | 1 | **$0.24** |
| **Keystone `5202`** | Cand 2 `−` conical coil spring plate (`10.80×11.30×0.50`) | **Active** | **DigiKey** `36-5202-ND`: **45,124 in stock**; **$0.33 @1** / $0.272 @10 | **Mouser** `534-5202`: **In stock (tens of thousands)**; **$0.33 @1** / $0.272 @10 | **TME**: 788 in stock @ $0.32 (@10); **Newark**: ~$0.363 | 3 | **$0.99** |
| **Keystone `5224`** | Cand 2 `+` solid button plate (`10.80×11.30×0.50`) | **Active** | **DigiKey** `36-5224-ND`: **29,677 in stock**; **$0.18 @1** / $0.151 @10 | **Mouser** `534-5224`: **In stock (thousands)**; **~$0.11–$0.14 @1** | Newark / TME stocked | 3 | **$0.54** |
| **Keystone `590`** | Cand 3 THM `−` leaf spring (3 PC pins) | **Active** | **DigiKey** `36-590-ND`: **103,000+ in stock**; **$0.24 @1** | **Mouser** `534-590`: **170,000+ in stock**; **$0.24 @1** / $0.198 @10 | Newark stocked | 3 | **$0.72** |
| **Keystone `596`** | Cand 3 THM `+` button (3 PC pins) | **Active** | **DigiKey** `36-596-ND`: **23,000+ local / 171k factory**; **$0.24 @1** / $0.198 @10 | **Mouser** `534-596`: **In stock**; **~$0.25–$0.35 @1** | Newark stocked | 3 | **$0.72** |
| **Keystone `5231`** *(current BOM — disqualified)* | Cand 4 SMT leaf spring | **Active** | **DigiKey** `36-5231-ND`: **tens of thousands**; **$0.69 @1** | **Mouser** `534-5231`: **40,000+ in stock**; **$0.39–$0.56 @1** | RS stocked | *(6)* | *($4.14 — fails fit)* |

*(Outer-end wire for Candidate 1/2: `~30 mm` of standard `22 AWG` silicone-insulated hookup wire, commodity stock `~$0.05`.)*

---

## 5. Side-by-Side Comparison Matrix

| Criterion (PO priority order) | **Cand 1: Retained Fin-Clip Monolithic Bridge (`209` ×3 + `228` ×1)** | **Cand 2: Slide-In Plates (`5202` ×3 + `5224` ×3)** | **Cand 3: Direct THM (`590` ×3 + `596` ×3)** | **Cand 4: Pure SMT (`5231` / `53` / `BK-57`)** |
|---|---|---|---|---|
| **1. Cost (contact BOM @ Qty 1 DigiKey)** | **`$1.14`** (+ `$0.05` wire) — **BEST** | `$1.53` (+ `$0.05` wire) | `$1.44` (+ case floor rework) | `$4.14` (disqualified) |
| **2. Low backtracking (PCB & case)** | **BEST** — keeps Slots 1–3, pitch `54.50`, `176×15.4` board, `209` part, flat floor | Medium — deletes Slots 1–3, replaces fins with 4 wall grooves, flat floor | **POOR** — grows board to `~184–188 mm` (breaks `176` cap) + 18 floor pockets | **IMPOSSIBLE** in `176×15.4` envelope |
| **3. Axial fit (`4.00 mm` gap, `54.50` pitch)** | **PASS** (`+1.47..+1.73 mm` bottom-out margin @50.5; check min-cell preload) | **PASS** (`+0.80..+1.30 mm` bottom-out margin; `5.2–5.7 mm` preload @49.2) | **FAIL** (`~8.0–8.6 mm`/joint → breaks `176` cap) | **FAIL** (`12.7–18.2 mm`/joint) |
| **4. Z stack (cell lift, top ≤ `14.65`, bottom `0.00`)** | **PASS** (`0.00` lift, `Z_max 12.24`, `0.00` bottom) | **PASS** (`0.00` lift, `Z_max 11.45`, `0.00` bottom) | **FAIL bottom** (`2.37 mm` pins below `0.80` PCB → needs `1.0–1.2 mm` floor pockets) | **FAIL width/axial** (`Z_top` passes) |
| **5. Contact resistance (6 interfaces + bulk + leads)** | **`~82 mΩ` typ** / `160 mΩ` aged — **BEST** | **`~275 mΩ` typ** / `355 mΩ` aged (**`~85 mΩ` only if hand-shunted**) | `~84 mΩ` typ / `162 mΩ` aged | N/A |
| **6. Drop @ `0.50 A` / `1.00 A` (% of `0.30–0.45 V`)** | **`41 mV` (`14%`) / `82 mV` (`27%` of `0.30 V`)** — **CLEAN PASS** | `138 mV` (`46%`) / **`275 mV` (`92%` of `0.30 V`)** — **FAIL/MARGINAL @ 1 A unshunted** | `42 mV` / `84 mV` — PASS | N/A |
| **7. Reverse-insertion keying (C8)** | **PASS** (`228` built-in at `BT3+` + `0.80 mm` PETG `Ø6.5` aperture on Fins 2 & 3) | Conditional (requires tall flanking ribs over `1.50 mm` `5224` dimple) | PASS (`596` + case rib) | FAIL (`5231` has none) |
| **8. Hand-assembly solder joints** | **4 joints** (2 outer wires only, cell-free ends) — **BEST** | 6–8 joints (+6 if coil shunts added) | 18 heavy PTH joints + 18 hardened pin cuts | N/A |
| **9. Freedom of future options** | **HIGH** — standard 2-SKU Keystone parts, zero PCB stress, easily shimmed or swapped to Cand 2 if case changes | High | Low (locks board length & floor pockets) | None |

---

## 6. Recommendation & Exact Board Changes (`pwr-row.kicad_pcb`)

**Adopt Candidate 1 (`3× Keystone 209` + `1× Keystone 228` + monolithic inter-cell fin bridges + relocated outer-end wire pads + `10.0 mm` `B.Cu` `PACK_NEG` pour).**

### 6.1 Exact PCB Deltas (Ready for Implementation Without Further Design Work)

All coordinates are verified by automated pairwise clearance check (minimum pairwise clearance across all east-end features = **`0.290 mm` ≥ `0.200 mm`** design rule; minimum clearance to board outline and `0.50 mm` snap-tongue strips = **`0.275 mm`**).

1. **Board outline, stackup, tongue keep-outs, and Fin Slots 1–3 — UNCHANGED:**
   - Outline `176.00 × 15.40 × 0.80 mm` (`asm X [−88.00, +88.00], Y [−62.20, −46.80]`).
   - Snap-tongue keep-outs `local Y [0.00, 0.50]` and `[14.90, 15.40]` remain pad/via-free.
   - Fin Slots 1–3 remain at exact existing `Edge.Cuts`:
     - Slot 1: `local X [5.35, 8.00], Y [3.20, 12.20]` (`asm [−82.65, −80.00]`)
     - Slot 2: `local X [59.85, 62.50], Y [3.20, 12.20]` (`asm [−28.15, −25.50]`)
     - Slot 3: `local X [114.35, 117.00], Y [3.20, 12.20]` (`asm [+26.35, +29.00]`)
   - *(Note: Fix the stale `[+22.35, +25.00]` typo in `REPORT-power-board-row-correction.md` line 116 at adoption.)*

2. **Delete all under-cell contact footprints and inter-cell bridge pours (0.00 mm cell lift):**
   - **Remove** `BT1` (`CELL_AA_CONTACT_PAIR_JE`), `BT2` (`CELL_AA_CONTACT_PAIR_JE`), `BT3` (`CELL_AA_CONTACT_PAIR`) pads 1 and 2 (`local Y [5.20, 10.20]`).
   - **Remove** `F.Cu` zones `BRIDGE_N` (`local X [55.0, 66.5]`) and `BRIDGE_S` (`local X [109.5, 121.0]`). Those nets are now carried directly above the board by the monolithic `Keystone 209` clips on Fins 2 and 3.
   - **Keep** the three cell silkscreen outlines (`local X [11.5, 55.5]`, `[66.0, 110.0]`, `[120.5, 164.5]` × `Y [0.6, 14.8]`) and `+` polarity markings (move BT3's `+` mark slightly west to `(164.5, 2.3)` so it clears Fin 4).

3. **Add two relocated outer-end wire pads using standalone draft footprint `pwr.pretty/CELL_AA_END_WIRE_PAD.kicad_mod` (`2.00 × 3.40 mm`, `F.Cu` + `F.Mask`, no solder paste):**

| Ref / Role | Footprint | Net | Local centre (mm) | Asm centre (mm) | Pad bbox local (mm) | Clearances verified |
|---|---|---|---|---|---|---|
| `BT1_NEG_PAD` (or `BT1` pin 2) | `pwr:CELL_AA_END_WIRE_PAD` | `PACK_NEG` | `(3.20, 9.60)` rot `0°` | `(−84.80, −52.60)` | `X [2.20, 4.20]`, `Y [7.90, 11.30]` | `1.15 mm` to Slot 1 (`5.35`), `2.20 mm` to W edge, `3.50 mm` to `TP2`, `3.60 mm` to S tongue |
| `BT3_POS_PAD` (or `BT3` pin 1) | `pwr:CELL_AA_END_WIRE_PAD` | `PACK_POS_RAW` | `(171.80, 5.70)` rot `0°` | `(+83.80, −56.50)` | `X [170.80, 172.80]`, `Y [4.00, 7.40]` | `0.67 mm` to Fin 4 + `228` max (`170.13`), `1.00 mm` to `J2`, `1.475 mm` to `J1` body, `1.60 mm` to `F1` body |

4. **East-end component relocations (opening `local X [167.85, 170.13]` cleanly for East Fin 4 + `Keystone 228`):**

| Ref | Footprint | Old local (mm) | **New local (mm)** | **New asm (mm)** | Body / Pad bbox local (mm) | Clearances & Harness Impact |
|---|---|---|---|---|---|---|
| `J1` | `GH_2P` (`BM02B-GHS-TBT`) | `(172.90, 12.30)` rot `0°` | **`(173.50, 11.75)` rot `−90°`** | `(+85.50, −50.45)` | Body `X [171.34, 175.66]`, `Y [8.875, 14.625]`; Pin 1 (`VBAT_OUT`) `(173.50, 11.125)`, Pin 2 (`PACK_NEG`) `(173.50, 12.375)` | `1.21 mm` to Fin 4+228, `0.34 mm` to E edge, `0.275 mm` to S tongue. `J1 → JBATT (24.0, 47.0)` = `115.2 mm` (`+0.8 mm`, still `125 mm` stock GH–GH class). |
| `F1` | `PTC_1206` (`1206L050/24WR`) | `(169.00, 3.40)` rot `0°` | **`(172.25, 1.60)` rot `0°`** | `(+84.25, −60.60)` | Body `X [170.65, 173.85]`, `Y [0.80, 2.40]`; Pads `X [170.75, 173.75]`, `Y [1.00, 2.20]` | `0.52 mm` to Fin 4+228, `0.30 mm` body / `0.50 mm` copper to N tongue, `0.50 mm` body / `0.70 mm` pad to `J2.1`. |
| `J2` | `SW_PADS_2P` (unchanged `4.0 mm` pitch) | `(174.30, 7.70)` rot `0°` | **`(174.50, 5.70)` rot `0°`** | `(+86.50, −56.50)` | `J2.1` (`PACK_POS_FUSED`) `X [173.80, 175.20], Y [2.90, 4.50]`; `J2.2` (`VBAT_OUT`) `Y [6.90, 8.50]` | `0.80 mm` to E edge, `0.375 mm` to `J1` body. `J2 → switch (0, −2.87)` = `101.8 mm` (`+1.2 mm`, still `110 mm` loop class). |
| `TP1` | `TESTPOINT` (`Ø2.00`) | `(166.50, 13.00)` (under BT3) | **`(169.00, 13.50)`** | `(+81.00, −48.70)` | `X [168.00, 170.00]`, `Y [12.50, 14.50]` | **`+0.25 mm` east of `BT3` (`167.75`) — now probe-accessible with all cells fitted!** `0.30 mm` to Fin 4 (`12.20`), `0.40 mm` to S tongue (`14.90`), `0.45 mm` to `NEG_VIAS`. |
| `TP2` | `TESTPOINT` (`Ø2.00`) | `(2.90, 3.40)` | **Unchanged `(2.90, 3.40)`** | `(−85.10, −58.80)` | `X [1.90, 3.90]`, `Y [2.40, 4.40]` | Unchanged; probe-accessible with all cells fitted. |

5. **Copper routing & `PACK_NEG` B.Cu pour upgrade (cuts PCB resistance `99.7 mΩ → 16.3 mΩ`):**
   - **West `PACK_NEG` `F.Cu` pour:** Trim to `local X [1.00, 4.90], Y [1.20, 14.40]` (west of Slot 1 only, zero copper east of Slot 1 under `BT1`). Connects `TP2` + `BT1_NEG_PAD` + **4× stitched `0.60/0.30 mm` vias** at `(2.20, 13.20)`, `(3.20, 13.20)`, `(4.20, 13.20)`, `(4.20, 12.20)`.
   - **`PACK_NEG` `B.Cu` return pour:** Replace the `1.00 mm` `B.Cu` trace at `Y = 14.30` with a **`B.Cu` copper zone** spanning `local X [1.50, 171.50], Y [1.20, 14.20]` (zone clearance `0.25 mm` carves cleanly around Slots 1–3, maintaining `≥ 10 mm` continuous width across all inter-slot spans and `≥ 1.75 mm` N/S necks past each slot!).
   - **East `PACK_NEG` vias & stub:** **3× stitched `0.60/0.30 mm` vias** at `(170.75, 11.40)`, `(170.75, 12.375)`, `(170.75, 13.35)` (`0.32 mm` clear of Fin 4 `170.13`, `0.29 mm` clear of `J1` body `171.34`), connected by a `0.80 mm` `F.Cu` stub directly into `J1.2 (173.50, 12.375)`.
   - **`PACK_POS_RAW` `F.Cu` routing:** `1.00 mm` `F.Cu` track from `BT3_POS_PAD (171.80, 5.70)` north to `F1.1 (171.30, 1.60)`; `0.60 mm` `F.Cu` stub south-west around Fin 4 clearance (or via short `B.Cu` bridge? No, `B.Cu` has `PACK_NEG` — route `0.50 mm` `F.Cu` along `X = 170.40` west of `POS_PAD`? Even cleaner: route `0.50 mm` `F.Cu` from `BT3_POS_PAD (171.80, 5.70)` south to `(169.00, 13.50)` via `(170.40, 8.20) → (169.00, 13.50)` — passing cleanly under the `Z = 0.25 mm`-elevated Fin 4 bridge under solder mask, `≥ 0.35 mm` clear of `NEG_VIAS`!).
   - **`PACK_POS_FUSED` `F.Cu`:** `0.80 mm` track from `F1.2 (173.20, 1.60)` → `(174.50, 1.60)` → `J2.1 (174.50, 3.70)`.
   - **`VBAT_OUT` `F.Cu`:** `0.80 mm` track from `J2.2 (174.50, 7.70)` → `(174.50, 9.60)` → `(173.50, 11.125)` (`J1.1`).

6. **Case follow-up inputs (minimal delta to existing case work):**
   - Keep Fins 1, 2, 3 at exact existing X/Y (`1.65 mm` nom / `1.52–1.78 mm`, top `Z = 10.50 mm`).
   - Add `0.80 mm` thick PETG reverse-insertion keying shrouds (`Ø6.5 mm` central hole at `Y = 7.70, Z = 7.35 mm`) flush against the west face of `209`'s back leg on Fins 2 and 3.
   - Add side-wall-supported East Fin 4 at `local X [168.10, 169.75]` (`asm [+80.10, +81.75]`), `Y [3.20, 12.20]`, `Z [0.25, 10.50]` (elevated `0.10 mm` above PCB top — zero PCB slot needed!) to carry `Keystone 228`.

---

## 7. Risks and PO Decision Points

### Key Risks & Mitigations
1. **Min-length AA cell (`49.20 mm`) spring preload in Bays 1 & 2 (Medium):** Without a shim, Bay 1 & 2 inside length (`52.42–52.68 mm`) leaves `3.22–3.48 mm` for `Keystone 209`'s leaf spring on an absolute minimum-length `49.20 mm` cell (only `0.32–0.58 mm` deflection against a conservative `3.80 mm` free reach, though Panasonic eneloop `BK-3MCD` at `50.1–50.4 mm` gets a healthy `1.3–1.8 mm` deflection). *Mitigation:* Verify actual free reach and normal force on real `Keystone 209` + eneloop cells at bench fit-check; if tighter preload is desired across all AA brands, add a `0.50 mm` flat shim (Decision Point #1).
2. **`Keystone 209` back-leg barb clearance vs `+` pip (Low):** Official drawing confirms `209`'s barbs are on the side walls, not the center of the back leg; still requires 5-minute physical inspection when parts arrive (and any `0.50 mm` flat shim eliminates this risk completely).
3. **`J1` mating plug clearance to `J2.2` wire exit (Low):** `J1` rotated `−90°` places `J1`'s vertical GH housing `0.375 mm` south of `J2.2`'s wire pad. *Mitigation:* Dress `J2.2`'s `26 AWG` switch wire east/north-east away from `J1` so the GH plug pulls straight vertically with zero snag.
4. **Cold-start drop if `F1` (`1206L050/24WR`) trips and settles at post-trip `R_1max = 0.75 Ω` (Systemic — exists in all candidates):** Post-trip `F1` alone drops `0.75 V` at `1.0 A` (`0.375 V` at `0.5 A`). Not caused by contacts, but reinforces keeping contact resistance `≤ 85 mΩ` and upgrading the `B.Cu` `PACK_NEG` pour.

### PO Decision Points

| # | Decision Point | Options & Cost / Backtracking Impact | Recommendation |
|---|---|---|---|
| **PO-1** | **Joint 1 & 2 positive-face preload shim** (to cover shortest `49.20 mm` IEC cells as well as `50.2–50.4 mm` eneloops) | **(a)** Bare `Keystone 209` back leg (`$0`, zero extra solder joints; `1.3–1.8 mm` preload on eneloops, `0.3–0.6 mm` on `49.2 mm` cells). **(b)** Sweat-solder one `0.50 mm` flat Ni-plated brass/steel `8 × 8 mm` shim onto `209`'s west back leg at Joints 1–2 (`~$0.20`, +2 bench solder steps; boosts `49.2 mm` preload to `0.95–1.08 mm` while keeping `+0.97..+1.10 mm` bottom-out margin at `50.50 mm`). | Start with **(a)** on bench fit-check with actual `209` parts; apply **(b)** only if measured `49.2 mm` preload is `< 3 N`. |
| **PO-2** | **East Fin 4 support style** (for `Keystone 228` at `BT3+`) | **(a)** Case side-wall bridge (`Z = 0.25..10.50`, no 4th PCB slot, `0.00` PCB slot cost, allows `TP1` trace underneath). **(b)** 4th PCB fin slot (`local X [167.85, 170.50]`, weakens the east end strip near `J1`/`F1` and forces `TP1` relocation). | **(a)** Side-wall bridge (zero PCB weakening). |
| **PO-3** | **Schematic alignment for off-board inter-cell bridges** (`BRIDGE_N` / `BRIDGE_S`) | At adoption time, update `pwr.kicad_sch` (or add a `pwr-row.kicad_sch` variant) so `BT1`/`BT2`/`BT3` reflect that `BRIDGE_N` and `BRIDGE_S` are mechanical clip bridges above the PCB and only `BT1_NEG_PAD` (`PACK_NEG`) and `BT3_POS_PAD` (`PACK_POS_RAW`) exist as PCB pads (keeps `ERC 0` and clean schematic-driven netlist). | Approve schematic sync at row-board adoption. |
| **PO-4** | **Alternative: Candidate 2 (`5202` + `5224`) or Candidate 3 (`590` + `596`)?** | **Cand 2** costs `+$0.39` BOM, removes all 3 PCB slots, and adds superior coil travel, *but* requires hand-shunting 3 coils to pass the `1.0 A` drop budget and redesigning Fins 1–3 into 4 case grooves. **Cand 3** removes all wires (`+$0.30` BOM), *but* breaks the `176 mm` cap (`~184–188 mm` board) and requires **18 local `1.0–1.2 mm` pockets** in the `2.0 mm` case floor slab (priced case-recess decision per Constraint 2). | Stay with **Candidate 1** (best on PO's Cost → Low Backtracking → Freedom priority). |

---

## 8. Token / Usage Self-Report

- **Tool-reported token/usage counters:** The Antigravity CLI environment used by worker `neon` does not expose live per-turn input/output token counters or billing telemetry to the agent context. Per the brief's cross-check protocol, exact before/after usage figures come from the PMO's external usage snapshots.
- **Work summary (for PMO cross-check):**
  - Local file reads: 19 (`brief.md`, `REPORT-power-board-row-correction.md`, `REPORT-power-board-row.md`, `REPORT.md`, `pwr.kicad_pcb`, `pwr-row.kicad_pcb`, `pwr.kicad_sch`, `CELL_AA_CONTACT_PAIR.kicad_mod`, `CELL_AA_CONTACT_PAIR_JE.kicad_mod`, `FABRICATION.md`, `design-note.md`, `decisions.md`, `stack_check.py`, `build_row_board_correction.py`, `mcu-power.md`, `wmain-design.md`, `aa-sizing.md`, `margin-budget.md`, `render-pwr-row-top.png`).
  - Python verification runs: 4 (exact S-expression `pwr-row.kicad_pcb` coordinate extraction; cylinder-clearance / copper-resistance / drop-budget audit; Candidate 1 & 2 axial stack and east-end layout audit; pairwise clearance & harness distance re-verification).
  - Web searches (datasheets + distributor stock/pricing): 27 targeted queries across Keystone `209`, `228`, `5231`, `5201`, `5202`, `5209`, `5224`, `590`, `596`, `52`, `53`, `92`, MPD `BK-57`/`BK-209`, TI `TPS63070`, Littelfuse `1206L050/24WR`, Panasonic eneloop `BK-3MCD`, and JST `BM02B-GHS-TBT`.
  - Files created (committed on `bakeoff2-contact-neon`, no push):
    1. `hardware/kicad/qualification/issue-303-pwr/STUDY-bakeoff2-contact-neon.md`
    2. `hardware/kicad/qualification/issue-303-pwr/pwr.pretty/CELL_AA_END_WIRE_PAD.kicad_mod`
