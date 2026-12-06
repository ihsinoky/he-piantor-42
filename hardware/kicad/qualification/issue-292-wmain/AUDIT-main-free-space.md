# AUDIT — Main (decagon) free space, measurement only

**Scope.** Measurement only — no design proposal, no board change.
Board: `wmain.kicad_pcb` as installed by D-070, sha256
`e7e9865bfb4c50bf859203a969a69c6b5163b9276d17fffdbae5d4ce9f48bf41`,
branch `interface-overlap-solder` tip `8e5cabf65`. Board area
**3,740.12 mm²**, span x 62.500–137.500 × y 74.734–141.113
(75.000 × 66.379 mm), symmetry axis x = 100. Board coordinates
throughout; smaller y = north. Figure: `audit-main-free-space.png`.

**Method.** Two metrics, both computed exactly (shapely) from the
as-saved board; largest rectangles on a 0.1 mm raster.

- **Metric A — all-layer copper-free** (the audit definition):
  outline eroded by the 0.50 mm edge rule, minus every copper shape
  on every layer (tracks, vias, pads, zone fills as saved), every
  footprint courtyard, every drill (hole clearance 0.25 mm) and
  every rule area, each item inflated by the 0.20 mm copper
  clearance.
- **Metric B — top-side placement view**: same construction
  restricted to F.Cu copper, F courtyards/pads, vias, drills and
  F-side rule areas — i.e. where a new top-side footprint could
  physically sit (pours on other layers re-fill; B.Cu is the joint
  face and carries no components by design, D-069).

Caveat: footprints without a defined courtyard (JPAD, SW1, the
LEDs, U1, most passives) are measured by their pad union inflated
0.6 mm (proxy, marked †). Areas are placement space, not
routability: a pocket that fits a land may still have no legal
escape routes.

## 1. Free-area map

| Metric | Free total | Share of board |
|---|---|---|
| A (all-layer copper-free) | **560.59 mm²** | 15.0 % |
| B (top-side placement) | **1,220.83 mm²** | 32.6 % |

Regions (disjoint partition: JINT band strips first — board ∩
x<76 / x>124, y 92–140 — then the centre column x 76–124 up to
y 132, then the south field y>132; the decagon's slants leave no
remainder, so separate east/west fields are empty by construction):

| Region | Area | Free A | Largest rect A | Free B | Largest rect B |
|---|---|---|---|---|---|
| West JINT band | 380.73 | 133.20 | 3.1 × 10.6 @ x 64.0–67.1, y 118.1–128.7 | 209.62 | 5.3 × 13.8 @ x 64.0–69.3, y 118.1–131.9 |
| East JINT band | 380.73 | 140.74 | 3.4 × 6.0 @ x 132.6–136.0, y 118.1–124.1 | 259.90 | 4.0 × 13.8 @ x 132.0–136.0, y 118.1–131.9 |
| Centre / trackpad | 2,518.89 | 219.28 | 12.2 × 5.5 @ x 104.5–116.7, y 75.2–80.7 | 563.14 | 13.8 × 5.5 @ x 83.3–97.1, y 75.2–80.7 |
| South field | 459.78 | 67.38 | 9.4 × 2.7 @ x 90.3–99.7, y 137.9–140.6 | 188.16 | 28.3 × 2.5 @ x 76.9–105.2, y 138.0–140.5 |

Largest connected free parts (Metric B): a 681.03 mm² network
wrapping the south and both bands (its largest single rectangle is
only the 42.1 × 2.3 mm south-edge strip @ y 138.03–140.33,
x 63.1–105.2); a 230.12 mm² north part (largest rectangle the
13.8 × 5.5 mm north strip above); a 93.09 mm² part east of the
trackpad disc (largest rectangle **5.8 × 5.8 mm** @ x 119.9–125.7,
y 110.2–116.0). Under Metric A the free area fragments into thin
channels: the three biggest parts (194.58 / 167.53 / 150.68 mm²)
have largest rectangles of only 3.1 × 10.6, 12.2 × 5.5 and
3.4 × 6.0 mm. **Nowhere on the board is there a free rectangle
deeper than 5.5 mm in both dimensions except the 5.8 × 5.8 mm
east-rim pocket and the two north-strip rectangles.**

## 2. Centre / trackpad zone

The trackpad bay on Main is the rule area `TRACKPAD_KEEP_OUT`:
disc centre **(100, 118)**, r 20 (Ø40, D-053; shell centre (0, 48)),
area **1,254.34 mm²** — one third of the board. It forbids
footprints; copper beneath is permitted and present (in Metric A
there is no free area inside r 20 at all; the nearest free point
to the centre is at 19.97 mm, i.e. the rim itself). **Zero
footprints and zero pads sit inside the disc** (verified on the
as-saved board; matches the Issue #292 record).

What rings the disc (centre distance from (100, 118)):

| Item | Position | Centre dist. | What it is |
|---|---|---|---|
| JPAD | (111.35, 96.8) | 24.05 | the implemented trackpad land, NE rim |
| TP2 | (102.5, 96.5) | 21.63 | test point |
| RPG | (104.5, 96.8) | 21.67 | pad-enable gate resistor |
| Q1 | (108, 96) | 23.41 | load switch (PAD_EN) |
| U2 | (89, 97) | 23.71 | NW rim circuitry |
| L1 | (95.5, 94.5) | 23.93 | inductor, N rim |

North of the rim, in the same column: J4 (USB, real courtyard
7.6 × 5.82) at (100, 90), the three LED lands at y 83 (§3), and
H1 at (100, 79.268) inside its hole reservation. The rim is fully
occupied: every point of the r 20 circle has circuitry within
≈1.6–4 mm outside it.

**JPAD as implemented** (measured): 6 pads 0.30 × 1.80 mm at
0.50 mm pitch (PAD_3V3, GND, PAD_SCL, PAD_SDA, PAD_DR, GND) plus
2 MP pads 1.0 × 1.2; total land field **5.40 wide × 3.10 deep**
(x 108.65–114.05, y 95.90–99.00), I2C signals only.

**What the connection would need (from the records).** D-053
adopts the Cirque TM040040-2024-302 (SPI factory configuration;
converts to I2C by removing the module's R1). The Issue #290
study's hand-forward (open item 3) requires a **12-pin FFC
connector site on Main's top side** plus a DR line to a
wake-capable GPIO; the module-side connector is 12-pin 0.5 mm FFC
(Molex 78127-1128 class; of the 12 pins only power, GND, SCL,
SDA, DR are used). The implemented JPAD is a 6-pin land — the
12 ↔ 6 conversion is recorded as **undecided** (build-guide
draft-0 §4.3 F-2 / §5.3; requirements-gaps 2026-11-24). No
Main-side 12-pin connector part or footprint is selected anywhere
in the records, so the fit test uses the only recorded yardstick:
a 12-pin land field in JPAD's own measured style = JPAD's field
widened by 6 pins × 0.50 mm → **≈ 8.4 wide × 3.1 deep**.

**Fit test — does that fit anywhere today? NO.**
- East-rim pocket (the only free pocket touching the rim):
  5.8 × 5.8 mm — the 8.4 mm side fits in neither orientation.
- NE rim beside JPAD: fragmented, largest rectangle 1.8 × 3.4 mm.
- South-edge strip 42.1 × 2.3 mm: depth 2.3 < 3.1.
- Two pockets fit *dimensionally* but are positionally
  disqualified: the north strip 13.8 × 5.5 mm (y 75.2–80.7) sits
  17.3 mm north of the disc's top edge, behind the J4/LED row —
  not a bay-rim site; the west band pocket 5.3 × 13.8 mm lies
  inside the Main↔Wing solder-lap band, i.e. under the Wing in
  the assembly.

## 3. Other space consumers

| Consumer | Recorded / measured need | State on the current board |
|---|---|---|
| Trackpad 12-pin FFC site | ≈ 8.4 × 3.1 mm land field (records yardstick, §2) | **No fitting pocket** (§2) |
| SW1 land (current form) | measured: 2 pads 1.2 × 1.8 @ (84.5, 132.9) / (84.5, 136.1); field ≈ 3.0 × 5.6 † | Placed, south-west field. The open SW1 decision is the case-side form; the side-wall variant would need a south-edge land — the south strip is 2.3 mm deep (Metric B) < the land's 5.0 mm pad span: **does not fit today** |
| Centre LEDs DLED_L / DLED / DLED_R | measured per land: pads 0.8 × 0.95, field ≈ 3.66 × 2.14 †; row x 88.42–108.08 @ y 83.0 | Placed (3 lands, north strip) |
| JPAD (implemented 6-pin land) | 5.40 × 3.10 measured (§2) | Placed, NE rim |
| JSWD (TC2050, D-061) | real courtyard 10.78 × 5.45 @ (110.5, 135.99) | Placed, south field |
| `TRACKPAD_KEEP_OUT` | Ø40 disc, 1,254.34 mm² | Reserved (D-053) |
| `ANTENNA_KEEP_OUT` | 9.6 × 9.0 = 86.40 mm² @ x 70.3–79.9, y 128.9–137.9 | Reserved (module antenna, SW of U1) |
| `HOLE_RESERVATION` × 3 | ≈ 5 × 5 each (19.54 mm²) @ H1 (100, 79.27), H2 (68.11, 134.4), H3 (131.89, 134.4) | Reserved (Wing MH_21 pass-through) |
| `MH21_L_CLEARANCE` | 3.2 × 3.2 @ x 70.71–73.91, y 113.32–116.52 | Reserved |
| `MODULE_FIELD_FINE` | 11.6 × 9.85 = 114.26 mm² around U1 | Design-rule area (D-057 fine-pitch exception), not a keepout |

## 4. Growth headroom — every direction is at a floor or fixed

| Direction | Blocker (measured from the current design records) |
|---|---|
| North edge (y 74.734) | Case north inner wall: the case north edge is one flush line across the full width with the north shelf / hinge behind it; board→wall rim floor is 1.200 mm (case follow-up report, 42/42 suite). Growth = case redesign, not board slack. |
| South edge (y 141.113) | Battery bay / shelf lid directly south in the case; Main's south rim measured 1.197 mm (south-margin pass), 1.200 mm construction floor after the decagon follow-up. At the floor. |
| West band line | The line *is* the joint: JINT_L pads flush on it, coincidence to Wing L pads 0.000002 mm (D-070). Moving it moves Wing L, which is seated in the case at rim ≥ 1.200 mm. Fixed. |
| East band line | Same joint constraint, and the one available case move is already spent: V1 moved the east wall 143.55 → 145.86 (assembly span 291.72 mm; Wing R east-tip rim 1.390 mm). Fixed without another case growth. |
| NW / NE shoulders | In plan they face the case's trackpad island disc; the Wing inner tips pass under the island rim (Wing ∩ disc slivers 27.89 / 27.92 mm², 3.60 mm Z gap — case reports). Growing the shoulders collides with island / Wing tips in plan. |

**Bottom line.** The board carries 560.59 mm² of all-layer
copper-free area (1,220.83 mm² top-side placement area), but it
is fragmented into channels and strips: the largest usable
rectangles are 13.8 × 5.5 mm (north strip), 5.8 × 5.8 mm (east
rim of the trackpad disc) and 42.1 × 2.3 mm (south edge). The
one recorded unplaced consumer — the trackpad's 12-pin FFC
site, ≈ 8.4 × 3.1 mm at the only recorded yardstick — fits in
no pocket at or near the bay, and the outline cannot grow in
any direction without moving the joint, a Wing, or the case.
