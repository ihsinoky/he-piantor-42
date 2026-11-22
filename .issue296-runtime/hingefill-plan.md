# Issue #296 — hinge closure round: plan

PO 2026-11-22, on the wing-lap perspective render: the opening at
the north shelf hinge (red) is to be closed; two holes around the
trackpad (purple) are to be identified.

## Purple holes — identified (no change)

The two circled holes are the shell openings over the wireless
Main's mounting holes **H2 / H3**:

- Plan position asm (±31.89, +64.40), straight Ø5.1 through the
  shell slab (void confirmed Z 8.9..10.8, radius 2.54, section +
  rod probes on the built shell-central).
- Directly below each: the tray boss Ø8, top 4.70 = Main
  underside, placed in Stage 3D at exactly these positions
  ("Main H2/H3 boss", Pilot B washer centres; case-3d.md).
- The Main board itself (D-063 file of record) carries
  MountingHole_2.2mm H2 at asm (−31.89, 64.40) and H3 at
  (+31.89, 64.40) — M2 fixing into the bosses.
- The Ø5.1 shell holes predate this issue: they are present in
  the g17 shell-central BREP unchanged (rod probe at the H2
  position in the g17 frame reads void). Purpose: screw /
  driver access from above to the H2/H3 fixings — the shell
  field (Z 8.90..10.90) lies over the Main (top 5.90), so
  without them the two screws cannot be driven or removed.
  They read as black holes in the render because no screws are
  modelled. H1 (0, 9.27) has no shell opening (section check).
- Disposition: functional, must stay openable. No change.

## Red opening — measured (CORRECTED after the first build)

The first build of this round implemented the curtain over the
whole hinge span and verification caught filler × shelf =
16.010 mm³ at the knuckle spans: at a knuckle span the LID is
present over the wall band (Y −2.37..−0.57, Z ≥ 15.35), so
there is no 1.45 slot there — the only passage is the designed
0.20 lid/wall mating gap. The plan's slot claim was wrong at
knuckle spans. Re-measurement (horizontal sight-ray map +
shell presence grid on the pre-round solids) gives the true
opening complex, all within |X| ≤ ~11:

(a) **Shelf notch pockets**: where the shelf is cut away for
    the hinge bosses (per side X (0.0..4.3) and (8.6..11.2),
    Z 15..22.3, Y −3.5..2.4), the wall top (15.15) is exposed
    to southern sight lines wherever no boss post stands:
    the centre gap (−0.5..0.5), the 0.30 gaps at 4.0..4.3 and
    8.6..8.9. Over the wall top there is a direct view into
    the bay.
(b) **Shell skin gaps**: the shell sheet does not reach the
    wall face over two wide bands — X −10.5..−2.5 and
    X +1.0..+10.5, from Y −0.37 south to Y ≈ 1.8–2.3 (presence
    grid, 0.5 step). Through them the dark Main cavity shows.
    (The sheet was limited to the pre-revision shell footprint;
    the g17 north edge is recessed there.) These two gaps are
    the black triangles in the PO's render.
(c) The under-wrap recess (Y −0.57..2.13, below the wraps) is
    a blind shadow pocket once (a) and (b) are closed — its
    back is the wall/posts/curtain, its floor the apron.

## Closure design (revised)

Two pieces, neither touches the shelf:

1. **Curtain at the notch spans only** — wall-top filler on
   the wall hosts at X −10.90..−8.6, −4.3..4.3, 8.6..10.90
   (infill slices X ≥ −6, tray-left slices X < −6):
   box(span, Y −2.37..−0.37, Z 15.15..17.60) cut by the axis
   cylinder r **3.10** → top follows the wraps at a uniform
   0.40 clearance (Z 16.21 at the south face, 16.78 north).
   It merges into the boss posts where they stand; it fills
   the centre gap and the 0.30 gaps. Radius argument as
   before: filler points ≤ 4.52 from A; the nearest rotating
   shelf material off-axis (notch back-wall corner) sweeps at
   4.92; the wraps are coaxial. Arc sweep verifies.
2. **Shell apron** — close the skin gaps: box(X −11.0..11.0,
   Y −0.37..2.30, Z 8.90..10.90) fused into shell-central
   (the sheet's own 2.0 band), added before the existing
   tray/infill trim so it is conformed by the project's own
   idiom. It meets the wall face at Y −0.37, overlaps the
   continuous skin south of Y 2.3, and widens the stop post's
   base (post top/contact unchanged). Main top is 5.90 —
   3.00 below the apron. Nothing shelf-side sweeps below
   Z 15.35 in this plan zone; the arc sweep verifies.

- Residual see-through at the wall line: the 0.40 annular
  running clearance under the wraps, plus the blind notch
  pocket above the curtain (back = the lid cut face).
  The centre stop post (top 19.10) is unchanged.

3. **Flank patches** — added after the revised build's render
   check: the PO-angle render still showed two dark triangles
   flanking the spine. Measured (assembly top-coverage grid
   at Z 10.5): the spine-swept sheet leaves two triangular
   pockets open at X ±(9..17), Y 3..13, straight down to the
   Main cavity — the same dark-opening complex in the PO's
   photo. Closed with sheet-band patches (X ±(8..18),
   Y 2.0..14.0, Z 8.90..10.90) fused into shell-central at the
   same place as the apron; the build's tray/infill trim
   conforms their outer/south edges. Below them is the Main
   top (5.90) — 3.00 clear under the patches.
- Pins (r1.05 at A) sit inside the r3.10 keep-out — insertion
  path untouched. Cells (top 14.65) stay below the curtain
  bottom (15.15). Latch receiver (X +12, north rib) is outside
  the span. The shelf itself is NOT modified.

## Pass conditions

1. Build exports clean; infill / tray-left remain single solids;
   shelf bbox + volume unchanged; outline 310.04 × 146.07 and
   Z ≤ 22.00 unchanged.
2. Closed state: curtain × shelf = 0.000; apron × shelf =
   0.000; both × cells / power board / Wings / plates /
   Main = 0.000 (verify_hinge's suite covers the hosts).
3. Closure measured on the built solids: (i) at the notch
   spans, no void outside the r3.10 keep-out in the wall band
   (residual = the 0.40 annulus only); (ii) shell presence
   grid over X −11..11, Y −0.37..2.30 shows no gaps.
4. verify_hinge.py re-run: arc sweep 0.000 at all sampled
   angles, stop contact ~95°, pin model fits, cell extraction
   sweeps unchanged.
5. verify_lap.py re-run: regression identical.
6. Re-render at the PO's angle + hinge close-up: the dark slot
   under the barrels is gone.
