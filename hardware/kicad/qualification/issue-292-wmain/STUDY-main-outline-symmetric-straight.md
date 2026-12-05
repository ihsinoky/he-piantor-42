# STUDY — Main outline redo at the requirements level: symmetry (R1) + minimum-length straight composition (R2)

Study only. The board file `wmain.kicad_pcb` is **not modified** (sha256
`b3721d1e…` before and after this study; `.kicad_pro` `39523b6f…`).
All verification was run on a scratch copy
(`.issue308-runtime/study-scratch/wmain-proposal.kicad_pcb`) whose only
change is the Edge.Cuts outline. Renders:
`render-main-outline-symmetric-straight.png` (proposal with the current
outline overlaid faintly), `render-main-outline-mirror-diff.png`.

PO requirement correction (2026-12-06 05:46): the original requirements
include **left-right symmetry**; the straight-line requirement was added
on top. "Straight" does **not** mean approximating curves with fine
segments — there is a **minimum segment length** so a human reads the
outline as made of straight lines: horizontal runs ≥ 1/3 of the total
width, vertical runs ≥ 1/3 of the total height, diagonals judged by
their dominant direction. The previous passes optimised deviation from
the old curved shape — the wrong target. This study re-derives the
outline from the requirements.

---

## v2 revision (2026-12-06, PO option B) — read this first

The PO chose **option B**: keep edge-reaching on **both** JINT pad rows
by changing the interface side, instead of accepting v1's O1 trade-off
(east pads inset 2.355 mm). Part II (§§9–14) is the v2 study. Headlines:

- The fix is a translation of Main's **east pad row** by
  **t = (+2.313, −0.450)** (2.356 mm along the band outward normal).
  The decagon polygon itself is **unchanged from v1** — its east band
  segment already rides the mirrored line; in v2 the east pads move out
  to meet it (pad-rect distance to the band line 2.355 → **0.000**,
  west row 0.001 — both rows edge-reaching, exactly the as-built
  condition on both sides).
- The Main-side rework is verified feasible on a scratch board (§9):
  pad-group connectivity identical for all nine affected nets, edge
  census no worse (the 89-item containment fix of §4 is preserved,
  negatives stay 0), no new copper pairs in the field.
- Of the two Wing-side variants, **V1 (Wing R pose shift) is
  recommended** (§§10, 13). V2 (pad-field shift inside Wing R) is
  **not** a clean translation: the shifted pads overlap three existing
  F.Cu routes and the H1 footprint (20 zero-distance pairs) — it would
  be a Wing fanout redesign, and it also gives up Wing-side
  edge-reaching (pads inset 1.698 mm). V1 changes no board routing at
  all; its costs are case-side (span +2.31 mm east) and it slightly
  reduces the open P3 interference (80.24 → 75.40 mm²).

Superseded by Part II: the O1 resolution in §5/§6 (the trade-off is
removed, not accepted), the §7 case table (those numbers are now the
V2-variant figures; the recommended V1 figures are in §12), and §8
item 2. The v1 text is kept below as history. Renders:
`render-main-outline-symmetric-straight-v2.png`,
`render-main-outline-mirror-diff-v2.png`. Board files still
unmodified; all v2 verification ran on scratch copies
(`.issue308-runtime/study-scratch/wmain-v2.kicad_pcb`,
`wwing-17r-v2.kicad_pcb`).

**Installed (2026-12-06, PO approval of v2 in full, incl. V1):**
installed into `wmain.kicad_pcb` in commit **`f9a284c56`** on this
branch. Before installing, the study scratch `wmain-v2.kicad_pcb` was
proven by full geometric diff to differ from the pre-install board by
exactly the §9 change set (decagon outline; JINT_R footprint +t; six
GND stubs lengthened; seven added B.Cu segments; zero via changes;
zero other changes), and that verified file is what was installed.
Gate on the as-saved board, fresh sessions: connectivity 45/45,
pad groups identical to baseline; census negatives 89 → 0, sub-0.50 =
the 28 JINT pads only; containment CROSSING 0 / TOUCHING 0; DRC
shorting/crossing/unconnected 0; `.kicad_pro` hash unchanged; JINT
coincidence max 0.000002 mm, cover R 3.942 / L 3.940; symdiff
0.000000 mm²; all 10 segments ≥ R2 minimums (worst +0.520). Decision
record: **D-070** (draft, docs/decisions.md). Installed-board render:
`render-main-outline-decagon.png`. Wing R's +t pose shift is
assembly-level (V1) and is consumed by the follow-up case pass.

All coordinates are board coordinates (mm). The symmetry axis is
**x = 100** (forced by the board itself: H1 (100.000, 79.268) and
J4 (100.000, 90.000) sit on it; H2 (68.107, 134.400) / H3 (131.893,
134.400) are an exact mirror pair about it).

---

## 1. Requirements, measured against the current outline

Current outline span (46-segment polygon, as installed at `56767f567`):
**W 71.864** (x 64.057–135.921) × **H 66.379** (y 74.734–141.113),
area 3,114.07 mm².

| Req | Rule | Minimum (on the current span) | Current outline |
|---|---|---|---|
| R1 | outline identical to its mirror about x = 100 | symdiff = 0 | **symdiff 293.85 mm²** (9.44 % of the outline area; union 3,260.99, intersection 2,967.14) |
| R2-H | horizontal-dominant segment length ≥ W/3 | **≥ 23.955** | see below |
| R2-V | vertical-dominant segment length ≥ H/3 | **≥ 22.126** | see below |

R2 violations in the current outline: **44 of 46 segments** are below
the minimum for their dominant direction. The only two passes are the
JINT band segments themselves (32.001 E / 32.000 W, near-vertical). The
longest south runs (14.915 / 14.293 / 14.253) fail the horizontal
minimum; every other segment fails likewise. This is the quantitative
form of the PO's P1 observation ("main基板は直線になってない"): the
polygon pass reduced 101 chords to 46 segments, but 46 short segments
still read as a curve, not as straight lines.

R1 violation, decomposed: the single largest contributor is the band
offset — the west JINT band line sits **2.356 mm further out** than the
mirror of the east band line (the inherited connector-era edge offsets
o_w − o_e = 2.355 mm). The connector claims that produced those
offsets are gone with the overlap joint; the binding in-band features
now are the pad rows themselves, flush with each side's own line.

## 2. Proposed outline — a symmetric decagon (10 segments)

Vertices (board coords, in order):

| # | Vertex | (x, y) |
|---|---|---|
| 1 | T_w | (82.882, 74.734) |
| 2 | D_w | (77.874, 100.500) |
| 3 | V_w | (63.500, 118.000) |
| 4 | C_w | (62.500, 140.800) |
| 5 | S_w | (87.000, 141.113) |
| 6 | S_e | (113.000, 141.113) |
| 7 | C_e | (137.500, 140.800) |
| 8 | V_e | (136.500, 118.000) |
| 9 | D_e | (122.126, 100.500) |
| 10 | T_e | (117.118, 74.734) |

Segment table (minimums from §1: H ≥ 23.955, V ≥ 22.126):

| # | Segment | Δ (dx, dy) | Length | Dominant | Min | Verdict |
|---|---|---|---|---|---|---|
| 1 | T_w→D_w (west band) | (−5.008, +25.766) | 26.248 | V | 22.126 | ✓ |
| 2 | D_w→V_w | (−14.374, +17.500) | 22.646 | V | 22.126 | ✓ (+0.520) |
| 3 | V_w→C_w | (−1.000, +22.800) | 22.822 | V | 22.126 | ✓ (+0.696) |
| 4 | C_w→S_w | (+24.500, +0.313) | 24.502 | H | 23.955 | ✓ (+0.547) |
| 5 | S_w→S_e (south edge) | (+26.000, 0) | 26.000 | H | 23.955 | ✓ |
| 6 | S_e→C_e | (+24.500, −0.313) | 24.502 | H | 23.955 | ✓ |
| 7 | C_e→V_e | (+1.000, −22.800) | 22.822 | V | 22.126 | ✓ |
| 8 | V_e→D_e | (+14.374, −17.500) | 22.646 | V | 22.126 | ✓ |
| 9 | D_e→T_e (east band) | (−5.008, −25.766) | 26.248 | V | 22.126 | ✓ |
| 10 | T_e→T_w (north edge) | (−34.236, 0) | 34.236 | H | 23.955 | ✓ |

**10 segments, shortest 22.646 mm — every segment passes its minimum,
no corner-treatment exceptions needed.** The polygon is symmetric by
construction (each vertex mirrors: 82.882↔117.118, 77.874↔122.126,
63.500↔136.500, 62.500↔137.500, 87.000↔113.000).

Span: **75.000 × 66.379** (W +3.136 vs current, H unchanged).
Area 3,740.12 mm² (+626.06). Grown region 626.21 mm², shrunk region
0.15 mm² — the proposal is, to within a sliver, a superset of the
current outline: it fills the neck-and-flare waist beside the bands
and the scalloped corners out to full body width, and replaces the
north bump with one flat edge at the current crown height
(y = 74.734) between the two band lines extended north.

Design notes (what binds where):

- **West band segment is the current band line itself**, extended
  north to the flat top and terminated at D_w (y = 100.500), 1.34 mm
  south of the pad field's southern end (pad 1 outer corner at
  y ≈ 99.165) — all 14 west pads stay on the coincident stretch.
- **East band segment is the mirror of the west line** (+2.356 mm
  perpendicular from the current east line) — see obstruction O1.
- The D→V diagonals capture the copper that the current outline leaves
  outside in the two band-bottom notches (§4) while clearing the west
  via field at (70.55–71.80, 116.70–118.35).
- The V→C→S path exists because the south corners are populated:
  H2/H3 discs, JBATT pads (to y 135.350), the HALL_3V3 run to
  y 137.838 and SW1 (to y 137.000) forbid any single diagonal from the
  flank to the south edge (see §6, rejected first candidate).

## 3. R1 result

| | symdiff vs mirror about x = 100 |
|---|---|
| Current outline | **293.85 mm²** (9.44 % of area) |
| Proposal | **0.00 mm²** (exact by construction; shapely measures 0.0000) |

See `render-main-outline-mirror-diff.png`: left panel — the current
outline's non-overlap concentrates along both band lines (the 2.356 mm
offset) and the south edge; right panel — proposal and mirror coincide.

## 4. Copper census on the proposal

Method: the standing edge census (`edge_census.py`, signed distance
of every pad / drill / track / via to the outline boundary, negative =
not contained) run on the installed board and on the scratch board,
joined per item (5,019 baseline items within 15 mm of the edge).
Adopted no-worse rule (from `REPORT-main-outline-polygon.md` usage):
no item may enter the sub-0.50 set, no sub-0.50 item may decrease or
flip sign; decreases for items staying ≥ 0.50 are reported.

**Verdict: PASS, with margin.**

- Items whose distance decreased while in the sub-0.50 set: **0**.
- Items that dropped from ≥ 0.50 to below 0.50: **0**.
- New sub-0.50 items: **0**. The proposal's sub-0.50 set is exactly
  the 14 JINT_L pads at +0.001/+0.002 — identical to baseline (the
  west edge is coincident with the current line there).
- Largest decrease anywhere (baseline ≥ 0.50 items): **0.052 mm**
  (a PAD_EN via at +8.912 → +8.860). No item's clearance was
  materially spent.
- The north pinch is gone: DLED_R.2 −0.000 → **+7.791**, RLED_R.1
  −0.000 → **+7.791**, DLED_L.2 +0.027 → +7.791; every LED pad ends
  ≥ +7.517 from the edge (the flat north edge + extended band lines
  replace the shoulder facets the pads touched). The pinch and its
  mirror are honoured by removal of the condition, not by exception.
- H2/H3: +2.360 / +2.720 → **+4.222 / +4.222** (now symmetric).
- JSWD pads: +4.023…+5.324 → +4.035…+5.334 (unchanged in kind).

**Headline finding — the current board has copper outside its own
outline, and the proposal cures it.** The baseline census counts
**89 items at negative distance**, all in the two notch triangles
beside the band bottoms (the outline necks in between the band lines
for y ≈ 84–112, then flares; several routes use the notch space):

| Net | Items | Worst | Where |
|---|---|---|---|
| PAD_SCL | 82 | **−1.440** | In2 staircase climbing the west notch, weaving across the band line (x ≈ 72.05–77.20, y ≈ 103.8–117.0) |
| USB_DM | 5 | −0.548 | dive across the west band line to (72.90, 114.10) |
| VBAT_GATE | 2 | **−3.813** | F.Cu stub at (127.400, 111.600–111.800), east notch; the x = 128.300 vertical crosses the flank |

The installed board's gate (copper-vs-copper pairs + drill pairs)
never checked outline containment, and connectivity is computed on
file geometry — so this persisted through the closure and remediation
passes. As drawn, those track portions lie outside the Edge.Cuts loop
and would be cut away at fabrication, severing the routes. Under the
proposal, **negative items: 89 → 0**; the worst of the 89 is now at
**+2.920** (the VBAT_GATE stub). Independent of this study's adoption
decision, the notch copper needs a fix (outline or re-route) before
any order of the Main board.

## 5. JINT re-verification against the proposal

Pads and Wing pose do not move in this study, so the joint geometry
was re-derived from the as-built boards, not assumed:

- **Pad coincidence**: rigid transforms refit from the 14 pad centres
  per side (Wing R rot −11°, Wing L rot +11°) reproduce the Main pad
  centres with max error **0.00006 mm** both sides — unchanged, as the
  pads are unmoved.
- **Cover (contact) length**: recomputed per the design definition
  (`geom11.py`: Main pad rect ∩ Wing board polygon, area / 0.8):
  **R 3.942 mm (all 14 pads), L 3.940–3.941 mm** — identical to the
  design record (3.939–3.945). The cover depends on the Main pads and
  the Wing boards only; it is invariant under the Main outline change.
- **Pad-to-edge**: west pads +0.001/+0.002 (flush — the west band
  segment is coincident with the current line); east pads −0.000 →
  **+2.355**, i.e. the east pad ends sit 2.355 mm inside the new edge.
  All 28 pads remain fully on-board on both sides.

Consequence (the proposal's one interface trade-off, see O1): the
east pads cease to be **edge-reaching**. The electrical joint
(coincidence, cover 3.94, lap resistance) is untouched; what changes
is the east side's solder-access character — the pad ends are no
longer exposed at the board edge castellation-style, but recessed
2.355 mm under the Main board's edge overhang (the Wing-side pad ends
remain at the Wing's edge). Whether that is acceptable is a PO
judgment; it is the price of full symmetry, and §6 shows it cannot be
avoided outline-only.

*[v2: superseded — the PO chose option B; the trade-off is removed by
moving the east pad row, see §§9–11.]*

## 6. Obstructions, ranked

**O1 — East edge-reaching vs symmetry: a real trade-off, resolved in
favour of R1+R2, flagged for the PO.**
The pad rows are not mirror images: the west band line sits 2.356 mm
further out than the mirror of the east line, and the pad rows are
flush with their own lines (centres 2.302/2.304 mm inside, half-length
2.3). Outline-only, a symmetric outline therefore cannot keep both
rows flush:

- keeping both current lines = the present asymmetry (R1 fails by the
  band strip, the bulk of the 293.85 mm²);
- moving the west line east to the mirror is blocked by the west pads
  themselves (flush at +0.001) and by the PAD_SCL staircase that
  weaves across that line (§4);
- a stepped east edge (current line along the pads, mirrored line at
  the north) needs a transition segment between the pad field's north
  end (northernmost pad corner at y ≈ 81.29) and the north edge
  (y = 74.734): the longest possible transition is ≈ 6.7 mm — below
  the R2 vertical minimum 22.126. A symmetric shoulder step on the
  west side fails identically (same ≈ 6.7 mm run). R2 forbids the
  step.

The remaining option is the one proposed: the east band segment rides
the mirrored line for its whole length; east pads inset 2.355 mm
(§5). Unblocking edge-reaching on the east requires an
**interface-class change** (shift the east pad row and the Wing R pose
+2.356 mm east), which is outside this study's outline-only scope.

*[v2: the PO approved exactly that interface-class change (option B);
it is worked out in §§9–11 and is feasible.]*

**O2 — Wing MH_21 holes: pose asymmetry an outline cannot fix; the
proposal improves both sides' condition.**
The Wing poses are not mirror images (per-side shifts fitted
independently in Step 2), so Wing R's MH_21_1 sits at Main
(125.384, 115.404) while the mirror of Wing L's MH_21_2
(72.310, 114.924) is (127.690, 114.924) — offset (−2.306, +0.480).
Both φ1.7 holes currently **straddle Main's edge** (centre-to-edge:
R 0.130, L 0.708; both hole discs are clipped by the edge). Under the
proposal both are fully over board (R **6.942**, L **4.856**
centre-to-edge; hole-edge clearances +6.09 / +4.01). The L-side
precedent — an F.Cu keepout disc r 1.60 at the hole position
(`MH21_L_CLEARANCE`) — remains fully on-board. On the R side the
current design has no such keepout; if parity is wanted when the
outline is adopted, a disc at MH_21_1's **actual** position is
F.Cu-clear (nearest F.Cu copper 2.858 mm from the centre > 1.60;
a B.Cu MUX_OUT_C fanout track passes 1.038 mm from the centre, but
the L precedent is F.Cu-only), whereas a disc at the strict **mirror**
position is not feasible (the F.Cu VBAT_GATE vertical at x = 128.300
passes 0.61 mm from (127.690, 114.924), inside r 1.60 — it would need
a VBAT_GATE re-route). Not an obstruction to R1/R2; recorded for the
adoption decision.

**O3 — Rejected first candidate (recorded per the verification
invariants).** An 8-segment variant (single D→S diagonals in the
south) was built and censused first; it **failed**: H2/H3 cut to
−2.853 (holes outside), JBATT.1's corner and the GND via at
(125.580, 134.500) outside (−0.343), 18 items dropped below 0.50 —
the southern item field (JBATT to y 135.350, HALL_3V3 to y 137.838,
SW1 to y 137.000) leaves no straight flank-to-south-edge line. The
delivered decagon's V→C→S path is the fix; the failed candidate is
discarded, not patched around.

No other obstructions: R1 and R2 are **both fully met** by the
proposal, outline-only, with no component, routing, pad or pose
changes.

## 7. Case impact (measured)

*[v2: this table is the V2-variant case (Wing poses unshifted). The
recommended V1 variant's case impact is in §12: span +2.31 mm east,
envelope 31,767 mm².]*

Method: the case envelope recipe of `case-redesign-overlap`
(+3.2 mitre offset of Main ∪ Wings ∪ switch bodies ∪ SW1 disc,
stepped south, island front facets, north edge = the FLUSH_Y −64.37
line, R3 fillets; inner wall = envelope − 2.0) re-run with the
proposal substituted for Main. The recipe first reproduces the built
case on the current board (span 289.41 × 139.07, envelope area
31,353 mm², Main rim 1.197 — all matching
`REPORT-case-south-margin.md`), then measures the swap:

| Quantity | Current board | Proposal | Δ |
|---|---|---|---|
| Case span | 289.41 × 139.07 | **289.41 × 139.07** | unchanged (Wing/key-driven) |
| Envelope area | 31,353 mm² | 31,509 mm² | +156 mm² (+0.5 %), growth confined to the southern band (asm y 45.7–74.7) where Main's fuller corners now drive the +3.2 offset |
| Main → inner-wall rim | 1.197 | **1.200** | the construction floor (3.2 − 2.0); the minimum point moves to Main's SW corner |
| All-boards rim | 1.197 | 1.200 | ≥ 1.00 ✓ |
| North flush line | Y −64.37, full width | unchanged | the envelope's north edge is a recipe constant; Main's own north edge stays at board y 74.734 (now a 34.236 flat instead of the bump crown) |
| Board span / area | 71.864 × 66.379 / 3,114 mm² | 75.000 × 66.379 / 3,740 mm² | W +3.136, H ±0 |

Seats: H1/H2/H3 boss positions are hole-driven and the holes do not
move, so the bosses still align. The Main seat ledge follows the
board outline and must be re-cut to the decagon in a follow-up case
pass (the board grows into the former notch and corner regions; no
seat dimension was re-verified here beyond the envelope/rim level).
Unaffected, verified by construction: the USB pocket (Fly position
and wall face derive from the case envelope's east extreme, which is
Wing-driven and unchanged), the trackpad island (disc position and
front facets are case-side; Main's south edge line is identical, only
wider), and the open P3 item (Wing tips vs battery cells — Wings and
cells unmoved; Main is not a party to that overlap).

## 8. What adoption would entail (for the PO decision)

1. Install the decagon as the Main outline (board pass; census gate
   as in §4 — the scratch-board numbers above are the expected
   result).
2. Accept the east JINT pads' loss of edge-reaching (O1), or send the
   interface back for the +2.356 mm east pad-row/Wing-R-pose shift.
   *[v2: the PO sent it back (option B) — see Part II.]*
3. Optionally add the R-side MH_21 F.Cu keepout at the hole's actual
   position (O2) in the same board pass.
4. Follow-up case pass: re-cut the Main seat to the new outline
   (envelope/rim already verified in §7).

If the proposal is **not** adopted, §4's notch-copper finding still
stands and needs its own fix before the Main board can be ordered.

---

# Part II — v2: both pad rows edge-reaching (PO option B)

## 9. The interface change on Main: east pad row +t

**Translation.** The east row moves by **t = (+2.313, −0.450)** in
board coordinates — 2.356 mm along the band outward normal
n̂ = (0.9816, −0.1908), the measured perpendicular offset of §1. The
west row does not move. Under the decagon, the moved east pads'
distance to the east band line is **0.000** for all 14 pads (baseline
as-built value against the old east line: −0.000; west row: +0.001) —
both rows are edge-reaching again, and the pad census value returns to
exactly the pre-existing JINT signature.

**As-built fanout topology** (measured on the installed board; this
determines the rework shape):

| Pad class | Pads | Connection |
|---|---|---|
| Stub + via | GND ×6 (1, 3, 5, 7, 11, 13) | 0.200 B.Cu stub from the pad centre to a via 2.05 mm inward; the stub direction is collinear with t (dot ≈ −1.000) |
| Chain | MUX_OUT_C/B/A (2, 4, 6), MUX_A2 (9), MUX_A1 (10), HALL_3V3 (14) | via ≈2.4–3.0 mm inward, then a B.Cu micro-segment staircase terminating at the pad's inner-end corner |
| Via-in-pad | MUX_EN1 (8), MUX_OUT_B (4) | a via lands inside the pad rect (local (0.360, −0.970) / (0.368, −1.331)) |
| Via-barrel | MUX_A0 (12) | F.Cu chain → via at (112.025, 85.500) whose barrel overlaps the pad's inner-end corner (centre 0.099 mm outside the rect, r 0.300) |

**Rework model** (built and verified on the scratch
`wmain-v2.kicad_pcb` = decagon + this rework):

- GND stubs: the pad-centre endpoint follows the pad; the via end is
  untouched — the stub lengthens along its own line (collinear, above).
- Chain pads: one extension segment per pad, terminal vertex →
  terminal + t (0.200, B.Cu), preserving the terminal's relative
  position against the moved pad exactly.
- Via-in-pad pads: nothing moves. Post-move, the EN1 via sits at local
  (+0.360, +1.386) and the OUT_B via at (+0.368, +1.025) — both still
  inside their pad rects (half-extents 0.40 × 2.30).
- MUX_A0: the via does **not** move. A first model (move the via,
  extend its F.Cu chain straight) **failed the pair check**: the
  straight F.Cu extension crosses an F.Cu GND route at
  (113.10–113.85, 85.10) with pair distance **0.000** — a short. The
  adopted model taps the via's B.Cu annulus in the pad's own lane: a
  0.200 B.Cu segment from the via position to via + t + 0.3·n̂, its end
  landing inside the moved pad rect. Recorded here per the
  verification invariants: the failed first model was discarded, not
  patched around.

**Verification (scratch vs installed board):**

- **Connectivity**: `conn2.py --refill` pad groups are **identical**
  for all nine affected nets (GND, MUX_OUT_C/B/A, MUX_EN1, MUX_A2,
  MUX_A1, MUX_A0, HALL_3V3) — every JINT_R pad stays in its baseline
  group.
- **Edge census**: negatives **89 → 0** (the §4 containment fix is
  preserved under the rework); sub-0.50 set = the 28 JINT pads at
  their as-built flush values and nothing else. Against the v1
  proposal scratch, the only items that change adversely are the 14
  east pads themselves (+2.355 → −0.000, the intended move); all other
  joined items are within 0.002, and the outline-only decreases match
  §4's signature (largest 0.052).
- **Copper pairs** (B.Cu, field bbox x 106–126, y 76–106; F.Cu around
  the A0 lane): no new pairs and no worsened pairs. The only pairs
  touching reworked items are the two pre-existing baseline pairs —
  GND↔MUX_OUT_B 0.202 (JINT_R.3 vs the OUT_B in-pad via) and
  GND↔MUX_EN1 0.210 (JINT_R.7 vs the EN1 in-pad via) — invariant under
  the axial slide, values unchanged. The extension segments and the
  A0 via-tap introduce no pair below 0.30.

## 10. Wing-side variants

Coincidence is preserved by construction in both variants and
verified: a Kabsch refit of Wing R pad centres onto Main's gives
rotation −11.0000° with max centre residual **0.000002 mm**; the
matched translations (Main row +t; Wing side +t in the same frame)
leave that residual unchanged. In Wing-local coordinates the matched
shift is **(+2.356, −0.000)** — exactly the board's +x axis.

**V1 — Wing R pose shift.** The Wing R board file is unchanged; the
whole board (pads, holes, keys) translates by t in assembly. Wing pads
stay flush with the Wing's inner edge (protrusion 0.658, as designed);
fabricated contact length **3.942 mm** on R (unchanged), 3.940–3.941
on L (unchanged). Case impact and P3: §12. (One Main-frame side
effect: Wing R's MH_21_1 hole moves +t against Main — §14.5.)

**V2 — Wing R pad-field shift.** Pose unchanged; the JINT field
translates (+2.356, 0.000) inside the board (modelled on the scratch
`wwing-17r-v2.kicad_pcb`):

- Via attachments mostly survive: the GND vias (local x +1.820) land
  at −0.536 after the shift, WING_EN's via at −1.049, MUX_OUT_A's at
  −0.699 — all still on their pads. The MUX_A0 via (offset −0.793)
  falls off its pad (−3.149) and must be translated with its In1
  track endpoint; the MUX_OUT_C / MUX_OUT_B track endpoints follow
  their pads. Pad-group connectivity after this model is identical to
  baseline, and the Wing edge census improves (sub-0.50 items
  19 → 6, zero items worse, the two pre-existing negatives — a GND
  via at (40.46, 115.72) — unchanged).
- **But the F.Cu pair check fails outright.** The strip immediately
  east of the field is routed: a MUX_OUT_B north–south run at
  x ≈ 41.05–41.35 (y 89.65–105.25), a GND diagonal
  (41.81, 93.64)→(43.22, 100.04) with its via, and the H_B4_RAW /
  H_B6_RAW chains at y ≈ 106.5. The baseline pads end at x = 40.743
  and clear all three; shifted pads end at 43.099 and **overlap them:
  20 zero-distance pairs** involving JINT pads 3, 5–14, plus pad 5
  overlapping the H1 footprint and near-misses at 0.047 (pad 6 vs H1)
  and 0.071 (pad 12 vs a GND via). V2 is therefore not a translation
  but a **re-route of the field-east strip** (three routes + H1
  keepout + the A0 via) in the same corner where 17R's MUX_A1/A2
  already failed to connect at 0.20 rules.
- Lap geometry under V2: the Wing pads' west ends move from
  protruding 0.658 past the inner edge (x = 36.801) to **inset
  1.698 mm** inside it (pads 2–14; pad 1 ends 0.358 mm from the
  outline's north cap edge). Wing-side edge-reaching — the property
  option B exists to preserve — is lost on the Wing side instead.
  Compensation: the Main pad becomes fully backed by the Wing board
  (cover 3.942 → **4.600**, the full pad length), and fabricated
  contact rises to 4.600 mm.
- Case impact: nil beyond §7/§12's decagon figures (pose, outline and
  keys unmoved) — verified by re-running the envelope recipe with the
  decagon and baseline Wings: span 289.41 × 139.07, envelope
  31,509 mm², rim 1.200 on all boards, identical to §7.

## 11. Revised outline check (v2)

The polygon is v1's decagon, unchanged: **10 segments, shortest
22.646 mm** (the two D→V diagonals), every segment at or above its R2
minimum with ≥ +0.520 mm margin; **R1 symdiff 0.00 mm²** by
construction. What v2 changes is the band-edge condition the PO asked
for: **both band segments now pass through their pad rows' outer
ends** — east pad-rect distance to the east band line 0.000 (was
2.355 inset in v1), west 0.001. JINT re-verification: coincidence
residual 0.000002 mm (centres, §10); fabricated contact R 3.942 (V1)
or 4.600 (V2), L 3.940–3.941 — the ≈3.94 mm/pad design figure holds
on both sides under the recommended variant, and the joint's
electrical geometry (coincidence, lap, per-pad contact) is otherwise
identical to the as-designed interface.

## 12. Case impact of the recommended variant (V1)

Recipe as §7 (validated again: it reproduces the built case's
289.41 × 139.07 / 31,353 / rim 1.197 on the current inputs). With the
decagon Main and Wing R + keys shifted by t_asm = (+2.313, −0.450):

| Quantity | V2 variant (= §7) | V1 (recommended) |
|---|---|---|
| Case span | 289.41 × 139.07 | **291.72 × 139.07** (+2.31 east) |
| Envelope area | 31,509 mm² | **31,767 mm²** (+258) |
| Rim (all boards) | 1.200 | **1.200**, with the east wall moved 143.55 → 145.86 |
| Wing R asm east extreme | 140.16 | 142.47 |

The east wall move is not optional: with the wall left at 143.55 the
recipe's rim for the shifted Wing R collapses to **0.000** (the Wing
would sit in the wall). Moving the wall by the same +2.31 restores
the 1.200 floor everywhere. Consequential case-pass items, all of the
same re-derivation class as the Main seat re-cut already entailed by
v1: Wing R seats and hole bosses translate by t_asm (hole poses move
with the board; bosses are case-side), Wing R plate cutouts follow
its keys, and the USB pocket / Fly translate east with the wall
(their relation — wall face vs envelope — is preserved). North flush
and the trackpad island are untouched.

**P3 under V1** (Wing R tip vs the battery cells, re-measured with
the §7-validated inputs; cells r 7.25 at X −16.5 / 0 / +16.5,
Y −33.62): plan overlap **80.24 → 75.40 mm²** (east cell unchanged
75.02; centre cell 5.22 → 0.38), i.e. ≈96 → **≈90 mm³**. The tip
vertex moves (3.83, −30.63) → (6.14, −31.08). V1 slightly reduces
P3 but does **not** resolve it — the Wing tips still cut the outer
cells, and the P3 fix remains a separate PO decision, unaffected in
kind by this variant choice.

## 13. Recommendation: V1 (Wing R pose shift)

1. **Board risk**: V1 changes no routing on any board — the Main
   rework of §9 is common to both variants, and Wing R's file is
   untouched. V2 shorts against three F.Cu routes as a rigid shift
   and is only realisable as a Wing fanout redesign (§10), on the
   board whose field corner already carries the unconnected
   MUX_A1/A2 residual.
2. **The property being bought**: option B is about edge-reaching.
   V1 keeps it on both boards (Main rows flush; Wing pads flush with
   the Wing edge, contact 3.942 as designed). V2 restores it on Main
   but surrenders it on the Wing (inset 1.698) — it moves the v1
   defect across the joint rather than removing it.
3. **Cost placement**: V1's costs land in the case pass (span
   +2.31 mm, envelope +258 mm², wall/pocket/seat re-derivation) that
   the decagon already requires; V2's costs land in board routing,
   the project's scarcest resource, for a contact gain (3.942 →
   4.600) over a figure that was already accepted in the design.

## 14. What adoption of v2 (V1) would entail

1. Main board pass: install the decagon outline **and** the §9 east
   row rework (row +t, stub lengthening, six chain extensions, the
   A0 B.Cu via-tap) in one pass, gated on the §9 verifications
   (connectivity identical, census negatives 0, no new field pairs).
2. Wing R: **no board change**. Its assembly pose translates by
   t_asm = (+2.313, −0.450); Wing L and Main poses are unchanged.
   (The assembly datum / case inputs must record the shifted pose.)
3. Case pass: Main seat re-cut (v1 §8.4) **plus** the east wall move
   to 145.86 with the USB pocket, Wing R seats/bosses and plate
   cutouts re-derived at the shifted pose (§12).
4. P3 stays open exactly as before (slightly reduced, §12); the
   Wing-tip trim decision is still the PO's to make.
5. O2's R-side MH_21 hole moves with Wing R: its Main-frame centre
   goes (125.384, 115.404) → (127.697, 114.954), centre-to-edge under
   the decagon 6.942 → **4.870** (hole-edge clearance 4.02; the L
   hole, pose unchanged, sits at 4.856) — still fully on-board. If
   the optional F.Cu keepout (O2) is added at adoption, its
   feasibility must be re-measured at the new centre (the 2.858 mm
   clearance of §6 was measured at the old one).
