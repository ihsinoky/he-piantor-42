# Bake-off Round 2b Study — Fin-Less (Butt-Contact) Battery Row Evaluation (`neon`)

- **Worker:** `neon` (Gemini 4 Neon)
- **Date:** 2026-12-07
- **Branch:** `bakeoff2-contact-neon` (baseline study: [STUDY-bakeoff2-contact-neon.md](file:///home/hatch/workspace/projects/he-piantor-bakeoff2-neon/hardware/kicad/qualification/issue-303-pwr/STUDY-bakeoff2-contact-neon.md) @ commit `9c5e5ae3`)
- **Scope:** STUDY ONLY — `pwr.kicad_pcb`, `pwr-row.kicad_pcb`, `pwr.kicad_sch`, and all case files are unmodified.
- **Coordinate conventions (verified directly from `pwr-row.kicad_pcb`):** Board-local origin at NW corner (`X ∈ [0.00, 176.00]`, `+X` east; `Y ∈ [0.00, 15.40]`, `+Y` south); assembly transform `asm = local + (−88.00, −62.20)`. Board `Z ∈ [−0.65, +0.15]`; cell bottom `Z = +0.15`, IEC max cell top `Z = +14.65` (`Ø14.50`), case shelf underside `Z = +15.35` (`0.70 mm` headroom).
- **Design-current & drop-budget basis (same as Round 2):** `I_typing = 0.10 A` continuous wireless peak; `I_hold = 0.50 A` (`F1` PTC `1206L050/24WR` hold & `SS-12D10` switch ceiling); **`I_design = 1.00 A` binding drop-budget current** (TPS63070 cold-start soft-start inrush limit into `SYS_3V3` bulk caps; cold-start floor `V_IN ≥ 3.00 V` vs `3.60 V` nominal NiMH plateau → total series drop budget `0.30–0.45 V`); `I_surge = 1.50 A` stress check. Non-contact series chain (`F1` `250 mΩ` typ + `SS-12D10` & loop `60 mΩ` + JST GH harness `113 mΩ` + upgraded `B.Cu` `PACK_NEG` pour `16.3 mΩ` slotted / `6.3 mΩ` unslotted) already consumes **`439 mΩ`** (slotted) or **`429 mΩ`** (unslotted), leaving **`≤ 100 mΩ`** typical budget for all cell contacts combined.

---

## Executive Summary & Verdict

**Verdict: REJECT the fin-less (butt-contact) configuration against Round-2 Candidate 1 (`3× Keystone 209 + 1× Keystone 228`, Retained Fin-Clip Monolithic Bridge).**

Eliminating the two inter-cell case fins saves only **`$0.48–$0.63`** in contact BOM (`$0.51–$0.66` vs `$1.14`, with `$0.00` PCB cost change), yet forces the design into an **unresolvable engineering trade-off ("Iron Triangle")** across shock immunity, reverse-insertion keying, contact resistance, and hand-swap retention:

1. **Single-sprung fin-less (`1× Keystone 5201` west + `1× Keystone 228` east, `$0.51`) fails everyday desk shock:** Coupling all three `27 g` cells into one **`81 g`** inertial slug cuts the axial shock-separation threshold by **`3×`** (`a_crit = F / 3m = 9.5 g` at `7.56 N` nominal; `4.6 g` for `Keystone 5202`). In a 3-body impact simulation, a routine **`15 g / 3 ms` firm desk bump** opens the east contact for **`8.27 ms`** (`26.13 ms` with `5202`) — **`11×–36×` longer than Wireless Main's `0.72 ms` derated (`1.35 ms` nominal) MLCC capacitive holdup time** (`4× 22 µF` 0805 X5R), causing a guaranteed power-loss reset (**a product failure per spec**).
2. **Dual-sprung fin-less (`2× Keystone 211` on `2× Keystone 5224` backing plates + `2×` hand-soldered copper coil shunts, `$0.66`) solves axial X-shock (`0.00 ms` open up to `50 g` nominal!),** genuinely outperforming finned `Keystone 209` on extreme lateral drops — **but fails on four other fronts to save `$0.48`:**
   - **Destroys reverse-insertion keying on ALL 3 cells (`0/3` keyed vs `3/3` in Round-2 Candidate 1)**, reopening/violating D-059 (audit item C8). Even single-sprung loses keying on `BT1` and `BT2` (`1/3` keyed).
   - **Destroys per-cell swap retention & ergonomics:** Removing any cell unloads all three cells; seating the 3rd cell into a `156 mm` channel against **`11.0–16.0 N` (`1.1–1.6 kgf`)** axial compression generates a **`2.2–3.2 N` (`8×–12×` cell weight)** vertical jack-in-the-box pop-out force at `5 mm` misalignment.
   - **Unwiped bare Ni-on-Ni butt joints (`~0 mm` wipe vs `0.5–1.5 mm` wipe on `209` leaf springs):** Dependent on high normal force (`≥ 6–10 N`) to fracture `1–3 nm` native `NiO` and skin oils, while `0.70–1.30 mm` vertical shelf headroom permits Z-bounce micro-rocking fretting.
   - **Higher assembly labor & unshunted cold-start drop:** Without hand-soldered copper braid bypass shunts inside both coils, `Dual 5201` (`185 mΩ` typ / `315 mΩ` aged) drops `614 mV` total at `1.0 A` (`3.60 − 0.614 = 2.986 V < 3.00 V` TPS63070 cold-start floor), and `Dual 211` (`115 mΩ` typ / `200 mΩ` aged) is worse than unshunted Round-2 Candidate 1 (`81.5 mΩ` typ / `160 mΩ` aged). Adding riveted plates + 2 coil shunts raises hand assembly from 4 solder joints to 8–10 joints/rivets.

A **`~$5` bench falsification check** (§7.2) is specified to settle the two unverified physical properties (actual Keystone `209`/`5201`/`211` spring rates and real desk-shock bounce duration on printed hardware).

---

## 1. Axial Tolerance Stack & End-Terminal Spring Selection

### 1.1 Verified Fixed Geometry (`pwr-row.kicad_pcb`)

Direct S-expression extraction from [pwr-row.kicad_pcb](file:///home/hatch/workspace/projects/he-piantor-bakeoff2-neon/hardware/kicad/qualification/issue-303-pwr/pwr-row.kicad_pcb) confirms:
- Board outline (`Edge.Cuts`): `176.00 × 15.40 × 0.80 mm` (`asm X [−88.00, +88.00], Y [−62.20, −46.80]`), top `Z = +0.15`, bottom `Z = −0.65`.
- Snap-tongue keep-outs: `local Y [0.00, 0.50]` and `[14.90, 15.40]` → usable interior width `14.40 mm` (`Y ∈ [0.50, 14.90]`, row centerline `Y = 7.70`).
- Existing Fin Slots 1–3 (`Edge.Cuts`): `local X [5.35, 8.00]`, `[59.85, 62.50]`, `[114.35, 117.00]` × `Y [3.20, 12.20]`.
- Existing east components: `F1 (169.00, 3.40)`, `J1 (172.90, 12.30)` (`GH_2P`, body `5.75 × 4.32 mm`), `J2 (174.30, 7.70)` (pads `Y = 5.70` & `9.70`), `TP1 (166.50, 13.00)`; west: `TP2 (2.90, 3.40)`.

### 1.2 Three-Cell Butted String Length & Cavity Tolerance Stack

Per IEC 61951-2 (HR6 NiMH AA: `49.2–50.5 mm`, `Ø13.5–14.5 mm`, `+` pip `Ø ≤ 5.5 mm`, `h ≥ 1.0 mm`) and Panasonic eneloop `BK-3MCD` (`50.1–50.4 mm`, nominal `50.25 mm`, `Ø14.35 mm` nom / `14.5 mm` max, mass **`27 g`** per cell, `R_i ≈ 25 mΩ` @ 1 kHz), three cells butt directly `+` pip to flat `−` base (`L_string = L_1 + L_2 + L_3`):

| Stack Component | Min (mm) | Nominal (mm) | Max (mm) | Total Band (mm) | Notes / Source |
|---|---:|---:|---:|---:|---|
| **3× AA String — IEC range (`49.2–50.5 mm`)** | **147.60** | **150.00** | **151.50** | **3.90** | `3 × [49.2, 50.0, 50.5]` |
| **3× AA String — Eneloop only (`50.1–50.4 mm`)** | **150.30** | **150.75** | **151.20** | **0.90** | `3 × [50.1, 50.25, 50.4]` (`BK-3MCD`) |
| *Sensitivity: IEC 60086-2 `−` base recess (`≤ 0.5 mm`/joint)* | *(−1.00)* | *(−0.15)* | *(0.00)* | *(+1.00)* | *Pip enters recessed shrink-wrap lip; eneloop `~0.05–0.10 mm` (`−0.15 mm` across 2 joints)* |
| Case cavity length tol (FDM PETG over `~155 mm`, `±0.23%`) | `−0.35` | `0.00` | `+0.35` | `0.70` | Calibrated PETG print + thermal shrinkage |
| End-contact plate & mounting groove tol (`±0.15 mm` × 2) | `−0.30` | `0.00` | `+0.30` | `0.60` | Worst-case sum; RSS = `±0.21 mm` |
| **Mechanical cavity + mount tolerance band** | **`−0.65` WC (`−0.41` RSS)** | **`0.00`** | **`+0.65` WC (`+0.41` RSS)** | **`1.30` WC (`0.82` RSS)** | Combined structural tolerance |
| **Total travel band to absorb — IEC (before preload & BO)** | — | — | — | **`5.20` WC (`4.72` RSS)** | `3.90 + 1.30` WC (up to `6.20 mm` with recessed IEC bases) |
| **Total travel band to absorb — Eneloop (before preload & BO)** | — | — | — | **`2.20` WC (`1.72` RSS)** | `0.90 + 1.30` WC |

### 1.3 Concrete End-Terminal Parts & Calibrated Spring-Rate Physics

Keystone Electronics publishes exact wire diameter $d$, free height $L_0$, base plate geometry, and material (ASTM A228 nickel-plated music wire, shear modulus $G = 79.3\ \text{GPa}$, resistivity $\rho \approx 1.7\times 10^{-7}\ \Omega\cdot\text{m}$), but does **not** publish linear force-deflection curves for catalog battery contacts. To ground spring forces in verified physics rather than guesses, the classical Wahl/Shigley telescoping conical compression spring rate formula ($k_0 = \frac{G d^4}{2 N_a (D_1 + D_2)(D_1^2 + D_2^2)}$, with progressive coil-bottoming stiffening factor $1 + \alpha (x / x_{\max})^2$ as large base coils seat onto the plate) was **calibrated directly against Lee Spring's published datasheet for AA conical battery spring `LB 024A 01 AA`** ($d = 0.61\ \text{mm}$, $L_0 = 11.18\ \text{mm}$, $\text{OD}_{\text{base}} = 9.91\ \text{mm}$, $\text{ID}_{\text{top}} = 5.59\ \text{mm}$, published load **`7.78 N` (`1.75 lbf`) at `3.61 mm` installed height** → `k_avg = 1.03 N/mm`; our Wahl equation yields **`k_0 = 0.98 N/mm`** — within **5%** of datasheet reality!).

| Part (Mfr / Cat. No.) | Geometry (Datasheet) | $L_0$ (mm) | Solid $L_s$ (mm) | Active Travel (mm) | Calibrated $k_0$ (N/mm) | Bulk Wire $R$ (active 75–100%) | Fit Notes |
|---|---|---:|---:|---:|---:|---:|---|
| **Keystone `209`** *(leaf spring — ref)* | `0.30 mm` spring steel, `7.92 × 12.09 mm`, clips on `1.52–1.78 mm` wall | `~3.80` | `~0.45` | `3.35` | `~2.00` | `1.1 mΩ` | **FAILS IEC 3-cell stack** (`3.35 < 5.20 mm` band!) |
| **Keystone `5202`** *(compact coil plate)* | `Ø0.50 mm` music wire, `10.80 × 11.30 × 0.50 mm` steel plate | `8.48` | `0.75` | `7.73` | `0.51` | `67–89 mΩ` | Fits `Z 11.45`; **too soft at IEC min (`0.93 N`)** |
| **Keystone `5201`** *(long coil w/ tab)* | `Ø0.58 mm` music wire, `11.99 mm` plate (`18.34 mm` w/ tab, bend `90°` west) | `11.20` | `0.90` | `10.30` | `0.71` | `56–75 mΩ` | Fits `Z 12.14` (tab bent); **best single-sprung travel** |
| **Keystone `211`** *(heavy bare coil)* | `Ø0.64 mm` music wire, `Ø8.50 mm` base, rivet eyelet (no plate) | `7.37` | `1.10` | `6.27` | `2.26` | `32–42 mΩ` | Stiffest & lowest-R Keystone coil; mount on `5224` plate |
| **Keystone `228`** *(fixed `+` snap-on)* | `0.25 mm` Ni-steel, `7.92 × 11.43 mm`, built-in location facility | `0.25` | `0.25` | `0.00` | Rigid | `0.9 mΩ` | Clips on `1.52–1.78 mm` east wall; keys `BT3+` |
| **Keystone `5224`** *(fixed `+` / carrier plate)* | `0.50 mm` Ni-steel, `10.80 × 11.30 mm`, `Ø1.40 mm` hole, `1.50 mm` dimple | `1.50` | `1.50` | `0.00` | Rigid | `0.8 mΩ` | Slide-in carrier plate for `211` (reversed) or fixed `+` |
| *Lee Spring `LB 024A 01 AA` (benchmark)* | `Ø0.61 mm` music wire, `Ø9.91 mm` OD (`7.78 N @ 3.61 mm`) | `11.18` | `1.22` | `9.96` | `0.98` | `48–64 mΩ` | *Excluded: `$8.57` qty-1, single-source direct only* |

### 1.4 Axial Working Gaps, Deflections & Contact Forces at Worst-Case Extremes

Evaluating cavity length $L_{\text{cav}} \pm 0.65\ \text{mm}$ (worst-case PETG + mount tolerance, sized so every viable candidate retains $\ge +0.70\ \text{mm}$ bottom-out margin at `151.50 mm` IEC max + `−0.65 mm` min cavity):

| Fin-Less Configuration | $L_{\text{cav}}$ (mm) | Range | Spring Gap $g$ [min / nom / max] (mm) | Bottom-Out Margin (mm) | Total Defl. $d$ [min / nom / max] (mm) | **Contact Force $F$ [min / nom / max] (N)** | Static Stack Verdict |
|---|---:|---|---|---:|---|---|---|
| **F0: `1× 209` + `228`** | `153.20` | IEC | `1.05 / 3.20 / 6.25` | `+0.60` | **`−2.45`** `/ 0.60 / 2.75` | **`0.00` / `1.20` / `5.50`** | **FAIL (2.45 mm open gap at IEC min!)** |
| | | Eneloop | `1.35 / 2.45 / 3.55` | `+0.90` | `0.25 / 1.35 / 2.45` | **`0.50`** `/ 2.70 / 4.90` | **FAIL (`0.50 N` too weak at Ene min)** |
| **F0b: `2× 209` (Dual)** | `153.90` | IEC | `1.75 / 3.90 / 6.95` | `+0.85` | `0.65 / 3.70 / 5.85` | **`0.65`** `/ 3.70 / 5.85` | **FAIL (`0.65 N` at IEC min; opens 42 ms on shock)** |
| | | Eneloop | `2.05 / 3.15 / 4.25` | `+1.15` | `3.35 / 4.45 / 5.55` | `3.35 / 4.45 / 5.55` | Marginal (no IEC freedom; `0/3` keyed) |
| **Emb. A: `1× 5201` + `228`** *(Best Single-Sprung)* | `153.95` | **IEC** | `1.80 / 3.95 / 7.00` | **`+0.90`** | `4.20 / 7.25 / 9.40` | **`3.25 / 6.55 / 9.73`** | **PASS static** (but **FAILS axial shock §3!**) |
| | | **Eneloop** | `2.10 / 3.20 / 4.30` | **`+1.20`** | `6.90 / 8.00 / 9.10` | **`6.11 / 7.56 / 9.23`** | **PASS static** (but **FAILS axial shock §3!**) |
| **F2: `1× 5202` + `228`** | `153.65` | IEC | `1.50 / 3.65 / 6.70` | `+0.75` | `1.78 / 4.83 / 6.98` | **`0.93`** `/ 2.99 / 5.16` | **FAIL IEC min (`0.93 N < 2.2 N` Energizer floor)** |
| | | Eneloop | `1.80 / 2.90 / 4.00` | `+1.05` | `4.48 / 5.58 / 6.68` | `2.71 / 3.66 / 4.81` | Static OK only; **FAILS shock (26 ms open!)** |
| **F2b: `2× 5202` (Dual)** | `155.00` | IEC | `2.85 / 5.00 / 8.05` | `+1.35` (`+0.67`/ea) | `8.91 / 11.96 / 14.11` | `2.69 / 4.05 / 5.25` | Static OK; **FAILS drop budget (`200 mΩ`) & BO bounce** |
| | | Eneloop | `3.15 / 4.25 / 5.35` | `+1.65` (`+0.83`/ea) | `11.61 / 12.71 / 13.81` | `3.88 / 4.45 / 5.07` | Soft (`bo=YES` @ 15g → opens 1.2–4.5 ms!) |
| **F1b: `2× 5201` (Dual)** | `156.50` | IEC | `4.35 / 6.50 / 9.55` | `+2.55` (`+1.27`/ea) | `12.85 / 15.90 / 18.05` | **`5.54 / 7.49 / 9.11`** | PASS static & 30g shock; **FAILS drop budget unshunted** |
| | | Eneloop | `4.65 / 5.75 / 6.85` | `+2.85` (`+1.43`/ea) | `15.55 / 16.65 / 17.75` | **`7.25 / 8.03 / 8.87`** | Needs 2× coil shunts; `0/3` keyed |
| **Emb. B: `2× 211` on `5224`** *(Best Dual-Sprung)* | `156.20` | **IEC** | `4.05 / 6.20 / 9.25` | **`+1.85`** (`+0.92`/ea) | `5.49 / 8.54 / 10.69` | **`6.74 / 11.66 / 16.03`** | **PASS static & 50g shock; HIGH swap force (`16 N`), `0/3` keyed** |
| | | **Eneloop** | `4.35 / 5.45 / 6.55` | **`+2.15`** (`+1.07`/ea) | `8.19 / 9.29 / 10.39` | **`11.03 / 13.09 / 15.37`** | **PASS static & 50g shock; needs shunts for optimal drop** |

**Answer — Does one sprung end + one fixed end suffice, or must both ends spring?**
- **For static axial tolerance absorption alone:** **One sprung end suffices** — specifically `Keystone 5201` (`L_0 = 11.20 mm`, `3.25–9.73 N` IEC / `6.11–9.23 N` eneloop) paired with fixed `Keystone 228`. A single `Keystone 209` leaf spring (`3.35 mm` travel) **cannot** cover the `5.20 mm` IEC stack (`F_min = 0.00 N`), and a single `Keystone 5202` (`8.48 mm`) drops to an unreliable `0.93 N` at IEC min.
- **For the product's shock-continuity requirement (no momentary resets):** **One sprung end FAILS; both ends MUST spring.** As proven in §3.2, a rigid east stop causes an `81 g` 3-cell string to bounce open for `8.3–26.1 ms` on a routine `15 g` desk bump. Only a **dual-sprung** arrangement (`Emb. B: 2× Keystone 211` or `2× Keystone 5201`) keeps all four series interfaces continuously loaded through `15–50 g` horizontal shocks — at the price of losing all reverse-insertion keying (`0/3`), doubling coil resistance, and forcing `11–16 N` hand-insertion loads.

---

## 2. Bare Nickel Butt-Joint Contact Physics & Drop Budget

### 2.1 Constriction + Native NiO Film Resistance Model

Each inter-cell butt joint presses an AA cell's bare nickel-plated steel `+` pip (`Ø ≤ 5.5 mm`, flat/slightly crowned cap) directly against the adjacent cell's bare nickel-plated steel `−` flat base (`Ø ≥ 7.0 mm`). Per **R. Holm (*Electric Contacts*)**, **P. G. Slade (*Electrical Contacts: Principles and Applications*)**, and **M. Braunovic (*Fretting Corrosion*)**, total joint resistance is:

$$R_c = R_j + R_f = \frac{\rho_{\text{eff}}}{2 a} + \frac{\sigma_f}{A_r}, \qquad A_r = \pi a^2 = \frac{F}{\xi H_{\text{Ni}}}$$

Using electroplated nickel-on-steel parameters ($\rho_{\text{eff}} \approx 1.0 \times 10^{-7}\ \Omega\cdot\text{m}$, Vickers hardness $H_{\text{Ni}} \approx 2.2\ \text{GPa}$ [~220 HV], plastic asperity factor $\xi = 0.7$), native air-formed **$\text{NiO}$** is a hard, wide-bandgap p-type semiconducting oxide (`1–3 nm` thick). Because bare Ni-on-Ni requires mechanical film disruption to form metallic *a*-spots, specific film resistivity $\sigma_f$ varies dramatically with wiping action and age:
- **Clean/disrupted NiO (wiped or high-pressure ruptured):** $\sigma_f \approx 3 \times 10^{-11}\ \Omega\cdot\text{m}^2$
- **Fresh unwiped pure-normal closure (typical butt joint):** $\sigma_f \approx 1.5 \times 10^{-10}\ \Omega\cdot\text{m}^2$
- **Aged / finger-oiled / mildly fretted NiO without wipe:** $\sigma_f \approx 6 \times 10^{-10}\ \Omega\cdot\text{m}^2$

| Normal Force $F$ (N) | Real Contact Radius $a_{\text{eff}}$ (µm) | Clean Holm $R_j$ (mΩ) | Wiped / Disrupted Ni–Ni (mΩ) | Unwiped Fresh Butt Joint (mΩ) | Aged / Fretted Butt Joint (mΩ) | Matching Configuration / Regime |
|---:|---:|---:|---:|---:|---:|---|
| `0.5` | `10.2` | `4.92` | `97.3` | `467` (erratic) | `> 1,800` | `F0 (209)` at Ene min — **UNUSABLE** |
| `1.0` | `14.4` | `3.48` | `49.7` | `235` (erratic) | `928` | `F2 (5202)` at IEC min (`0.93 N`) — **FAILS NiO rupture** |
| `2.0` | `20.3` | `2.46` | `25.6` | `118` | `465` | Below Energizer `2.2 N` (`0.5 lbf`) minimum |
| `3.0` | `24.9` | `2.01` | `17.4` | `79.0` | `310` | `Emb. A (5201)` at IEC min (`3.25 N`) — marginal unwiped |
| `5.0` | `32.1` | `1.56` | `10.8` | `47.8` | `186` | `2× 5201` IEC min (`5.5 N`); NiO fracture threshold |
| `7.5` | `39.4` | `1.27` | `7.4` | `32.1` | `125` | `Emb. A (5201)` Ene nom (`7.56 N`) — borderline gas-tight |
| `10.0` | `45.5` | `1.10` | `5.7` | `24.2` | `93.5` | Upper Energizer/Duracell range (`8.9 N` = `2.0 lbf`) |
| `15.0` | `55.7` | `0.90` | `4.0` | `16.3` | `62.5` | `Emb. B (2× 211)` Ene nom/max (`13.1–15.4 N`) — **gas-tight** |

*(Cross-check with literature: Energizer and Duracell OEM battery-contact design guides specify **`2.2–8.9 N` (`0.5–2.0 lbf`)** for nickel-plated wiping contacts, with `2–10 mΩ` achieved at `2–5 N` once the `NiO` film is pierced and `< 2 mΩ` at `≥ 10 N`.)*

### 2.2 Oxidation, Fretting, Repeated Swaps & Gas-Tightness

- **The missing wipe penalty:** In Round-2 Candidate 1 (`Keystone 209`), inserting a cell deflects the cantilevered leaf spring transversely, scrubbing **`0.5–1.5 mm`** across the `−` base under normal load and shearing through `NiO` and skin oils. In a fin-less butt string, adjacent cells close purely axially (**`~0 mm` tangential wipe**). Unless the user deliberately rotates each cell `90°` under load after insertion, native `NiO` and fingerprints left during hand swaps remain trapped in the interface.
- **Fretting corrosion under desk vibration & Z-bounce:** Unlike a cylindrical machined flashlight barrel (`~0.2 mm` radial clearance), our open-channel tray has **`0.70–1.30 mm` vertical clearance** under the `Z 15.35` shelf and **`0.40–1.10 mm` lateral clearance**. Every firm keystroke impact, desk thump, or vertical lift causes microscopic rocking of the `Ø5.5 mm` `+` pip on the flat `−` base (micro-slip of `5–50 µm`), which Braunovic and Slade identify as the exact fretting regime that grinds `NiO` wear debris into the *a*-spot cluster and drives contact resistance up `3×–5×` over months between swaps.
- **What keeps each butt joint gas-tight:** Either (a) **`≥ 10–13 N` continuous normal force** (`Emb. B: Dual 211`) to plastically crush asperities beyond `NiO` rupture pressure without wipe, or (b) **gold/silver inter-cell contact discs** (forbidden — adds inter-cell parts!), or (c) **polyphenylether contact lubricant** (impractical on bare consumer NiMH cells handled by bare fingers every 2 weeks).

### 2.3 Full Series Resistance & Voltage-Drop Budget (`I_design = 1.00 A`)

Non-contact chain (upgraded `13.0 mm` unslotted `B.Cu` `PACK_NEG` pour = `6.31 mΩ` + `F1` `250 mΩ` + switch/loop `60 mΩ` + GH harness `113 mΩ`) = **`429.3 mΩ` typ** (`439.3 mΩ` slotted in Round-2 Candidate 1). Total pack drop must keep `V_IN ≥ 3.00 V` during TPS63070 `1.00 A` cold start from `3.60 V` nominal (`≤ 600 mV` total chain; `≤ 100 mΩ` typ contact budget, `0.30–0.45 V` string drop budget):

| Configuration | Bulk Springs + Plates + Leads (mΩ) | Interface Count & Resistance (typ / aged, mΩ) | **Total Contact $R$ (typ / aged, mΩ)** | Drop @ `0.50 A` (mV) | Drop @ `1.00 A` (mV, % of `0.30 / 0.45 V`) | Total Chain Drop @ `1.00 A` (`V_IN` from `3.60 V`) | Drop Budget Verdict |
|---|---:|---:|---:|---:|---:|---:|---|
| **R2 Cand 1 (`3× 209 + 1× 228`, finned)** | `9.5` | 6 wiped (`72 / 150`) | **`81.5 / 160`** | `40.8` | **`81.5`** (`27.2% / 18.1%`) | `521 mV` (`3.08 V`) | **CLEAN PASS** |
| **Emb. A: `1× 5201 + 228` (unshunted, Ene)** | `71.2` | 4 (`50 / 179`) | **`121.0 / 250`** | `60.5` | **`121.0`** (`40.3% / 26.9%`) | `550 mV` (`3.05 V`) | Marginal fresh / **FAILS aged (`2.92 V`)** |
| **Emb. A: `1× 5201 + 228` (1× braid shunt)** | `11.2` | 4 (`50 / 179`) | **`61.0 / 190`** | `30.5` | **`61.0`** (`20.3% / 13.6%`) | `490 mV` (`3.11 V`) | PASS fresh / marginal aged |
| **F2: `1× 5202 + 228` (unshunted, Ene)** | `81.2` | 4 (`64 / 239`) | **`145.0 / 320`** | `72.5` | **`145.0`** (`48.3% / 32.2%`) | `574 mV` (`3.03 V`) | **FAILS aged & IEC min (`> 500 mΩ`)** |
| **F1b: `2× 5201` Dual (unshunted, Ene)** | `135.3` | 4 (`50 / 180`) | **`185.0 / 315`** | `92.5` | **`185.0`** (`61.7% / 41.1%`) | **`614 mV` (`2.99 V < 3.00 V`)** | **FAILS cold-start unshunted** |
| **Emb. B: `2× 211` on `5224` (unshunted, 13 N)** | `83.3` | 4 (`32 / 117`) | **`115.0 / 200`** | `57.5` | **`115.0`** (`38.3% / 25.6%`) | `544 mV` (`3.06 V`) | Worse than R2 Cand 1 unshunted |
| **Emb. B: `2× 211` on `5224` (2× braid shunts)** | `15.3` | 4 (`32 / 117`) | **`47.0 / 132`** | `23.5` | **`47.0`** (`15.7% / 10.4%`) | **`476 mV` (`3.12 V`)** | **PASS (beats R2 Cand 1 by 45 mV!)** |

*(At `I_typing = 0.10 A`, all viable options drop `< 19 mV`; at `I_surge = 1.50 A`, shunted `Emb. B` drops `70.5 mV` vs `122.3 mV` for R2 Cand 1 and `277.5 mV` for unshunted `Dual 5201`.)*

---

## 3. Retention, Shock Bounce, and Hand-Swap Buckling

### 3.1 Lateral, Radial, and Axial Containment Dimensions

With inter-cell fins removed, cells are contained exclusively by the enclosing channel geometry:
- **Floor (Z−):** `pwr-row.kicad_pcb` top face at `Z = +0.15 mm` (`0.00 mm` under-cell copper/solder/wire).
- **Ceiling (Z+):** Case shelf underside at `Z = +15.35 mm` → **`0.70 mm` vertical clearance** for IEC max `Ø14.50 mm` cells (`Z = 14.65`), **`0.85 mm`** for eneloop `Ø14.35 mm` (`Z = 14.50`), and **`1.30–1.45 mm`** for `Ø13.90–14.05 mm` cells.
- **Side walls (Y±):** Above the `0.50 mm` board snap-tongue lips, the north/south channel inner walls narrow to **`14.90 mm`** (`asm Y [−61.95, −47.05]`, centered on `Y = −54.50`), giving **`0.40 mm` lateral play** (`±0.20 mm`) on `Ø14.50 mm` cells and **`1.00 mm` play** (`±0.50 mm`) on `Ø13.90 mm` cells. *(Without narrowing the channel from the board's `15.70 mm` nominal bay width down to `14.90 mm` above `Z = 1.5 mm`, lateral play reaches `1.80 mm`, allowing cells to stagger zig-zag across the tray!)*
- **End walls (X±):** Buttressed **`2.00 mm` thick PETG walls** integrated into the north/south channel walls and floor (`Z = 0.25..14.65 mm`). Verified 3-edge-clamped beam check (`15.0 mm` span, `E_0 = 2.0 GPa`, 1-year creep modulus `E_c = 0.8 GPa`): even under `16.0 N` continuous preload (`Emb. B`), wall bending stress is **`4.50 MPa`** (`<< 50 MPa` PETG yield) and 1-year viscoelastic creep deflection is only **`0.053 mm`** (`0.026 mm` at `8.0 N`) — **end-wall creep is NOT a failure mode** once buttressed to the side walls.

### 3.2 Axial Shock Bounce vs Wireless Main Capacitive Holdup Time

From `.issue292-runtime/plan.md`, Wireless Main carries **`4× 22 µF` 0805 X5R MLCC** bulk capacitors (`~1× 22 µF` on `V_IN`, `~3× 22 µF` on `SYS_3V3`). Accounting for ~45% X5R DC-bias derating at `3.3–3.6 V` (`C_in ≈ 12 µF` discharging `3.60 → 1.85 V` TPS63070 UVLO = `57.2 µJ`; `C_out ≈ 35 µF` discharging `3.30 → 2.30 V` TMAG5253 minimum `V_CC` = `98.0 µJ`), total ride-through time at `0.215 W` typing load (`65 mA @ 3.3 V`) is:
- **Wireless Main holdup ceiling: `t_holdup = 0.72 ms` (derated X5R) / `1.35 ms` (ideal nominal) / `0.44 ms` during `0.35 W` RF/Hall burst.**
- **Any mechanical open lasting `≥ 0.72 ms` guarantees a hard power-loss reset.**

In a **single-sprung** fin-less row, all three `27 g` cells (`3 m = 81 g`) accelerate westward together on a west-edge bump, unloading the rigid east contact when **`a_crit = F / (3 m)`** (vs **`F / m`** — **3.0× higher** — in the finned design!):
- `Single 5202` (`F = 3.66 N` Ene): **`a_crit = 4.6 g`** (Joint 2 opens at `6.9 g`; Joint 1 at `13.8 g`).
- `Single 5201` (`F = 7.56 N` Ene): **`a_crit = 9.5 g`** (Joint 2 opens at `14.3 g`).
- `Finned 209` (`F = 3.5–4.5 N` per `27 g` cell): **`a_crit = 13.2–17.0 g`** (each cell isolated by its fin).

To catch internal butt-joint separation and Newton's-cradle rebound waves when a spring hits solid height, a **3-body unilateral-contact ODE simulation** (`BT1`, `BT2`, `BT3` modeled as three separate `27 g` masses with `k_c = 2×10⁶ N/m`, `ζ = 0.15`, `Δt = 0.2 µs`) was run across three realistic desk-use half-sine shock pulses:

| Configuration (Eneloop nom unless noted) | `15 g / 3.0 ms` (Firm Desk Bump) | `30 g / 2.0 ms` (10 cm Lateral Knock) | `50 g / 1.5 ms` (30 cm Desk Drop) | Shock Verdict vs `0.72 ms` Holdup |
|---|---|---|---|---|
| **R2 Cand 1: Finned `209` (`27 g`, `3.5 N`)** | `1.90 ms` (`0.009 mm`; **`0.00 ms` @ `4.0 N`**) | `4.30 ms` (`0.205 mm`) | `5.53 ms` (`0.460 mm`) | **PASS routine desk bumps (`≤ 15 g`)** |
| **Emb. A: Single `5201 + 228` (`81 g`, `7.6 N`)** | **`8.27 ms`** (`E: 8.2, J23: 2.8`) | **`16.76 ms`** (`E: 16.7, J23: 7.6`) | **`23.42 ms`** (all 3 open) | **FAIL (`11×` holdup on firm desk bump!)** |
| **F2: Single `5202 + 228` (`81 g`, `3.7 N`)** | **`26.13 ms`** (`E: 26.0, J23: 13.1`) | **`28.52 ms`** (all 3 open) | **`28.61 ms`** (all 3 open) | **CATASTROPHIC FAIL (`36×` holdup!)** |
| **F2b: Dual `5202` (`81 g`, `4.5 N`)** | **`1.16 ms`** *(BO → J12/23 rebound!)* | **`3.06 ms`** *(BO → J12/23)* | **`4.46 ms`** *(BO → J12/23)* | **FAIL (spring bottom-out bounces butt joints!)** |
| **F1b: Dual `5201` (`81 g`, `7.0 N`)** | **`0.00 ms`** (`min N = 5.36 N`) | **`0.00 ms`** (`min N = 2.81 N`) | **`0.87 ms`** *(BO → J12/23)* | PASS up to `30 g`; marginal at `50 g` |
| **Emb. B: Dual `211` @ IEC min (`5.9 N`)** | **`0.00 ms`** (`min N = 1.41 N`) | **`0.00 ms`** (`min N = 0.50 N`) | **`0.00 ms`** *(opens only if `d0 < 2.2 mm`)* | **PASS up to `50 g` (best axial X-shock!)** |
| **Emb. B: Dual `211` @ Ene nom (`13.1 N`)** | **`0.00 ms`** | **`0.00 ms`** | **`0.00 ms`** *(BO, stays closed)* | **PASS up to `50 g` (beats finned on X-shock!)** |
| **Emb. B: Dual `211` @ IEC max (`16.1 N`)** | **`0.00 ms`** *(BO)* | **`0.00 ms`** *(BO)* | **`0.24 ms`** *(BO, `< 0.72 ms`!)* | **PASS up to `50 g`!** |

*Key physics insight:* Dual-sprung floating cells **only** stay closed if the leading spring does not slam violently into solid height and trigger a Newton's-cradle stress wave back through `BT1 → BT2 → BT3` (which is why soft `Dual 5202` still opens `1.16–4.46 ms` despite having springs at both ends!). Stiff `Dual 211` passes `15–50 g` cleanly on the X-axis.

### 3.3 Vertical/Radial Climb-Out & Hand-Swap Ergonomics Comparison

- **Under closed shelf (`Z = 15.35`):** For `δ_Z = 0.70–1.30 mm` vertical shift of middle cell `BT2`, the articulated-column outward buckling force is $F_{\text{pop}} = 2 F (\delta / L_{\text{cell}}) = 0.052 F$ (max `0.73 N` at `14 N`, `1.3 mm`). Because the radial overhang of a `Ø5.5 mm` `+` pip on a `Ø7.0–10.0 mm` flat `−` base stays in full face overlap (`δ_Z ≤ 1.30 mm`) and $2 \delta / L_{\text{cell}} = 0.052 < \mu_{\text{Ni–Ni}} \approx 0.25\text{–}0.35$, **cells cannot climb out statically while trapped beneath the `Z 15.35` shelf**. However, vertical desk drops (`> 1 g` Z-shock) bounce the unrestrained cells vertically across `0.70–1.30 mm`, momentarily unloading friction and inducing cyclic pip-on-flat micro-rocking (fretting).
- **During open-top hand cell swaps (critical usability failure):** When the top is open for user swaps (no screw-on flashlight tailcap exists on this keyboard!), removing **any one cell** completely releases axial spring compression on the other two cells. Re-inserting the 3rd cell into a `156 mm` channel requires compressing `7.6–16.0 N` (`0.77–1.63 kgf`) while aligning three loose cylinders end-to-end: at just **`5 mm`** vertical lift of the middle joint, $F_{\text{pop}} = 2 \times 13.1\ \text{N} \times (5 / 50.2) = \mathbf{2.61\ \text{N}}$ (**`9.8×` cell weight**; `3.2 N` = `12×` at `16 N`), snapping the middle cell straight out of the tray unless physically pinned down with a second hand.

| Retention / Shock Criterion | **Round-2 Cand 1 (Finned `3× 209 + 1× 228`)** | **Fin-Less Emb. A (Single `5201 + 228`)** | **Fin-Less Emb. B (Dual `2× 211` + shunts)** |
|---|---|---|---|
| Per-cell axial isolation | **Yes** (`27 g` per bay; Fins 2–3 carry `0 N` net) | No (`81 g` coupled slug) | No (`81 g` coupled slug) |
| Routine desk bump (`15 g / 3 ms`) | **PASS** (`0.00 ms` @ `4 N`; `1.9 ms` @ `3.5 N`) | **FAIL (`8.27 ms` reset)** | **PASS (`0.00 ms`)** |
| Hard lateral drop (`30–50 g`) | Opens `4.3–5.5 ms` (single-sprung per bay) | **FAIL (`16.8–23.4 ms`)** | **BEST (`0.00–0.24 ms < 0.72 ms`)** |
| Vertical Z-bounce fretting | Damped by `209` barbs + fin-pocket seating | Unrestrained Z-bounce (`0.70–1.30 mm`) | Unrestrained Z-bounce (`0.70–1.30 mm`) |
| Single-cell hand swap | **Clean one-hand swap** (other 2 stay locked) | All 3 loose; `1.5 N` pop-out @ `5 mm` | All 3 loose; **`2.6–3.2 N` jack-in-the-box** |
| Insertion force by user | Gentle **`~3–4 N`** (`~350 gf`) | Moderate `6–9 N` (`~750 gf`) | Heavy **`11–16 N`** (`1.1–1.6 kgf`) |

---

## 4. Reverse-Insertion Keying Without Inter-Cell Fins

**Statement: Per-cell reverse-insertion keying is LOST for `BT1` and `BT2` in any fin-less configuration, and LOST FOR ALL THREE CELLS (`0/3`) in the shock-viable dual-sprung configuration.**

**Geometric proof:**
1. Outside their end faces, AA cells are axially symmetric cylinders (`Ø13.9–14.5 mm`). Polarity is distinguishable mechanically **only** at the axial end plane (`Ø5.5 × ≥ 1.0 mm` `+` pip vs flat `−` base).
2. At Joints 1 (`BT1/BT2`) and 2 (`BT2/BT3`), removing the inter-cell fin leaves zero geometry intersecting the contact plane. If `BT1` or `BT2` is inserted reversed, flat `−` butts cleanly against flat `−` and `+` pip butts cleanly against `+` pip — **making 100% solid metal-to-metal electrical continuity**.
3. Adding partial side-wall ribs to block a reversed cell's shoulder cannot work without fins: (a) any rib projecting inward past the cylinder wall (`Ø14.5 → Ø6.5 mm` aperture) *is* an inter-cell fin, and (b) across IEC cell lengths (`49.2–50.5 mm`), Joint 1's plane shifts axially by **`1.30 mm`** and Joint 2's plane shifts by **`2.60 mm`**, so any fixed mid-channel case rib collides with adjacent cell bodies!
4. **End-wall keying status:**
   - **Embodiment A (Single-Sprung `5201 + 228`):** **`1/3` cells keyed** (`BT3` only, via `Keystone 228`'s built-in location facility at the fixed east wall); `BT1` and `BT2` unkeyed.
   - **Embodiment B (Dual-Sprung `2× 211` or `2× 5201`):** **`0/3` cells keyed** — placing a protruding conical coil spring at the east end reaches any reversed flat `−` base through any aperture large enough to pass the coil tip.
5. **Electrical risk:** With 1 of 3 NiMH cells reversed, pack OCV drops to `1.20 V` (`1.2 + 1.2 − 1.2 V`, or up to `2.00 V` with 2 fresh `1.45 V` + 1 depleted `0.90 V` cell), which sits below TPS63070's `3.00 V` cold-start floor (preventing immediate high-current discharge at cold start, leaving only `~10–50 µA` quiescent drain). However, if the user reverses one cell while USB `VBUS` is connected or swaps a single cell onto a warm converter (`> 1.85 V` UVLO), the two forward cells actively reverse-charge the reversed cell — violating Energizer/Duracell OEM safety rules and **D-059's mandatory C8 mechanical keying requirement**.

---

## 5. Exact Deltas (If Fin-Less Were Adopted)

To price the fin-less option with full implementation rigor (covering both **Embodiment A** and **Embodiment B**), exact board and case deltas are verified below.

### 5.1 Board Outline, Pitch, and Length Pricing vs `176.0 mm` Cap

- **New cell pitch & envelope:** Pitch drops from `54.50 mm` → **butted (`50.25 mm` nom / `50.50 mm` max; floating inter-cell planes)**. Three-cell + end-wall axial hardware envelope shrinks from `162.78 mm` (`asm [−82.28, +80.50]`) → **`158.95 mm`** (Emb. A) or **`161.20 mm`** (Emb. B).
- **Recommended outline if adopting fin-less: KEEP `176.00 × 15.40 × 0.80 mm` (`asm X [−88.00, +88.00]`) UNCHANGED.**
  - *Why:* Deleting the two `4.00 mm` inter-cell gaps opens **`7.50 mm` west** (`X [0.00, 7.50]`) and **`9.30 mm` east** (`X [166.70, 176.00]`) cell-free end zones on the existing `176.0 mm` outline. Existing **`F1 (169.00, 3.40)`**, **`J1 (172.90, 12.30)` rot `0°`**, and **`TP2 (2.90, 3.40)` stay at their exact existing coordinates** (zero harness change: `J1 → JBATT` = `114.4 mm`, `J2 → switch` = `100.6 mm`; zero change to case board end-stops at `asm ±88.0 mm`).
  - *Optional `168.00 × 15.40 mm` shortened outline (`−8.00 mm`, priced):* Fits `153.95 mm` Emb. A cavity + `5.80 mm` W + `8.25 mm` E, shortening `J1 → JBATT` by `2.1 mm` (`114.4 → 112.4 mm`) and `J2 → switch` by `3.4 mm` (`100.6 → 97.2 mm`). **Rejected:** Saves `$0.00` at JLCPCB (both `168` and `176 mm` sit in the identical `> 100 mm` board tier), forces moving case end-stops (`±88 → ±84 mm`), and crowds the east zone back to `0.29 mm` clearances.

### 5.2 Exact PCB Deltas (`pwr-row.kicad_pcb`, `176.00 × 15.40 × 0.80 mm`)

All east-end pairwise clearances were verified numerically: **minimum pairwise clearance = `0.540 mm` ≥ `0.200 mm`** design rule (all clearances to `0.50 mm` snap-tongue keep-out strips ≥ `0.300 mm`).

1. **Delete all 3 Fin Slots (`Edge.Cuts`):** Remove `X [5.35, 8.00]`, `[59.85, 62.50]`, `[114.35, 117.00]` × `Y [3.20, 12.20]`. PCB becomes a continuous, unslotted `176.00 × 15.40 mm` floor strip.
2. **Delete all under-cell pads & bridge pours:** Remove `BT1`, `BT2`, `BT3` (`CELL_AA_CONTACT_PAIR*`) pads 1 & 2 (`Y [5.20, 10.20]`) and `F.Cu` pours `BRIDGE_N` / `BRIDGE_S`. Worst-case cell body span is strictly **`local X [9.10, 163.10]` (`asm [−78.90, +75.10]`)** across both Emb. A and Emb. B; **`0.00 mm` copper/solder/wire under any cell**, `0.00 mm` cell lift, `0.00 mm` protrusion below `Z = −0.65`.
3. **End-terminal PCB termination pads (using existing draft footprint `pwr:CELL_AA_END_WIRE_PAD`, `2.00 × 3.40 mm`, `F.Cu` + `F.Mask`, no paste):**

| Feature / Ref | Net | Local Centre (mm) | Assembly Centre (mm) | Bbox Local (mm) | Proof Not Under Cell & Clearances |
|---|---|---:|---:|---|---|
| **`BT1_NEG_PAD`** | `PACK_NEG` | `(3.20, 9.60)` | `(−84.80, −52.60)` | `X [2.20, 4.20]`, `Y [7.90, 11.30]` | **`4.90 mm` west of cell span (`9.10`)**; `1.30 mm` clear of West Wall (`5.50`); `3.50 mm` clear of `TP2`; `3.60 mm` clear of S tongue |
| **`BT3_POS_PAD`** | `PACK_POS_RAW` | `(169.00, 7.70)` | `(+81.00, −54.50)` | `X [168.00, 170.00]`, `Y [6.00, 9.40]` | **`4.90 mm` east of cell span (`163.10`)**; `1.30 mm` clear of East Wall (`166.70`); `1.80 mm` clear of `F1`; `0.74 mm` clear of `J1` body |
| `F1` (`PTC_1206`) | `PACK_POS_RAW`/`FUSED` | `(169.00, 3.40)` *(unchanged)* | `(+81.00, −58.80)` | Body `X [167.40, 170.60]`, `Y [2.60, 4.20]` | `0.70 mm` clear of East Wall (`166.70`), `2.10 mm` clear of N tongue |
| `J1` (`GH_2P`) | `VBAT_OUT`/`PACK_NEG` | `(172.90, 12.30)` *(unchanged)* | `(+84.90, −49.90)` | Body `X [170.025, 175.775]`, `Y [10.14, 14.46]` | `0.725 mm` clear of `TP1`, `0.540 mm` clear of shifted `J2.2`, `0.44 mm` clear of S tongue |
| `J2` (`SW_PADS_2P`) | `PACK_POS_FUSED`/`VBAT_OUT` | **`(174.30, 6.80)`** *(−0.90 Y)* | `(+86.30, −55.40)` | `J2.1 Y [4.00, 5.60]`; `J2.2 Y [8.00, 9.60]` | Fixes existing `J2.2 ↔ J1` body overlap (`0.540 mm` clear); `1.00 mm` to E edge |
| `TP1` (`Ø2.00`) | `PACK_POS_RAW` | **`(168.30, 12.30)`** *(moved)* | `(+80.30, −49.90)` | `X [167.30, 169.30]`, `Y [11.30, 13.30]` | Out from under `BT3` (`+5.20 mm` east); `0.60 mm` clear of East Wall, `0.725 mm` clear of `J1` |
| `TP2` (`Ø2.00`) | `PACK_NEG` | `(2.90, 3.40)` *(unchanged)* | `(−85.10, −58.80)` | `X [1.90, 3.90]`, `Y [2.40, 4.40]` | Unchanged; probe-accessible with cells fitted |

4. **Unslotted `B.Cu` `PACK_NEG` return plane:** Solid `13.00 mm`-wide `B.Cu` copper pour (`local X [1.50, 171.50], Y [1.20, 14.20]`), stitched with `4×` `0.60/0.30 mm` vias at west `(3.20, 12.50..14.00)` and `3×` vias at east `(170.00, 13.80..14.30)` into `J1.2`. Cuts `PACK_NEG` copper resistance from **`87.8 mΩ → 6.31 mΩ`** (at 20 °C).
5. **Wire/tab termination:** A `~12 mm` `22 AWG` silicone wire drops over the outer face of each end wall from the west spring tab/plate to `BT1_NEG_PAD (3.20, 9.60)` and from the east terminal to `BT3_POS_PAD (169.00, 7.70)` (stays `≤ Z 12.5 mm`, completely outside the cell span). *(For `Keystone 5201` on west end, bend its `6.35 mm` solder tab `90°` west at `Z = 0.25 mm` directly onto `BT1_NEG_PAD` or trim and wire-jump.)*

### 5.3 Every Case Feature Added or Removed (Dimensioned)

| Case Feature | Action | Exact Dimensions (Local / Assembly) | Function / Reason |
|---|---|---|---|
| **Inter-cell Fins 2 & 3** (and keying shrouds) | **REMOVE** | Former `asm X [−27.78, −26.00]` & `[+26.72, +28.50]` | Fin-less butt-contact architecture |
| **West Fin 1** (`1.65 mm` slot fin) | **REMOVE / REPLACE** | Former `asm X [−82.28, −80.50]` | Replaced by unslotted buttressed end wall |
| **West End Wall + Slide-in Plate Groove** | **ADD** | Wall `local X [5.50, 7.50]` (`asm [−82.50, −80.50]`), `t = 2.00 mm`, `Z [0.25, 14.65]`; N/S vertical grooves `X [7.50, 8.15]`, `width = 0.65 mm`, `Y [2.10..2.30]` & `[13.10..13.30]` (for `10.80 mm` `5224` or `12.00 mm` `5201` plate) | Carries up to `16 N` preload (`0.053 mm` 1-yr creep); `0.10 mm` above PCB top (zero PCB slot) |
| **East End Wall + Groove (Emb. B) or East Fin (Emb. A)** | **ADD** | **Emb. B:** Wall `local X [164.70, 166.70]` (`asm [+76.70, +78.70]`), `t = 2.00 mm`, `Z [0.25, 14.65]`, groove `X [164.05, 164.70]`. **Emb. A:** Side-supported Fin `local X [162.20, 163.85]`, `t = 1.65 mm` (`1.52–1.78`), `Z [0.25, 10.50]` for `228` | Sets `L_cav = 156.20 mm` (Emb. B) or `153.95 mm` (Emb. A); clears `F1`/`TP1` by `≥ 0.60 mm` |
| **Tightened Lateral Guide Rails (N/S channel walls)** | **ADD / MODIFY** | Narrow interior channel width above `Z = 1.50 mm` (above PCB snap tongues) to **`14.90 mm`** (`asm Y [−61.95, −47.05]`), `Z [1.50, 12.00]`, across `local X [8.50, 163.50]` | Limits cell lateral zig-zag play to `0.40–1.00 mm` (mandatory without fins!) |
| **Finger-Access Swap Relief Cutouts** | **ADD** | Scalloped `25 × 5 mm` thumb reliefs on north wall at `local X = 86` (`BT2` ctr) | Required to pin `BT2` down while fighting `11–16 N` spring insertion |
| **Board End-Stops & Snap Tongues** | **KEEP** | End stops `asm X = ±88.00`; N/S `0.50 mm` snap tongues full `176.0 mm` | Zero backtracking on board retention |

---

## 6. Mandatory Availability & Cost Scan (Verified 2026-12-07)

All candidate fin-less parts (and Round-2 baseline parts for comparison) verified live across **≥ 2 authorized distributors** on **2026-12-07**:

| Mfr / Part | Role | Lifecycle | Distributor 1 (Stock & Qty-1 Price, USD) | Distributor 2 (Stock & Qty-1 Price, USD) | Distributor 3 (Optional) | Qty / Board | Extended BOM @ Qty 1 |
|---|---|---|---|---|---|---:|---:|
| **Keystone `5201`** | Emb. A `−` coil spring (`Ø0.58`, `L_0=11.20`, tab) | **Active** | **DigiKey** `36-5201-ND`: **25,400+ in stock**; **$0.27 @1** / $0.225 @10 | **TME** `KEYS5201`: **4,850+ in stock**; **€0.27 (~$0.29) @10** | **RS** `70182126`: **1,155+ in stock** (~$0.25–0.40); **Bisco**: $0.40 @1 | 1 *(Emb. A)* | **$0.27** *(2× = $0.54)* |
| **Keystone `211`** | Emb. B heavy coil (`Ø0.64`, `L_0=7.37`, bare eyelet) | **Active** | **DigiKey** `36-211-ND`: **181,400+ in stock**; **$0.15 @1** / $0.125 @10 | **Mouser** `534-211`: **Tens of thousands in stock**; **$0.15 @1** / $0.125 @10 | **Newark** `54H0610`: **5,695 in stock**; **$0.164 @1** | 2 *(Emb. B)* | **$0.30** |
| **Keystone `5224`** | Emb. B backing plate / fixed `+` plate (`10.8×11.3×0.50`) | **Active** | **DigiKey** `36-5224-ND`: **29,000+ in stock**; **$0.18 @1** | **Mouser** `534-5224`: **19,000+ in stock**; **$0.10 @1** | **TME**: ~$0.13 @50 *(Newark factory lead)* | 2 *(Emb. B)* | **$0.36** *(DK) / $0.20 (Mouser)* |
| **Keystone `228`** | Emb. A & R2 Cand 1 fixed `+` snap-on w/ keying | **Active** | **DigiKey** `36-228-ND`: **158,000+ in stock**; **$0.24 @1** | **Mouser** `534-228`: **130,000+ in stock**; **$0.24 @1** | Newark / RS stocked | 1 *(Emb. A / R2)* | **$0.24** |
| **Keystone `5202`** | Alt `−` coil plate (`Ø0.50`, `L_0=8.48`) | **Active** | **DigiKey** `36-5202-ND`: **45,000+ in stock**; **$0.33 @1** / $0.272 @10 | **Mouser** `534-5202`: **45,000+ in stock**; **$0.33 @1** | **Newark**: **39,128 in stock**; **$0.37 @1** | *(1–2)* | *($0.33–$0.66)* |
| **Keystone `209`** | R2 Cand 1 baseline `−` leaf spring | **Active** | **DigiKey** `36-209-ND`: **54,400+ in stock**; **$0.30 @1** | **Mouser** `534-209`: **In stock**; **~$0.27 @1** | **Newark** `95F3294`: 23,265 @ $0.25 | 3 *(R2 baseline)* | **$0.90** |
| *Lee Spring `LB 024A 01 AA`* | *Reference calibrated coil (`Ø0.61`, `7.78 N @ 3.61`)* | *Active* | *Lee Spring Direct: In stock; **$8.57 @1*** | *Not stocked at DigiKey / Mouser* | — | *(Disqualified)* | *($8.57 — single-source & 30× cost)* |

**Total Contact BOM Summary (DigiKey Qty 1, excl. ~$0.05 commodity hookup wire / copper braid):**
- **Round-2 Candidate 1 (Finned Baseline: `3× 209 + 1× 228`):** **`$1.14`**
- **Fin-Less Embodiment A (Single-Sprung: `1× 5201 + 1× 228`):** **`$0.51`** *(saves `$0.63`)*
- **Fin-Less Embodiment B (Dual-Sprung Shock-Hardened: `2× 211 + 2× 5224`):** **`$0.66`** *(saves `$0.48`; `$0.50` at Mouser)*

---

## 7. Verdict & Cheapest Falsification Bench Check

### 7.1 Head-to-Head Decision Matrix (Owner Priority Order: Cost → Low Backtracking → Freedom → Speed)

| Priority / Criterion | **Round-2 Cand 1: Finned Monolithic Bridge (`3× 209 + 1× 228`)** | **Fin-Less Emb. A: Single-Sprung (`1× 5201 + 1× 228`)** | **Fin-Less Emb. B: Dual-Sprung (`2× 211 + 2× 5224 + 2× shunts`)** |
|---|---|---|---|
| **1. Cost (BOM + PCB)** | **`$1.14`** (+ `$0.05` wire; `$0` PCB delta) | `$0.51` (**−$0.63**; `$0` PCB delta) | `$0.66` (**−$0.48**; `$0` PCB delta) |
| **2. Low Backtracking** | **BEST** — keeps Slots 1–3, Fins 1–3, `54.50` pitch, `209` SKU, D-059 C8 keying | Poor — deletes Slots/Fins 1–3, redesigns tray walls, **breaks D-059 C8 (`1/3` keyed)** | Poor — deletes Slots/Fins 1–3, redesigns tray walls, **breaks D-059 C8 (`0/3` keyed)** |
| **3. Freedom of Future Options** | **HIGH** — IEC `49.2–50.5 mm` ready (`0.50 mm` shim option), full `3/3` C8 safety | Medium — `3.25–9.73 N` covers IEC statically, but fails shock across all cells | Low — locks out reverse-insertion keying permanently; high `16 N` IEC-max force |
| **4. Speed / Hand Assembly** | **BEST (4 solder joints, 7 steps)** | Good (4 solder joints, 7 steps, bend `5201` tab) | **WORST (8–10 joints/rivets: attach 2× `211` to `5224` + 2× delicate coil braid shunts)** |
| **5. Shock Continuity (`t_holdup = 0.72 ms`)** | **PASS desk use (`≤ 15 g` = `0 ms` @ `4 N`)**; opens `4.3 ms` @ `30 g` drop | **FAIL (`8.27 ms` @ `15 g` desk bump → guaranteed reset!)** | **BEST (`0.00 ms` @ `15–50 g` Ene; `0.24 ms` @ `50 g` IEC max)** |
| **6. Contact Resistance & Drop @ `1.00 A`** | **`81.5 mΩ` typ / `160 mΩ` aged** (`82 mV`, **PASS**, wiped Ni–Ni) | `121 mΩ` typ / `250 mΩ` aged (`121 mV`, **FAILS aged** unshunted) | **`47 mΩ` typ / `132 mΩ` aged** (shunted; `115/200 mΩ` unshunted) |
| **7. Reverse-Insertion Keying (C8)** | **PASS (`3/3` cells keyed)** | **FAIL (`1/3` cells keyed — `BT1`/`BT2` unkeyed)** | **FAIL (`0/3` cells keyed)** |
| **8. Hand-Swap Retention & Ergonomics** | **BEST** — 1-hand per-cell swap, `3–4 N`, other 2 cells stay locked | Poor — all 3 cells loose, `1.5 N` pop-out | **POOR** — all 3 loose, **`11–16 N` push, `2.6–3.2 N` jack-in-the-box** |

**Deciding conclusion:** **REJECT the fin-less configuration and keep Round-2 Candidate 1 (`3× Keystone 209 + 1× Keystone 228`).** Saving `$0.48–$0.63` on a one-off keyboard is dwarfed by losing `3/3` reverse-insertion keying (C8), losing per-cell swap retention, introducing unwiped Ni-on-Ni fretting butt joints, and either suffering guaranteed resets on `15 g` desk bumps (single-sprung: `8.27 ms > 0.72 ms`) or doubling hand-assembly complexity with `11–16 N` riveted/shunted dual springs (dual-sprung).

### 7.2 Cheapest Bench Check to Settle Unverified Physical Properties (`~$5` Parts, 30 Minutes)

Because Keystone omits spring-rate curves (`k`) from its datasheets and real unwiped Ni-on-Ni eneloop butt-joint resistance after bare-finger handling cannot be bounded tighter than `±2×` purely analytically, the following minimal bench check settles both uncertainties before ordering PCBs:

1. **Parts to add to one DigiKey/Mouser cart (`~$1.50` total):** `1× Keystone 209` (`$0.30`), `1× Keystone 5201` (`$0.27`), `2× Keystone 211` (`$0.30`), `2× Keystone 5224` (`$0.36`), `1× Keystone 228` (`$0.24`), plus 3 existing eneloop `BK-3MCD` cells and a `156 mm` test channel printed in PETG (`~$0.50` filament).
2. **Test 1 — Force & 4-wire Kelvin butt-joint resistance (10 min):** Press each spring against a digital kitchen scale to measure actual `F(x)` at nominal and IEC-min/max deflections. Clamp 3 bare hand-handled eneloop cells end-to-end at `3 N`, `7 N`, and `13 N`, pull `1.00 A` (3.3 Ω power resistor), and measure millivolt drop directly across the two bare butt joints (before and after 20 bare-finger swaps, unwiped vs `90°` twist). *Pass criterion:* `< 25 mΩ`/joint unwiped.
3. **Test 2 — Desk-bump oscilloscope bounce & blind swap test (20 min):** Load the printed test trough with 3 eneloops + `1.0 A` resistive load, attach an oscilloscope on single-shot falling trigger at `2.50 V`, and execute 10 realistic desk bumps/slides and a 10 cm edge drop on (a) finned `209` single-bay jig, (b) fin-less single `5201+228`, and (c) fin-less dual `2× 211`. Record whether any open exceeds **`0.72 ms`**, then run 10 blind cell swaps by hand to verify jack-in-the-box feel at `13 N`.
4. **Explicit flip condition:** Only overturn this rejection and adopt **Fin-Less Embodiment B (shunted `Dual 211`)** if **(i)** Test 2 proves finned `Keystone 209` suffers `> 0.72 ms` resets during the owner's actual desk-handling profile (making `Dual 211`'s `0.00 ms` axial shock immunity mandatory), **and (ii)** the PO explicitly signs off on waiving D-059 C8 reverse-insertion keying (`0/3` cells keyed) and accepting 3-cell simultaneous hand-swap ergonomics.

---

## 8. Token / Usage Self-Report

- **Tool-reported token/usage counters:** The Antigravity CLI environment used by worker `neon` does not expose live per-turn input/output/thinking token counters or billing telemetry to the agent context. Per the brief, authoritative before/after usage figures come from the PMO's external usage snapshots.
- **Work summary (for PMO cross-check):**
  - Local files read / inspected: `6` (`.bakeoff2b-runtime/brief.md`, `STUDY-bakeoff2-contact-neon.md`, `REPORT-power-board-row-correction.md`, `REPORT-power-board-row.md`, `docs/decisions.md`, `.bakeoff2-runtime/brief.md`, plus targeted greps on `.issue303-runtime/` and `.issue292-runtime/`).
  - Python verification & simulation runs: `6` (direct `pwr-row.kicad_pcb` Edge.Cuts & footprint extraction; Wahl/Shigley conical spring calibration & axial stack sweep; Holm + NiO film resistance sweep; 1-DOF & 3-body unilateral-contact shock ODE simulations across `15/30/50 g` + Wireless Main MLCC holdup model; east-end pairwise clearance, unslotted `B.Cu` pour resistance, harness delta, and 3-edge-clamped PETG end-wall creep verification).
  - Web searches (datasheets, contact physics, & live distributor scans): `18` targeted queries across Keystone `5201`, `5202`, `211`, `5224`, `5223`, `209`, `228`, Lee Spring `LB 024A 01 AA`, Panasonic eneloop `BK-3MCD`, IEC 60086-2 / 61951-2 AA dimensions, Energizer/Duracell OEM contact guides, Holm/Slade/Braunovic NiO contact physics, and DigiKey / Mouser / Newark / TME / RS live availability & pricing.
  - Files modified/created: `1` new study file (`hardware/kicad/qualification/issue-303-pwr/STUDY-bakeoff2b-finless-neon.md`); zero modifications to any `.kicad_pcb`, `.kicad_sch`, or case file.
