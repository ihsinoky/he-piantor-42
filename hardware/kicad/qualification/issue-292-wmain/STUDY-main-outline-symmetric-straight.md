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
3. Optionally add the R-side MH_21 F.Cu keepout at the hole's actual
   position (O2) in the same board pass.
4. Follow-up case pass: re-cut the Main seat to the new outline
   (envelope/rim already verified in §7).

If the proposal is **not** adopted, §4's notch-copper finding still
stands and needs its own fix before the Main board can be ordered.
