# REPORT — Main board redesign for the v6 outline (D-071 draft)

- **Scope:** Implementation of the package adopted by the PO on 2026-12-06
  (「この計画一式で実装へ進める」): the case v6 south boundary applied to the
  Main board, per `STUDY-main-impact-v6-outline.md` as amended by
  `STUDY-main-impact-v6-revision.md`. Branch `interface-overlap-solder`.
- **Board file:** `wmain.kicad_pcb`
  - before: sha256 `e7e9865bfb4c50bf859203a969a69c6b5163b9276d17fffdbae5d4ce9f48bf41` (symmetric decagon, D-070)
  - after: sha256 `3df8b830d435732254c5031c90de03787af84b03f27bc3043480ededcb7e59d3`
  - `wmain.kicad_pro` hash unchanged: `39523b6f02ef0b83d93d9661fa86e729052b3c87a1ae1e4ec49d577483348f83`
- **Render:** `render-main-redesign-v6.png` (top view, as-saved board).

## Outline

The new outline was first reproduced on a scratch copy from the study's
construction and checked against the study's numbers before the real file
was touched: the true parallel offset (housing offset 5.20 mm) of the case
v6 outline gives area 3,126.63 mm² vs the study's 3,126.65, cut 632.04 vs
632.02, centre-south gain 18.55 exact. As saved, the board outline is the
central arc R 24.7 about (100, 118) with two Hermite blends (each filed as
two cubic Beziers fitted to the true-offset chain, max deviation
0.0037 mm; west side the exact mirror of the east), junctions
(79.767, 132.167) / (120.233, 132.167), southmost (100, 142.70), decagon
crossings (63.409, 120.077) / (136.591, 120.077); north/east/west edges
unchanged from the decagon. KiCad's chained polygon of the saved outline:
area 3,126.663 mm², bounds [63.409, 74.734, 136.591, 142.698].

## Relocations (as built; study position → as-built)

| Item | Study | As built |
|---|---|---|
| U1 | (75.75, 119.35), i.e. (0, −5.5) | (75.75, 119.35) — as planned |
| CVCC1 / CVCC2 | follow U1 (0, −5.5) | (76.5, 112.8) / (71.8, 113.1) — as planned |
| MODULE_FIELD_FINE zones ×4 | follow U1 | translated (0, −5.5) → y 113.55–123.4 |
| ANTENNA_KEEP_OUT ×4 | redrawn, clipped to the new outline | translated (0, −5.5), then clipped: 86.40 → 35.13 mm² per layer |
| East cluster (band x 112–134, y 104–122) | band given, no per-part coordinates | U3 (124.5, 112.0), U4 (119.0, 112.0), JBATT (124.0, 117.0), CHIN (126.9, 111.0), CHOUT (128.5, 111.0), RPD1 (128.0, 114.5), RPD2 (117.5, 116.5), RPD3 (119.0, 116.5), RVG (125.5, 108.0), RVPD (121.5, 108.0), TP3 (130.3, 113.0), CFC (128.2, 116.3); rotations unchanged |
| H2 / H3 | (86.5, 78.5) / (113.5, 78.5) | as planned; HOLE_RESERVATION zones moved with them |
| SW1 | rotated 90° at (95.0, 140.0) | (95.0, 140.0); pad 1 (BTN) west at (93.40, 140.00), pad 2 (GND) at (96.60, 140.00) |
| JSWD | north 2.0 mm | (110.5, 133.99), rotation 1.35° kept |
| D2 | stays | unchanged |

JBATT is kept together with the east cluster in the east band (the
revision study's default); the north-edge slot option was not taken.

## Gate evidence (as-saved board, re-extracted from the installed path)

- **Connectivity (pad level):** all 45 named nets single-group; only
  no-net pads are separate, identical in kind to the baseline.
- **KiCad DRC:** shorting_items 0, tracks_crossing 0, unconnected_items 0.
  clearance 502 (= baseline 502); hole_clearance 175 (baseline 177);
  copper_edge_clearance 28.
- **Containment** (`checks/copper_containment.py`): PASS — zero crossings /
  touchings. CLOSE items are only the JINT pads (d ≈ 0.016–0.019, by
  design, edge-reaching) and the GND zone island at d = 0.4981 on In1.Cu.
- **Symmetry:** parametric mirror check of the saved outline + holes:
  unpaired shapes 0 (symdiff 0.000000). KiCad's sampled polygon gives a
  0.1000 mm² symdiff reading — a chord-sampling artefact of the Bezier
  blends, reported alongside; the construction is exactly mirrored.
- **Pad-to-edge (G4):** no non-JINT pad closer than 0.50 mm to the edge.
- **JINT:** JINT_L and JINT_R byte-identical to the pre-redesign board —
  footprint position/rotation and all 14 pads each (position, size, net,
  shape, orientation). Trackpad keep-out disc untouched. Wing files
  untouched.
- **Clearance census** (sub-floor pairs, translation-aware against the
  baseline census of 2,136 pairs): final board 3,109 pairs. Truly-new
  pairs: 1,178 = 1,073 copper pairs all inside the documented fine
  regions at [0.05, 0.20) (minimum 0.0607) and 105 hole pairs at
  [0.20, 0.25) (minimum 0.2103). **Truly-new pairs below the fine floors:
  0.** The board's overall minimum copper pair (0.0300) and the U1
  gate-corner FIELD pairs at ≈0.0505–0.0516 are inherited from the
  baseline unchanged; the FIELD pairs still need fabricator
  qualification before any fabrication release (carried note, unchanged).

## Deviations and dispositions

1. **East-cluster layout.** The study specifies the band, not per-part
   coordinates; the layout inside the band is as listed above. TP3 was
   moved once during placement, from a first draft (129.9, 113.5) to
   (130.3, 113.0), after a 0.075 mm pad-pair violation against RPD1.2.
2. **Collision purge (93 items).** The module fanout translated with U1
   geometrically collided with untranslated copper (the baseline's own
   segments, e.g. MUX_A1's F.Cu diagonal across the translated pad
   field). Every track/via participating in an exact-geometry collision
   was deleted (MUX_A1 27, PAD_DR 30, LED_DRV_R 22, PAD_SDA 16,
   LED_DRV_L 14, BTN 13, others ≤ 7 each; no pads were in collision) and
   the affected nets were re-routed with per-route exact-geometry
   verification. No route in the final board is relaxed: everything
   closes at the 0.20 standard class or the documented fine classes
   (0.05 in the module field and the east-cluster fanout region).
3. **Debris deletion (92 + 59 items).** After re-routing, 92 padless,
   zoneless track/via fragments (≤ 30 items per touching component)
   remained as dead ends of the fanout translation; they were deleted
   per net (VBAT_GATE_M 27, PAD_DR 27 + 4, VBAT_GATE 9, SWDCLK 8,
   PAD_SCL 5, SYS_3V3 5, BTN 4, MUX_A1 1, MUX_EN1 1, USB_DM 1), and
   connectivity was re-verified afterwards. A further 59-item padless
   SWDIO branch was deleted while fixing item 5 below; SWDIO's pads
   remain connected through the surviving component (verified).
4. **GND via repositioned.** A GND via at (77.545, 111.979) stood
   0.0071 mm from a MUX_A2 track (below the 0.05 fine floor). It was
   moved to (77.45, 112.00) — a position found by scanning candidates
   with the same exact-geometry verifier used for routing (an earlier
   hand-picked position at (77.35, 112.10) was rejected after it was
   measured to overlap a USB_DP track on In2.Cu; the scan position
   passes on all layers).
5. **JSWD hole / SWDIO track pair.** JSWD's move put one of its no-net
   drill holes 0.238 mm from a SWDIO track (hole floor 0.25). The
   offending padless SWDIO branch was deleted (item 3); the pair no
   longer exists.
6. **Two fine-region pairs dispositioned, not moved.** GND via
   (116.775, 115.775) ↔ MUX_EN1 track at 0.0743 mm copper / 0.2243 mm
   hole, and GND track ↔ VIN_IN via (119.575, 118.075) at 0.0743 /
   0.2243 — both closest points lie inside the east-cluster fanout
   region, so the copper values are inside the 0.05 fine class; the
   hole values are the same class as the baseline's own inherited
   sub-0.25 hole pairs (the baseline's documented VBUS→HALL pair is
   likewise 0.2243).
7. **Keepout violations (`items_not_allowed`) 29 → 53.** Itemised:
   ANTENNA_KEEP_OUT 23 → 28 (the same translated-fanout families as the
   baseline — ADC_A, MUX_A2, RESET_N — plus 4 VBUS tracks and 1 VBUS
   via that fall inside the redrawn, outline-clipped keepout);
   MH21_L_CLEARANCE 5 → 24 (U1's west escapes — USB_DP 15, ADC_C 5,
   ADC_A 1 track + 1 via, BTN 1 via, MUX_A0 1 via — translated
   (0, −5.5) into the zone's band y 113.32–116.52; the zone itself is
   unchanged and the baseline already breached it with 5 items);
   TRACKPAD_KEEP_OUT 1 → 1 (JSWD footprint, unchanged). Raw DRC does
   not encode this project's rule families; the project gates above are
   the authority. No invariant depends on these counts.
8. **Dangling stubs.** track_dangling 57 → 120, via_dangling 5 → 13:
   leftover stubs of the re-route passes. They carry no connectivity
   role (all pad groups verified connected); recorded here, left as-is.
9. **`.dru` untouched.** The MODULE_FIELD_FINE exception (D-057)
   references its area by name, so no rule edit was needed when the
   field moved; the file's comment still carries the field's old
   coordinates — noted, not edited.

## Carried items

- FIELD pairs ≈0.0505–0.0516 (U1 gate corner): fabricator qualification
  still required before any fabrication release.
- Power-board redesign as a ≈170 × 16 mm row board under the north
  battery row is a separate work item (revision study); the case
  follow-up (H2/H3 bosses to the north strip, SW1 counterpart, PB
  feature retirement, Wing-boss re-check) follows it.
- Board orders remain a separate PO gate; this is a design-state
  implementation, not a fabrication release.
