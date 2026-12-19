# D-078 · Populated seat · 2026-12-19

Case geometry passes at integration-20261213 base 2a796f399. Keep D-076
and fabrication on hold. No board, JINT, outline or order changes. No push.

## Envelope and support

The shell now opens through R20.25 at (0,48). TM040040-2023-302 at
Z12.70 with 5.15 ±0.20 thickness reaches Z7.35 worst case. Depth to
bare Main is 5.50. Maximum Z is 22.000 (underside −2.65, physical span
24.65). Exact cylinder against shell and cover gives 0.0000 mm³ each.
The continuous vertical insertion prism clears all ten parts, four boards
and named obstacles. The generic 1.11 component blanket still gates the
shell. It would falsely occupy the Ø40 keep-out in the module test.
Check real population before release. A read-only top pad box screen
(seatpads.py via nwrun) puts a JSWD box at R19.969. Include its finish
in the gap gauge. Budget 0.10 total downward placement error plus Main
rise, bow and finish, leaving 0.05 minimum. Check actual parts in a fixture.
Z12.40 would overlap nominal Main by 0.15 at maximum thickness.

Use a flush assembly jig and edge adhesive spanning the nominal 0.25
radial gap. The R20.20 cover throat limits combined eccentricity and
radial errors to below 0.20. Use separated bond arcs around 0°, 60°,
120°, 180° and 270° from +X toward +Y. Each has a verified Ø2 × 1.60
solid witness. The nominal radial land is 2.05 to R22.30. The rabbet
retains 0.80 vertical stock. The local JBATT corner leaves only
hypot(18.45,9.325) − 20.25 = 0.423 radial, measured 0.427 in four STL
sections (seat-stock.py and log). Exclude this narrow strip from bonding
and structural credit. Inspect print continuity. No floor bridges the bore.

Three R3 posts replace two at the same 6.65 height from floor to Main.
Original posts ended below Main and did not directly hit the module.
The new centres (±15,48), (−5,67) support both sides and the switch,
with full checked bearing. Gross bearing grows 56.55 to 84.82 mm².
For equal material and parallel uniform compression, summed EA/L grows
50%. This says nothing about central PCB bending or shell flex under a
finger. Four unchanged shell columns passed annulus, head and pilot
checks. The perimeter ledge remains. Qualify the edge bond, actual
bondable side height, creep, print quality and loaded deflection before
release. The cover alone cannot hold up the module.

## Cable

Historical proposal superseded by D-079. Aim the jumper toward X−10. The through slot extends north to Y19.5
beside the candidate (−14.50,18.95), with R4.5 end and R1.5 tangent
mouth blends in plan. A 7 wide gauge at Y22–34, Z9.35–10.25 clears
the case including the cover. This gauges the opening alone and extends
into the module for the handoff. Straight width 9 leaves 1 per side.
Reserve R2 or larger for free flex bends outside the disc pending the
cable drawing. A 90° turn needs at least 2 in each tangent direction.
Keep the flex suspended clear of the planar top and bottom edges.
Do not fold over the lip or run cable in the 0.15 underside gap.
The module receptacle position, west-facing connector turn, latch opening,
cable thickness and shell-lift slack still require a routed assembly check.
The slot is a case reservation only.

## Verification and delivery

Full gate exited 0 with **145 PASS / 0 FAIL / 6 DISP**. The brief's
101 was at 6940ca462. The later d155b789f checks bring the supplied
redo-verify_case_overlap.log to 135 PASS. All remain, plus ten for the
gauge, three posts, five lands and populated insertion. Repeated shell
drop, shelf drop and swing, hinge, pin, button and JBATT checks.
The six DISP lines match the prior log exactly.

- Wing thumb relief −1.009 mm plan rim, 0.69/0.72 skins.
- HC6-R frame opening 0.0000 mm.
- Full skirt proxy intersections in mm³, right shelf 26.145459,
  right JBATT 6.390095, left shelf 26.447941, left cover 3.435730.

From hardware/case/issue-overlap-redesign run build_case_overlap.py,
verify_case_overlap.py and render_case_overlap.py in order using
~/workspace/tools/cad-venv/bin/python. See seat-{build,gate,render}.log.
Regenerated shell-central, centre-infill and dependent trackpad-cover
STEP/STL plus renders/render-top{,-v6}.png and render-section-centre.png.

The linked Git metadata was read-only and approval failed. Named refs
are in .integ-runtime/seatgit. Bundles seat-base (requires parent),
seat-geometry, seat-exports and seat-final (latter three require base)
are in .integ-runtime. Changes also present in the shared worktree.
Token usage unavailable in this runtime.
