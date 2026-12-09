# Bake-off round 1 — Main schematic correction pass (Sonnet)

Branch `bakeoff1-main-sonnet`, base `c8bde0a6c` (layout-corrected Main). Not pushed.
Answers F-01, F-02, F-03, F-06, F-11 and the decisions record. All numbers below
were measured or computed in this pass; where a datasheet could not be fetched
that is said in place and again under "Residuals".

## 0. Summary

| Finding | Carbon's claim | My verdict | Change made |
|---|---|---|---|
| F-01 | PS/SYNC tied low → forced PWM; symbol pin mislabelled | **Confirmed** (datasheet p.3 and §8.4.5) | U2.1 → VIN_IN; symbol pin renamed `PS/SYNC` |
| F-02a | Q1 gate gets only 1.65 V vs V_GS(th) max 2.5 V | **Confirmed**; the gate is driven from a 3.3 V GPIO, so it never depends on the battery | Q1/RVG/RVPD deleted |
| F-02b | Off-state: battery leaks through RV1 into P0.02 (abs max 3.6 V) | **Confirmed** (voltage); current is limited to ≈ 0.6–1.2 µA by RV1 | always-on 1 MΩ/1 MΩ: node ≤ 2.4 V |
| F-02c | D2 reverse leakage lifts VBAT+ on USB-only | **Unsettled in size** (PMEG4020ER datasheet not fetchable); the mechanism is confirmed | firmware rule; no part change |
| F-03 | Cold-start floor ≈ 3.30–3.45 V > 3.15 V | **Confirmed**; my own range is 3.29–3.50 V (NiMH, 0.15 Ω PTC, 0.1–0.5 A) | **none** (thresholds/topology untouched); options quantified in §4 |
| F-06 | Placeholder footprint; JBATT collides with the real body | **Confirmed**; the colliding neighbours are not the ones Carbon named (the layout correction had already moved RFB) | real footprint; JBATT and RFB moved (§5) |
| F-11 | R_0603 for LEDs, centres −1.75 mm off axis | **Confirmed** | `LED_0603`, centres 92 / 100 / 108 |

Decisions: D-062 written (backfill), amendment notes on D-048 / D-059 / D-060, new D-072 (draft). D-064 not used.

## 1. F-01 — TPS63070 PS/SYNC (U2 pin 1)

- **Schematic as built:** U2 pin 1 had label `GND`; the custom symbol named pin 1 "GND".
- **Datasheet** (SLVSC58B, `ds/tps.txt` l.243 and §8.4.5, l.785–798): "Pull to low for forced PWM, pull high for PWM/PFM (power save) mode." "The power save mode is disabled when PS/SYNC is set low." Thresholds V_THR 0.8 V (0.77–0.83), VIH 1.1 V, input current ≤ 0.2 µA, abs max VIN/PS/SYNC/EN 20 V. Quiescent current in PFM 54 µA typ / 103 µA max (l.363), so PFM is the right light-load mode for the runtime model.
- **Claim "keeps draining the cells past 2.85 V":** the mechanism is confirmed, the size is not. EN (pin 14) is tied to VIN_IN, so nothing opens EN at 2.85 V; U2 runs until VIN falls to the UVLO of 1.85 V typ (1.7–1.95 V). The firmware cutoff only puts the MCU to sleep. The forced-PWM no-load current is not tabulated in the datasheet and I did not measure it, so I give no figure for it. With PFM the converter's own cost at no load is bounded by the 54–103 µA above.
- **Fix:** U2.1 → `VIN_IN` (stub at (76.2, 179.07)); pin name `GND` → `PS/SYNC` in both the embedded `lib_symbols` and `wmain.kicad_sym`. PCB: U2 pad 1 is on VIN_IN, routed up and over pad 15 at y = 95.0 (pad 1 and pad 15 are boxed in; one 0.1 mm GND link (88.275, 95.6)→(88.40, 96.0)→(88.42, 96.5)→(88.637, 96.952) was needed).
- **Not done (flagged):** the datasheet (l.800–804) recommends a 1 kΩ–1 MΩ series resistor between VIN and PS/SYNC, shareable with EN. The existing EN connection is direct to VIN_IN; I kept PS/SYNC consistent with it and added no part (VIN_IN ≤ 5.5 V here vs 20 V abs max). PO point P2.
- **Bench item:** in PFM the output ripple is larger than in PWM; check the Hall ADC readings (HALL_3V3 is a 3.3 V sensor supply).

## 2. F-02 — VBAT_SENSE

### 2.1 Claims checked against the actual netlist (base `c8bde0a6c`)

Net list (kicad-cli netlist): `VBAT_GATE_M` = RVG.1 + U1.27 (P0.17); `VBAT_GATE` = Q1.G + RVG.2 + RVPD.1; `VBAT_DRAIN` = Q1.D + RV2.2; `VBAT_SENSE` = RV1.2 + RV2.1 + CVS.1 + U1.40 (P0.02); Q1.S, RVPD.2, CVS.2 on GND.

1. **Gate drive.** The gate divider is RVG 100 k from the MCU GPIO P0.17 and RVPD 100 k to GND, so V_G = VDD/2 = **1.65 V** with P0.17 high (VDD 3.3 V). It does not depend on the battery at all. The 2N7002 datasheet used (Diodes 2N7002B, `ds/2n7002b.txt` l.139): V_GS(th) **1.0 V min / 2.5 V max** at 250 µA, no typical value. So a part at the top of the band never turns on (1.65 < 2.5); a part at the bottom turns on weakly. The 3.15 V / 2.85 V thresholds therefore depend on part lottery. **Confirmed.** (R_DS(on) is only given at V_GS 5 V and 10 V, 3.2–7.5 Ω.)
2. **Off-state leakage into P0.02.** With Q1 off (the normal state, P0.17 low) the node VBAT_SENSE is fed from VBAT+ through RV1 = 1 MΩ and has no path down except the clamp of the pin. Steady-state the pin clamps at about VDD + one diode drop, 3.9–4.0 V at VDD = 3.3 V, which is above the 3.6 V (VDD + 0.3 V) absolute maximum for any VBAT+ above ≈ 3.9 V (every fresh-cell state). The current is limited by RV1: (4.45 − 3.9)/1 MΩ ≈ 0.55 µA for 3 NiMH, (4.8 − 3.9)/1 MΩ ≈ 0.9 µA for alkaline (up to ≈ 1.2 µA if the clamp sits at 3.6 V). **Confirmed as a voltage-rating violation; the injected current is small** (I did not find an injection-current rating, the nRF52840 datasheet could not be fetched).
3. **D2 reverse leakage.** D2 has K = VIN_IN (pin 1), A = VBAT+ (pin 2), so with USB present VIN_IN ≈ VBUS − V_F(D1) ≈ 4.7 V and D2 is reverse biased. If the cells are *absent*, VBAT+ is only loaded by the sense divider; it rises until D2's reverse current equals the divider current. For the new 2 MΩ divider that is I_R(≈ 4.7 V, 25 °C) ≥ 2.3 µA to bring VBAT+ close to VIN_IN, i.e. VBAT_SENSE ≈ 2.3 V (reads as a full battery). **I could not settle this:** the PMEG4020ER datasheet pages came back as a bot-challenge page (`ds/PMEG4020ER.pdf` is HTML), so I have no I_R(V_R) figure. With the cells present the cells clamp VBAT+ and the leak only trickle-charges them (µA scale); the sense reads the cell voltage correctly.

### 2.2 Chosen design (adopts Carbon's candidate)

Always-on divider RV1 1 MΩ (VBAT+ → VBAT_SENSE) and RV2 1 MΩ (VBAT_SENSE → GND), CVS 10 nF unchanged; Q1, RVG, RVPD deleted (with their 8 wires and 8 labels); RV2's lower label `VBAT_DRAIN` → `GND`; U1 P0.17 gets a no-connect flag. I could not beat the candidate: a switched divider needs a GPIO plus a transistor with the very V_GS problem above, and the always-on cost is negligible (below).

Requirements (a)–(d):

| Req | Result |
|---|---|
| (a) detect 3.15 V / 2.85 V over the full range | Node = V/2: 1.425 V at 2.85 V, 1.575 V at 3.15 V, 2.225 V at 4.45 V, 2.40 V at 4.8 V. Thresholds are 150 mV apart at the node (≈ 170 LSB at 0.88 mV/LSB, 12-bit, assuming the SAADC gain 1/6 and internal 0.6 V reference — from memory, not checked against the nRF datasheet). Ratio error of two 1 % resistors ≤ ±1 % → ±32 mV at 3.15 V, ±29 mV at 2.85 V, small against the 300 mV spacing. |
| (b) P0.02 within abs max in every power combination | Cells only with VDD present: node ≤ 2.40 V < 3.6 V. USB only: VBAT+ ≤ ≈ 4.7 V → node ≤ 2.35 V < 3.6 V. Both: same. Neither: 0 V. **One residual:** cells present, VDD = 0 (U2 not running, e.g. cells below the 3.0 V start level or right after insertion): the node is up to 1.4–2.4 V against an abs max of 0.3 V. The injection is limited by RV1‖RV2 = 0.5 MΩ to ≈ (1.43−0.6)/0.5 MΩ ≈ 1.7 µA at 2.85 V. I cannot remove it without a part; it is disclosed rather than hidden (§7). |
| (c) quiescent current | I = V/(RV1+RV2) = V/2 MΩ: **1.43 µA at 2.85 V, 1.58 µA at 3.15 V, 2.2 µA at 4.45 V, 2.4 µA at 4.8 V** (+ the ≤ 10 nA leakage class of the pin). Runtime model 1,900 mAh / 12.2 days = 6.49 mA average, so the divider costs **0.034 %**. Old design off-state: ≈ 0.6–1.2 µA (the clamp current above), so the new always-on cost is of the same order. |
| (d) settling | τ = (RV1‖RV2)·CVS = 0.5 MΩ × 10 nF = **5 ms**. 1 %: 23 ms; 0.1 %: 35 ms; ½ LSB of 12 bit: 45 ms. Because the divider is always on there is **no enable-then-wait**; after a plug event wait ≥ 50 ms. SAADC source impedance is 0.5 MΩ, so use the long acquisition time (40 µs) and rely on CVS as the charge reservoir (recollection, to be bench-checked). |

**Firmware note (breaking):** P0.17 is now unused. With USB only and no cells the sense value is meaningless (see 2.1-3). Rule: treat the battery reading as valid only when VBUS is absent, or when the reading is below VBUS − (a margin); never raise a "full battery" decision while VBUS is present.

## 3. F-01/F-02 gate check

ERC: **0 violations** (kicad-cli, severity all). Netlist diff against base is exactly the intended change (U2.1 net, the three deleted parts and their nets, RV2.2 → GND, U1.27 unconnected). Nets: 45 → **42** (VBAT_GATE, VBAT_GATE_M, VBAT_DRAIN gone). The warning "schematic has annotation errors" appears on the base schematic too.

## 4. F-03 — cold-start voltage budget

Requirement: the converter starts at VIN_IN ≥ **3.00 V** (datasheet l.356: "for start-up; Vout < 3.0 V: 3.0 V min"; once started VIN ≥ 2.0 V suffices, falling UVLO 1.85 V, rising hysteresis 850 mV). Start-up input current is limited to typically 1 A while PG is low (datasheet l.969–971), and the real start-up current of this board is **unmeasured** — it dominates the result, so I tabulate 0.1 / 0.3 / 0.5 A.

Drop elements (design values from the brief and the schematic; where I had no datasheet I say so):

| Element | Value | Source |
|---|---|---|
| 3 × NiMH AA internal resistance | 3 × 30 mΩ = 0.09 Ω (alkaline fresh: 0.45–0.9 Ω) | typical figures from memory, unverified |
| PTC F1 (power board, not in this schematic) | 0.15–0.75 Ω | brief |
| GH harness + switch loop | 125 + 110 mm, out and back ≈ 0.47 m; AWG28 0.213 Ω/m → 0.10 Ω | gauge is an assumption |
| Contacts (cells, GH ×2) | ≈ 0.05 Ω | assumption |
| D2 (PMEG4020ER) V_F | 0.25 V (0.1 A) … 0.30 V (0.5 A) … 0.35 V (1 A) | brief; datasheet not fetched |

Resulting minimum cell-side voltage for a cold start (3.00 V + drops), NiMH:

| Start current | PTC 0.15 Ω: resistive | + D2 | **floor** | PTC 0.75 Ω: floor |
|---|---|---|---|---|
| 0.1 A | 0.039 V | 0.25 V | **3.29 V** | 3.35 V |
| 0.3 A | 0.117 V | 0.28 V | **3.40 V** | 3.58 V |
| 0.5 A | 0.195 V | 0.30 V | **3.50 V** | 3.80 V |

**Verdict:** the claim "floor above 3.15 V" is confirmed; my range 3.29–3.50 V brackets the brief's 3.30–3.45 V. It is **impossible with the diode-OR as built** to start at 3.15 V: D2 alone costs 0.25 V, so even zero resistive drop gives ≥ 3.25 V. I made no change (thresholds and the OR-ing topology are untouched).

Practical reading: a *cold* start happens only when U2 was off, i.e. at cell insertion or after a UVLO event, because EN follows VIN and a running converter holds on down to VIN 2.0 V; a USB unplug while running is not a cold start. So the floor mostly bites a keyboard with part-used cells that is reconnected (hot-swapped) below ≈ 3.3–3.5 V (not verified on hardware).

Quantified options for the PO (none applied):

1. **Keep D2, restate the cold-start requirement** as ≈ 3.5 V (3.3 V with low start current and a 0.15 Ω PTC). Cost: none; the 3.15 V warning then arrives *below* the restart level, so a keyboard shut off at the warning cannot be restarted until the cells are replaced.
2. **D2 → P-channel ideal-diode stage** (reverse-blocking, ≈ 25–50 mΩ). Floor = 3.00 V + I·(R_cell+R_PTC+R_wire+R_contacts+R_on): with PTC 0.15 Ω: 3.04 V (0.1 A), **3.13 V (0.3 A)**, 3.22 V (0.5 A) → consistent with 3.15 V up to ≈ 0.3 A; with PTC 0.75 Ω: 3.10 / 3.31 / 3.50 V — the PTC then dominates and must be a low-resistance part. Costs a part and a controller/gate network; changes the OR topology, so a PO decision.
3. **Lower the start current** (a series limiter or slower soft start): not available in this design without new parts.

An EN-divider UVLO would *raise* the start level; it is not a fix for F-03 (it could serve the F-01 drain concern; PO point P2).

## 5. F-06 — GH connector footprint

- **Installed:** `wmain.pretty/JST_GH_BM02B-GHS-TBT.kicad_mod` (copied from `power-board-row-redesign` e834bde68): origin at the signal-pad midpoint; at 0° pin 1 west, body north (y −4.45…−0.2, 5.75 wide); signal pads 0.6 × 1.7 at ±0.625; reinforcement tabs 1.0 × 2.8 at (±2.475, −3.35). I added a silk text `1+` below pad 1 (0.8 mm, absolute upright at the installed pose). `GH2.kicad_mod` removed. The JST datasheet itself could not be fetched here (`ds/egh*.pdf` are error pages); I rely on the dimensions recorded in the e834bde68 footprint (the brief's figures: tabs ±2.475/±3.35, 1.0 × 2.8; body 5.75 × 4.25).
- **Collision check (my measurement, real body + tabs against the corrected layout's pads):**

| Pose | Body overlaps | Tabs within 0.2 mm of |
|---|---|---|
| (124.0, 117.0) rot 0 (as in base) | RPD2.1/.2, RPD3.1/.2, U3.3/.4 | RPD2, RPD3, RPD1, CHIN, U3 |
| (124.0, 117.0) rot 180 | RFB.1, RFB.2 | RFB, CFA.2, RFA |
| **(124.3, 116.5) rot 180** (chosen) | RFB.2 (RFB itself is then moved) | RFB |

  So the collision is **real**, but Carbon's "RFB at (124.7, 119.5)" is from the pre-correction layout; at the corrected pose the real body hits RPD2/RPD3/U3 to the north. Rotating 180° puts the one-sided body south, where only RFB is in the way.
- **Forced moves (each reported):**
  1. JBATT (124.0, 117.0) rot 0 → **(124.3, 116.5) rot 180**: pin 1 (VBAT+) now at (124.925, 116.5), pin 2 (GND) at (123.675, 116.5); mapping pin 1 = VBAT_OUT side kept; the move is (+0.3, −0.5).
  2. RFB (126.6, 120.55) → **(126.6, 122.8)** (out of the real body's footprint area).
  3. Copper under or against the new tab lands re-routed (nets VBAT+, ADC_A, ADC_B, MUX_OUT_B, MUX_OUT_C, SYS_3V3, GND, LED_*, HALL_3V3, CONV_PG, PAD_SCL, VIN_IN; added/removed segment counts per net are in the commit): the ADC_A path to RFA.2 became a via-in-pad (pad is boxed in by the tab, the MUX_OUT_A via and the ADC_B trace); the SYS_3V3 In2 diagonal got a local detour west of that via (a 35 mm line, three new segments, same endpoints). No net or pad connectivity changed except the deliberate F-01/F-02 ones. **Via-in-pad on RFA.2** is a hand-assembly/reflow caution (solder wicking on a 0603 pad); flag for the assembler or use the offset alternative if the house rule forbids it.
- **Tab nets:** the two tab lands carry no net (as in the footprint); if the PO wants them on GND for mechanical grounding it is a one-line change.
- **Pin-1 / pin-2 reversal with commodity 2-pin GH cables.** A pre-crimped red/black cable can be crimped either way round and I could not confirm any key that prevents flipping a 2-pin GH housing (datasheet not fetchable). Electrical consequence of a reversed connector, worked from the netlist: cell + lands on GND, cell − on VBAT+. D2 is then reverse biased (≈ 9 V < 40 V), RV1/RV2 pull VBAT_SENSE negative through ≥ 0.5 MΩ (≈ 3 µA clamp current), and nothing else touches VBAT+, so the board is **not damaged and simply does not run from cells**. Cheap mitigations, in order: (1) the silk `1+` mark added at pad 1 and a fab-drawing note "pin 1 = red = VBAT+"; (2) specify a manufactured, labelled harness (pin 1 red) rather than loose commodity cables; (3) if the PO wants hard protection, a series P-FET/diode on the harness side — not needed for damage, only for the confusing no-power symptom.

## 6. F-11 (board part) — LEDs

`LED_0603.kicad_mod`: pads identical to R_0603 (±0.825, 0.8 × 0.95, F.Cu + F.Mask), pad 1 = anode, pad 2 = cathode; cathode marks: a silk bar at x = +1.5 (clear of the pad mask), a Fab band, a courtyard. DLED_L / DLED / DLED_R use it. The six LED parts moved **+1.75 mm in x**: LED centres **92 / 100 / 108** (symmetric about x = 100, y 83.0 unchanged), resistors 95.5 / 103.5 / 111.5. Their routing was re-done (LED_A, LED_A_L/R, LED_DRV, LED_DRV_L/R, VBAT_SENSE segments in that area; VBAT_SENSE gets a via at (101.75, 83.0) because the old via at (100.25, 82.1) fell under the moved DLED pad).

## 7. Gates (final installed board, fresh sessions)

| Gate | Result |
|---|---|
| Connectivity / DRC | 42/42 nets; shorting 0, crossing 0, unconnected 0 |
| DRC counts vs base `c8bde0a6c` (same flags) | clearance 501 vs 501 (it varies 499–501 with zone fill); hole_clearance 12 vs 12; hole_to_hole 2 vs 2; items_not_allowed 1 (JSWD, inherited) vs 1; copper_edge 30 vs 30; silk_over_copper 10 (base 14, 2 `silk_overlap` and the lib issue gone) |
| Reviewer clearance census (copper floor 0.20, hole floor 0.25; baseline = base board, no shift) | **0 new sub-floor copper pairs, 0 new hole pairs, 0 worsened**. A first run found 2 new pairs (the GND link vs the VIN_IN via, 0.192 mm); the via was moved 0.05 mm east and the census re-run to 0. |
| Containment (`checks/copper_containment.py`) | PASS (zero crossings/touchings) |
| JINT_L / JINT_R footprint blocks | byte-identical to base |
| `.kicad_pro` | hash `39523b6f02ef0b83…` unchanged (checked after every save; the final board was installed by file copy) |
| Outline | Edge.Cuts shapes identical to base |
| Symmetry of LEDs | centres 92 / 100 / 108 |
| Keep-outs (trackpad, antenna, MH21_L) | no new `items_not_allowed` (only the inherited JSWD one) |
| ERC | 0 violations |
| Schematic ↔ PCB | 56 refs on both sides, 270 pads compared, 60 mismatches = the **same 60** as the base (J2/J3 ↔ JINT pre-existing, D-069 "schematics still show the connectors"); no new mismatch (a stale `VBAT_GATE_M` net on U1.27 was caught by this gate and cleared) |

The census is the check that actually exercises "no new sub-floor pairs"; the DRC clearance count alone does not, because it moves by ±1 between zone fills.

## 8. Decisions record

- **D-062** written into `docs/decisions.md` (between D-061 and D-063), verbatim from the `issue-296-centre3` record (including its 14 → 9.5 mm amendment), with a backfill note and three added bullets: the later housing change (D-071), the later electrical clauses (D-072 draft) and a note on the record.
- **Superseded notes** appended after D-048, D-059 and D-060 (pack count ×4 → ×3 by D-062; housing later by D-071).
- **D-072** (draft) added at the end of the file for this pass. **D-064 was not used.**

## 9. Residuals and open points

1. **Datasheets not fetched:** PMEG4020ER (I_R and V_F), nRF52840 (P0.02 limits, SAADC), JST eGH. D2 leakage at 4.7 V and the SAADC figures are therefore unsettled; the F-03 D2 drops use the brief's 0.25–0.35 V.
2. **VDD = 0 injection** into P0.02 when cells are present but U2 is not running (§2.2 b): ≈ 1.7 µA at 2.85 V, rating exceeded formally. No fix without a part.
3. **Firmware:** P0.17 is unused; gate any battery decision on VBUS being absent (§2.2).
4. **Start-up current is unmeasured**; it sets the F-03 floor (3.29–3.50 V). A bench measurement closes F-03.
5. **Manufacturing package** (`manufacturing/` BOM, CPL, gerbers) is stale against this branch (it was already stale against the base: DLED at 96.0 in the CPL vs 98.25 on the board) and is **not regenerated**; Q1/RVG/RVPD rows and the JBATT/DLED footprint notes still appear in the BOM.
6. **Schematic stale versus PCB** by the 60 pre-existing J2/J3 ↔ JINT mismatches.
7. **Via-in-pad on RFA.2**; 0603 wicking risk (§5).
8. The two tab lands are unconnected by design.

## 10. PO decision points

- **P1:** F-03 — keep D2 and restate the cold-start requirement (≈ 3.5 V), **or** replace D2 by an ideal-diode stage (floor ≈ 3.13–3.22 V at 0.3–0.5 A with a 0.15 Ω PTC). Thresholds 3.15 V / 2.85 V unchanged until decided.
- **P2:** a shared 1 kΩ–1 MΩ series resistor on EN + PS/SYNC (datasheet recommendation) and/or an EN-divider UVLO to stop the drain near 2.85 V.
- **P3:** PFM ripple versus the Hall ADC readings (bench).
- **P4:** harness specification (keyed, pin 1 red) versus loose GH cables.

## 11. Token and usage figures (as my tool reports them)

Claude Code session transcript (Sonnet 5.5), summed over the 192 assistant API turns of this session: input 386 tokens, output 213,200 tokens, cache write 502,147 tokens, cache read 35,259,556 tokens. No plan-window usage readout is available to me in this non-interactive session; the PMO's before/after snapshots are the reference.
