> D-079 supersedes the historical JPAD proposal below. See [the current interface](../../../../docs/f10-optionA.md).

> Historical design inputs. D-075 and [the respin record](REPORT-respin.md) supersede the proposed coordinates and placement hold.

# Main respin inputs · 2026-12-13

Design only. Baseline is wmain.kicad_pcb at dcef3fa66 and the
[adopted case](../../../case/issue-overlap-redesign/build_case_overlap.py).
All dimensions in mm. Subtract (100,70) from PCB XY for assembly XY,
+Y south. Use Main Z 6.00–7.20. The November concept predates this arc
and board stack.

## SW1

Replace the top tact land at PCB (95,140) with an F.Cu normally open
momentary side-actuated SMT tact with mechanical hold-downs. Keep BTN
(P0.23) west and GND east, short/long/held-at-power-up semantics and no
new wire. Target actuator axis assembly X −5, Z 8.30, facing +Y,
free tip Y 72.40 (PCB 95,142.40). This is a tip datum, not a library origin.
Main edge interpolates to Y 72.19 there and retreats to 71.37 at X −8.
Budget X −8…−2, Y 67…71 for pads and body, height ≤2.0 above Main
(0.30 below Z 9.50 field). Require supported lands with fab edge setback
across the full width. Select MPN from drawing and move body inward or
revise tip length if necessary. No assumed rectangular board extension.

Keep the independent power slide at X 0 on the battery bay south pad
(X ±4.5, Y −3.37…−2.37). SW1 is on the exterior south arc, far from
that bay and clear of the ±19.5 tray splits. Preserve the support at
(−5,64), perimeter seat and locator load path. Check lateral retention
under repeated presses.

At X −5 Z 8.30 a +Y line through the current STEPs crosses shell-central
at 72.896…75.277 and centre-infill at 75.429…77.455. Cut a bottom-open
skirt clearance for the full swept flange and a separate closed guide
through the infill. Keep the guide entirely in one part. Recheck the
shell drop and the remaining roof. Delete the Ø5.2 cover relief requirement,
mushroom and top access reservation. Leave the trackpad cover continuous
at SW1. Retire legacy assembly steps 0-2 and 5-3 for this operation.

Trial face 3.2 × 1.6 in a 3.8 × 2.2 slot, centred on axis. Match the
arc with 0.10 recess at rest (centre Y 77.355). Inside flange seats
against a profiled wall stop. Tip Y 72.65 gives 0.25 air and 4.705
centre length. Use a broad nose allowing ±0.40 lateral error and light
return flexure to seat the flange across free play. Insert from inside
before shell installation. Gauge printed slide fit and shim tip length
to 0.20–0.30 actual gap. Set inward stop after guaranteed actuation
and before rated overtravel including stack error. Verify release,
flushness, simultaneous power-on hold and access with cover fitted.

Estimate one local BTN termination and GND return plus hold-down clearance
within roughly 8 × 6 near old pads (93.4,140) and (96.6,140).
Budget 2–5 mm per tail and 0–2 return vias pending selected pinout.

## JPAD

Use the F-10 adapter J1 pattern F10.pretty/FH12-6S-0.5SH(55).kicad_mod
([land reference](https://raw.githubusercontent.com/KiCad/kicad-footprints/master/Connector_FFC-FPC.pretty/Hirose_FH12-6S-0.5SH_1x06-1MP_P0.50mm_Horizontal.kicad_mod)).
F-10 measured only 0.0225 mm² overlap per anchor. Replace the whole
footprint including paste, mask, pin mark and courtyard. Keep F.Cu 0°,
mouth south, origin PCB (111.35,98.65) for this specific library.

| Feature | Old | Proposed PCB coordinates and size |
|---|---|---|
| 1–6 | 0.30 × 1.80 | X 110.10…112.60 step 0.50, Y 96.80, 0.30 × 1.30 |
| MP pair | ±2.20,+1.60 from row, 1 × 1.2 | X 108.20 and 114.50, Y 100.05, 1.80 × 2.20 |
| Courtyard | placeholder | X 106.80…115.90, Y 95.65…103.55 |

Preserve PAD_3V3, GND, PAD_SCL, PAD_SDA, PAD_DR, GND in order.
Keep MP electrically isolated pending manufacturer review. Confirm
bottom contact, latch motion and pin 1 at both ends against the actual
FFC. Check F-10 continuity through to J2 (12,11,9,10,4,11).
Trial opposite-face 75 mm link to adapter near (0,−14.5) needs a
south exit and turn north. Verify bend radius, cable sweep, shell,
315° boss, latch access and insertion sequence on populated models.

**Placement hold.** The fixed row is a routing starting point.
Right MP covers CPOUT GND centre (114.8,100.475) and via
(115.038,99.174). VBUS runs through both MP regions at Y 100.4
and down X 114.6. Q_OR at (108,96) occupies the new courtyard.
Budget a local power cluster re-layout including those two parts,
VBUS detour with original current capacity and displaced vias, then
inspect all six contact tails for shortened toe coverage and re-fan
as needed. Preserve decoupling loops. Allow roughly 15 × 13 of review
area plus cable clearance. If power placement fails, translate the
whole connector and recheck all six escapes. No global reroute assumed.

Before release reconcile symbols, footprint revisions and BOM, verify
manufacturer drawings, refill planes, run full DRC, opens, ERC and
parity, inspect fabrication layers, then test physical fit and function.
Neither placement is released for fabrication.
