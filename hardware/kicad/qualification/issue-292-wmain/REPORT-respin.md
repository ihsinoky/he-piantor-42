# Main respin · 14 December 2026

**Engineering candidate, no purchase release.** D-075 records the board
and the D-074 baseline. KiCad 9.0.9 was used throughout.

## Electrical evidence

Restored 7203b2481 and 3e9ad84a0 on 060bc51d9. The restored project had
189 DRC items. A 0.40 mm deliberate clearance control left the count
unchanged. Changing semicolon comments to # activated the rule file.
With enclosedByArea for both objects, the 0.10 mm width rule exposed
199 segments and the clearance check found 12 pairs. Widened the
out-of-field runs and split two transitions near U1. The D-057 exception
requires complete containment. The field has not expanded.

The nominal adapter position interfered with the JINT_R escape and trackpad
keepout. Translating JPAD to (115.30,94.25) preserved Q_OR and CPOUT.
Moved the A escape via, diverted the B track and rerouted VBUS at 0.12 mm.
The F-10 J1 library land matches byte for byte. The unnetted MP anchors
are isolated. From pin 1 to 6 the J2 destinations are 12, 11, 9, 10, 4, 11.
The adapter's Gerber verifier passed six paths. Confirm the physical FFC
contact faces and latch clearance on the sample.

Run checks/respin.py and checks/verify_dangling.py with KiCad's Python
from this directory. Run checks/copper_containment.py wmain.kicad_pcb
with Shapely and pcbnew. Results for board 508b55d8a follow.

- ERC 0 errors and 0 warnings. Zero opens and 191 matching connected
  pin assignments. XML export still prints an annotation warning. The
  CLI also reports a missing API schema in this unpacked runtime.
- Both JINT footprint blocks and all 12 outline objects are byte-identical
  to 060bc51d9. Minimum via gaps are 0.317743 mm left and 0.339020 mm right.
  3,541 copper shapes checked, zero crossing or touching. A 0.505 mm edge
  target cleared the 0.4981 mm ground pour. Only 28 JINT lands are close.
- [61 individual DRC items](checks/respin-residuals.csv) remain visible.
  KiCad flags 28 D-069 mating lands and JSWD as errors. The JSWD courtyard
  overlaps the keepout by 6.95 mm² per whole-set review. It has no fitted
  component and no pad centres inside. Retain the D-063(b) deviation.
  No other error types remain.
- The other 32 items are 21 track and 11 via warnings. Removing all 68
  initial warnings created 18 opens. After iterative pruning and refill,
  deleting any remaining flagged item individually created one open.
  Keep those connections. Removing one CSV entry made the gate fail.

## Mechanical evidence and sample checks

Run extract_boards.py, build_case_overlap.py and verify_case_overlap.py
in [the case directory](../../../case/issue-overlap-redesign) with cad-venv.
The 135 passing checks include shell drop, switch motion, F-10 at (0,−14.5),
FH12 and the cable exit. Six existing dispositions cover Wing rim relief,
HC6-R and four keycap proxies. No new exceptions. The first FH12 envelope
overlapped the 315° boss by 5.396 mm³. Its new Z 9.45 underside gives
0.25 mm nominal clearance. Verify screw length and engagement before
assembly. Keep the tip above the connector. The exit check covers only
the first straight section. A full return bend, insertion and the proposed
75 mm cable remain to be tested.

Use the [Panasonic EVQP7J01P drawing](https://api.pim.na.industrial.panasonic.com/file_stream/main/fileversion/245500#page=3).
The four straight solder terminals provide retention. The north pair
is BTN and the south pair GND. Check terminal rows, solder strength and
overtravel against a physical switch. SW1 is at assembly X −5. The
independent power slide remains at X 0.

Insert sw1-plunger from inside the centre infill before dropping the
shell. The curved face sits about 0.1 mm inside the wall. The flange is
captured between the wall and skirt. No top hole or mushroom is used.
Nominal tip Y 71.75 leaves 0.25 mm free play. Check printed fit and shim
as necessary. The housing and case clear 0, 0.25 and 0.50 mm displacement.
At 0.55 mm the stop engages in the interference test. Verify reliable
return across the free play, simultaneous power-on hold and repeated
presses. The plunger relies on switch return and has no separate spring.

## Packages and remaining work

Run `python3 checks/verify_packages.py` from the Main directory with KiCad 9.0.9 on PATH. A negative control expecting 45 Main placements failed as intended.

Fresh exports matched 28 Main and 11 power-row plot, drill and job files
after removing timestamp headers. Placement coordinates and angles matched
46 and 2 rows respectively. Both SHA256SUMS manifests passed. Main ZIP
entries matched the loose files. See [Main](manufacturing/FABRICATION.md)
and [power row](../issue-303-pwr/manufacturing-row/FABRICATION.md).
Power-row DRC and opens were zero. Row schematic parity remains unavailable.
Keep J1 precision routing and the D-073 contact bench checks open.

The PMO decision addressed Main escapes. Wing changes remain separate.
Reproduced 17R with ten hole clearances and eight drill-spacing items,
17L with one each and one copper sliver. Neither has opens. No Wing
files were changed.
