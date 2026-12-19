# F-10 Option A · 19 December 2026 · HOLD

D-079 records the PO choice. Worktree and named bundles are based on
3ba01f6d6. The four-board set is prepared for PMO review only. No
independent review, requote, push, order or payment occurred.

## Evidence

- [Metrology, polarity, coordinates and service path](../docs/f10-optionA.md).
  Cirque J1 is a vertical Molex 78127-1128 with a separate jumper. The
  78127-1220 drawing supplies reference geometry. No physical sample.
- SE +45° keeps the slot away from PAD_EN. The final unplated R1 opening
  is 9.20 × 5.50 at assembly (10.960155,58.960155). JPAD on B.Cu at
  (6.010407,54.010407) faces inward. SYS_3V3 bypasses the slot.
  ADC_A detours around an anchor, with the pad signals and ground rerouted.
  B.Cu has a local courtyard exception. The front exclusion is intact.
- KiCad 9.0.9. a.erc has zero errors and warnings. all.rpt has zero opens
  and **29 errors**, 28 JINT edge clearances plus JSWD in the trackpad
  keepout. These match the inherited errors. No rule relaxation or DRC
  exclusions. The requested zero-error result remains blocked by the
  protected mating geometry. The residual list drops obsolete dangling
  warnings. arespin.log verifies 190 connected pins, isolated NC set,
  unchanged front parts other than JPAD, H1–H3, U1, RF rules, outer
  Edge.Cuts and JINT byte identity (0.000 mm delta). CLI emitted the
  missing API schema diagnostic and netlist annotation warning.
- aplane.log verifies a single In1 polygon, 0.5055 mm to the slot,
  return strips 3.0124 and 3.0290 mm, no new voids beneath USB or U1.
  This leaves minimal process margin. Confirm fabrication tolerances.
- [Case section](../hardware/case/issue-overlap-redesign/renders/render-f10-section.png).
  Re-extracted inputs preserve the other three board hashes. The shell
  no longer has the NW slot. Three ribs and cover reliefs use provisional
  angular datums. The original shell passage gauge became a restored-web
  check. JPAD and exit checks use the new location. The retired adapter
  clearance remains a legacy regression probe only.
- cad-venv build, verify and render exited 0. arelease.log contains
  **164 PASS, 0 FAIL, 6 DISP**, dispositions identical to seat-gate.log.
  Maximum Z22.00 and surface Z12.70. Closed and open connector gauges
  clear by at least 1.5566 and 0.7000 mm respectively. At J1 mouth
  Z7.35/7.55/7.75 the housing clears Main by 0.5582/0.6416/0.5500 mm.
  Cable intersections with all 10 parts and four boards are 0.0000 mm³,
  minimum clearance 0.625 mm. alift.log bounds 15 mm of straight lift
  at fixed 44 mm free length and R2. No floor relief or guide added.
- [Four-board handoff](../hardware/kicad/qualification/issue-292-wmain/manufacturing/quote-handoff.md).
  averify.log checks the ZIP and fresh plots, drills and placements,
  including 45 top prototype placements and hand-installed bottom JPAD.
  The four straight cuts and four arcs appear on the profile Gerber.
  No duplicate slot operation in the drill file. awings.log verifies the
  Wing manifest. Main ZIP SHA256 is
  2ca412962675f8317c0df89584cf431779ec22aef5fba8f57472c8f4694d171d.

## Release blockers

Gauge results only. Check notch angles, housing dimensions, entry positions,
open sweep, adhesive support, bow and edge wear on hardware. The nominal
15266 stiffener would project 5.3 mm using the 1220 reference depth.
The J1 straight limit is 4.15 mm and the moving JPAD limit is 2.81 mm.
Qualify a controlled jumper including thickness, bend rating, insertion
depths, cable length and face. The polarity table is conditional. Verify
the stripe and buzz all twelve conductors unpowered. Resolve inherited
DRC findings and obtain independent Action 6 review before requote.

Milestones under .integ-runtime use matching named refs f10a-decision,
f10a-route (superseded trial), f10a-case and f10a-final. Only f10a-final
is the complete handoff. Bundles require the integration base. The shared
Git ref store is read-only, so local refs use optionA.git. The checkout
contains the edits without a branch switch. Token accounting unavailable
from this runtime.
