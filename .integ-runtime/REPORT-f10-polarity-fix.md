# F-10 polarity correction · 2026-12-19 · HOLD

Based on integration-20261213 at 516783376. No push, requote or order.
Use the [updated interface record](../docs/f10-optionA.md) for the full
trace, face assumptions and manufacturing holds.

## Electrical and manufacturing evidence

- Read Cirque GP-DS-170415 v1.2 Figs. 2 and 4 and Table 1 from
  TM040040_Spec.pdf (SHA256 fd10c3601f70b7c3e632165ca0db0ddf4f6a483b7b58bef6b7d31445ccf43802).
  Clockwise on the component side becomes −w in assembly. The ribbon
  preserves w. J1 12/11/10/9/4 reach JPAD 1/2/3/4/9 for 3V3/GND/SDA/SCL/DR.
  Changed the library and embedded symbol, JPAD nets and routing.
  All other ways are individually NC. No rotation or slot change.
- All 22 JINT and Edge.Cuts blocks compare byte for byte with the base.
  Case input extraction changed only the two Main hash fields.
- KiCad 9.0.9 pol-parity.log and pol.rpt show 12/12 positions, 190/190
  connected pins, ERC 0, opens 0. DRC matches the reviewed list exactly,
  28 JINT edge clearances and one JSWD keepout error. The CLI reported
  the missing API schema and the inherited netlist annotation warning.
- pol-plane.log confirms one In1 polygon, 0.5055 mm gap, 3.0124 and
  3.0290 mm transverse returns. Accept the unchanged 2.63656 mm outer
  contour web for review. Even removing all clearance to the fixed
  TC2050 locating bore cannot recover the required 0.36344 mm.
- Main ZIP SHA256 9943af40d9f1c2e55a39101eaa1d894c3ddd417d6b0688079ea59c2e84034d89.
  pol-hashes.log and pol-verify.log verify 42/42 hashes, 28 fresh
  export files and 46 placements, including 45 prototype top placements.
  JPAD remains hand-installed on bottom.

## Release holds

Hirose confirms bottom contact. Direct download failed and automatic
approval rejected the retry. The web PDF extraction exposed no usable
entry view. Obtain the controlled drawing and confirm entry, pin mark,
contact normals and latch on samples. Keep A/D, J1 radius, clocking,
notches, insertions, stiffeners, cable and lift qualification open.
Buzz all twelve ways unpowered before supply. Require CAM review,
inherited DRC disposition, independent polarity review and requote.

## Delivery

Named refs in .integ-runtime/polarity.git and matching incremental
bundles f10pol-route and f10pol-final require 516783376. Use the final
bundle for handoff. Shared branch unchanged. Token counts unavailable
in this runtime.

## Case gate

Rebuilt in an isolated copy after extraction. All ten STL files match
the checkout byte for byte. After a process interruption, reran verify,
render and lift against the rebuilt parts. All exited 0. See pol-*.log
for 164 passes, six dispositions, zero failures and the 15 mm lift pass.
Updated the obsolete NW opening comment in render_case_overlap.py.
