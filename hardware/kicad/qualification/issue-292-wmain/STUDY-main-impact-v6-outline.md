# STUDY — Main-board impact of the adopted v6 outline, and relocation plan

**Status.** Study only — no board or case geometry was changed.
Board: `wmain.kicad_pcb` as saved on `interface-overlap-solder`
tip `c22449281` (D-070 decagon install, sha256 `e7e9865b…`).
Case outline: the PO-adopted v6 south boundary on
`case-redesign-overlap` tip `baa56b42f`
(`hardware/case/issue-overlap-redesign/render_north_battery_south_curve_v6.py`).
Figure: `study-main-impact-v6.png` (this directory).
Board coordinates throughout (mm); asm = board − (100, 70).

**Method.** Main's new outline = the v6 case outline inset by the
5.20 mm housing offset (wall 2.0 + rim 3.2, the basis of the v4–v6
studies), with the south boundary following that inset curve across
the full width and all other edges unchanged from the decagon. The
**cut** is current-board ∖ new-outline; the **gain** is the strip
where the inset curve sits south of the current south edge.
Inventory is geometric, from the as-saved board (pcbnew effective
shapes; zone fills as saved). Connectivity is a pad-level graph
(pads + tracks + vias + zone fills, layer-aware, touching =
connected), computed before and after clipping every item to the
new outline. Planning basis: a pad or via touched by the cut is
lost; a cut track's on-board remnants still conduct. Free space is
recomputed with the AUDIT-main-free-space method (Metrics A/B) on
the new outline, all current items clipped to it.

## 1. The new outline in numbers

| | Current (decagon) | New |
|---|---|---|
| Area | 3,740.12 mm² | **3,126.65 mm²** |
| Cut | — | **632.02 mm²** = 2 × 316.01 (mirror-symmetric corners) |
| Gain | — | **18.55 mm²**, x 91.29–108.71, max depth 1.59 (south edge reaches y 142.70 at centre) |
| Span | 75.000 × 66.379 | 75.000 wide; north edge unchanged (y 74.734); south max 142.70 |
| Symmetry (R1) | symdiff 0 | **symdiff 0.0000 mm²** about x = 100 — preserved |

The new south boundary is the inset of the adopted curve: a
circular arc R 24.7 about the trackpad centre (100, 118) at the
centre, Hermite blends, then the insets of the P1/P5→terminus
straights. Note for the record: this edge is curve-defined by the
PO's adoption, an exception of the same family as the case's
semicircle/south curve; D-070's R2 straight-segment rule continues
to hold on every other edge. The cut boundary meets the west/east
band lines at y ≈ 120.1 (W) / 118.0 (E) and the south edge's
straight runs at x ≈ 91.3 / 108.7.

## 2. What the cut removes or touches

### 2.1 Footprints

**Removed outright (7)** — every pad in the cut:

| Ref | At (board) | What is lost |
|---|---|---|
| H2 / H3 | (68.11, 134.4) / (131.89, 134.4) | Main's south fixing holes, ⌀2.2; centres lie **10.39 mm** south of the new edge — the holes and their 5×5 reservations are entirely in the cut |
| JBATT | (124.0, 134.5) | the battery input land — VBAT+ and GND pads both removed |
| CHIN | (126.9, 128.5) | SYS_3V3 / GND |
| CHOUT | (128.5, 127.5) | HALL_3V3 / GND |
| RPD1 | (130.22, 128.18) | HALL_PWR_EN pull-down |
| TP3 | (128.8, 130.5) | HALL_3V3 test point |

**Destroyed or straddling (10)** — displaced in practice:

| Ref | Damage |
|---|---|
| **U1** (module, (75.75, 124.85)) | South pad row 65–72 (no-net) removed, pad 73 grazed; **GND pad 7 cut 59 %**; USB_DP pad 8 sits **0.033 mm** from the new edge, USB_DM pad 10 at 0.433, MUX_A1 pad 6 at 0.284 (edge rule 0.50). The module cannot stay. |
| **U3** (124.5, 128.8) | Pads 2, 3, 4, 5, 6 removed (GND, HALL_PWR_EN, HALL_3V3), pad 1 (SYS_3V3) cut 69 % — the hall-power switch is gone. |
| U4 (119.0, 132.0) | Pads 4/5 cut 46 % / 3 %; PAD_3V3 pad 6 at 0.273 from the edge. |
| RPD2 / RPD3 | Signal pads (MUX_EN0 / MUX_EN1) removed; GND pads cut 12 % / 99.8 %. |
| RVG (125.5, 126.3) | VBAT_GATE_M pad removed; VBAT_GATE pad grazed. |
| RVPD (121.5, 130.2) | GND pad cut 98 %; VBAT_GATE pad at 0.202 from the edge. |
| CFC (127.9, 123.4) | ADC_C pad cut 44 %. |
| SW1 (84.5, 134.5) | BTN pad grazed 1.4 % (0.23 mm of copper) — small, but §5.4 shows no in-place slide repairs it. |
| JSWD (110.5, 135.99) | Pads survive (worst 0.473 mm from the edge — 0.027 under the 0.50 rule); the TC2050 courtyard crosses the edge by 2.32 mm² at its SE corner. |

D2 (121.5, 124.8): pads fully safe; only its KiCad bounding box
(silk extents) crosses — it stays. Every other footprint is
untouched. **The JINT pad fields are untouched**: all 28 pads
intact, the nearest pad ≥ 24.65 mm from the cut; contact geometry
(R 3.942 / L 3.940 mm per pad) unchanged, and the fields do not
move. Wing MH_21_1 (both sides) stays on board, 4.869 mm from the
new edge (was 4.870 from the old — unchanged).

### 2.2 Vias, tracks, zones, rule areas

- **Vias: 20 touched** — 13 removed (GND ×7, PAD_SCL, MUX_A1,
  SYS_3V3, VBAT_GATE_M, ADC_A, VBAT+ — one each), 2 cut (GND, at
  U1's SW corner), 5 inside but < 0.50 mm from the new edge
  (GND ×2 at (128.68, 123.0) / (128.29, 123.4), SYS_3V3, USB_DP,
  USB_DM — the last two are U1's escape vias and move with it).
- **Tracks: 134 segments touched** across 12 nets — ≈ 60.5 mm
  removed outright and ≈ 26.5 mm in partially cut segments.
  Largest losses: HALL_3V3 16.9 mm removed, ADC_A 9.6, GND 9.3,
  MUX_A1 5.4 (+3.5 cut), ADC_B 5.1 (+3.9), HALL_PWR_EN 4.2 (+2.0).
- **GND pour (In1)**: loses 282.2 mm² (10.9 % of its fill) at the
  two corners but remains **one connected piece** (2,297.4 mm²).
- **Rule areas**: `ANTENNA_KEEP_OUT` 94.8 % cut (all instances);
  `MODULE_FIELD_FINE` 24.8 % cut; the H2/H3 `HOLE_RESERVATION`s
  removed with the holes (H1's stays); `TRACKPAD_KEEP_OUT`
  untouched — the disc remains fully on board, 4.70 mm from the
  cut. No standalone silk/fab drawings fall in the cut.

## 3. Connectivity impact (pad level)

Before: 45 nets, every net one group (matches the D-070 gate).
After the cut, **12 nets are affected**:

**Split into two groups (4)** — a live path is severed:

| Net | Separated |
|---|---|
| ADC_A | U1.48 ‖ CFA.1, RFA.2 |
| ADC_B | U1.46 ‖ CFB.1, RFB.2 |
| MUX_A1 | U1.6 ‖ JINT_R.10, JINT_L.10 |
| PAD_SCL | U1.3 ‖ JPAD.3, RPU1.2 |

**GND** falls into 5 pad groups — but the plane itself is one
piece (§2.2); the splits are the displaced parts' remnant pads
(RPD2.2 / RPD3.2, RVPD.2) and U1.1 / U1.7, whose corner GND vias
are removed. All re-tie when U1 and the cluster are re-placed.

**Pads lost with displaced parts (7 nets)** — the remaining pads
stay mutually connected, but the net loses its source or a member:
HALL_3V3 loses U3.6, CHOUT.1, TP3.1 (only JINT_R.14 / JINT_L.14
remain — the net has no source until U3 is re-placed);
HALL_PWR_EN loses U3.3, RPD1.1 (only U1.15 remains); VBAT+ loses
JBATT.1, the input land itself; VBAT_GATE_M loses RVG.1;
SYS_3V3 loses CHIN.1 (U3.1 damaged); MUX_EN0 / MUX_EN1 lose their
pull-downs RPD2.1 / RPD3.1. ADC_C keeps its connection but CFC.1
is 44 % cut.

**Hard flags.** (i) HALL_3V3: its source (U3) is displaced and its
distribution crosses to both Wings' pin 14 — re-run from the
cluster's new home. (ii) ADC_A/B/C: long east↔west sense runs;
both ends move (cluster north, U1 north), so they are re-laid
across the centre — copper under the trackpad disc is permitted,
as today. (iii) U1's antenna keep-out cannot be carried whole:
at the module position that clears the pads (§5.2) the keep-out's
SW corner still crosses the new edge, and clearing the keep-out
alone would need a ≥ 10.6 mm slide, which the disc rim and the
north circuitry forbid. Disposition proposed in §5.2. No net is
unroutable in principle: every affected net's endpoints sit on
parts that stay or are re-placed in §5, in regions with measured
placement space (§4).

## 4. Free space on the new outline, and the north question

Recomputed (AUDIT method, current items clipped to the new
outline — i.e. before any relocation):

| Metric | Before (decagon) | After (new outline) |
|---|---|---|
| A (all-layer copper-free) | 560.59 mm² | **409.00 mm²** |
| B (top-side placement) | 1,220.83 mm² | **838.92 mm²** |
| Largest rect A | 12.2 × 5.5 (north strip) | **12.1 × 5.8** @ x 104.61–116.71, y 75.23–81.03 |
| Largest rect B | 13.8 × 5.5 (north strip) | **13.8 × 5.8** @ x 83.31–97.11, y 75.23–81.03 |

Other pockets: east field — B part 117.1 mm² with a 5.8 × 5.8
rect @ (120.11, 110.43) and A rect 4.1 × 4.1 @ (121.71, 110.33);
south field reduced to strips (A 8.0 × 2.7, B 10.9 × 3.3, both at
y ≈ 138.2–141.0); west field B rect 5.3 × 4.4 @ (70.61, 110.03)
(inside the lap band — not placement space). The centre-south
gain (18.55 mm², ≤ 1.59 deep) is edge relief for the JSWD/SW1
area, not a placement pocket.

**The north, verified.** The PO's direction was to use the north
that this package opens. Measured, it does not open for Main:

- The vacated battery bay is case volume: cavity 56.5 × 60.0
  ≈ 3,390 mm² of case floor — but the **power board stays in it**
  (52.5 × 58.0 ≈ 3,045 mm² footprint, top Z 0.15; the north-row
  leads run to it), the shelf and hinge stay above it, and the
  bay's south wall (face at asm y −0.37) plus the hinge webs
  (reaching asm y +2.13, + 0.40 running clearance, at |x| ≤ 10.9)
  remain standing between the bay and Main.
- Main's north edge (asm y 4.734) could advance at most **1.4 mm**
  over the centre (hinge webs + the 1.2 rim floor) and 3.9 mm at
  the flanks — and the flanks are the decagon shoulders, which
  face the trackpad island and the Wing tips (AUDIT §4: growth
  collides). A compliant advance is a ≈ 26 × 1.4 mm strip behind
  which H1's reservation already sits; it hosts nothing in the
  relocation set.

So the plan below uses what is actually available: the **east
band** (the cluster's own north), **U1's column slack** (a 5.5 mm
slide), the **pre-existing north-strip pockets** (the only
5 × 5-capable space on the board — for H2/H3), and the
centre-south gain as edge relief. The one place the package's
north genuinely touches Main is the battery feed itself — see
the JBATT option in §5.3.

## 5. Relocation plan

### 5.1 H2/H3 → the north strip: (86.5, 78.5) / (113.5, 78.5)

A grid search over the whole new board (0.25 mm grid, symmetric
pairs, full rule set: 5 × 5 reservation inside Metric-A free
space, drill-to-copper ≥ 0.25, drill-to-edge ≥ 0.50,
drill-to-drill ≥ 0.25, no disc / antenna / MH21-clearance /
H1-reservation overlap) finds **80 feasible positions — all in
the north strip** (y 76–82). Shrinking the reservation to
4.5 × 4.5 or 4.0 × 4.0 (a D-067-style relaxation) changes only
the count (142 / 219); the rim and south still have **none** —
the binding constraints there are copper, the disc and the
bands, not the reservation size. Proposed pair, board
(86.5, 78.5) / (113.5, 78.5) = asm (∓13.5, 8.5): symmetric ✓;
drill-to-copper 2.481, drill-to-edge 2.666, 13.52 mm from H1 —
all far above the floors. Case side: bosses relocate to the
centre infill at asm (∓13.5, 8.5), south of the bay wall and
clear of the hinge-web bands (|x| ≤ 10.9); the two corner bosses
are deleted. **Flag (mechanical):** all three Main fixings
(H1 + H2′/H3′) then sit in the north half, within y 8.5–9.3 asm;
the south — now a free curve — is held only by the tray seating
and the JINT laps. If that is not acceptable, the alternative is
not another hole position (there is none) but a case-side
seating/ledge answer for the south edge, to be taken up in the
case follow-up.

### 5.2 U1 (module) → north 5.5 mm: centre (75.75, 119.35)

Sliding U1 north along its own column: at Δ = 5.5 mm every pad
clears the new edge by ≥ 0.50 (at 5.0 the south row still
violates). CVCC1 / CVCC2 — the module's own VCC caps at
(76.5, 118.3) / (71.8, 118.6) — are exactly what the module
would land on, so they move with it; the translated field
(11.6 × 9.85 → y 114.4–124.3) collides with no other courtyard,
and the pads stay clear of the trackpad disc (module east edge
79.65 < disc west rim 80.0). `MODULE_FIELD_FINE` moves with the
module. `ANTENNA_KEEP_OUT` moves too, with the §3 disposition:
redraw it clipped to the new outline — its off-board part is
vacuous (no board, no copper), its on-board part must stay
copper-free in the re-layout, which includes re-laying U1's SW
escape fanout (the PAD_SCL / MUX_A1 / ADC_A vias at
(73.05, 126.35), (72.9, 125.55), (77.03, 129.8) fall in the moved
keep-out / cut zone and are re-placed with the reroute). The
module's B-side fanout must stay out of `MH21_L_CLEARANCE`
(x 70.71–73.91, y 113.32–116.52) — the moved field's north-west
corner reaches into its y-range on the F side only. USB_DP/DM,
PAD_SCL/SDA, MUX_A1 and ADC_A/B escapes re-run from the module's
new position; J4 (USB) is north of the module, so the USB pair's
run shortens its south detour.

### 5.3 The east power cluster → the east band, y 104–122

U3, U4, JBATT, CHIN, CHOUT, RPD1, RPD2, RPD3, RVG, RVPD, TP3 and
CFC move ≈ 12–18 mm north into the east band (x 112–134,
y 104–122), joining RFA/RFB/RFC (already at y 119.5) — the same
circuit neighbourhood (ADC sense + hall power + battery front
end). The band currently holds no other footprints; measured
placement space: Metric-B part 117.1 mm² plus the 5.8 × 5.8 rim
pocket (Metric-A fragmentation there is from In2 tracks that
themselves move in this reroute). All cluster lands are small
(pad unions 1.1–2.2 mm² each, 19.7 mm² total; largest land field
2.71 × 2.45) — the fit is a re-layout task, not a space
discovery. The two edge-risk GND vias at (128.68, 123.0) /
(128.29, 123.4) and the SYS_3V3 via at (123.7, 127.6) are
re-tied inside the same re-layout. **JBATT option:** instead of
the band, the battery land can take the north-edge slot at
≈ (107.5, 78.2) (the 6.4 mm-wide Metric-A remnant between H1's
reservation and the H3′ square) — the shortest battery lead to
the power board in the bay, and the one place the package's
north opening is real for Main. Cost: it separates JBATT from
its front-end parts and crowds the north strip. Study
recommendation: keep the cluster together in the east band;
take the JBATT-north option only if lead length is judged to
matter more.

### 5.4 SW1 → rotated 90°, south centre (95.0, 140.0)

No translation of SW1 in its current orientation satisfies the
edge rule and the trackpad disc together (grid-searched
dx −2…+3, dy −1.5…+0.5: the disc's SE rim and the rising edge
form a vise — north/east feed the disc, south/west feed the
edge). Rotated 90° in place also fails (disc corner graze at
every edge-legal position). Rotated 90° at the south centre it
fits with margin: centre (95.0, 140.0) gives edge margin 1.53,
disc distance 1.29, no pad collisions; a feasible window runs
eastward from x ≈ 94 along y 139–141, inside the gain strip's
shelter. Case-side consequence to record: the button then sits
at the trackpad island's south rim (asm (−5, 70)) — which pairs
naturally with the cover-notch plunger form and effectively
informs the still-open SW1 form decision; the side-wall flush
form has no verified land site on the new outline.

### 5.5 JSWD → north 2.0 mm: centre (110.5, 133.99)

At Δ = 2.0 mm north: worst pad 2.033 mm from the edge, courtyard
fully on board (at 1.5 mm a 0.086 mm² courtyard graze remains),
no pad collisions. The SWD land pattern is otherwise unchanged.

### 5.6 Reroutes

All cut tracks re-run in the implementation pass. Channels: the
vacated north part of U1's old field, the east band, and the
south-centre strip. VBAT+ / VBAT_GATE(_M) are local to the
cluster + U1.27 and re-close once §5.2/§5.3 land. Estimated
scope from §2.2: ≈ 87 mm of track to re-lay across 12 nets,
plus 13 vias to re-place.

## 6. Effects summary

- **Connectivity:** all 45 nets remain connectable after §5 —
  every split net's endpoints are on parts that stay or are
  re-placed, and no net loses its only pad. Hardest:
  HALL_3V3 distribution, the ADC crossings, the antenna
  keep-out redraw (§3).
- **JINT / Wing contact:** untouched — fields do not move,
  pads ≥ 24.65 mm from the cut, contact per pad unchanged.
- **Symmetry (R1):** outline symdiff 0.0000; holes = H1 on the
  axis + the H2′/H3′ mirror pair ✓. Parts placement was never
  mirror-symmetric (module west, power east) and §5 keeps that
  structure; SW1 moves from asm x −15.5 to −5, nearer the axis.
- **Trackpad disc:** fully preserved; the 12-pin FFC site
  question is unaffected (the disc rim's occupancy is unchanged
  except U1's slide, which is west of the disc and does not
  approach it).
- **Case side:** H2/H3 bosses move to asm (∓13.5, 8.5) and the
  corner bosses are deleted (fixing-triangle flag, §5.1); SW1's
  case counterpart moves to the island's south rim (§5.4);
  JSWD's relief shifts 2.0 mm north with the land. Nothing else
  in §5 touches a case feature.
- **P3 / battery:** unaffected by this study's moves — the
  north-row package already resolves P3; §5.3's JBATT option is
  the only interaction, and it is optional.

## 7. For the implementation pass

1. Re-lay out in this order: outline → H2′/H3′ + reservations →
   U1 group slide (module, CVCC1/2, field, keep-out redraw) →
   east-band cluster → SW1 rotation → JSWD nudge → full reroute
   of the 12 affected nets → gate (the D-070 gate plus the
   containment check; add a pad-to-new-edge ≥ 0.50 check, which
   is what JSWD/U1 violated marginally here).
2. Decide the two flagged items: the all-north fixing triangle
   (§5.1) and SW1's form against its new site (§5.4).
3. The case follow-up must move the two bosses, delete the
   corner bosses, and re-check the shelf swing against Main's
   unchanged north edge (no advance is proposed).
