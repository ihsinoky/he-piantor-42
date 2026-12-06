# STUDY — Main impact revision: the power board is a free variable

**Status.** Study only — no board or case geometry was changed.
Revision of `STUDY-main-impact-v6-outline.md` (the impact study) after
the PO decision: 「電源基板は再設計する。そもそも電池配置的にこの位置に
ある必要はない」 — the power board will be redesigned, and given the
north battery row it has no need to sit in the centre bay. This study
re-examines (1) where the power board should go, (2) what actually
blocks Main's north, with the power board removed from the reasoning,
and (3) what changes in the impact study's relocation plan.
Figure: `study-main-impact-v6-revision.png` (this directory).
Coordinates are asm (X-centred, +Y = south) unless marked board
(board = asm + (100, 70)).

**Method.** Independent re-measurement from the as-saved board
(`interface-overlap-solder` tip `4823fa7a4`) and the case build
sources, using the impact study's published rules (AUDIT metrics;
§5.1 hole rules). Validation against the impact study: the pipeline
reproduces its hole search **exactly** — 80 feasible pairs, and the
proposed pair's margins to the digit (drill-to-copper 2.481,
drill-to-edge 2.666). Free-space totals land 1.4 % under the study's
(freeA 403.15 vs 409.00; freeB 827.69 vs 838.92) because this
revision approximates the v6 south blends with the published arc +
offset straights instead of the Hermite blends (cut 669.9 vs
632.02 mm²); every north-side number below is insensitive to that
difference, and the north-strip rectangles agree with the study's
to ≤ 0.2 mm.

## 1. What the power board is, and what it must connect to

The "power board" (Issue #303, branch `issue-303-pwr`, Draft PR
#304) is the **battery floor board**: 52.5 × 58.0 × 0.8 mm, sitting
in the centre bay (asm x ±26.25, y −62.37..−4.37, Z −2.50..0.15).
It carries the cells themselves — Keystone 209 leaf springs /
5231 buttons (hand-fit) for BT1–BT3 — the series bridges, PTC
fuse F1 in the + leg, and two connectors. Its complete connection
list:

| # | Connects to | How |
|---|---|---|
| 1 | The 3 cells | Integral contacts on the board (it is the cell floor). In the bay design the cells stand N–S on it; in the adopted package the row runs E–W along the north, so the contacts move to the row regardless of where the board's electronics sit: pack terminals at the row ends (asm x ≈ ±75.8, y ≈ −54.5), inter-cell joints at x ≈ ±25.3 |
| 2 | Main's JBATT | J1 = JST BM02B-GHS-TBT (2-pin, +/−) on the board's south edge → straight GH–GH cable, ~100 mm class as designed for the current layout (straight-line J1 (0, −6) → JBATT (24, 64.5) = 74.5 mm) |
| 3 | The power switch | J2 loop pads → off-board SS-12D10-class slide switch on the bay south wall's inner face (case pad at asm x ±4.5, y −3.37..−2.37, Z 2.2–8.8); wire run ≈ 15 mm class |
| 4 | — | Nothing else. No USB (the Fly daughterboard feeds Main's J4 by EZmate, a separate path), no data, no Wing connection |

So the board is a passive battery interface: contacts + bridges +
fuse + two connectors. Everything on it except the cell contacts
is four small parts that can ride on any board that touches the row.

## 2. Candidate positions for the redesigned board

### (a) A long board under the north row — RECOMMENDED

A ≈ 170 × 16 mm board in the row band (asm y −62.4..−46.7, Z at
the old board's level, top 0.15), carrying all six cell contacts,
both bridges, F1, J1 and J2 — the current board's idiom, reshaped
from a square to a strip.

- **Battery leads: 0 mm** (contacts integral, as today).
- **Output to Main:** J1 on the board's south edge. To JBATT's
  north-edge slot (asm (7.5, 8.2)): **≈ 55 mm** straight-line. To
  JBATT in the east band (asm (23, 43)): **≈ 90 mm**. Both are
  stock GH-cable territory; the as-designed ~100 mm class is the
  ceiling, not a problem.
- **Switch loop:** J2 at the board's centre south edge → the
  switch on the bay south wall: **≈ 44 mm** straight-line
  (≈ 50 mm class routed), up from ≈ 15 mm. The only number that
  gets worse; it is a two-wire loop, and it shrinks again if the
  case redesign ever moves the switch.
- **Z / space:** the board sits under the cells in the same stack
  the feasibility study verified (cell top 14.65 < shelf underside
  15.35 over the centre; open channel outside the shelf). It rides
  in the same wall notches the row already requires, bridges the
  0.8 mm tray-floor step at |x| > 30.25 on the notched walls, and
  **replaces the support rail/floor across ±79 that the row
  package already requires** — no extra part. Its own fixing
  along the channel (snap tongues / end stops, in the current
  board's snap-tongue idiom) is a redesign item for the case
  follow-up.
- **Frees:** the entire bay south of the row band — ≈ 56.5 × 44
  ≈ 2,500 mm² of case floor (of the 3,390 mm² cavity) becomes
  empty case volume. **Blocks:** nothing for Main (§3).

### (b) A distribution board stays in the bay + a passive rail at the row

The row still needs a support floor and contact hardware across
±79, so (b) is *two* artefacts: a contact rail at the row
(bridges at the ±25.3 joints) plus a redesigned bay board holding
F1/J1/J2, fed by loose leads.

- **Battery leads: 2 × ≈ 50 mm** (row terminals (±75.8, −54.5) →
  rail/board ends at the bay walls (±26.3, −54.5)), plus the rail
  itself.
- **Output to Main:** J1 stays at the bay's south edge (≈ (0, −6)):
  to JBATT's north slot **≈ 16 mm**; to the east band ≈ 54 mm;
  to JBATT's current site 74.5 mm (the ~100 mm class as designed).
- **Switch loop:** ≈ 15 mm class, as today — (b)'s one win.
- **Frees:** nothing; the bay stays occupied by a board that no
  longer touches a cell. **Blocks:** nothing for Main (§3) — but
  it spends the redesign on a board whose only remaining job is
  holding a fuse and two connectors, and adds a rail + two loose
  leads inside the case.

### (c) Case-integrated contacts + a stamp board

Cell contacts hand-fitted into the case channel itself (the
current design already hand-fits the Keystone parts and uses case
fins as the 209 lands, so the idiom half-exists), bridges as short
links on the channel (≈ 0–10 mm), and a ~30 × 16 mm stamp board
with only F1/J1/J2 — at the row's centre south edge (output/switch
numbers ≈ (a)) or in the bay remnant (≈ (b)).

- Smallest PCB of the three, and it can free the bay like (a).
- But cell retention and contact registration become **case
  mould features along 170 mm**, and cell-swap loads go into the
  case plastic instead of a board — a new idiom coupled to the
  least revisable part of the product.

### Recommendation: (a)

In the PO's priority order. **Cost:** one board, and it *is* the
support floor the row package already requires — no separate
rail, no 2 × 50 mm leads, no second contact system; the output
cable stays a stock class. **Low backtracking:** the verified
current board's architecture carries over unchanged (contacts +
bridges + F1 + J1/J2 on the cell floor; the machine-verified
series topology is preserved by construction), and the case mods
are the feasibility study's already-measured set. **Freedom:**
the bay — the case's only large volume — is freed whole (service
space, a future bay deletion, or the north clamp of §4), and the
battery interface stops depending on the bay. **Speed** (last):
(a) is also the least new design — a reshape, not a new
architecture. (b) is a new board *plus* a rail to preserve a
location whose function has left; (c) trades a strip of PCB for
case-tooling risk.

## 3. Main's north, re-measured

The impact study (§4) concluded the north does not open, blaming
the occupied bay. Separating the blockers shows the power board
was never one of them — and corrects the flank figure:

| Blocker | Geometry | PB-dependent? |
|---|---|---|
| **Wing tips** | The Wing boards lap Main's shoulders in plan (297 mm² per side) and their inner tips reach Main's north edge line: the Wing boundary **touches the edge line at asm |x| = 13.1** and covers the plan area north of it for |x| ≳ 16 (at |x| = 12 the Wing's southern reach is still only y −0.94). Z also conflicts (the tips are the hinge-passage tips, not part of the lap step) | No — board geometry |
| **Hinge webs** | Boss spans (asm x 0.5–4.0, 8.9–10.9, mirrored) project south of the bay wall to **y +2.13**, Z 10.90–19.30 | No — shelf hinge structure |
| **Bay south wall** | Face at y −0.37 (hinge span top 15.15; flank sills 4.45) — stands *behind* the Wing tips and webs everywhere | No — case structure |
| **Power board** | South edge at y −4.37 — 2.0 mm inside the cavity, behind the wall's inner face (−2.37). It never reached the gap between the wall and Main | — **it never blocked anything** |
| Shelf swing | Swept envelope over the hinge zone; the case follow-up already owes this re-check | No |

Consequences:

- **Flank advance ≈ 0** (was: "3.9 mm at the flanks" — that figure
  measured to the bay wall only and is superseded: the Wing tips
  bind first, at the edge line itself). The residual sliver
  between the Wing boundary and the strip (|x| 11–16) is < 3 mm
  deep and < 3 mm wide — it cannot host a 5 × 5 reservation.
- **Centre advance ≤ 1.4 mm** over the hinge span |x| ≤ 10.9
  (webs at +2.13 + the 1.2 rim floor), as the impact study had it.
  Growth ≈ 21.8 × 1.4 ≈ 30.5 mm².
- **Deleting the bay changes Main's outline by 0.0 mm**: under
  power-board candidate (a) the bay could in principle be deleted
  as a compartment, but the wall is not the binding constraint
  anywhere — the Wing tips and hinge webs bind first. The "bay
  deleted" variant and the "wall kept" variant give Main the
  *same* outline.
- **Z-aware footnote (not a planning basis):** the webs (Z ≥
  10.90) and the opening stop post (asm x ±0.45, y 1.88–3.38,
  Z ≥ 10.0) both clear Main's component blanket (top Z 8.31) by
  ≥ 1.69 mm, so statics alone would not forbid a Z-separated
  centre advance toward the wall (≤ 3.9 mm). It is unverified
  against the shelf swing envelope, it breaks the plan-rim
  convention, and §4 shows it buys nothing — recorded so the
  option is visible, not recommended.
- **Newly usable pockets: none.** With the +1.4 centre growth
  applied (variant V1), the north strip's largest rectangles are
  *identical* to V0 (Metric A 11.9 × 5.9 @ board x 104.6–116.5,
  y 75.2–81.1; Metric B 13.6 × 5.9 @ x 83.5–97.1). The growth
  strip is fragmented by H1's reservation and the existing north
  circuitry; it hosts nothing in the relocation set.

## 4. The relocation plan, revised (deltas vs the impact study)

**§5.1 H2/H3 — proposal and flag both UNCHANGED.** The grid
search re-run on V1 (the +1.4 centre-advance outline) finds 81
feasible pairs vs V0's 80: the single addition is board
(92.25, 76.5) / (107.75, 76.5) (asm (∓7.75, 6.5)), which crowds
H1 (7.88 mm from its centre) and improves nothing. The feasible
set remains a tight north-strip cluster (d 9.75–14.25,
cy 77.75–79.00 board); rim and south still have **zero** under
every variant. The proposed pair (86.5, 78.5) / (113.5, 78.5)
stands, and so does the flag: all three fixings sit in the north
half; the south curve is held by tray seating + the JINT laps.

- On the specific question whether the freed bay changes the
  flag: **it cannot host a south seat — the bay is on the wrong
  side of Main.** What it does make possible, under candidate
  (a), is a case-side **north clamp**: a ledge from the bay wall /
  infill over Main's north edge. That strengthens the side that
  already has all the fixings; the south answer remains what
  §5.1 said — accept tray + laps, or build the south seat from
  the tray/island side as new case structure (case follow-up).

**§5.2 U1 — UNCHANGED.** Its 5.5 mm slide is limited by the disc
rim and its own circuitry, not by the north edge; the extra
1.4 mm of edge buys it nothing.

**§5.3 East cluster — placement UNCHANGED; the JBATT option's
numbers are revised.** The study weighed JBATT's north-edge slot
as "the shortest battery lead to the power board in the bay".
That framing is void — under (a) there is no board in the bay —
but the slot still wins on cable length against the row board
(≈ 55 vs ≈ 90 mm to the east band), by a wider margin than the
study recorded. The counter-argument is unchanged (the slot
separates JBATT from its front-end parts in the east band). The
keep-the-cluster-together recommendation stands as the default;
the implementation pass should decide it with the revised
numbers (a 35 mm cable difference, not a feasibility question).

**§5.4 SW1 — UNCHANGED.** Its new site and the open form decision
are south-side; the power-board move does not touch them. (The
*power switch* is a different part — its J2 loop grows to
≈ 44 mm under (a), §2.)

**§5.5 JSWD — UNCHANGED.**

**§6 case side — additions for the case follow-up.**
(i) The relocated H2/H3 bosses and deleted corner bosses stand
as the impact study had them. (ii) Under (a), the case's
power-board-dependent features retire: the fin slots that land
the 209 springs, the snap-tongue strips, and the ledge cutaways
over the PB envelope. (iii) **Re-check item:** the Wing bosses
that were omitted *because* their centres fall on the PB
envelope (Wing R H2, Wing L H4 — "no boss" in the current case)
lose that obstruction rationale when the board leaves the bay;
whether they can be restored is a case-follow-up measurement,
flagged here as a question, not a claim. (iv) The row board
needs its fixing along the channel designed (snap tongues / end
stops). (v) The shelf-swing re-check against Main's north edge
remains owed — with the *unchanged* edge, since no advance is
proposed.

**§7 implementation order — one insertion.** Add the power-board
redesign (row board, candidate (a)) as its own work item,
upstream of the case follow-up: its J1/J2 positions feed the
JBATT decision (§5.3 delta) and the switch-wire routing. The
board-side order is otherwise as the impact study's §7.

## 5. Bottom line

- Power board → **a long board under the north row** (a): zero
  battery leads, ≈ 55–90 mm output cable, ≈ 44 mm switch loop,
  the bay freed whole.
- Main's north was never blocked by the power board. It is
  blocked by the Wing tips (flanks, ≈ 0) and the hinge webs
  (centre, ≤ 1.4 mm) — the impact study's conclusion stands, its
  flank figure is corrected, and deleting the bay would change
  Main's outline by 0.0 mm.
- The relocation plan survives intact: H2/H3 flag **unchanged**,
  U1 / cluster / SW1 / JSWD **unchanged**, JBATT's option
  re-priced (55 vs 90 mm), and the case follow-up gains the
  PB-retirement items and one re-check (the omitted Wing bosses).
