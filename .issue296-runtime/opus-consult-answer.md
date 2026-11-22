# Consultation answer — Issue #296, hinge/bay surface recurrence

Advisor: Opus (second opinion). Sources: `case-3d.md` (all rounds, with
close reading of hinge, trim/correction, pad cover, pad lap, Wing lap and
hinge-closure rounds), `hingefill-plan.md`, `build_case3d.py` (shell
revision §, hinge + closure §, shelf notch §), `po-annotated-1/2.jpg`.
I did not rebuild or probe the model. Statements about which faces form
the remaining triangles come from reading the geometry, not from a
measurement. Where that matters, I say so.

---

## Q1 — Diagnosis

**Yes. This is a modelling-approach problem, not an execution problem.**
Each round did what it set out to do, and its verification passed
honestly. The defect class keeps coming back for structural reasons that
no single round was allowed to touch. I found five specific causes, and
the first two matter most.

### 1. No one designs the centre top surface. It is left over from earlier booleans.

After the slope was removed, the centre field is a **flat plane at
Z 10.90**. Yet the script never builds it as a plane. It builds it like
this (`build_case3d.py`, "SHELL REVISION"):

- It loads the g17 `shell-central` BREP and cuts out the bay column.
- It fuses in the old strips' south lobes.
- It applies a Y-Z profile cut at 10.90 (`prof_cut`), which removes the
  skin wherever the old underside sat above 10.90.
- It rebuilds a "flat sheet" from 14 translated copies of the pre-cut
  shell (`sweep_down`), intersected with `slab_low` and cut again. As a
  result, **the sheet's plan footprint is whatever the g17 shell happened
  to cover.**
- At the end, the shell is trimmed by the finished trays and infill (the
  "conform" idiom).

So the outline of the visible field is never written down anywhere. It
comes out of the inherited g17 geometry plus the order of the booleans.
That is exactly where the hinge-closure round's defects (b) and (c) came
from:

- **(b)** The skin did not reach the wall face. The log explains why:
  "the sheet was limited to the pre-revision shell footprint; the g17
  north edge is recessed there".
- **(c)** Triangular flank pockets beside the spine. The log calls them
  "spine-swept sheet leaves…".

Neither was a design decision. Both were found later with presence grids,
then closed with hand-sized boxes (apron `box(-11,11,-0.37,2.30,…)`,
flanks `box(±8..18, 2..14, …)`). The next boolean then trimmed those
boxes again. Patches sized from a measurement of an accidental shape are
themselves accidental shapes.

### 2. The hinge was added by cutting into a lid that was designed to be removed

The lid was designed as a removable plate. The hinge was then made by
**subtracting oversized boxes** from it:

```
shelf = cut(shelf, box(xa, xb, -3.5, 2.4, 15.0, 22.3),
                   box(xa, xb, -2.67, -0.17, 10.9, 15.6))
```

Each notch is a 5.9 × 7.3 rectangular prism. The thing that fills it is a
round wrap of r 2.70 about A = (Y −0.57, Z 19.30), which spans
Y −3.27..2.13 and Z 16.6..22.0, plus a post that occupies only Y ≤ −0.37.
**A rectangle minus an inscribed circle always leaves corner voids.** The
south-lower corner (about Y −0.37..2.4, Z 15.0..17) has no material
anywhere in it. It is bounded by the shelf's notch side faces, the wrap
above and the curtain behind. From the owner's viewpoint it reads as a
dark triangle.

I believe these are the triangles in po-annotated-2.jpg. The log itself
calls them "blind notch pockets' mouths". Note that the curtain
(`box(…,15.15,17.60)` minus r 3.10) only reaches Y −0.37. Nothing occupies
the region south of the wall line and below the wrap, except the apron at
10.90, 4–5 mm further down.

The closure round could not fix this, because it was required to leave
the shelf untouched ("shelf … volume and bbox identical"). It filled
around the notch instead of reshaping the notch.

### 3. No single source of truth for the bay boundary

The "south edge of the bay / hinge line" exists as at least nine
independent literals:

| Value | Meaning |
|---|---|
| `BAY.ys` −0.37 | bay footprint |
| `CAV.ys` −2.37 | cavity inner face |
| −0.570 | lid edge / `AX_Y` |
| −0.37 | `prof_pts` start |
| −0.37..2.30 | apron |
| −3.5..2.4 | lid notch |
| −2.67..−0.17 | skirt notch |
| r 3.10 / 17.60 | curtain |
| 1.88..3.38 | stop post |

They were typed by hand in different rounds, and each was correct
against the state of the model at that moment. Nothing links them, so a
new feature cannot "know" where the field edge actually is. Gaps between
them are invisible until they are rendered.

### 4. Surface ownership is fragmented across four parts and decided by boolean order

The hinge zone has material from `shell-central`, `infill`, `tray-left`
(split at X −6, so the hinge is **asymmetric in ownership**) and `shelf`.
The final conform trim decides which part owns which volume. Evidence:
the closure round moved a 122.962 mm³ seat block from tray to shell as a
side effect. When ownership is a by-product of the build order, a region
can easily end up owned by nobody. That is how a void appears.

### 5. Acceptance criteria measure the wrong property

Every verify script checks interference (0.000), through-gaps (ray /
presence grids at one Z) and sweeps. None of them checks **visible
surface quality**. That means comparing the top-down and owner-angle
depth against the *designed* surface, with each seam and hole whitelisted
from a registry.

The owner's standard is "flush, clean surface". The gate's standard is
"no through-gap". With that mismatch, an honest worker will keep reporting
green and the owner will keep finding holes. This is the process half of
the diagnosis, and it must be fixed whatever option is chosen.

**Net:** the per-round execution was good. Measurements were careful,
self-caught defects were recorded, and regressions were held. The pattern
recurs because each round adds a local boolean to an undesigned surface.
Each fix creates new cut faces at the boundary of the patch, and the
gate is blind to the property the owner judges.

---

## Q2 — Options

| | (A) One more targeted patch | (B) Remodel centre-bay + hinge zone as one construction | (C) Remodel entire top surface |
|---|---|---|---|
| **Scope** | Fill the notch-pocket corners (e.g. a south "cheek" under each wrap, or shrink the notch boxes) | Region about \|X\| ≤ 22.4 (Zone A, plate-free), Y from the cavity face −2.37 to about Y 20 (north of the pad rabbet r 28). Rebuild shell top, hinge bosses, shelf notches and stop post as one designed construction. Delete `sheet_a`/`sweep_down` for Zone A, apron, flanks, curtain, box notches. | Every top-visible surface (centre, south band, pad seat, Wing lap rib, north band) from one parametric field definition |
| **Robustness vs this defect class** | Low. Root causes 1–4 untouched. I estimate ≥ 50 % chance the next render shows another recess (e.g. the 0.40 annulus, the skirt-notch slot Z 10.9..15.6, the shelf cut faces). | High *inside the zone*, where every defect so far has been. Medium at the zone boundary, but that boundary can be put on already-designed edges (Wing band inner offset, pad rabbet circle, cavity face). | Highest everywhere |
| **Risk to verified results** | Lowest per round. All suites re-run as-is. | Moderate and contained. Hinge arc sweep, 95.0° stop, pin fit, latch proof (X +12, outside the zone), cell extraction, Main H1/DLED/plunger clearances must be re-proven. The existing scripts already do this (`verify_hinge/corr/lap/winglap/hingefill`), which is a big asset. Pad shiplap, Wing lap, south unification, north flush and shelf span sit outside the zone. They should regress identically, and if they don't, that is the signal. | High. Pad shiplap, Wing lap rib/tongue, south unification + C0.5 chamfer, north flush band, cap keep-outs and SW1 island all get re-derived. Every invariant on the list is touched at once, and most baselines need re-baselining rather than plain regression. |
| **Rough effort** | 1 round (about the size of the hinge-closure round) | About 2–3 rounds. About 150–250 lines replaced, verify suites re-used, plus one new visual gate. | About 6–10 rounds |
| **Backtracking risk** | High. Likely to be followed by yet another round. | Low. Nothing outside the zone is re-opened. | Medium. Large surface area for new surprises in areas the owner already accepted. |
| **Freedom** | Narrows: more patches make every later change harder | Opens: a parametric hinge zone lets the hinge type, the stop or the bay edge change later | Opens most, at the highest cost |

One fact makes (B) much cheaper than it sounds: **the centre field is now
a plane at 10.90.** A planar field does not need surface modelling. It is
one 2D region extruded from 8.90 to 10.90. All of the complexity
(sweep_down, prof_cut, sheets, patches) exists only to recover a plane
from inherited 3D geometry.

---

## Q3 — Construction discipline (for B, applicable to C)

1. **One designed field region per flat level.** Define the Zone A field
   as one closed 2D wire, built from named boundary curves:
   - north: the bay cavity face line
   - east/west: the Wing band's inner offset edge, the same offset object
     that `build_wing_band` uses
   - south: the pad rabbet outer circle and the existing field

   Subtract designed holes (DLED Ø2.1, SW1, stop-post seat), then extrude
   once from 8.90 to 10.90. No `sweep_down`, no `prof_cut` and no g17
   footprint inside the zone. g17 may supply the *underside* features
   (bosses, ribs), but never the visible top.

2. **Single source of truth for the bay boundary.** A small parameter
   block derives everything from one value each:
   - `BAY_S_WALL_IN`, `BAY_S_WALL_OUT` (and the lid edge)
   - `HINGE_AXIS = (Y, Z)`, `WRAP_R`, `RUN_CLR`
   - `KNUCKLE_SPANS`, `BOSS_SPANS`

   Notches, curtains, post faces, apron edges and stop location are all
   *computed* from these. No hand-typed −0.37 / −0.57 / 2.30 / 2.4
   literals in the zone.

3. **The hinge is designed as a closed joint, not as cuts.**
   - **Notch = clearance envelope of what moves through it.** Cut the
     shelf by the boss solid offset by `RUN_CLR`, swept over 0..95° about
     A (or, equivalently, by a coaxial cylinder r WRAP_R + RUN_CLR plus
     the post offset). Do not use a rectangular box. Every remaining gap
     is then the designed running clearance (e.g. 0.30–0.40), which reads
     as a hairline, not a pocket.
   - **Bosses rise out of the field.** The boss post runs in plan from the
     wall to where the wrap meets the field, closing the under-wrap
     region with designed geometry. Use a tangent web or fillet from the
     field to the wrap, inside the shelf's swept clearance.
   - **Interleave spans exactly.** Knuckle/boss X spans abut with a
     designed axial clearance, and no X range is left belonging to no
     one. Check this as a 1-D interval cover in code: the union of
     boss + knuckle + clearance intervals must equal the hinge span.

4. **Ownership is decided up front, not left to the build order.** Each
   visible region in the zone has exactly one owner part, recorded in
   the parameter block. Move the infill/tray-left split off the hinge
   (e.g. give all four bosses to one host) so the hinge is symmetric. Use
   the end-of-build conform trim only for designed fits. It must not
   change who owns a visible face. Treat any host change as a failure,
   not as a side effect to record.

5. **A seam registry, plus a visible-surface gate (the most important
   item).**
   - Every intentional seam, channel and hole goes into a registry with
     its location and nominal width/depth. Examples: pad rabbet hairline
     0.45, Wing band hairline ≤ 0.30, hinge running clearance, H2/H3
     Ø5.1, plunger notch, screw holes.
   - New gate script:
     - Rasterise the assembled top as a height map (0.25 mm) and compare
       it with the designed level map (22.00 shelf, 12.70 pad ring, 10.90
       field, …).
     - Ray-cast depth from the owner's two photo viewpoints (SW oblique,
       about 30° elevation) and from straight down.
     - **Fail** on any connected depression > 0.3 mm deep and > 0.25 mm²
       that is not in the registry.
   - This turns "do not read as openings" from a judgment into a
     measurement that matches the owner's standard. Run it on the current
     build first. It should flag the triangles, which also validates the
     gate.

6. **Freeze the zone interface.** Before remodelling, record the
   outside-of-zone solids' volumes and bboxes plus the existing verify
   baselines. After the remodel, everything outside the zone must regress
   *identically* (same numbers, not just still green).

7. **No patch fusion inside the zone after the remodel.** Any future
   change goes into the parameter block or the designed wire, never into
   an added box. If a change cannot be expressed that way, the
   construction needs extending. A patch is not the fix.

---

## Q4 — Recommendation

**Choose (B): remodel the centre-bay + hinge zone as one designed
construction, and add the visible-surface gate (Q3-5) before starting.
Do not do (A). Do not do (C) now.**

Reasoning against the owner's priorities:

1. **Cost (effort/rework).**
   - (A) looks cheapest per round, but has the worst expected total
     cost: the root causes stay, so another round after it is likely.
   - (C) re-derives about six accepted, verified subsystems that are not
     defective.
   - (B) spends effort only where every defect so far has appeared.
     Because the field is planar now, the core of (B) is a 2D region
     extrude, which is cheap. The verify suites already exist and can be
     re-used unchanged.
2. **Low backtracking.** (B) re-opens nothing the owner has already
   accepted outside the zone (pad cover, shiplap, Wing lap, south edge,
   north flush band, shelf span). Its boundary sits on edges that are
   already designed, and the "outside regresses identically" rule (Q3-6)
   makes any backtrack visible immediately. (A) is the option most likely
   to need undoing, since each patch is cut again by the next round.
3. **Freedom.** (B) turns the hinge zone into parameters (axis, spans,
   clearances, field wire). The hinge type, stop or bay edge can later
   change without new patches. It also does not prevent doing (C)
   later, because the same discipline can grow outward one zone at a
   time. If the gate later flags defects outside the zone, extend (B) to
   that zone. Commit to (C) only if that happens repeatedly.
4. **Speed.** Lowest priority. (B) is about 2–3 rounds.

**Suggested order:**

1. Write the visual gate and run it on the current build. It should fail
   on the hinge triangles. If it does not, fix the gate first.
2. Write the zone parameter block and field wire.
3. Redesign the hinge as a joint: envelope-cut notches, field-rising
   bosses, exact span cover, single host.
4. Delete the Zone A sheet, apron, flanks, curtain and box notches.
5. Run the full regression (all existing verify scripts with identical
   numbers outside the zone, hinge sweep at 95.0°, latch, 12-step swap)
   plus the visual gate.
6. Render at the owner's angle.

**Uncertainty, stated honestly:**

- I did not probe the model. My attribution of the po-annotated-2
  triangles to the notch-box corner voids (cause 2) is very likely but
  not measured. Step 1 confirms or corrects it at little cost.
- The 0.40 running annulus will still be a visible hairline around the
  wraps by design. The owner should be shown, and should accept, that the
  registry hairline is the target, not zero.
- If the owner's standard turns out to be "no visible hinge mechanism at
  all", that is a different hinge concept (concealed hinge under the
  lid). It would be a scope change, not a fix. (B)'s parametric zone is
  the right place to try it, but I do not recommend opening it now.
