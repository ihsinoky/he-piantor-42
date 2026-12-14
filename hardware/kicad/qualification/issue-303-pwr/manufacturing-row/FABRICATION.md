# D-073 power row · engineering hold

Use pwr-row.kicad_pcb only. Two layers, 0.8 mm, 176 × 15.4 mm.
Preserve all three routed slots. J1 tabs have 0.22 mm nominal copper
to the east edge. JLCPCB CLOSE applies here. Specify precision routing (±0.10 mm) and obtain written registration
acceptance before fabrication. Verify J1 orientation in assembly preview.
CPL uses KiCad absolute coordinates with Y increasing north. Only F1 and
J1 are machine placed. Hand-wire the pack ends and remote switch.

KiCad 9.0.9 DRC found zero violations and zero opens. The row
schematic passes ERC and native parity with zero findings. BT1 is the
negative wire pad and BT3 is positive. The D-073 bench gate in
../REPORT-power-board-contact-fix.md remains open. No order authorization.
Run sha256sum -c SHA256SUMS from this directory with the source board present.
