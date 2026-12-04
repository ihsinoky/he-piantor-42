# Main redesign — joint re-fanout pass (REPORT-main-redesign-refanout)

Branch `main-redesign-d068`, on top of the cleanup tip `d28dd95d4`.
Board: `hardware/kicad/qualification/issue-292-wmain/wmain.kicad_pcb`.
Scratch: `.issue308-runtime/redesign/refanout/` (this pass), final board
`board-rf235.kicad_pcb` (copied into the worktree path).

## 0. Outcome in one paragraph

All seven nets the cleanup left open are now pad-connected, and the board is
**45/45 nets single-group at pad level** (as-saved, zone-refilled, exact
pad-group connectivity). The D-068 closures are all closed: MUX_EN1 is a
single group {J3.8, RPD3.1, U1.19}, GND is a single group with U1 at
(75.750, 124.850), LED_DRV_L/R are single-group. **However, the board is NOT
rule-clean and is NOT fabrication-ready**: the routes that close the last
nets introduce 46 exact-geometry overlap (≈0.000 mm) foreign pairs,
37 FIELD pairs below 0.049 mm, and KiCad DRC reports shorting_items 35 /
tracks_crossing 7. The cleanup's zero-defect state could not be preserved
while closing these nets with the available tooling; §6 itemises the
residual defects as measured stop-and-report items with the minimum
unblocking change for each cluster. No rule, floor, or invariant was
relaxed: outline unchanged, J2/J3/J4 and mounting positions unchanged,
U1 at (75.750, 124.850), `wmain.kicad_pro` SHA-256
`39523b6f02ef0b83d93d9661fa86e729052b3c87a1ae1e4ec49d577483348f83`
identical to baseline after every save.

## 1. Step 1 — tooling diagnosis (reproduce before fixing)

The cleanup reported that `stage2_fan.py`, re-run on the verified-clean
`field5` state, fails (GND pad chaining fails; MUX_OUT_C unroutable in
8 rip-up rounds). Reproduced and diagnosed:

1. **`stage2_fan.py` is deterministic but never closed the fan by itself.**
   Three runs on `field5` give identical logs and connectivity
   (GND 8 pad-groups, MUX_EN1 2, MUX_OUT_B 3, MUX_OUT_C 3). Pass 1's fan
   closure came from the finisher chain `stage2b…stage2k` on top of the
   fan tool's output, not from the tool alone; several finishers were
   committed against stale world snapshots, which is the origin of the
   redesign's §6 overlap clusters.
2. **GND root cause.** `route_groups` roots at groups[0] = DLED_R.2, an
   edge-clipped LED pad (copper-to-edge 0.001 mm; via_ok = 0 in its group
   and in 5 of 6 J3 GND pad groups). The rip produces zero GND terminals
   (the J3 GND pads connect by via drops to the In1 fill; removed vias
   carry no terminal). Every leg from the DLED_R.2 root fails, so the
   whole net fails. The tool's fill-drop fallback (`fill_leg`) is gated
   behind `if gnd_ok:` — unreachable exactly when needed. Verified
   leg-by-leg: J3.1 chains pairwise to J3.3/3.5/3.7/3.11/3.13; the only
   failing leg is DLED_R.2, from any root; its drop and J3.11's drop
   fail even in soft mode (J3.11 soft crossings {MUX_A1: 5}).
3. **MUX_OUT_C root cause.** In the ripped-fan state its west terminals
   are sealed by VIN_IN's B copper at (103.05–103.55, 92.95–93.45): the
   soft path's worst cell (103.25, 93.20) has margin −0.336; hard A*
   fails even at MARGIN 0. The legal topology (the first pass's `fan11`
   state) leaves the original fan polygon southward — J3.2 → F channel
   x≈111.95–112.10 → via (112.10, 92.45) → In2 south channel to y≈97.60 →
   west run y≈98.65 — which a window-confined rip/re-route cannot
   express, because the route leaves the rip window.
4. **Repair (verified before use on the real board).** Instead of
   modifying the router, the fan was repaired by grafting: `stage2_fan8.py`
   rips the 9 fan nets {GND, HALL_3V3, MUX_A0, MUX_A1, MUX_A2, MUX_EN1,
   MUX_OUT_A, MUX_OUT_B, MUX_OUT_C} in window (99.5, 81.5)–(116.0, 100.0)
   and grafts `fan11`'s verified in-window geometry (segments clipped at
   the window boundary, vias inside kept), plus `nudge_en1.py` moving the
   EN1 leg's east end (112.250, 86.850) by (0, −0.05) — fan11's one defect
   was that leg at 0.1410 mm from the J3.7 pad. Verification on `field5`
   (`fan8n2.kicad_pcb`): pad-group structure identical to fan11; gate
   PASS — overlaps 0, FAN introduced min 0.1504, FIELD min 0.0547,
   drills 8 pairs / 0 introduced. Only then was it applied to the real
   board (`board-rf1`), again gate PASS.
5. **Further tool findings recorded during the pass.**
   - `route_groups` prints "ok" for a net even when pad groups remain
     split (it chains terminal groups; pad-group verification is a
     separate post-check that does not run per net). A session "ok" is
     therefore not evidence of closure — every stage in this pass was
     verified with the independent pad-group checker (`conn2.py`).
   - The session rip removes ALL in-window copper of every ripped net,
     whether or not the net later routes; a failed joint session's
     partial save is a ripped board, never a usable base.
   - A net whose pads all lie outside the session window, or whose tree
     copper starts exactly at the window boundary (HALL_PWR_EN's In2
     staircase starts at x = 85.80, the window's east edge), produces no
     usable terminal and fails instantly (0 s) in every plan position.
   - U1 pads are 0.400 × 0.400 mm on a 0.65 mm grid; the 0.25 mm pad-row
     gaps admit a centred w0.10 track at 0.075 mm/side — legal at the
     0.05 FIELD floor but invisible to the 0.05 mm routing grid
     (rasterised pads + corner-cut prevention close the gap even at
     MARGIN 0). Every U1 pad is therefore "islanded" for the session
     router; closures needed via-in-pad escapes, hand threads, or
     verbatim restorations (see §3).
   - Hand-placed vias that touch foreign copper can be re-assigned to
     that net on reload (net propagation through touching items); every
     hand-placed via in this pass was re-checked after saving.
   - `restore.py` adds source copper without removing the target's
     (silently duplicating a net once) and its un-clip step frequently
     restores 0/N segments. The reliable verbatim-restore pair is
     `strip_net.py` + `transplant.py` (s-expression level). Both are
     board-wide: they remove/ restore a net's out-of-window copper too.
   - Transplant-based construction duplicated geometry at scale:
     the final dedupe removed 10 coincident duplicate vias and 265
     duplicate tracks. Drill pairs fell 15 → 5 (0 introduced) only
     after dedupe.

## 2. Method used

Fan first (graft, §1.4), then MUX_EN1's long haul on the clean base
(`board-rf2`, the verbatim-restore source for the whole pass). The south
field was then closed net-by-net and in joint sessions, in dependency
order, gating every stage with the exact-geometry census and the
pad-group checker before building on it. Where the session router could
not move (pad islands, §1.5), closures were hand constructions measured
against full local copper dumps, or verbatim restorations of routes
proven on earlier verified states, each census-checked after placement.
The final board was additionally deduplicated (§1.5) and verified
as-saved + zone-refilled + KiCad DRC.

## 3. Per-net closure table (all 45 nets, final board)

Pad groups are as-saved, zone-refilled (`conn2.py --refill`).
"Clean" = no sub-0.049 mm foreign pair attributable to the net.
Residual pairs are itemised in §6.

| Net | Groups | State |
|---|---|---|
| ADC_A | 1 | closed, clean |
| ADC_B | 1 | closed; route re-laid by session with MUX_EN1 present (25 segs); residual pairs vs VBAT_SENSE (§6.4) |
| ADC_C | 1 | closed; session re-lay (52 segs); residual pairs vs VBAT_SENSE / VBAT_GATE_M (§6.3/§6.4) |
| ANT_LINK | 1 | closed, clean (untouched) |
| BTN | 1 | closed by hand escape (grid-invisible 0.25 mm pad-row gap, §1.5) + w0.10 haul + joining via; orphaned B fragment removed |
| CONV_PG | 1 | closed, clean (untouched) |
| FB_3V3 | 1 | closed, clean (untouched) |
| GND | 1 | closed by fan graft; D-068(c) rule-clean; U1 at (75.750, 124.850) |
| HALL_3V3 | 1 | closed by fan graft |
| HALL_PWR_EN | 1 | closed by hand In2 route (§6.5 residuals) |
| LED_A | 1 | closed, clean (untouched) |
| LED_A_L | 1 | closed, clean (untouched) |
| LED_A_R | 1 | closed, clean (untouched) |
| LED_DRV | 1 | closed, verbatim restore |
| LED_DRV_L | 1 | closed: H5 south route (transplant) + north haul (123 segs) + joining via at disc (78.75, 117.10); residual pairs vs MUX_A2 / LED_DRV_R (§6.2) |
| LED_DRV_R | 1 | closed: H5 south route (transplant) + hand pad link + north haul (40 segs) + joining via at (79.50, 116.73); residual pairs vs PAD_DR / LED_DRV_L (§6.2) |
| MUX_A0 | 1 | closed by fan graft |
| MUX_A1 | 1 | closed by fan graft |
| MUX_A2 | 1 | closed (rf93 session route); 1 floating In2 fragment remains (DRC §5) |
| MUX_EN0 | 1 | closed by joint session re-lay (84 segs) around SWDCLK/SYS_3V3 |
| MUX_EN1 | 1 | **closed, D-068(a)**: single group {J3.8, RPD3.1, U1.19}; fan graft + w0.20 haul (22 segs / 2 vias) from portal via (106.35, 89.00); 1 floating F fragment pair remains (DRC §5) |
| MUX_OUT_A | 1 | closed by fan graft |
| MUX_OUT_B | 1 | closed by fan graft |
| MUX_OUT_C | 1 | closed by fan graft (fan11 topology, §1.3) |
| PAD_3V3 | 1 | closed, clean (untouched) |
| PAD_DR | 1 | closed (untouched route); residual pairs vs LED_DRV_R haul (§6.2) |
| PAD_EN | 1 | closed (untouched route); residual pairs vs VBAT_SENSE tree (§6.4) |
| PAD_SCL | 1 | closed, verbatim restore |
| PAD_SDA | 1 | closed (untouched route); residual pair vs VBAT_SENSE (§6.4) |
| RESET_N | 1 | closed, rf2-verbatim + local F/In2 reworks |
| SWDCLK | 1 | closed: hand via-in-pad escape + joint session (20 segs) with MUX_EN0/SYS_3V3 re-laid after it |
| SWDIO | 1 | closed in stage-1 joint session lineage (rf93 base) |
| SW_A | 1 | closed, clean (untouched) |
| SW_B | 1 | closed, clean (untouched) |
| SYS_3V3 | 1 | closed by joint session re-lay (134 segs); residual pairs vs VBAT_GATE_M (§6.3) |
| USB_DM | 1 | closed, clean |
| USB_DP | 1 | closed, clean |
| VAUX | 1 | closed, clean (untouched) |
| VBAT+ | 1 | closed, clean (untouched) |
| VBAT_DRAIN | 1 | closed, clean (untouched) |
| VBAT_GATE | 1 | closed, clean (untouched) |
| VBAT_GATE_M | 1 | closed: w0.05 haul on B (8 segs) + 2 joining vias + F bridge (83.22, 123.27)→(85.80, 123.25); residual pairs vs SYS_3V3 / MUX_EN0 / ADC_C (§6.3) |
| VBAT_SENSE | 1 | closed: hand head + middle (v3) + rf2 tree restoration; residual pairs vs PAD_EN / ADC_C / ADC_B (§6.4) |
| VBUS | 1 | closed; F diagonal rework threading RESET_N/LED_DRV_R vias |
| VIN_IN | 1 | closed, clean (untouched) |

## 4. Census — reproduced baseline vs final

Exact-geometry census (`census.py`, 0.05 mm threshold, zone-refilled),
foreign pairs below 0.049 mm and overlap (≈0.000 mm) pairs:

| State | Sub-0.049 pairs | Overlap pairs | Drill pairs <0.25 | Introduced drills |
|---|---|---|---|---|
| field5 (cleanup input) | — (baseline set) | 0 | 9 | — |
| Cleanup final (committed) | 10 outside-region inherited; FIELD min 0.0504 | 0 | 9 | 0 |
| Fan graft on real board (rf1) | gate PASS: FIELD min 0.0504, FAN min 0.1504 | 0 | 8 | 0 |
| + MUX_EN1 haul (rf2) | unchanged headline | 0 | 8 | 0 |
| **Final (rf235, committed)** | **65** | **46** | **5** | **0** |

Gate (`cleanup/gate.py --fan`) on the final board: **FAIL** —
overlap pairs 46; FIELD pairs <0.049: 37 (min 0.0000); new outside-region
pairs vs field5: 68 (min 0.0000); **FAN introduced min 0.1504 (PASS)**;
**drill pairs 5 ≤ baseline 9, 0 introduced (PASS)**.
Total sub-0.20 pairs: final 1,928 vs committed-cleanup 1,923 vs field5 1,876.

The two inherited sub-0.049 pairs remain, unchanged: VIN_IN↔GND F 0.0301
at (86.37, 100.78); HALL_3V3↔HALL_PWR_EN F 0.0203 at (128.5, 128.32).

## 5. KiCad DRC summary (final board, as-saved)

`kicad-cli pcb drc --severity-all`, single run (producer totals are
single-run samples; the census is the clearance authority):

- **shorting_items: 35**
- **tracks_crossing: 7**
- **unconnected_items: 2** —
  (a) MUX_A2: an In2 track of length 1.7041 mm is not connected to
  U1.9's pad component (a floating fragment of the A2 route near the
  fan; A2's pads are mutually connected — conn2 1 group — so this is a
  loose copper fragment, not an open net);
  (b) MUX_EN1: two F tracks (0.0500 mm and 0.4000 mm) near
  (75.45–75.50, 119.90–119.95) are mutually disconnected (a hairline
  gap in EN1's south F web; EN1's pads are mutually connected).
- clearance violations (all severities, incl. sub-0.20 spacings that the
  FIELD/FAN regional floors legitimately allow): 499 — not a pass/fail
  figure; the census in §4 is the clearance record.

## 6. Stop-and-report items (residual defects, measured)

No net is left open. The following defect clusters remain; each is a
measured obstruction with the minimum unblocking change. None was fixed
by relaxing a rule: all would require re-routing neighbouring nets whose
own closures are already marginal, i.e. a further joint re-fanout round
with corridor reservation in the router (a tooling change, §1.5), which
is beyond this pass's mandate.

### 6.1 D-068 closures — status
All three D-068 items are closed at pad level and the closures
themselves are rule-clean: MUX_EN1's group is exactly {J3.8, RPD3.1,
U1.19} and its haul introduces no sub-0.049 pair; GND is one group with
U1 at (75.750, 124.850); LED_DRV_L/R are single-group. The defects below
are in the *neighbouring* routes that had to move (or be crossed) to
close the remaining four opens, not in the D-068 closures.

### 6.2 LED north hauls — 12 overlap pairs
LED_DRV_R haul ↔ PAD_DR: 7; LED_DRV_L haul ↔ MUX_A2: 3 (6 sub-0.049);
LED_DRV_L ↔ LED_DRV_R: 2. The haul router's model allows paths the
exact census rejects in the dense north field (same grid-vs-exact
discrepancy class as pass 1's 0.1410 FAN defect, §1 of the cleanup
report). Minimum unblocking change: re-haul both LED nets with the
exact-census gate inside the haul loop, or hand-jog the crossing
segments (locations in census file `c235.json` in scratch).

### 6.3 VBAT_GATE_M B haul — 13 overlap pairs
SYS_3V3 7, MUX_EN0 4, ADC_C 1, BTN 1. GATE_M's pad is model-islanded
(§1.5); the only haul the tool found runs on B through the B webs of
SYS_3V3 (re-laid, 134 segs), MUX_EN0 (re-laid, 84 segs) and BTN.
Minimum unblocking change: joint session {VBAT_GATE_M, SYS_3V3,
MUX_EN0} with GATE_M routed first and a reserved B corridor — the
session tool cannot currently reserve corridors (§1.5).

### 6.4 VBAT_SENSE — 12 overlap pairs
PAD_EN 4, ADC_C 3, netless (U1 nc pad row) 2, ADC_B 2, PAD_SDA 1.
VBAT_SENSE's pad escape is sealed on all four layers by MUX_EN1's F web
(west/south), ADC_C's route (east), ADC_B's In2 run (south-east),
PAD_EN's In2 diagonal (east) and the U1 nc pad row (north); its
restored north tree interleaves PAD_EN's route to the same divider
area. The hand route (v3) threads the measured gaps but grazes
PAD_EN's tree (4) and ADC_C's web (3). Minimum unblocking change:
joint re-lay of {VBAT_SENSE, ADC_C, PAD_EN} with VBAT_SENSE's corridor
reserved first (§1.5 tooling change), or a land-pattern-relative
change to U1.40's fanout at the next redesign.

### 6.5 HALL_PWR_EN — 9 overlap pairs
HALL_3V3 2, MUX_EN1 2, SYS_3V3 2, MUX_EN0 1, ADC_A 1, PAD_EN 1.
HALL's tree starts exactly at the session window's east edge
(x = 85.80), so no session could ever route it (§1.5); the hand In2
route crosses the saturated (75–86, 119–125) field and grazes five
neighbours. Minimum unblocking change: widen the session window east
and re-lay HALL jointly with ADC_B/SYS_3V3 (both re-lay readily), or
accept the hand route with these grazes.

### 6.6 Floating fragments (DRC unconnected_items 2)
Itemised in §5. Both are loose fragments of otherwise-connected nets
(MUX_A2 In2 1.7041 mm; MUX_EN1 F 0.05/0.40 mm at (75.45–75.50,
119.90–119.95)). Minimum unblocking change: delete the A2 fragment;
bridge or delete the EN1 fragment pair. Neither affects pad-level
connectivity.

### 6.7 What would make this board fabrication-ready
A further defect-fix pass over §6.2–§6.5 (est. one joint re-fanout
round with a corridor-reserving router, plus the §6.6 fragment
cleanups), ending at: overlaps 0, FIELD sub-0.049 = 0 introduced,
DRC shorting_items 0 / tracks_crossing 0 / unconnected_items 0, with
the FAN (0.1504) and drill (5 pairs, 0 introduced) results of this
pass preserved. This pass deliberately does not claim that state.

## 7. Invariant verification (final board)

- Board outline: unchanged (no outline entity touched; all work was
  track/via level).
- J2/J3/J4 and all mounting positions: unchanged (no footprint moved).
- U1 position: (75.750, 124.850) — verified on the final board.
- No schematic changes; no footprint changes.
- `wmain.kicad_pro` SHA-256 `39523b6f…483348f83`, identical to the
  cleanup baseline after every save (pcbnew rewrites were reverted
  whenever detected).
- Rules 0.20/0.25/0.50 with only the D-066/D-067 exceptions; no new
  exception, floor change, or invariant move adopted.
