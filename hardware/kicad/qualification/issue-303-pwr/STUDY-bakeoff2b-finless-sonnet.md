# Bake-off round 2b — fin-less (butt-contact) battery row (worker: sonnet)

Study only. `pwr-row.kicad_pcb`, the schematic and all case files are untouched.
No draft footprint was written. Branch `bakeoff2-contact-sonnet`.
Web/stock figures dated 2026-12-07. Baseline for the verdict: my round-2 study
`STUDY-bakeoff2-contact-sonnet.md` (R2).

## 0. Summary

1. **Adopt, provisionally, for eneloop-class cells only.** The fin-less string
   works on paper with one coil spring at the west end and one fixed button at the
   east end. It keeps the 176.0 mm board, removes the R2 pitch problem (R2 D1:
   178.4 mm) and the 209 working-range gate (R2 G1), and cuts the contact BOM from
   6 parts to 2.
2. **It does not give a cell-length range.** With the end terminals set for
   eneloop (50.1–50.4 mm) a three-cell string shorter than 148.8 mm (e.g. 49.5 mm
   cells) opens at the spring end. Setting it up for the whole IEC range (49.2–50.5)
   uses 4.8 mm of a 6.4 mm coil stroke and leaves no margin for a hand swap (§1).
3. **Shock is worse by 3× per newton of spring force, but not different in kind.**
   One spring holds all 81 g of cells instead of 27 g per cell, so the opening
   threshold is about 1–3 g axial (§3). R2's finned design also opens in any real
   drop (its threshold is about 4–11 g if its leaf gives 1–3 N; Keystone publishes
   no force). The product therefore needs electrical ride-through either way. I treat that as
   not discriminating, and I give the bench check that tests it (§7, B2).
4. **Reverse-insertion keying is not available** without a part between the cells
   (§4). R2 had none either (its C8 is open), so this is not a regression,
   but a finned design can still be given one later and this one cannot.
5. **One new hazard of this arrangement:** a 3-cell string with no pockets cannot
   have a middle cell dropped in unless the end cell is pushed back by
   about 3–4 mm (§3.4). It is the normal AA-holder action, but it is a new user step.
6. The things I could not verify from primary sources: spring rate (Keystone
   publishes none; my number is computed from geometry), the pip-to-flat joint
   resistance after fretting, and cell mass/pip height. Gates in §7.

## 1. Axial tolerance stack

### 1.1 Facts used (re-derived from the board file, not R2 prose)

- `pwr-row.kicad_pcb`: board 0..176 × 0..15.4 (Edge.Cuts), cell axis y 7.7. The
  cell centres in R2 text (33.5 / 88.0 / 142.5) sit on pitch 54.5 and the nub-tip /
  flat datum is centre ±25.25, i.e. 8.25 … 167.75 for the end cells.
- Cell length L (flat to pip tip, brief): IEC 49.2–50.5, eneloop 50.1–50.4.
  Joint behaviour: a butt joint adds nothing; the string length is the sum of cell
  lengths, because pip tip of cell n touches the flat of cell n+1.

| String length L_s = 3 × L | Min | Nominal | Max | Spread |
|---|---|---|---|---|
| IEC (49.2 / 49.85 / 50.5) | 147.60 | 149.55 | 151.50 | **3.90** |
| eneloop (50.1 / 50.25 / 50.4) | 150.30 | 150.75 | 151.20 | **0.90** |

### 1.2 End-terminal parts (Keystone catalog M60 sheet "Spring & Button Contacts",
`datasheet.octopart.com/5201-Keystone-datasheet-10924727.pdf`, rendered and read)

| Part | What the drawing shows |
|---|---|
| **5201** (−) negative spring with tab, "AA·CR2·A" | plate 11.2 w × 12.0 h × 0.51 t; coil OD 6.4 (.250); spring side-view length **10.5 (.414)**; coil centre 7.0 (.275) above the plate bottom; tab 3.0 long, hole Ø1.5 |
| **5223** (+) positive button with tab | same plate; button Ø6.0, relief **1.4 (.057)**; centre 7.0 above plate bottom; tab 3.0 |

Correction to R2 §1.2/§1.5, which read ".250 [6.4]" as a spring depth: on this sheet
.250 is the coil outer diameter; the free length of the coil is the 10.5 mm
dimension. The rest of this study uses 10.5. (R2's reading of the 209 is separate and
is not re-opened here.)

**No datasheet gives a force or a spring rate.** Keystone's sheet says only
"spring contacts adjust to variations in battery lengths"; two further searches (coil
contact datasheets with force; Farnell/Keystone 290 sheet) returned none. So the force
numbers below are mine and are marked "calc":

- Coil geometry from the drawing: OD 6.4, about 6 active turns, wire Ø0.5–0.6 (read
  from the .020 plate thickness class; not stated).
- k = G·d⁴ / (8·D³·N), G = 79 GPa, D = OD − d, N = 6:
  d = 0.5 → **0.50 N/mm**, d = 0.6 → **1.09 N/mm**. I carry **0.5–1.1 N/mm**.
- Solid height ≈ (N + 1.5)·d = 3.8–4.5 mm → travel to solid 6.0–6.7 (use 6.4);
  working stroke limited to 75 % → **4.8 mm**.

### 1.3 Does one sprung end + one fixed end suffice?

Define G = button crest to coil-root plane. Compression c = 10.5 + L_s − G.
Tolerance on G: ±0.2 (case + solder position, my assumption) → ±0.3 on c with RSS
of the cell terms.

| Option | G (mm) | IEC min c | IEC max c | eneloop min c | eneloop max c |
|---|---|---|---|---|---|
| **E (eneloop)** — recommended | 158.30 | 0.1 | 3.7 | 2.5 | 3.4 |
| I (IEC range) | 157.20 | 0.9 | 4.8 | 3.6 | 4.5 |

(E at IEC min: 10.5 + 147.60 − 158.30 = −0.20, i.e. 0 ± 0.3: **open** for the
shortest IEC set. Any set with L_s < 148.8 mm gives c < 0, e.g. three 49.5 mm cells.)

Contact force at the extremes (calc, k = 0.5 / 1.1 N/mm):

| Option, case | c (mm) | F (N), k = 0.5 | F (N), k = 1.1 |
|---|---|---|---|
| E, eneloop min | 2.5 − 0.3 = 2.2 | 1.1 | 2.4 |
| E, eneloop max | 3.4 + 0.3 = 3.7 | 1.9 | 4.1 |
| I, IEC min | 0.9 − 0.3 = 0.6 | 0.3 | 0.7 |
| I, IEC max | 4.8 + 0.3 = 5.1 | **over the 4.8 working limit** | — |

Hand swap adds about 1.0 mm (§3.4): option E peaks at 4.7 (limit 4.8, solid at 6.4).
Option I peaks at 6.1 — essentially solid.

**Answer: one sprung end (coil, west) + one fixed end (button, east) suffices for
eneloop** (needs 0.9 + 0.6 tolerance + preload; uses 2.2–4.7 of 4.8 mm). **For
the full IEC range it does not suffice with margin** (3.9 + 1.2 tolerance +
preload 0.6 + swap 1.0 = 6.7 > 6.4 solid). Putting a coil at both ends
would give ≈ 2 × 4.8 = 9.6 mm of stroke, but the + end then needs a coil pressing on a
Ø5.5 pip, which the coil ID (≈ 5.3) does not centre; I did not pursue it. If IEC
cells must be accepted, that is a reason to keep fins, not to change the spring.

I checked the extremes twice (end-of-range table above): the first pass used the
4.8 limit at the IEC max and looked fine (c = 4.8); including ±0.3 on G pushes it
past the limit (5.1). That is why option I is not recommended.

## 2. The butt joints

Four interfaces carry the current: coil ↔ cell 1 flat, pip 1 ↔ flat 2, pip 2 ↔
flat 3, pip 3 ↔ button. Every one is nickel against nickel (the cell can and pip
are nickel-plated steel; both Keystone parts are "Nickel Plate").

### 2.1 Resistance estimate

Constriction only (Holm, single circular spot, identical metals):
R = ρ / (2a), a = √(F / (π·H)); ρ(Ni) = 6.99e-8 Ω·m; H = 2–4 GPa for plated nickel
(my assumption; a thin layer on steel is not well characterised).

| F (N) | a (µm) | R_constriction (mΩ) |
|---|---|---|
| 0.5 | 6.3–8.9 | 3.9–5.5 |
| 1.5 | 10.9–15.5 | 2.3–3.2 |
| 2.5 | 14.1–19.9 | 1.8–2.5 |
| 5.0 | 19.9–28.2 | 1.2–1.8 |

Holm's law is textbook theory (a web search returned secondary sources that
describe it; I did not find a Ni-on-Ni measurement). It is a **floor**: it ignores the
oxide film. Real nickel pairs at 1–3 N sit well above it. I carry **6–50 mΩ per
joint**, the upper end being R2's 50 mΩ figure for the 209/5223 interfaces. I
found no measured value for pip-to-flat. Gate B1.

### 2.2 Oxidation, fretting, repeated swaps

- Nickel forms a thin, hard, poorly conducting oxide. A joint with no sliding wipe
  does not break it; the first contact after a swap has a short slide
  (pip across the flat while lowering), then none.
- Fretting (micro-motion of a few µm from case flexing, vibration, thermal
  cycling) is the known failure of un-noble contacts held at low force: oxide debris
  accumulates and resistance climbs, sometimes intermittently. A Southampton paper
  found in search ties minimum contact resistance to force and discusses fretting
  of connector contacts; it is not specific to Ni/steel.
- Here a joint sees fretting every time the string is loaded differently, which is
  every shock and every cell swap. A finned joint sees the same relative motion
  between one cell and its own contacts only.
- What keeps the joint "gas-tight enough": **force** (option E gives 1.1–4.1 N,
  so ≥ 1.1 N on every joint and the same force on all four, because they are in
  series), and the swap wipe. I have no source for a minimum force for Ni–Ni; my
  recollection of AA flashlights and 2–4 cell toys is 2–5 N springs. That is above
  option E's minimum (1.1 N at k = 0.5) and is an argument for lowering G by 0.5–1.0
  mm if bench B1 shows drift (stroke headroom allows it: option E max 3.7 → 4.2).
- Features: none available. Gold or tin plating cannot be added to the cells' pips.
  The only lever is spring force.

### 2.3 String drop (design current 1.0 A, same basis as R2)

R2 used 1.0 A at 3.0 V (peak load 1.6–2.5 W ÷ (3.0 V × 0.85) = 0.63–1.0 A), budget
0.30–0.45 V total, not counting cells' own ≈ 3×(20–30) mΩ and F1. Same here.

| Element | Low (mΩ) | High (mΩ) | Basis |
|---|---|---|---|
| Coil wire (5201) | 77 | 142 | calc: wire length π·D·(N+1.5) ≈ 137–139 mm, ρ(steel) 1.6–2.0e-7 Ω·m, d 0.5–0.6; turns do not short at c < 4 |
| coil end ↔ cell − flat | 5 | 40 | §2.1 |
| 5201 plate + tab solder + trace | 5 | 8 | |
| butt joint 1 | 6 | 50 | §2.1 |
| butt joint 2 | 6 | 50 | §2.1 |
| pip 3 ↔ 5223 button | 10 | 40 | |
| 5223 plate + tab + trace | 5 | 8 | |
| **chain** | **≈ 115** | **≈ 338** | |

At 1.0 A: **0.115–0.338 V = 26–113 % of the 0.30–0.45 V budget**. R2-A: 125–315 mΩ.
The two are equivalent within the error of my estimates; **the coil's own wire
resistance (77–142 mΩ) is the largest single item and it is a calculation from a
geometry I read off a drawing**, not a datasheet value. If this turns out near the high
figure the high-end chain (338 mΩ) exceeds the 0.30 V budget at 1.0 A (not at
0.63 A: 0.21 V). Gate B1 measures it.

## 3. Retention and shock

### 3.1 What holds each cell now

| Direction | Constraint | Dimension (from board file / brief) |
|---|---|---|
| Down (−Z) | board top | Z 0.15 |
| Up (+Z) | case shelf underside | Z 15.35; cell top 0.15 + Ø: Ø14.5 → 14.65 (margin **0.70**), Ø13.9 → 14.05 (margin **1.30**) |
| Lateral (±Y) | case walls at board edges (assumed: the bay is as wide as the 15.4 board; I did not read the case file) | free play **0.90 (Ø14.5) – 1.50 (Ø13.9)** total, ±0.45–0.75 |
| Axial | spring (west) and button (east) only | string free to slide c = 2.2–3.7 mm (option E) before the spring is solid |

No cell has an axial stop of its own. This is the whole difference from the finned
row, where each cell sits between its fin and button and has its own spring.

### 3.2 Drop / desk shock

Cell mass: eneloop BK-3MCD ≈ 27 g (my recollection of the datasheet value; not
re-read). String 81 g.

- Opening threshold. When the case is accelerated along the string axis, the string
  stays coupled only as long as the spring force can accelerate it:
  a_open = F / (3 m). F = 1.1–2.4 N (option E, min preload) → **a_open = 13–30 m/s² =
  1.3–3.0 g**. Finned design with the same force per leaf on one 27 g cell:
  F/m = 41–89 m/s² = 4.2–9.1 g (3× higher). Keystone gives no 209 force, so the finned
  figure is only a ratio.
- Which joint opens: accelerating the case toward the east, the cells lag west and the
  button leaves pip 3 immediately; accelerating toward the west, the cells are
  thrown into the button and the coil tip leaves flat 1 after the string has moved
  by the preload c_min (2.2 mm).
- Magnitude: a desk-height drop of a plastic enclosure gives hundreds of g for 1–5 ms
  (generic figure, not measured for this product). Relative displacement during such
  a pulse is of order ½·a·t² = 1–10 mm, i.e. larger than the 2.2 mm preload, so the
  spring end opens too. **Both designs open under a real drop**; this one opens
  about 3× earlier. Interior joints open only if the string stretches apart, which it
  cannot (it can only compress), so they stay closed under the spring force, and
  open when the whole string rebounds.
- Can a cell climb out or the string shift permanently: no. The shelf limits any lift to 0.70–1.30 mm, which is less than the pip height
  (0.8–1.0, estimate), and the string cannot move further than the spring stroke. Lateral play lets the string zig-zag by up to
  ±0.75 mm; pip Ø5.5 against a flat that is ≈ 13 mm across keeps the joint made.
- What the design does about it: nothing in the string itself. The mitigation is
  electrical ride-through on PACK_POS_RAW (not sized here; for scale, 0.7 A for 5 ms
  at 0.5 V droop needs ≈ 7 mF, which is large) or accepting resets after a hard drop.
  The finned design needs the same ride-through at a 3× higher threshold, which is
  not a different class of solution.

### 3.3 Terminal-plate backing (a feature I had to add)

The coil/button reaction is 4.1–4.7 N at the plate, acting 7.0 mm above the tab
joint (button/coil centre 7.0 above plate bottom). Moment 29–33 N·mm on a tab
0.51 × ≈ 3.2 mm (width not legible on the drawing): bending stress
M / (w·t²/6) = 29–33 / 0.139 ≈ **210–240 MPa**, which is at the yield of nickel-plated
steel. Without a case backstop the plate bends. So each plate needs a rib on
its back face: **1.0 thick × ≥ 8.7 wide × reaching Z ≥ 7.2 above the board** (see §5).
In the finned design the fin plays this role.

### 3.4 Hand swap

A middle cell B is removed by lifting it; no axial move is needed (pip sliding on
the neighbour's flat). Once B is out, the spring pushes cell A east by c
(2.2–3.7 mm), so the gap is L_B − c. To lower B in, A has to be pushed back by c
plus about 1.0 mm for the tilt (pip height; I did not find the IEC pip
protrusion, 0.8–1.0 is my estimate) = **3.2–4.7 mm**, force 1.7–5.2 N at the
spring rates above. B tilted pip-end first wedges A back (one-handed, as in any AA
holder), but there are no pockets that hold A and C in place while B is out.
Not a showstopper; it is a new step the finned design does not have.

## 4. Reverse-insertion keying

**Lost.** A reversed cell presents the pip where a flat was expected. Every
interface still conducts: pip-on-pip (both +) or flat-on-flat (both −) between
neighbours, flat on coil, pip on coil (pip Ø5.5 vs coil ID ≈ 5.3, sits on the end
turn), flat on the button boss. The string length is unchanged (sum of lengths).
Keying needs a feature in the axial position of an end face, and with a floating
string that position varies by ±1.5–2.0 mm and is not fixed in the case. A reversed
cell gives 1.2 V net and, under load, reversal current through that cell; this is
the same hazard R2 listed (R2 D2). R2's finned design also had no working key,
but a fin-and-pocket key could have been added later; here it cannot.

## 5. Exact deltas

All local coordinates (x from board west edge, y from south edge). Datum: east button
crest x_E = **167.10** (keeps the existing + face plane at 168.50 = crest + 1.40).

**Option E, G = 158.30.**

### 5.1 Terminals and their PCB connections

| | West: Keystone 5201 | East: Keystone 5223 |
|---|---|---|
| Coil root / plate front face x | 167.10 − 158.30 = **8.80** | **168.50** |
| Plate x-extent (0.51 t) | 8.29 … 8.80 | 168.50 … 169.01 |
| Plate y-extent (11.2 wide, centred 7.7) | 2.10 … 13.30 | 2.10 … 13.30 |
| Tab slot (new Edge.Cuts cut-out, 0.81 × 3.2, tab width unverified) | x 8.14 … 8.95, y 6.10 … 9.30 | x 168.35 … 169.16, y 6.10 … 9.30 |
| Top solder land around the slot | PACK_NEG, x 8.0 … 9.1, y 5.8 … 9.6 | PACK_POS_RAW, x 168.2 … 169.3, y 5.8 … 9.6 |
| Nearest cell end (never nearer) | flat at 8.80 + 10.5 − c(≤ 3.7) = **≥ 15.6** | pip tip at **167.10** |
| Solder point vs cell | 15.6 − 9.1 = 6.5 mm clear | 168.35 − 167.10 = **1.25 mm clear**, east of the pip |
| Z | plate 0.15 … 12.15; coil centre 7.15 vs cell axis 7.10 (Ø13.9) – 7.40 (Ø14.5): 0.25 off | same |

Tab protrudes 3.0 − 0.8 = 2.2 mm below the board; trim to ≈ 1.0 (R2 did the same;
case floor not checked).

### 5.2 Board changes

1. **Outline: unchanged 176.0 × 15.4.** The string occupies x 8.8 + 10.5 − c …
   167.10; the east zone beyond 169.3 keeps its 6.7 mm. No length is bought.
2. Delete the three CELL_AA_CONTACT_PAIR(_JE) footprints' pads (all land copper that was
   under or at cell ends): pad 1 lands x [c + 22.30, c + 26.10] and pad 2 lands
   [c − 25.25, c − 22.30] at c = 33.5 / 88.0 / 142.5. Nothing is then under a cell
   except mask-covered pour (R2 §1.5 problem gone: no lift).
3. Delete the three fin slots [5.35, 8.00] / [59.85, 62.50] / [114.35, 117.00]
   × y [3.2, 12.2]; add the two tab slots above.
4. Interior nets BRIDGE_N / BRIDGE_S disappear (no inter-cell copper): the
   topology becomes PACK_NEG → 5201 → 3 cells → 5223 → PACK_POS_RAW → F1; the
   existing `topology_check` walk (J1.2 → BT1 → BT2 → BT3 → F1 …) has to be
   rewritten, not just re-run.
5. **F1 moves east +1.8** (169.0 → 170.8; pad 1 at 169.85, edge 169.3, clear of the
   plate back face 169.01 by 0.29). F1 pad 2 east edge 172.3 vs J2 pad edge
   173.6: 1.3. Re-route PACK_POS_RAW and PACK_POS_FUSED (not laid out; DRC not run).
   TP1 (166.5, 13.0) stays; it is 0.6 west of the boss crest plane and out of the
   plate (plate front face 168.5).
6. West: TP2 (2.9, 3.4) and the PACK_NEG via (4.2, 14.3) unchanged. Plate back face
   8.29 vs via 4.2: no conflict.

### 5.3 Case features

| Removed | Added |
|---|---|
| 3 fins, 1.52–1.78 t, cell-side faces at the −26.00 planes | west backstop rib behind the 5201: x 7.30 … 8.29 (1.0), y 2.1 … 13.3, Z up to ≥ 7.2 |
| 3 × Keystone 209 clip seats | east backstop rib behind the 5223: x 169.01 … 170.01, y **4.6** … 13.3 (stays clear of F1, y ≤ 4.0), Z up to ≥ 7.2 |
| 3 fin notches / tongue relief (case-side, not read) | lateral walls: bay inner width 15.4 − (to be set ≥ Ø14.5 + 0.4) |

Case dimensions are derived from the board file only; the case CAD was not read,
so these are requirements for the case author, not checked fits.

## 6. Availability scan (Octopart seller feeds, 2026-12-07)

| Part | Distributor | Stock | Qty-1 / nearest price (USD) |
|---|---|---|---|
| **5201** (−, tab) | RS | 1,155 | 0.33 @1 |
| | TME | 4,770 | 0.284 @10 (MOQ 10) |
| | Heilind | 2,061 | 0.1615 @100 |
| | Future | 17,885 | 0.13 @750 (MOQ 150) |
| **5223** (+, tab) | Heilind | 1,875 | 0.0969 @1 |
| | RS | 640 | 0.34 @1 |
| | TME | 3,450 | 0.143 @10 (MOQ 10) |
| | Sager | 137 | 0.0713 @5,000 |

Corrects R2's 5223 line: Future's offer is 12,340 pcs with MOQ 200 / 0.0864 @1,000,
not 0.0969 @1; the 0.0969 @1 is Heilind's.

Lifecycle (Octopart attribute): 5201 "Production (updated 2 months ago)";
5223 "Production (updated 2 years ago)". No end-of-life notice seen. Coil-only
variant without tab, 5222 (Newark 1,090 @ 0.209 @1, TME 5,042 @ 0.965 @1) is an
alternative if the tab slot is unwanted, but then the plate must be soldered
edge-on; not studied.

Cost: 5201 + 5223 ≈ **$0.43 (RS qty-1 $0.67)** against R2-A's ≈ $0.9. Fewer hand joints:
4 (two tabs, two plates' tabs) against R2-A's 12.

## 7. Verdict

**Adopt the fin-less configuration** (option E, eneloop only) in place of R2's
recommendation (Candidate A: 5223 plates + 209 on fins + gap-pad jumpers, pitch 55.1,
board 178.4), by the owner's order:

- **Cost:** BOM $0.43 vs ≈ $0.9; hand joints 4 vs 12; no 178.4 mm board (R2 D1),
  no jumper wires; case loses three fins and three clip seats.
- **Low backtracking:** this is *worse* in two ways: eneloop-only cell length
  (any three cells under 148.8 mm total open it), and rework risk on the case backstop
  ribs. It is *better* in that R2's two unverified gates (209 working range, 5223
  boss form) are replaced by gates on parts that are cheaper to test (below).
- **Future options:** worse for keying and for IEC range (both are only recoverable by
  putting fins back); neutral for pitch.
- **Speed:** better (no pitch change, board length unchanged, west end already
  has the plate position near the old fin).

Deciding numbers: stack spread 0.9 mm (eneloop) vs 3.9 (IEC) against a 4.8 mm
working stroke; chain 115–338 mΩ vs R2-A's 125–315 mΩ at 1.0 A (equal within
error); shock threshold 1.3–3.0 g vs 4.2–9.1 g (both far below a real drop, so
ride-through is needed either way); parts $0.43 vs $0.9.

**What would reverse this:** the coil wire resistance coming out at the high end
(338 mΩ chain at 1.0 A, 0.34 V against a 0.30 V budget) or butt-joint resistance
drifting after fretting. Cheapest bench checks, in one afternoon with parts
under $2 (2 × 5201, 2 × 5223, 3 eneloop cells, a 4-wire milliohm meter or a DMM with a
known 1 A load):

- **B1 (resistance, force):** lay 3 cells between a 5201 and a 5223 on a flat
  board at G = 158.3 and at 157.3; measure end-to-end drop at 1.0 A, then again
  after 50 swaps and after 30 min on a vibrating surface (a phone vibration motor
  taped to the board is enough); record the spring force with a kitchen scale at
  c = 2.2 and 3.7. **Settles:** spring rate (§1.2), coil resistance (§2.3), joint
  drift (§2.2). Pass: ≤ 300 mΩ chain, drift < 20 mΩ.
- **B2 (shock):** same rig, scope on the string voltage under a 0.5 A load,
  tap/drop from 0.3 m onto a desk. **Settles:** whether the interruption exceeds
  the electronics' ride-through (§3.2).
- B3: caliper of the 5201/5223 tab width and boss centre height (R2 G3), needed
  for the slot width in §5.1.

If B1 fails, return to R2-A (finned) and carry the corrections in §1.2 and §6.

## 8. Usage self-report

My CLI exposes no token or usage figures in this session, so I cannot report them.
Work done: read brief, R2 study, board file, REPORT-correction, design note
(grep); fetched Octopart pages for 5201/5222/5223 and the Keystone sheet
(rendered as image); two web searches; computed tables with Python. Scratch downloads are
in `.bakeoff2b-runtime/sonnet-dl/` (untracked). The PMO's external snapshots are authoritative.
