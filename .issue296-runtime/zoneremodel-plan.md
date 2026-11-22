# Issue #296 — ZONE REMODEL round (plan B): plan note

PO decision 2026-11-23: option (B) from the Opus consultation
(`opus-consult-answer.md`, Q3 discipline + Q4 order of work) —
remodel the centre-bay + hinge zone as ONE designed construction,
preceded by a new visible-surface gate. The consultation's Q1
diagnosis is the brief: (1) the centre top surface was never
designed (inherited g17 footprint + boolean order), (2) the hinge
was cut into the lid with rectangular boxes, leaving corner voids
(the dark triangles in `po-annotated-2.jpg`), (3) no single source
of truth for the bay boundary, (4) fragmented surface ownership,
(5) acceptance criteria measured through-gaps, not visible
surface quality.

## Zone boundary

- X: −22.4..+22.4 — the established Zone A / Zone B split of the
  sheet machinery (the Wing band's offset edge lies outside
  Zone A; the split at 22.4 is where the construction already
  divides, and the new field slab is internal to the shell
  beyond it, so no new seam is created there).
- North: the bay cavity face Y = −2.37 (the wall band is in the
  zone: the hinge bosses stand on it).
- South: the pad rabbet outer circle r28.0 about (0, 48) — an
  already-designed edge (pad lap round). The field wire closes
  along X = ±22.4 between the wall face and the circle.
- Inside the zone the visible top is one designed construction:
  field slab (shell-central), wall band + all four hinge bosses
  (centre-infill, single host), stop post (shell-central), shelf
  notches cut by the hinge's own swept envelope.
- Outside the zone: NO construction changes. Geometry must
  regress identically (verify numbers, union surfaces, outline).
  Intended in-zone host changes (union unchanged, recorded as
  host deltas): the bay south-wall slice X −11.2..−6.0 moves
  tray-left → centre-infill so all four bosses sit on one host;
  the hinge-fill curtain / apron / flank patches are deleted
  (their volumes leave infill / tray-left / shell-central).

## Parameter block (single source of truth, in build_case3d.py)

    ZW_X        = 22.4                    zone half-width
    WALL_IN_Y   = -2.37  (= CAV.ys)       cavity inner face
    WALL_OUT_Y  = -0.37  (= BAY.ys)       wall outer face = field north edge
    LID_EDGE_Y  = -0.57                   shelf south edge line
    AX          = (LID_EDGE_Y, 19.30)     hinge axis (Y, Z)
    WRAP_R      = 2.70                    boss/knuckle wrap radius
    RUN_CLR     = 0.40                    hinge running clearance
    BOSS_SPANS  = [(0.5, 4.0), (8.9, 10.9)]   per side
    KNUCKLE_SPANS = [(4.3, 8.6)]              per side
    AXIAL_CLR   = 0.30                    boss<->knuckle axial gap
    HINGE_END   = 11.2                    boss2 end + end clearance
    FIELD_Z     = (8.90, 10.90)           field slab
    WALL_SPLIT_L = -11.2                  infill/tray-left wall split (west)

Interval cover per side (checked in code, verify_surface):
[0.0, 0.5) pin-head space (centre gap −0.5..0.5 shared),
boss1 [0.5, 4.0], clearance (4.0, 4.3), knuckle [4.3, 8.6],
clearance (8.6, 8.9), boss2 [8.9, 10.9], end clearance
(10.9, 11.2]. Union over both sides = [−11.2, 11.2], no orphan
range, no overlap. Every zone boundary literal in the build is
computed from this block; no hand-typed −0.37 / −0.57 / 2.30 /
2.4 in the zone after this round.

## Steps

0. This plan + checkpoint commit.
1. VISUAL GATE FIRST (`verify_surface.py`), run on the CURRENT
   build (reproduction):
   - Seam registry (designed features with location + nominal
     size): hinge running clearance (r WRAP_R..WRAP_R+RUN_CLR
     about AX at the hinge spans), knuckle under-barrel working
     space, latch groove (floor 19.80) + slider grip grooves,
     H2/H3 access holes Ø5.1 at (±31.89, 64.40), DLED hole Ø2.1
     at (−4, 13), SW1 plunger disc at (−15.5, 64.50), pad
     rabbet/flange zone (r ≤ 29 about (0,48) — governed by
     verify_lap, excluded here), plate footprints (switch
     holes by design — governed by the plate suites, excluded).
   - Height-map test (0.25 mm, mesh-rasterised from the asm3d
     BREPs): designed levels — zone field wire 10.90, centre
     field |X| ≤ 41.5 south of the zone 10.90, shelf top 22.00
     over the closed shelf footprint; registry masks applied.
     FAIL: connected depression > 0.3 deep and > 0.25 mm²
     outside the registry.
   - Hinge sight-line test: rays from due south at elevations
     0° and 30° over the hinge grid (X −12..12, Z 11..22);
     first-hit Y compared with the DESIGNED south profile from
     the parameter block (boss spans: web face at
     AX_Y + WRAP_R = 2.13 for Z ≤ AX_Z, wrap surface above;
     knuckle spans: lid edge / barrel; gap spans: lid edge /
     wall face). FAIL: recess > 0.3 beyond the designed face
     over a connected patch > 0.25 mm².
   - PASS CONDITION FOR THE ROUND: the gate FAILS on the
     current build, and the flagged patches coincide with the
     notch-pocket triangles circled in po-annotated-2.jpg
     (boss spans, Y −0.37..2.4 south of the barrels). If it
     does not flag them, the gate is fixed before any geometry
     is touched, and that is recorded.
2. FREEZE (before any geometry change): part volumes + bboxes
   from asm3d BREPs → `freeze-solids.json`; fresh runs of
   verify_corr / verify_hinge / verify_lap / verify_winglap /
   verify_hingefill / verify_padcover → `freeze-*.log`.
3. REMODEL build_case3d.py:
   a. Parameter block (above).
   b. FIELD: one closed 2D wire (north = wall face line,
      sides X = ±ZW_X, south = rabbet arc r28), DLED hole
      subtracted, extruded once FIELD_Z, fused into
      shell-central where sheet_a was. DELETE sheet_a and its
      sweep_down construction for Zone A (sheet_b / Zone B
      machinery stays — outside the zone).
   c. WALL SPLIT: build_tray(−1) south-wall segments clipped
      at WALL_SPLIT_L; build_infill south-wall boxes start at
      WALL_SPLIT_L. All four bosses then sit on centre-infill.
   d. BOSSES: boss() on infill only; each boss gains a SOUTH
      WEB — a designed fin in the boss's X span from the wall
      face (WALL_OUT_Y) to the wrap's south tangent
      (AX_Y + WRAP_R), from the field top (10.90) up to the
      axis height, fused with post + wrap. The under-wrap
      region at boss spans is then designed boss geometry,
      not a pocket. DELETE the hinge-fill curtain block.
   e. STOP POST from parameters (measured numbers kept:
      X ±0.45 in the centre gap, Y 1.88..3.38, top 19.10;
      the 95.0° contact is re-proven by the sweep).
   f. DELETE the apron and flank-patch fusions (the designed
      field wire covers their ground by construction).
   g. SHELF NOTCHES: the two box cuts are replaced by ONE
      envelope cut per side — the swept union (1° steps,
      0..95°) of the RUN_CLR-expanded bosses + pins (pin
      geometry as in verify_hinge.one_pin), expressed in the
      shelf's closed frame. Every remaining gap at the hinge
      is then the designed running clearance, by construction.
      Knuckle fuse + pin slots + skirt fin trim unchanged.
   h. Rebuild + exports; git status checked for unrelated
      changes before committing.
4. REGRESSION: all suites re-run and compared with the freeze —
   identical numbers outside the zone (pairwise 0.000 except
   the accepted artifacts: J_WING envelope 42.380/side,
   plunger vs Ø44 probe disc 3.672; cell sweeps
   175.806/176.803/175.806 + 0.014 tongue graze; power-board
   drop 12.000; latch proof 0.840 engaged / 0.000 entries;
   shelf span ±152.30; outline 310.04 × 146.07; Z max 22.00;
   north face flush). In-zone re-proofs: pin fit 0.000, arc
   sweep first contact at 95.0° only, interval cover exact.
   verify_hingefill is superseded by verify_surface for the
   closure claims (its curtain/apron/flank probes have no
   referent after this round) — recorded, not silently dropped.
   Visual gate GREEN, hinge running clearance present only as
   the registered hairline.
5. RENDERS (Blender, standing scripts' framing): PO
   perspective → files/case296-winglap-persp.png; top →
   files/case296-3d-top.png; NEW hinge close-up →
   files/case296-hinge-closeup.png.
6. RECORDS: case-3d.md addendum (failures included, honestly);
   summary comment on Issue #296 via gh; final commit.

## Invariants (pass conditions for the round)

Outline 310.04 × 146.07; Z ≤ 22.00 everywhere; hinge opens
95.0° (first sweep contact at the stop); 12-step tool-less
battery swap unchanged (cell extraction sweeps identical);
latch geometry + engagement unchanged (0.840 / 0.000 re-proof);
shelf span X ±152.30, shelf top 22.00; north face flush;
trackpad cover + shiplap unchanged (verify_lap identical);
Wing lap rib + tongue unchanged (verify_winglap identical);
H2/H3 access holes at (±31.89, +64.40) unchanged; SW1 plunger
seat unchanged; assembly order (power board before Wings)
unchanged; shelf opens/removes exactly as before from the
user's perspective.
