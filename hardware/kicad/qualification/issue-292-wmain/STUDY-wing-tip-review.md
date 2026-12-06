# STUDY — Wing-tip review: does the tip need its area, and what would trimming buy?

**Status.** Study only — no board or case geometry was changed.
**Question (PO, 2026-12-06).** 「wingの先端はそこまで領域が必要
なのか？見直してくれ。また、mainの部品・回路が収まる見込みなら
無理に変更する必要はない」 — review the Wing tips' area need; if
Main's parts/circuits already look housed under the current
relocation plan, do not force changes.
**Boards of record.** Wing R
`hardware/kicad/qualification/issue-299-wwing/17R/wwing-17r.kicad_pcb`
(sha256 `a0d3e7e4…`) and Wing L `…/17L/wwing-17l.kicad_pcb`
(`bc3df4e8…`), byte-identical across the interfacedesign and
caseredo worktrees; Main `wmain.kicad_pcb` (D-070 decagon,
`e7e9865b…`). Branch `interface-overlap-solder` tip `6f13854da`;
case `case-redesign-overlap` tip `baa56b42f` (adopted v6 package).
**Figure.** `study-wing-tip-review.png` (this directory).
Assembly coordinates (asm) throughout; board = asm + (100, 70)
for Main, and the Wing transforms of the case study (R: θ=−11°,
t=(−39.217, −71.566); L: θ=+11°, t=(−157.101, −109.758)).

**Method.** Geometric audit of the as-saved boards. The two Wings
were audited **per side, not assumed mirrored**: outlines and
placements mirror within ≤ 0.03 mm, but the routing does not
(R: 1,365 segments / 405 vias; L: 767 / 191) — and the difference
decides the answer on L (§2). Trim lines were optimised in the
corner frame of each Wing's north-west corner (intercepts p along
the west edge, q along the north edge, straight cut), with a
side-correct feasibility test: a candidate line fails if any pad,
track or via is cut by it or comes within the 0.50 mm edge rule,
with the φ5 hole keepout held intact or sacrificed per scenario.
The H2/H3 pair search of the impact study (§5.1 there) was re-run
on the grown Main outline with an independently rebuilt free-space
model (§5).

## 1. What "the tip" is

The tip is the Wing end that laps Main's north edge: bounded by
the NW corner — asm (6.143, −31.077) on R, mirrored on L — the
west edge south to the JINT band guard (station 42.03 along the
edge from the corner; JINT pad 14's north end), and the north
edge east to the first key column. The wider window
{x ≤ 40, y < 4.734} measures 1,199.23 mm² (R) / 1,200.31 mm² (L),
but that is mostly key field; the tip strip proper is the band
west of the test-point staircase whose centres sit 5.199 mm from
the west edge line. Wing areas: R 9,030.259 / L 9,030.256 mm².

## 2. Tip inventory — the inner end is not bare

| Item | In / behind the tip strip |
|---|---|
| Fixing hole | **H2** (R) asm (9.834, −28.331); **H4** (L) asm (−9.826, −28.361); φ2.2 NPTH. Each carries a **φ5.0 keepout disc** defined in the Wing file. Disc slack: **0.599 mm** to the west edge, **0.900 mm** to the north edge (centre at corner-frame (u, v) = (3.099, 3.400)) |
| Test points | A staircase of 10 TPs runs north–south behind the strip, centres 5.199 mm from the edge line: TP_H_CTR_RAW (12.315, −26.572), TP_H_DIAG_RAW, TP_H_N_RAW, TP_W_A0/A1/A2, TP_W_EN, TP_W_GND, TP_W_GND_A, TP_W_GND_B (17.467, −0.068) |
| ICs | U_MUX_A (22.812, −9.257), U_MUX_B (25.674, 5.468) and C_MUX_A/B sit behind the TP row — not in the strip, but they anchor the channel that feeds it |
| Copper in the strip — **R** | The strip itself is pour-only; behind the TP row runs a live N–S routing channel (H_B6_RAW, MUX_OUT_A/C, WING_EN, H_x_RAW). Westernmost channel copper: a via whose copper edge is **3.952 mm** from the edge line |
| Copper in the strip — **L** | **MUX_OUT_C (B.Cu) runs inside the strip itself, 0.443 mm from the west edge line, for stations ≈ 3–43** — the full length of the tip. (0.443 < the 0.50 edge rule: an as-saved condition of the L board, recorded here for the next Wing re-layout) |
| Switches / keycaps | None over the strip. Innermost key column centres (38.71, −21.52), (41.95, −4.83), (45.20, 11.86); cap west extent ≈ x 29.0 |
| JINT pads | South of the band guard (station 42.03); pad 14's north end (15.776, 9.867) is outside the tip zone |
| Case bosses | **None bear on the tip holes today** — Wing R H2 / L H4 have no case boss (omitted for the old power-board envelope; the revision study flags that rationale for re-check in the case follow-up) |

Loaded vs bare, measured by what can actually be removed (§4):
with every function preserved — hole, φ5 disc, and all copper at
≥ 0.50 — the removable area is **≤ 16.77 mm² (R) / ≤ 2.04 mm²
(L)**. The apparently empty strip is the disc's and the channel's
clearance field, not spare board.

## 3. Minimum tip and its binding features

- **R — the φ5 keepout disc seals the corner.** A function-
  preserving cut line must stay ≥ 2.50 mm from the H2 centre; the
  disc's slack to the two edges is only 0.599 / 0.900 mm, so any
  straight cut is pinched to a sliver (§4, T-A/T-B). Absolute
  floor if the disc were sacrificed but the hole kept: cut line
  ≥ 1.60 mm from the centre (drill + 0.50).
- **L — MUX_OUT_C seals the whole strip.** At 0.443 mm from the
  edge, any new edge east of the present one violates the track's
  clearance. Deleting H4 does not change this (§4, T-C on L).
  A real L trim requires re-routing MUX_OUT_C first.

## 4. Trim scenarios (straight cut at the NW corner; per side)

| Scenario | Definition | Wing Δ R | Wing Δ L | Crossing / Main advance | Envelope Δ | New H2/H3 pairs |
|---|---|---|---|---|---|---|
| T-A | Max corner cut, hole + φ5 disc kept | **−5.29** (p 1.50, q 7.05) | **−2.04** (p 1.60, q 2.55; bound by MUX_OUT_C) | none | 0 | none |
| T-A2 | Disc sacrificed, hole kept at drill + 0.50 | **−12.92** (p 2.45, q 10.55; bound by the H2 hole) | −2.04 (unchanged) | none | 0 | none |
| T-B | Max straight cut, hole + disc kept | **−16.77** (p 40.55, q 0.65 — a west-edge sliver; bound by H_B4/H_B6 tracks) | −2.04 | none | 0 | none |
| T-C | Hole deleted | **−90.12** (p 40.05, q 4.50; bound by H_B4/H_B6 tracks at +0.006 and the TP_H_CTR_RAW pad at +0.03) | −2.04 (deleting H4 buys nothing) | crossing 13.10 → **13.50**; advance **≤ 1.87 mm over x ∈ [13.10, 13.50]** | 0 | **none** (§5) |

Both-Wing totals: T-A −7.33, T-A2 −14.96, T-B −18.81,
T-C −92.16 mm² — at most 1.0 % of one Wing (0.51 % of the pair).

**Case.** The envelope does not move in any scenario: for
y < 26 the case outline is the ENV_HEX (north edge −64.37,
verticals ±145.86), not the Wing; the Wing tip contributes
nothing to it. The case's Wing ledge is derived from the Wing
outline at build time (`wing.difference(wing.buffer(-3.5))`) and
would follow a trim automatically — a trim forces no case work,
and earns none.

**Main.** Only T-C touches Main's north at all: a freed sliver
of 2.43 mm² of outline growth per side, ≤ 1.87 mm deep and
0.40 mm wide at the flank (the bay-wall rim cap of 3.904 mm does
not even bind). After the 0.50 mm edge erosion of Metric A it
contributes **+0.01 mm²** of free space in total. It is not a
pocket; nothing in the relocation set can use it.

## 5. H2/H3 pair search, re-run on the grown Main (T-C)

The §5.1 search (0.25 grid, symmetric pairs, 5 × 5 reservation
in Metric-A free space, drill-to-copper ≥ 0.25, drill-to-edge
≥ 0.50, drill-to-drill ≥ 0.25, no disc / antenna / MH21 /
H1-reservation overlap) was re-run against the T-C-grown
outline, with the free-space model rebuilt independently from
the as-saved board (rect pads, courtyard proxies — a strictly
more permissive model than AUDIT's):

- Validation: decagon area reproduced exactly (3,740.12 mm²);
  the proposed pair's margins reproduced **exactly** —
  drill-to-copper 2.481, drill-to-edge 2.666, 13.52 mm to H1;
  free-A rebuilt at 589.27 vs AUDIT's 560.59 mm² (the +5 % is
  the proxy allowance, in the permissive direction).
- Baseline: 97 feasible symmetric pairs under the permissive
  model (the impact study's 80 under the AUDIT-exact model) —
  **all in the north strip**, board y 77.75–79.25, |x| 9.75–14.25.
  No rim or south candidate passes even on the uncut decagon.
- Grown: the feasible set is **identical** (97 = 97, grown-only
  = ∅). An extended grid that also admits centres north of the
  strip finds zero centres in or near the slivers.
- Analytic bound, independent of the free-space model: the
  sliver is ≤ 0.49 mm wide; a candidate hole alone needs
  2 × (1.1 + 0.50) = 3.2 mm of width, the reservation 5 mm.
- The south-fixing flag of the impact study (§5.1 there) is
  unchanged: all three Main fixings still sit in the north half;
  the sliver cannot host a fixing, and the alternative remains
  case-side seating, not another hole position.

## 6. Interactions

- **P3 / the north battery row.** None. The row band
  (asm y −62.4..−46.7) clears the Wing north edge's west end
  (y ≈ −31) by ≥ 14.8 mm. A plan-view corner cut changes
  nothing in Z and nothing in the row channel; the trim neither
  relieves nor worsens the row package.
- **Wing outline artifacts (spike near board x ≈ 78; H3 hook at
  board (96, 106)).** Both are on the Wing **south** edge. No
  tip trim touches them, and their cleanup does not need a trim;
  the two are orthogonal. If a Wing re-layout is ever opened
  for other reasons, the T-A line can be folded in at zero
  marginal risk; T-C should not be folded in (it deletes a
  fixing, §7).
- **Wing fixing set.** T-C deletes H2/H4 — two of the Wings'
  four fixings — while the case follow-up still carries the
  open re-check of whether the bossless rationale for exactly
  these holes (the old power-board envelope) should be
  reversed. Deleting the holes would foreclose that option
  before it is decided.

## 7. Verdict — leave the tips as they are

Under the PO's constraint the answer is plain: the impact
study's relocation plan already houses every Main part and
circuit, and **trimming the tips buys nothing Main needs** —
no new H2/H3 positions (§5), no usable pocket (+0.01 mm² of
free space), no envelope reduction (Δ = 0). The only thing on
offer is ≤ 92 mm² of Wing board area, and only via T-C, which
deletes both tip fixings; on L, no trim of any size is
available without re-routing MUX_OUT_C first.

Ordered by the PO's priorities:

1. **Cost** — no cost lever moves: the saving is ≤ 1.0 % of one
   Wing's area, the case envelope (the panel/case driver) is
   unchanged, and no part or process changes.
2. **Low backtracking** — a trim is a Wing outline change that
   would need re-verification against the case ledge, the joint
   and the fixing set, in exchange for nothing; the current
   outlines are already verified against all three.
3. **Freedom** — keeping H2/H4 preserves the boss-restoration
   option whose rationale is still under re-check (§6); T-C
   spends it for 90 mm².
4. **Speed** — no schedule effect either way.

**Recorded for future use**, if a Wing re-layout is opened for
other reasons: the minimum-tip lines of §4 (T-A per side; T-C
for R only), and the side observation that L's MUX_OUT_C
already runs at 0.443 mm from the west edge — inside the
0.50 mm edge rule — in the as-saved board.
