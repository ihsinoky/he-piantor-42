# Main outline symmetrisation — outline-stage study

Study only: **no board file was modified.** All numbers are measured from
`wmain.kicad_pcb` on branch `main-redesign-d068` (tip `8f1db72e6`) and the
Issue #308 Wing board files (asm extraction of record). Frame: assembly
(asm = Main board − (100, 70)); mirror = negate X; +Y = south.

## 1. The asymmetry, measured

- Main outline: area **3,057.8 mm²**, bbox X −36.188..+36.166,
  Y +4.988..+71.113.
- Mirror symmetric-difference about X = 0: **352.4 mm² (11.5 % of the
  outline)**; max boundary deviation **4.08 mm** (Hausdorff). This
  reproduces the 2026-12-04 case audit (352.4 / 4.08) from the
  redesign-branch file.

Decomposition by connected component (components come in mirror pairs):

| Region | Area (mm²) | Share |
|---|---:|---:|
| NE/NW edge bands, incl. shoulder tails | 2 × 98.9 = 197.8 | 56 % |
| South edge | 2 × 56.8 = 113.6 | 32 % |
| North-bump blend | 2 × 11.8 = 23.6 | 7 % |
| SE/SW shoulder tips | 2 × 8.5 = 17.0 | 5 % |
| Sub-0.5 mm² fragments | ≈ 0.4 | — |

### What drives it

1. **The NE/NW edge-line offsets.** Fitted from the board file:
   o_e = **13.545**, o_w = **15.900** (§R3 record 13.544 / 15.900),
   Δ = **2.355 mm**. The connectors sit at u = 19.0, 3.0 mm inside their
   edge lines (§R3 rule) — symmetric *relative to their edges*:
   J3 asm (13.98, 16.64) rot +101°, J2 asm (−16.29, 16.19) rot −101°,
   and J2 = mirror(J3) + 2.355·NW exactly. The edges are asymmetric, so
   the connectors are too.
2. **The offsets are inherited, not load-bearing.** §R3 set each line as
   the banded offset (+0.15) of the *pre-#308* claim envelope. On the
   current board no claim reaches either line: largest in-band claim
   reach (wa3 claim rules) is JPAD 12.195 on the NE (1.20 mm slack) and
   COUT2 13.903 on the NW (1.85 mm slack). Nothing placed today forces
   o_w = 15.900.
3. **The south edge** is the +1.2-offset closing envelope over an
   asymmetric claim field — west anchors H2 / SW1 / TP5 (standoff
   1.15 / 1.16 / 0.82 mm), east anchors H3 / JBATT / JSWD / RPD1 / RPD3
   and the charger cluster (1.16 / 1.21 / 1.15 / 1.16 / 1.30 mm). No
   single tangent claim; it is envelope morphology, not a placement.
4. **The north bump is symmetric; its blend is not.** H1 is on-axis
   (asm (0, 9.268); claim disc r 3.1 + 1.2 → north point Y 4.988). The
   23.6 mm² blend asymmetry comes from the envelope transitions into
   the unequal edge lines and from the LED row's −1.75 mm west shift
   (DLED_L / DLED / DLED_R at X = −9.75 / −1.75 / +6.25).
5. **U1 does not drive the outline.** The ISP1807-LR at asm
   (−24.25, 54.85) (the D-068 adopted +0.65 mm east position) has its
   claim standing **1.775 mm clear** of the outline. Its east shift is
   outline-neutral; symmetrisation neither needs nor implies moving U1.
6. **Pre-existing, unrelated:** the LED row already touches the north
   outline — DLED_R pad 2 at distance 0.000 (its claim box 5.87 mm²
   outside), DLED_L pads at 0.027 / 0.237. The north edge has no slack;
   no option below moves it.

## 2. Options

Constructions (study-level, wa3's own geometry rules): **A** — NE edge
line raised to o = 15.900, J3 rides with it (+2.355 mm along NE, to
(16.29, 16.19), the exact mirror of J2). **B** — NW edge line cut to
o = 13.545, J2 rides with it (+2.355 mm along −NW, to (−13.98, 16.64),
the exact mirror of J3). **C** — connectors and edge lines kept; the
free outline outside the edge bands is replaced by its mirror-union.
**A+C / B+C** — the combinations. Spans are pad-row-centroid to
pad-row-centroid from the current files (record basis: 20.866 / 18.518;
file basis: 20.862 / 18.516 — Δ ≤ 0.004).

| Measure | Current | A | B | C | A+C | B+C |
|---|---:|---:|---:|---:|---:|---:|
| Residual symdiff (mm²) | 352.4 | 201.7 | 201.7 | 150.8 | **0.0** | **0.1** |
| Max deviation (mm) | 4.08 | 4.08 | 4.08 | 2.21 | 0 | 0.001 |
| Outline area (mm²) | 3,057.8 | 3,133.2 | 2,982.4 | 3,158.6 | 3,234.0 | 3,083.3 |
| Clearance R / L (mm) | 8.14 / 7.44 | 8.14 / 7.44 | 8.14 / 7.44 | 7.44 / 7.44 | 7.44 / 7.44 | 7.44 / 7.44 |
| Channel R / L (mm) | 13.80 / 11.45 | 11.45 / 11.45 | 13.80 / 13.80 | 13.80 / 11.45 | 11.45 / 11.45 | 13.80 / 13.80 |
| FFC span R / L (mm) | 20.86 / 18.52 | 18.52 / 18.52 | 20.86 / 20.86 | 20.86 / 18.52 | 18.52 / 18.52 | 20.86 / 20.86 |
| Slack vs 25 mm FFC (mm) | 4.14 / 6.48 | 6.48 / 6.48 | 4.14 / 4.14 | 4.14 / 6.48 | 6.48 / 6.48 | 4.14 / 4.14 |
| North edge Y | 4.988 | 4.988 | 4.988 | 4.988 | 4.988 | 4.988 |
| Case envelope 317.62 × 146.07 | — | Δ0 | Δ0 | Δ0 | Δ0 | Δ0 |
| Settled item moved | — | **J3** | **J2** | none | J3 | J2 |

Notes on the table:

- A standard 25 mm straight FFC serves both sides in **every** option
  (worst slack 4.14 mm = the slack the current R side already flies
  with under §R3).
- Clearances are bound by the SE/SW shoulder pairs — R (31.6, 46.8) ↔
  Wing (39.7, 45.8), L (−32.5, 47.9) ↔ Wing (−39.8, 46.4) — which A/B
  do not move. C makes R the mirror of L: 7.442 on both sides, i.e.
  0.011 mm above the 7.431 class. Channel = Main edge-line segment
  (u ∈ [14, 46]) to the Wing outline; the 10.226 class is held in
  every option.
- Case envelope: the board-union width is 311.06 in all options; the
  case record 317.62 × 146.07 is bound by the Wings/walls (X) and by
  the bay north wall (−64.37) and antenna tab (+81.70) (Y). Main stays
  within |X| ≤ 36.19 in every option, so the case envelope — width,
  depth, and the battery-bay interface (Main south edge unchanged,
  max Y 71.113 everywhere) — does not change.
- The north edge (H1 bump) is identical in all options; lowering it
  remains blocked by the H1 reservation, as measured in the redesign
  pass, and is orthogonal to symmetry.

### What each option disturbs

**A (J3 moves).** The J3 fan/braid: **734 track segments / 11 nets /
13 vias within 5 mm** of the pad row (1,110 segments within 8 mm) —
the D-067/D-068 closure area (MUX_EN1 fan, J3 GND drops). Moving J3
reopens the densest, hardest-won routing on the board. Benign items:
J3 body claim grazes RLED_R's claim by 0.4 mm² of allowance box
(pad-to-pad clearance after the move 3.56 mm); all claims stay
contained; the board grows +75.4 mm²; the R channel narrows to 11.45.

**B (J2 moves).** J2's own fan is light: **40 track segments / 9 nets /
13 vias within 5 mm** (104 within 8 mm). The removed strip (75.4 mm²
between the old and new NW lines) contains foreign routing that must
be re-routed inside the kept board: **151 track segments** — PAD_SCL
114 (a diagonal run at u ≈ 38–41 climbing s 13.6 → 15.9 toward the
edge), SYS_3V3 14, MUX_A1 6, USB_DM 5, MUX_A0 4, MUX_A2 4, MUX_EN0 2,
LED_DRV 2 — plus **8 vias** and one GND zone-fill corner; **37 more
segments** (PAD_SCL 24, GND 5, MUX_A1 3, SYS_3V3 3, MUX_EN0 2) sit
within 0.50 mm of the new line and must nudge to keep the edge rule.
No foreign pads are in the strip (only J2's own MP pads, which move
with it); the nearest foreign pad, COUT2 pad 2, is 1.51 mm clear of
the new line (rule 0.50); only COUT2's allowance box pokes 0.34 mm²
past it. One check item: J2's body claim overlaps DLED_L's claim box
by 6.84 mm² (pad-to-pad after the move 1.25 mm) — a body-level
clearance confirmation, or a ~1 mm DLED_L shift, at redesign time.
The board shrinks −75.4 mm²; both channels widen to 13.80.

**C (nothing moves).** Outline-only change (+100.8 mm² by union). No
placement or copper is disturbed; every claim contained today stays
contained, and the LED claims' pre-existing excess shrinks (DLED_R
5.87 → 0.73, RLED_R 7.06 → 3.94 mm²). The cost is the R clearance
margin: 8.14 → 7.44, onto the class boundary (see table note). The
shrink (intersection) variant of C is **not viable** — the LED row
already touches the north outline (item 6 above), so shrinking the
free outline would clip placed parts. C leaves the edge bands — the
largest single cause — untouched.

## 3. Recommendation

- **No single option reaches a symmetric outline.** A and B each leave
  201.7 mm² (the south edge, bump blend and shoulder tails — envelope
  morphology that only C addresses); C leaves 150.8 mm² (the edge
  bands). Full symmetry requires one of A/B **plus** C.
- **A is dominated by B.** Same band fix, same span/channel
  equalisation — but A reopens the J3 braid (734 segments in the
  5 mm disc, the D-068 closure area) where B's connector-side rework
  is 40 segments; A narrows both channels to 11.45 where B widens
  both to 13.80; A grows the board where B shrinks it. A's only
  advantage is FFC slack (6.48 vs 4.14 mm), and 4.14 mm is the slack
  the adopted §R3 geometry already uses on the R side — proven
  adequate for the same 25 mm catalogue FFC.
- **Recommend B+C** for a fully symmetric outline (residual 0.1 mm²,
  join-level residue), or **B alone as a staged first step**: it
  removes the designed-in connector asymmetry and equalises spans,
  channels and the clearance-driving geometry, and C can follow later
  without disturbing B's work. **C alone is not recommended** — it
  spends the R clearance margin down to the class boundary while
  leaving the largest cause (the edge bands) in place.
- **Minimum settled-item change:** A → J3 moves 2.355 mm along its
  edge normal; B → J2 moves 2.355 mm along its edge normal; C → none.
  H1, U1, J_WING, both Wing boards and the north edge are untouched
  by every option.

## 4. Method and caveats

- Option outlines are geometric constructions in wa3's own rules
  (edge-quad union for A; half-plane cut over u ∈ [14, 46] for B;
  mirror-union outside the edge bands for C). A real redesign must
  re-blend the band joins and re-verify with the board census; the
  residuals quoted for A+C/B+C are join-level, not routing-level.
- Claims use the §R3 (wa3) body-claim rules (pads bbox + class
  allowance; H = r 3.1 disc) for comparability with the record;
  pad-level checks use true pad sizes from the board file.
- Wing geometry is the current record (Issue #308 files; the Wing
  pair is mirror-exact, symdiff 0.000). The separately running Wing
  natural-outline pass will change Wing geometry — if it lands first,
  clearances and channels here must be re-measured against it.
- Figures: `fig_current.png`, `fig_A.png`, `fig_B.png`, `fig_C.png`,
  `fig_BC.png` (assembly top view, north up; Main zoom with the
  option's mirror and residual symmetric difference). Numbers:
  `numbers.json`.
