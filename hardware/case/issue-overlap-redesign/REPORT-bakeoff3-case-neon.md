# Bake-Off Round 3 — Case Follow-Up Pass (`v6` Outline + North Battery Row) — REPORT (Neon)

**Status:** COMPLETE 2026-12-09. **DRAFT — NOT FOR ORDER OR FABRICATION RELEASE.**
- **Branch / Worktree:** `bakeoff3-case-neon` (from `case-redesign-overlap` tip `baa56b42f`)
- **Worker / Model:** Gemini 4 Neon (Antigravity CLI)
- **Milestones (local commits, not pushed):**
  - Milestone 1 (`e368ca289`): `extract_boards.py` + `inputs.json` (read-only `git show` extraction from fixed refs `0f3d69f45` and `e834bde68`, parser bug fixes)
  - Milestone 2 (`0eb084ffd`): `build_case_overlap.py`, `verify_case_overlap.py`, `render_case_overlap.py`, 9 regenerated STEP/STL parts (all single connected solids), and 4 renders (`59 PASS / 0 FAIL / 3 DISP`)
  - Milestone 3 (this commit): `REPORT-bakeoff3-case-neon.md`
- **Board-file invariance:** **ZERO board files modified** (`git diff --name-only baa56b42f..HEAD` touches only `hardware/case/issue-overlap-redesign/`). All board inputs were read directly via `git show`:
  - Main (`0f3d69f45:hardware/kicad/qualification/issue-292-wmain/wmain.kicad_pcb`): SHA-256 `7d7a8c20ca749d2a7b3dca4bd631015358a360f8e62b38e481f72ab6f1205779`
  - Wing 17R (`0f3d69f45:hardware/kicad/qualification/issue-299-wwing/17R/wwing-17r.kicad_pcb`): SHA-256 `146ca9294e122cffdf03b903d7180d3c451314ec84e338922cf1fabb752b4a59`
  - Wing 17L (`0f3d69f45:hardware/kicad/qualification/issue-299-wwing/17L/wwing-17l.kicad_pcb`): SHA-256 `dcb0661499eea3370ec1884773e3a41e84c805bfb08d2ccc6526327f3c5fd8c1`
  - Interface (`0f3d69f45:.issue308-runtime/redesign/iface/design.json`): SHA-256 `6babbd7a6c1ca2bbb6045da22ddac0be314ccad73c0496847ae1b3cbca07dc4f`
  - Power board (`e834bde68:hardware/kicad/qualification/issue-303-pwr/pwr-row.kicad_pcb`): SHA-256 `2f3b40581575b1c5f859a138f10c7df35bd7648256c4be1390623b16563a5785`

---

## 1. Visual Verification — Top View & True BREP Sections

### Top View — v6 Case Outline with All 4 Fixed Boards Placed
![v6 Case Top View with All 4 Fixed Boards Placed](renders/render-top-v6.png)
*(Rendered from built parameters and extracted fixed board geometries: [render-top-v6.png](renders/render-top-v6.png) / [render-top.png](renders/render-top.png). North up, asm frame.)*

### True 3D BREP Cross-Sections
- **North battery row (`Y = -54.50`):** [render-section-pwr-row.png](renders/render-section-pwr-row.png) — proves 3× AA cells (`Z 0.15..14.65`) clearing continuous `north-shelf` ceiling (`Z 15.35`, `+0.70 mm`), Fins 1–3 through Slots 1–3, Keying Shrouds 2 & 3 with closed `Ø6.5 mm` circular apertures (`Z 4.10..10.60` + `0.90 mm` top arch), and East Fin 4 (`Z 0.25..10.50`, `0.10 mm` above PCB top, zero 4th slot).
- **Centre section (`X = 0.00`):** [render-section-centre.png](renders/render-section-centre.png) — proves north battery row + vacated centre bay + hinge axis (`Z 19.30`) + raised Main v6 (`Z 6.00..7.20`) with north boss, centre support post, south perimeter seating ledge, and full-360° `trackpad-cover` inside the v6 `R 29.9` south wall.
- **Relocated Fly DB pocket (`X = -102.50`):** [render-section-usb.png](renders/render-section-usb.png) — proves Fly board (`Z 3.00..4.59`), USB-C shell (`3.59..7.91`), `W14 × H5.5` opening (`3.55..9.05`), solid `1.85 mm` upper bezel (`9.05..10.90`), closed `north-shelf` plateau (`11.10..22.00`, `+2.05 mm` above opening), and EZmate underside housing (`1.55..3.00`).

---

## 2. Verification Invariant 1 — Independent Audit of Input Claims

Every claim in the brief and lineage was independently reproduced against the real `0f3d69f45` and `e834bde68` board files before any CAD build. **Two legacy parser bugs** were caught and fixed in `extract_boards.py` (naive `;` stripping corrupted quoted `descr` strings and silently dropped `U1`, `JBATT`, `DLED*`, `J1`; missing `gr_curve` cubic-Bezier parsing truncated Main's v6 south outline from `3,126.5 mm²` to `2,188.9 mm²`).

| Input Claim (Brief / Lineage) | Independent Measurement on Real Files | Verdict |
|---|---|---|
| v6 raw outline: `R 29.9` @ `(0, 48)`, `P5 (±43.37, 53.34) → (±146.61, 16.29)`, ハ `11.00°`, `30,601 mm²`, `293.21 × 142.27` | `V6_RAW`: `P5 = (±43.369, 53.342)`, `E = (±146.605, 16.291)`, `SPLICE = (±130.926, -64.370)`, slant `11.0000°`, area **`30,600.66 mm²`**, span **`293.21 × 142.27 mm`**. With R3 corner fillets: `30,595.07 mm²`, `292.33 × 142.25 mm`. | **CONFIRMED** |
| All 42 keycaps & Wings fit inside v6 inner wall (`-2.0 mm`) | All 42 caps inside `ENV_IN` (`min = 3.203 mm` at `U_HC6_R`); all 42 switch bodies inside (`min = 4.051 mm`); Main inside (`min = 3.198 mm`). **HOWEVER, Wing R `(37.514, 54.212)` & Wing L `(-37.507, 54.182)` thumb tips sit `0.988 / 1.018 mm` inside `V6_RAW` outer — breaching the `2.0 mm` inner wall by `1.012 / 0.982 mm` (`2.75 / 2.61 mm²`, pure bare FR4, `8.27 mm` from nearest copper).** | **PARTIALLY REFUTED** (relieved locally in case; PO option flagged) |
| Power board `176.0 × 15.4 × 0.8 mm` at `asm X ±88.0, Y -62.2..-46.8`, top `Z 0.15`, 3 slots, cells `±54.5 / 0` | Exact match (`2,710.400 mm²`, `X [-88.0, +88.0], Y [-62.2, -46.8]`, Slots 1–3 at `[-82.65,-80.00]`, `[-28.15,-25.50]`, `[+26.35,+29.00] × Y [-59,-50]`). | **CONFIRMED** |
| `JBATT` at board `(123.200, 105.500)` rot `90°`, `J1 → JBATT` straight-line `104.74 mm` | `JBATT` asm `(+23.200, +35.500)` rot `90°`, `J1` asm `(+83.030, -50.475)` rot `-90°`, straight-line **`104.744 mm`**. **CRITICAL BOARD-SIDE FINDING:** vertical `BM02B-GHS-TBT` (`Z 7.20..11.40` header / `14.50` mated plug) collides in 3D with `shell-central` (`21.43 mm³`), `trackpad-cover` (`17.40 mm³`), `plate-right` (`7.86 mm³`, `0.51 mm` from `U_HC6_R` cutout), and `U_HC6_R` keycap (`1.78 mm²` plan overlap). | **CONFIRMED + BOARD-SIDE BLOCKER FOUND** |
| Main `H2/H3` at `asm (∓13.5, 8.5)` (`board (86.5, 78.5) / (113.5, 78.5)`) | Exact match (`H1 (0, 9.268)`, `H2 (-13.5, 8.5)`, `H3 (+13.5, 8.5)`). **CRITICAL BOARD-SIDE FINDING:** `H2/H3` centres sit only **`0.328 / 0.329 mm`** inboard of the lapped Wing 17L/17R edge (`Z 4.70..5.90`). Stepped D-bosses clear Wings (`0.0000 mm³`), but a descending M2 screw shank (`r = 1.00 mm`) intrudes **`0.672 / 0.671 mm`** (`1.112 / 1.109 mm³`) into Wing 17L/17R PCB. | **CONFIRMED + BOARD-SIDE BLOCKER FOUND** |
| Carbon F-07.3: power board south edge vs Wing north edge `0.19 mm` plan overlap | Measured in v6 pose: Wing R **`0.188 mm`** (`0.0909 mm²` at `X 87.03..88.00`), Wing L **`0.219 mm`** (`0.1235 mm²` at `X -88.00..-86.87`). Z separation = **`+4.550 mm`** (`PWR top 0.15` vs `Wing bottom 4.70`); `0.0000 mm³` 3D overlap. | **CONFIRMED** (plan-only, resolved) |
| `SW1` at `asm (-5.0, 70.0)` | Exact match (`board (95.0, 140.0)` → `asm (-5.0, 70.0)`, `22.561 mm` from `(0, 48)`, `2.561 mm` outside `r=20` trackpad module). | **CONFIRMED** |
| Wing tip holes `17R H2 / 17L H4` (`Ø2.2` NPTH, `Ø5.0` keepout) clear for bosses | `17R H2 (+9.834, -28.331)` & `17L H4 (-9.827, -28.361)`: `18.47 / 18.44 mm` clear of relocated power board, `18.92 / 18.89 mm` clear of cells, `23.07 mm` from `U_MUX_A`, nearest copper/via `≥ 2.511 mm` (R) / `≥ 2.918 mm` (L) (outside `r=2.50` keepout). | **CONFIRMED** (bosses restored) |
| Carbon F-11(b): blind hinge-pin holes | Confirmed in legacy `build_case_overlap.py` lines 551–553: outer bosses `[±8.9..±10.9]` stopped bore at `±10.85` (`0.05 mm` unprintable blind cap) while centre gap is only `1.0 mm`. | **CONFIRMED** (fixed: through-bored to `±11.20`) |
| Carbon F-11(c): `61.5 mm` Main cantilever | Re-measured on v6 Main (`max Y = 72.698` vs old `71.113`): **`64.198 mm`** from `H2/H3` (`63.430 mm` from `H1`), **`43.915 mm`** past south-most JINT pad (`Y = 28.783`), **`20.177 mm`** past Wing lap edge (`Y = 52.521`). | **RE-MEASURED** (`61.5 → 64.20 mm`; supported) |

---

## 3. Per-Item Dispositions (Brief Items 1–10)

### Item 1 — v6 Outline Construction of Record
- **Built geometry:** Exact reproduction of `render_north_battery_south_curve_v6.py` inside `build_case_overlap.py`: north flush `Y = -64.37` between `SPLICE = (±130.926, -64.370)`, ハ-splayed sides at `11.0000°` to `CORNER = (±146.605, +16.291)`, straight south shoulders from `CORNER` to `P5/P1 = (±43.369, +53.342)`, tangent-continuous Hermite blends to `J = (±24.493, +65.150)`, and central circular arc `R = 29.9 mm` about `(0, 48)` (`Y_max = +77.90`). Four sharp outer corners filleted at `R = 3.0 mm` (built span `292.33 × 142.25 mm`, area `30,595.07 mm²`; unfilleted raw v6 `293.21 × 142.27 mm`, `30,600.66 mm²`).
- **Housing audit:** All 42 keycaps (`16.5 × 16.5`) clear the inner wall by **`≥ 3.203 mm`** (`U_HC6_R`); all 42 switch bodies (`15 × 15`) clear by **`≥ 4.051 mm`**; Main clears `ENV_IN` by **`≥ 3.198 mm`**; Wing R/L clear `ENV_IN` by **`≥ 1.200 mm`** everywhere **except** the two thumb tips `(±37.51, 54.21)`.
- **Wing thumb-tip relief (dispositioned):** Wing R `(37.514, 54.212)` and Wing L `(-37.507, 54.182)` breach `ENV_IN` by `1.012 / 0.982 mm` (`2.75 / 2.61 mm²`, `8.27 / 8.30 mm` from nearest copper). To achieve **`0.0000 mm³` board × case interference** without modifying the fixed Wing boards or altering the PO-approved v6 outer outline, `build_case_overlap.py` cuts a local board-plane inner-wall relief pocket (`Z = 4.40..6.20`, `+0.30 mm` plan clearance). Full `2.00 mm` wall thickness is preserved below `4.40` and above `6.20`; residual outer skin over the `1.8 × ~5 mm` pocket is **`0.688 mm` (R) / `0.718 mm` (L)** (`0.84 / 0.87 mm` at `0.15 mm` clearance) — flagged as **PO Decision Point #3** below.

### Item 2 — North-Row Case Package (Answering Carbon F-07.2)
- **Retired obstructions:** Old centre-bay E/W walls (`|X| = 28.25..30.25`, which previously would have required `165.1 mm³/side` cell-cylinder notches or `259.1 mm³/side` full-channel cutouts), old centre-bay `209` fins (`Y = -62.02..-60.37` and `-8.37..-6.72`), old E/W fixing tongues, and old `north-shelf` E/W skirt fins (`124.1 mm³/side` inside `Y ≤ -46.30`) are all retired.
- **Shelf cutback & Carbon F-07.2 proof:** `north-shelf` roof underside is continuously raised to **`Z = 15.35 mm`** across **`X [-89.50, +89.50], Y [-64.37, -46.30]`** (fusing seamlessly into the `Z = 11.10..22.00` outer plateaus beyond `|X| = 89.25` and south of `Y = -46.30`). Verified on the built BREP solid: shelf material inside `X [-79.75, +79.75] × Y [-61.75, -47.25] × Z [14.65, 15.34]` = **`0.0000 mm³`**. Cell row top (**`Z = 14.65 mm`**) clears the shelf underside (**`Z = 15.35 mm`**) by **`+0.700 mm`** across all 3 cells; latch slider (`Z = 13.35..22.00` at `Y ≤ -61.45`) clears Cell 2 cylinder (`Z_top = 9.46 mm` at `Y = -61.45`) by **`+3.89 mm`** (`0.0000 mm³` overlap).

### Item 3 — Power-Board Seating (`e834bde68` Case Interface Spec) & Carbon F-07.3
- **Channel & retention:** Flat floor `FLOOR = -0.65` (`pwr-row` `Z = -0.65..+0.15`, `0.00 mm` bottom protrusion); West/East end stops at `X = [-89.50,-88.00]` and `[+88.00,+89.50]` (`Z = -0.65..3.00`, `+1.70 mm` below Wing underside `4.70`); south channel rail `Y = [-46.80,-45.30], Z = -0.65..3.00` over `X [-86.0, +79.5]` (leaving `X [+79.5, +88.0]` open for `J1` south harness exit); 3 symmetric pairs of discrete `0.50 mm` snap tongues on pad/via-free strips (`local Y [0, 0.50]` & `[14.90, 15.40]` at `X [-68,-60], [-10,-2], [+42,+50]`, `Z = +0.15..+0.95`, `+3.89 mm` clear of cell cylinders).
- **Fins 1–3 (`Keystone 209`):** `t = 1.65 mm`, `Z = -0.65..+10.50`, `Y = [-59.00, -50.00]` through Slots 1–3 at `asm X [-82.15,-80.50]`, `[-27.65,-26.00]`, `[+26.85,+28.50]` (`0.50 mm` clearance each side of every slot; `PwrRow × case = 0.0000 mm³`).
- **Keying apertures on Fins 2 & 3 (closing C8):** `0.80 mm` thick PETG shrouds flush against `209`'s `0.30 mm` west back leg (`asm X [-28.75,-27.95]` and `[+25.75,+26.55]`, `Z = +0.25..+11.50` — `0.10 mm` above PCB top, anchored to north wall & south rail), each bored with a closed **`Ø6.5 mm`** circular through-hole centered at **`asm Y = -54.50, Z = +7.35 mm`** (`0.90 mm` solid top arch `Z = 10.60..11.50`, `+3.85 mm` below shelf `15.35`). Verified: `ap2 = 0.0000 mm³`, `ap3 = 0.0000 mm³`.
- **East Fin 4 (`Keystone 228`, NO 4th PCB slot):** `asm X [+80.10, +81.75]` (`local [168.10, 169.75]`), `Y [-59.00, -50.00]`, `Z [+0.25, +10.50]` (`0.10 mm` clear above `pwr-row` top `0.15`). Supported at both ends by a north bridge arm into the north wall (`Y [-62.60,-59.00]`, clearing `F1` `X ≥ 82.00` by `+0.25 mm`) and a south offset tie stepping east around `TP1 (80.95, -48.50)` (`X [81.75, 82.85], Y [-50.00,-45.30], Z [0.25, 4.40]`, clearing `J1` `X ≥ 83.23` by `+0.38 mm` and Wing R `Z = 4.70` by `+0.30 mm`). Verified: `Fin 4 body = 140.0/140.0 mm³`, `under Z 0.22 = 0.0000 mm³`, `TP1 probe column = 0.0000 mm³`, `F1 body = 0.0000 mm³`.
- **Outer-end jumpers & `J1` harness:** West jumper (`local X [1.50,5.35], Y [7.50,11.70], Z [0.15,12.50]`), East jumper (`local X [170.13,173.20], Y [3.20,7.30], Z [0.15,12.50]`), and `J1` mated plug (`asm X [83.23,87.48], Y [-53.35,-47.60], Z [0.15,7.45]`) all verified **`0.0000 mm³`** against all 9 case parts. Harness exits `J1` southward along board `+Y` (`X [79.5, 88.0]`) into a moulded floor corridor (`Z = -0.65..1.80`, under Wing R, through east hinge-wall gap `X = +6.5`) to Main `JBATT (+23.20, +35.50)`: routed length **`136.0 mm`** (straight-line `104.74 mm`, `140–150 mm` stock GH–GH class).
- **Carbon F-07.3 disposition:** Plan overlap between `pwr-row` south edge (`Y = -46.80`) and Wing north edges measures **`0.188 mm` (`0.0909 mm²`)** on Wing R (`X 87.03..88.00`) and **`0.219 mm` (`0.1235 mm²`)** on Wing L (`X -88.00..-86.87`). Vertical Z separation is **`+4.550 mm`** (`PWR top 0.15` vs `Wing bottom 4.70`; nearest Wing B.Cu part `U_HC0` is `13.7 mm` south). Wing ledge is trimmed by `PWR_PLAN` (`~0.1 mm²` corner relief) and snap tongues stay inboard (`|X| ≤ 68 mm`). Verified 3D overlap `PwrRow × Wing R/L = 0.0000 mm³` — **RESOLVED & CLOSED**.

### Item 4 — Main Retention
- **Built geometry:** All three Main north bosses — `H1 (0.000, 9.268)`, `H2 (-13.500, 8.500)`, `H3 (+13.500, 8.500)` (`Z = FLOOR..6.00`, M2 pilot `r = 1.0`) — sit together inside the single-solid `centre-infill` (`X ∈ [-19.5, +19.5]`). Main's south half is retained per D-071 without new south holes via: (i) a `2.5 mm`-wide continuous perimeter seating ledge (`Z = FLOOR..6.00`) along Main's unlapped south arc/blends (`Y ≥ 53.0`), (ii) two underside support posts (`r = 3.0 mm`, `Z = FLOOR..6.00`) at `(0, 48.0)` and `(-5.0, 64.0)` directly under trackpad and `SW1` press loads (Main B.Cu has zero components outside `JINT_L/R`), (iii) the two `JINT` solder laps, and (iv) `shell-central`'s south retainer skirt (`Z = 7.50`, `0.30 mm` above Main top).
- **Board-side stop-and-report (`H2/H3` M2 screw shank):** Because `H2/H3` sit only `0.328 / 0.329 mm` inboard of Wing 17L/17R's inner edge (`Z = 4.70..5.90`), `build_case_overlap.py` relieves `H2/H3` bosses by `Wing + 0.25 mm` above `Z = 4.70` (stepped D-bosses: `Wing × centre-infill = 0.0000 mm³`). However, a descending M2 screw shank (`r = 1.00 mm`) at `(∓13.5, 8.5)` intrudes **`0.672 / 0.671 mm`** (`1.112 / 1.109 mm³`) into the fixed Wing 17L/17R PCB edge — flagged as **PO Decision Point #2**.

### Item 5 — SW1 Reservation at `asm (-5.0, 70.0)`
- Moved from superseded `(-15.5, 64.5)` to **`asm (-5.0, 70.0)`** (`wmain.kicad_pcb` `0f3d69f45`).
- Retired the old `Y = 69.70` / `Y = 69.00` flat south chops on `shell-central` and `trackpad-cover`: both now extend cleanly into the v6 `R 29.9` south arc (`ENV_IN` `R = 27.90`, `trackpad-cover` outer `R = 27.55 < 27.90`, full 360° shiplap rabbet!). Cover screw bosses updated to symmetric `(45°, 145°, 225°, 315°)` (`315°` clears `JBATT` by `+0.50`, `JPAD` by `+1.03`, `plate-right` by `+2.91`; `45°/145°` clear `SW1` `r=6` disc by `≥ 9.15 mm`).
- **Verified neutral reservation (no plunger/hole/notch):** `r = 3.0 mm` core (`Z = 9.50..10.30`) = **`22.6 / 22.6 mm³` (`100.0%` plain)**; `r = 6.0 mm` disc (`Z = 9.50..10.90`) = **`135.0 / 158.3 mm³` (`85.3%` plain)** (shortfall solely the pre-existing `10.30` rabbet annulus). Height budget over Main top `7.20` = **`2.30 mm`** (`FIELD_Z0 = 9.50`). LED discs `(-8/0/+8, 13.0)` = **`39.6 mm³` each (`100%` plain)**.

### Item 6 — Wing Bosses (`17R H2 / 17L H4`) — RESTORED
- Re-checked against completed Wings `0f3d69f45`: `17R H2 (+9.834, -28.331)` and `17L H4 (-9.827, -28.361)` (`Ø2.2 mm` NPTH, `Ø5.0 mm` keepout) now clear the relocated north-row power board by **`18.47 / 18.44 mm`**, the AA cells by **`18.92 / 18.89 mm`**, `U_MUX_A` by **`23.07 mm`**, and all F.Cu/B.Cu copper/vias by **`≥ 2.511 mm` (R) / `≥ 2.918 mm` (L)** (strictly outside `r = 2.50 mm` keepout).
- **Disposition:** **BOTH BOSSES ADDED** to `centre-infill` (`r = 2.50 mm` upper land `Z = 3.70..4.70` matching `Ø5.0` keepout, stepped from `r = 3.50 mm` base `Z = -0.65..3.70`, M2 pilot `r = 1.0`). All **4/4 mounting holes on both Wings** are now supported and fastened (`0` omitted Wing bosses; verified `67.6 mm³` boss material per side, `0.0000 mm³` interference).

### Item 7 — Retired Old-Bay & Superseded Features
Removed cleanly from `build_case_overlap.py`:
1. Old centre-bay power-board envelope (`X ±26.25, Y -62.37..-4.37`), old PB ledge cutouts, and Wing H2/H4 boss omissions.
2. Old centre-bay E/W walls (`|X| = 28.25..30.25, Y = -62.37..-2.37`), E/W fixing tongues (`ty = -50, -20`), and flank bay-south sills outside `|X| = 10.90`.
3. Old centre-bay `209` fins (`Y = -62.02..-60.37` and `-8.37..-6.72`) and `FIN_TRIM`.
4. Old `north-shelf` E/W skirt fins inside the battery row (`|X| = 28.25..30.25`).
5. Old right-wall USB pocket (`X = 136.85..145.68, Y = -51.78..-28.22` — physically outside the v6 ハ east wall `X = 135.66` at `Y = -40`) and old under-Wing-R EZmate corridor.
6. Old flat south chops on `shell-central` (`Y = 69.70`) and `trackpad-cover` (`Y = 69.00`) + apron hack.

### Item 8 — Fly Daughterboard Relocation Pricing (Carbon F-04 & 異議-02)

#### Stop-and-Report: Centre-Bay North Wall Is Hard-Blocked
- **Candidate A (centre-bay outer north wall, `X ≈ 0, Y = -64.37`):** **INFEASIBLE (hard 3D blocker).** A north-facing Fly V4.2 (`23.57 × 8.30 × 1.59 mm`, USB-C mouth `0.235 mm` proud, `0.30 mm` wall setback) occupies `Y = [-63.835, -55.535], Z = [1.55, 7.91]`. The fixed north battery row occupies `X = [-88.0, +88.0], Y = [-62.20, -46.80], Z = [-0.65, +14.65]` (`pwr-row` + AA Cell 2). Fly collides **`6.215 mm`** deep in Y and **`100%`** in Z with AA Cell 2. Above Cell 2 (`Z = 14.65..15.35`) only `0.70 mm` exists beneath the **hinged** `north-shelf` lid (`Z = 15.35..22.00`), which swings open `94.5°` for battery swaps and also carries the latch slider (`X = 2..22`).
- **Candidate B (internal vacated centre-bay north partition, `X ≈ 0, Y = -46.80`):** **INFEASIBLE (inaccessible port).** Places the USB-C mouth `17.57 mm` behind the outer north wall (`Y = -64.37`), completely walled off by AA Cell 2 (`Z 0.15..14.65`) and `pwr-row` — a USB-C plug cannot reach it (same failure mode as D-037).
- **Vacated Centre Bay (`異議-02` — power switch + trackpad adapter):** **FULLY FEASIBLE for internal components.** With batteries moved north, the vacated bay provides: (1) full-height north pocket `≥ 37 × 12.8 × 16.0 mm` (`Y = -46.8..-34.0`), (2) full-height central corridor `12.5..23.4 × 27.6 × 16.0 mm` (`Y = -30.0..-2.4`), and (3) under-Wing floor volume `38+ × 44.4 × 5.05 mm` (`Z = -0.65..4.40`, clear of `U_MUX_A` at `|X| = 22.8`). Power switch stays cleanly at `(0, -2.87)` (`J2 → switch = 102.4 mm` straight / `~110 mm` routed), and a future `~15 × 15 × 2 mm` 12↔6 trackpad FFC adapter fits with ample margin.

#### Priced Comparison of All 5 Fly DB Relocation Candidates
| Candidate | Fly Centre (asm) | v6 Footprint Growth | Interference / Clearances | Bundled **170 mm** Pico-EZmate Cable to `J4 (0, 20)` | Verdict |
|---|---|---:|---|---|---|
| **A. Centre-bay north outer wall** | `(0.0, -59.69)` | `0.00 mm` | **HARD BLOCKER:** `6.22 mm` into AA Cell 2 + `pwr-row` (`Z 0.15..14.65`); hinged lid above | `~92 mm` (moot — blocked) | **REJECTED (Stop-and-Report)** |
| **B. Vacated bay internal partition** | `(0.0, -42.65)` | `0.00 mm` | **HARD BLOCKER:** USB-C mouth `17.57 mm` behind outer wall, blocked by Cell 2 | `~70 mm` (moot — unreachable) | **REJECTED (Stop-and-Report)** |
| **C. North outer wall EAST of `pwr-row`** | `(+102.50, -59.69)` | **`0.00 mm`** | `0.000 mm³` interference; Wing R `+3.37 mm`, `pwr-row` `+2.72 mm`, shelf `+2.05 mm`; shares east end with `J1`/`J2` harnesses | 2D `138.4 mm`, 3D `~146 mm`, `+15% = 159.2 mm` **≤ 170 mm (FITS)** | **FEASIBLE (Alt 2 — mirror of D)** |
| **D. North outer wall WEST of `pwr-row` (Implemented)** | **`(-102.50, -59.69)`** | **`0.00 mm`** | **`0.000 mm³` interference**; Wing L **`+3.34 mm`**, `pwr-row` **`+2.72 mm`**, shelf **`+2.05 mm`** (`+1.30 mm` to thick overmold); zero east-end harness crowding (`TP2` only on west end); open from above when shelf swings `94.5°` | **2D `138.4 mm`, 3D `~146 mm`, `+15% = 159.2 mm ≤ 170.0 mm` (FITS w/ `+10.8 mm` margin)** | **RECOMMENDED & IMPLEMENTED IN CAD** |
| **E. East ハ-slanted side wall (`±11°`)** | `(~+140, -35)` | **`+9.0 mm` bump** (violates v6 outline) | Wing R inner wall rim is only `1.20 mm` vs `8.30 mm` Fly width | `~178 mm` > 170 mm (**requires 300 mm cable**) | **REJECTED** |

- **Implemented embodiment & PO confirmation:** Because Candidate D satisfies every invariant with **zero footprint growth**, **zero interference**, **bundled 170 mm cable compatibility**, and zero east-end harness congestion, it is built and verified in `tray-left` (`Fly × tray-left = 0.0000 mm³`, `EZmate corridor = 0.0000 mm³`, opening margins present on all 4 sides). Confirming **West (D) vs East (C)** port side is flagged as **PO Decision Point #4**.

### Item 9 — P3 Closure (Measured with Exact Numbers)
- **Prior P3 defect:** In the centre-bay geometry (`REPORT-case-decagon-followup.md`), Wing R and Wing L tips intersected the outer AA cells (`Z 4.70..5.90` inside cell `Z 0.15..14.65`) by `~90 mm³` (R) + `~91 mm³` (L) = **`~181 mm³`**, preventing cell seating.
- **v6 north-row measurement:**
  - `Cells plan` (`X [-79.75, +79.75], Y [-61.75, -47.25]`) vs `Wing R` / `Wing L` / `Main`: **plan overlap = `0.0000 mm²`**, min horizontal plan clearance = **`1.831 mm` (Wing R)** / **`1.801 mm` (Wing L)** / **`51.984 mm` (Main)** (at Wing Z `4.70..5.90`, cylinder reach shrinks by `0.157 mm` → clearance `≥ 1.96 mm`).
  - Exact 3D BREP check: `cells × Wing R/L/Main = 0.0000 mm³`, `cells × trays/infill = 0.0000 mm³`, `cells × shelf (closed & open 94.5°) = 0.0000 mm³`.
  - **Pure vertical removal path** with `north-shelf` open `94.5°`: lifts `+2, +4, +6, +8, +12, +16 mm` all measure **`0.0000 mm³`** against every case part AND every board (the old `0.8 mm` north slide workaround is no longer needed).
- **Verdict:** **P3 CLOSED.**

### Item 10 — Carbon F-11 Case Items
- **(a) 3-piece bottom unfastened — RESOLVED:** Moved bottom split seams to symmetric **`X = ±19.50 mm`** (`tray-left` `X ≤ -19.50`, `centre-infill` `[-19.50, +19.50]`, `tray-right` `X ≥ +19.50`). This makes `centre-infill` a **single connected solid** (`solids = 1`, eliminating the legacy 2-solid floating west hinge-boss island) housing all 3 Main bosses, both Wing tip bosses, all 4 hinge bosses, and the entire latch receiver. Added **6× M2 vertical lap-joint fasteners** (3 per seam at clear stations `Y = -40.0, -20.0, +58.0`): `centre-infill` extends `4.0 × 7.0 mm` threaded tabs (`Z = -1.50..+3.20`, M2 pilot `r = 0.85`) into matched `+0.15 mm`-clearance pockets in `tray-left`/`tray-right` above a `1.00 mm` continuous bottom lap flange (`Z = -2.65..-1.65`) with M2 countersunk through-holes (`r = 1.1` / head `r = 2.0`, flush with underside `ZB = -2.65`). Verified `0.0000 mm³` part×part and board interference.
- **(b) Blind hinge-pin holes — RESOLVED:** Opened both outer hinge-boss bores through to **`X = ±11.20 mm`** (was `±10.85`, leaving a `0.05 mm` blind cap). `X = ±11.20` sits in open air (`+9.8 mm` inboard of plates at `|X| ≥ 21.25`), allowing direct external insertion of standard `Ø2.0 mm` stainless hinge pins (`2 × 10.2 mm` or `1 × 21.8 mm`). Verified `E = 0.0000 mm³`, `W = 0.0000 mm³`.
- **(c) Main cantilever — RE-MEASURED & MITIGATED:** Re-measured on v6 Main (`max Y = 72.698`): **`64.198 mm`** from `H2/H3` (`Y = 8.50`), **`63.430 mm`** from `H1` (`Y = 9.268`), **`43.915 mm`** past south-most JINT pad (`Y = 28.783`), **`20.177 mm`** past Wing-Main lap edge (`Y = 52.521`, lap area `284.8 / 284.6 mm²`). Downward unsupported cantilever is reduced to **`0.0 mm` in compression** by the continuous `2.5 mm` south perimeter tray seating ledge (`Z = 6.00`) + two underside support posts (`(0, 48.0)` and `(-5.0, 64.0)` under trackpad/`SW1`); upward travel is bounded to `≤ 0.30 mm` by `shell-central`'s south retainer skirt (`Z = 7.50`) + the two JINT solder laps.
- **(d) Shell-central fixing — PO DECISION POINT (NOT DECIDED):** `shell-central` remains conform-trimmed without added fasteners in this build. Three measured options are priced below for PO selection:

| Option | Fixing Mechanism & Measured Sites (asm) | Clearances / Pocket Geometry | Pros & Cons |
|---|---|---|---|
| **Option 1A: 4× M2 board-free tray standoffs** | 2× north `(±6.5, +1.9)` + 2× mid-flank `(±36.1, +29.0)` bolted from underside (`ZB`) or top | North pocket `110.9 mm²` (`r_max = 2.25 mm` → `Ø4.0` boss); mid-flank pockets `51.3 mm²` each (`r_max = 2.50 mm` → `Ø4.5` boss); zero board contact | Positive 4-corner clamping independent of boards; requires 4× M2 screws + tight `0.25–0.50 mm` boss-to-board margin at north pocket |
| **Option 1B: 2× M2 north standoffs + south snap-lips** | 2× M2 at `(±6.5, +1.9)` + snap detents along the `3.20 mm`-wide south arc rim (`R = 24.7..27.9`) | North pocket `r_max = 2.25 mm`; south arc board-free band `218.2 mm²` (`r_max = 1.25 mm`, too narrow for M2, ideal for `1.2 mm` PETG snap clips) | Minimal fasteners (2× M2), clean south rim near `SW1`; snap-clip durability depends on PETG print orientation |
| **Option 2: Shared Main `H1/H2/H3` stacking screws (D-037 idiom)** | 3× M2×10 top-entry screws through `shell-central` + `2.30 mm` insulating POM spacers (`Z 7.20..9.50`) into Main `H1/H2/H3` bosses | Uses existing Main holes (subject to resolving PO Decision #2 on `H2/H3` Wing-edge clearance); zero new pockets needed | Clamps shell + Main together rigidly; 3 visible M2 countersunk heads on top north strip; south still needs clips |
| **Option 3: Captive under-plate shiplap flanges + snap detents** | `1.5 mm` lateral flanges on `shell-central` (`Z = 8.40..9.20`) tucked under `plate-left`/`plate-right` (`Z = 9.40`) + north/south detents | `+0.20 mm` under plates, `+1.20 mm` over Main top (`7.20`), clear of `U1`/`L1`/`J4`/`JPAD` | Zero fasteners, 100% clean top surface; servicing `shell-central` requires lifting switch plates |

---

## 4. Verification Gate Output & Part Summary

Full run of `verify_case_overlap.py` (`.bakeoff3-runtime/verify_final.log`, exit code `0`): **`59 PASS / 0 FAIL / 3 DISP`**.

### Built Part Summary (All 9 Parts `solids = 1`)
| Part | Solids | Volume (mm³) | X (mm) | Y (mm) | Z (mm) |
|---|---:|---:|---|---|---|
| `tray-left` | 1 | 42,160 | `-146.16 .. -19.50` | `-64.37 .. +70.64` | `-2.65 .. +15.15` |
| `tray-right` | 1 | 42,080 | `+19.50 .. +146.17` | `-64.37 .. +70.66` | `-2.65 .. +15.15` |
| `centre-infill` | 1 | 19,190 | `-23.50 .. +23.50` | `-64.37 .. +77.88` | `-2.65 .. +22.00` |
| `shell-central` | 1 | 6,580 | `-46.00 .. +46.00` | `-0.37 .. +75.88` | `+7.50 .. +19.10` |
| `north-shelf` | 1 | 76,290 | `-142.60 .. +142.61` | `-64.37 .. +2.13` | `+8.00 .. +22.00` |
| `plate-left` | 1 | 3,600 | `-141.09 .. -21.25` | `-45.45 .. +52.49` | `+9.40 .. +10.90` |
| `plate-right` | 1 | 3,600 | `+21.26 .. +141.09` | `-45.42 .. +52.52` | `+9.40 .. +10.90` |
| `latch-slider` | 1 | 250 | `+2.00 .. +22.00` | `-63.65 .. -57.25` | `+13.35 .. +22.00` |
| `trackpad-cover` | 1 | 1,010 | `-27.21 .. +27.21` | `+20.45 .. +75.55` | `+10.30 .. +12.70` |

### Gate Check Summary (`verify_case_overlap.py`)
| Category | Checks | Result | Key Measured Values |
|---|---:|---|---|
| Envelope & north flush | 4 | **4/4 PASS** | `max Z = 22.000`; span `292.33 × 142.25 == env` (`v6 raw 293.21 × 142.27`); `0` bad columns (trays & shelf) |
| Board rim & plate frames | 3 | **2 PASS / 1 DISP** | Plate min frame `1.999 mm` (`≥ 1.00`); non-thumb min rim `1.200 mm`; thumb tip `-1.009 mm` (relieved at `Z 4.4..6.2`, `DISP #1`) |
| Boards × case & Wing B.Cu | 3 | **3/3 PASS** | `Main / WingR / WingL / PwrRow × all 9 case parts = 0.0000 mm³`; `F-07.3 PwrRow × Wings (3D) = 0.0000 mm³`; `Wing B.Cu × seats = 0.0000 mm³` |
| Main top envelopes × shell | 7 | **5 PASS / 2 DISP** | `U1`, `L1(2.0)`, `J4 plug`, `JPAD`, `Main blanket 1.11` all **`0.0000 mm³`**; Board-side audits: `JBATT` (`DISP #2`), `H2/H3` M2 shank (`DISP #3`) |
| Part × part (all 36 pairs) | 1 | **1/1 PASS** | `0.0000 mm³` across all 36 pairs |
| Hinge sweep & Carbon F-11(a/b) | 9 | **9/9 PASS** | `15/30/45/60/75/90°` all `0.000 mm³`; `94.5°` stop-only; outer bores through `0.0000 mm³`; `centre-infill` `solids=1` + 6× M2 seam tabs (`min 85.5 mm³`) |
| Joint-band iron access (R & L) | 2 | **2/2 PASS** | `0.0000 mm³` in both access zones |
| Power-board Case Interface Spec | 8 | **8/8 PASS** | East Fin 4 `140.0/140.0` & `under=0.0000`; Shrouds 2/3 `76.4 mm³` & `Ø6.5` holes `0.0000`; W/E jumpers, `J1 (Z≤7.45)`, `TP1`, `F1`, `JBATT` corridor (`136.0 mm`) all `0.0000 mm³` |
| Wing tip bosses (`17R H2 / 17L H4`) | 1 | **1/1 PASS** | Restored (`67.6 mm³` each, 4/4 holes per Wing) |
| Fly DB NW pocket & 170 mm EZmate | 5 | **5/5 PASS** | Fly/shell/housing `0.0000 mm³`; `0` footprint growth; opening margins W/E/T/B `11.3/11.3/19.0/25.7 mm³`; EZmate `0.0000 mm³`, `138.4 mm` 2D, `+15% = 159.2 ≤ 170.0 mm` |
| North-row cells, F-07.2 & P3 closure | 12 | **12/12 PASS** | Shelf ceiling `≥ 15.35` (`0.0000 mm³` below `15.34`); cells × shelf/latch/trays/Wings/Main = `0.0000 mm³`; pure vertical lifts `+2..+16 mm` all **`0.0000 mm³`** |
| Reservations & trackpad module | 7 | **7/7 PASS** | `SW1 (-5,70)` core `100%` (`22.6/22.6`), disc `85.3%` (`135.0/158.3`); `DLED_L/DLED/DLED_R` `39.6 mm³` each; trackpad module × shell/cover `0.0000 mm³` |

---

## 5. PO Decision Points & Board-Side Stop-and-Report Register

1. **[BOARD-SIDE BLOCKER — Main `JBATT` vertical `BM02B-GHS-TBT` Z-collision (`DISP #2`)]:** On fixed `0f3d69f45` Main (`MT = 7.20`), `JBATT` at `(123.2, 105.5)` rot `90°` (`asm X [18.75, 23.00], Y [32.625, 38.375]`) reaches `Z = 11.40` (unmated) / `14.50 mm` (mated `GHR-02V-S` plug), colliding with `shell-central` (`21.43 mm³`), `trackpad-cover` (`17.40 mm³`), `plate-right` (`7.86 mm³`, `0.51 mm` from `U_HC6_R` cutout), and `U_HC6_R` keycap (`1.78 mm²` plan overlap). **Not edited here (boards fixed).** Recommended Main respin fix: swap to right-angle `SM02B-GHS-TB` (`2.95 mm` tall → `Z = 10.15 mm`) or 2-pin solder pads (`Z ≤ 9.0 mm`) and shift ~2–3 mm north-west off `plate-right` / `U_HC6_R`.
2. **[BOARD-SIDE BLOCKER — Main `H2/H3` M2 screw shank vs Wing 17L/17R edge (`DISP #3`)]:** `Main H2/H3` at `asm (∓13.5, 8.5)` lie `0.328 / 0.329 mm` inboard of Wing 17L/17R's inner edge (`Z = 4.70..5.90`). Case D-bosses clear Wings (`0.0000 mm³`), but a descending M2 screw shank (`r = 1.00 mm`) intrudes `0.672 / 0.671 mm` (`1.112 / 1.109 mm³`) into the Wing PCB edge. PO options: (a) shift `Main H2/H3` `~1.5 mm` inboard to `(∓11.5..12.0, 8.5)` on a Main respin, (b) add `1.0 mm` semicircular relief notches in Wing 17L/17R inner edges, or (c) retain `H2/H3` as seating/alignment pads without penetrating screws (`H1` + `JINT` laps + tray seating).
3. **[v6 Outline / Wing Thumb Tip (`DISP #1`)]:** Wing R/L thumb tips `(±37.51, 54.21)` leave `0.69 / 0.72 mm` outer wall skin in the `1.8 × ~5 mm` board-plane relief pocket (`Z 4.40..6.20`). PO options: (a) accept the local `0.7 mm` PETG board-plane relief pocket (v6 outline unchanged, zero board edit — currently built), (b) trim the `2.75 mm²` bare-FR4 Wing thumb corner on a future Wing respin (`8.27 mm` from copper), or (c) grow the v6 south blend locally by `+1.3 mm`.
4. **[Fly DB Port Side (Item 8)]:** Centre-bay north wall is hard-blocked by the north battery row. Confirm implemented **North-wall West (`cx = -102.50`)** vs mirror **North-wall East (`cx = +102.50`)** — both have zero footprint growth and fit the bundled `170 mm` Pico-EZmate cable (`159.2 mm` at `+15%`).
5. **[Carbon F-11(d) `shell-central` Fixing]:** Select among **Option 1A** (4× M2 board-free standoffs), **Option 1B** (2× M2 north standoffs + south snap-lips), **Option 2** (shared `H1/H2/H3` stacking screws), or **Option 3** (captive under-plate shiplap flanges + detents) in §3 Item 10(d).
6. **[Standing Open Project Gates (unchanged)]:** D-065 contact bench gate (`Keystone 209` back-leg contact through `0.80 mm` PETG `Ø6.5 mm` aperture + `49.20 mm` cell preload), PO caliper measurement of mated EZmate plug underside protrusion (audit row 15), SW1 case-side button form, and keycap profile (`判断1`).

---

## 6. Token / Usage & Session Telemetry

- **Model:** Gemini 4 Neon (High) via Antigravity CLI.
- **Tool-reported token/quota counter:** The Antigravity CLI runtime does **not** expose live token counts or quota consumption inside the agent session context (`.bakeoff3-runtime/result.json` is populated by the PMO's outer harness upon exit). Please read the authoritative token and quota figures from the outer harness telemetry (`result.json` / CLI exit summary).
- **Observable session execution metrics:**
  - Start timestamp: `2026-12-09 19:50:49 +09:00`
  - Final verified build + verify + render pipeline runtime: `8m 04s` (`build=0`, `verify=0`, `render=0`)
  - Commits created on `bakeoff3-case-neon`: 3 milestone commits (zero board files modified, not pushed).
