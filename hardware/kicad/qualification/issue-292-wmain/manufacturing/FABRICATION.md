# Main engineering sample · D-075 candidate · hold for review

Use the four-layer 1.2 mm board at revision 508b55d8a. The archive contains
the KiCad 9.0.9 layer set, job and drills. Use copper, profile, mask, silk,
paste and drills for fabrication. Drawing and courtyard files are references.
Do not treat the job file as approval to manufacture.

- Require written qualification for 0.05 mm track and space inside
  MODULE_FIELD_FINE only (X 69.3–80.9, Y 113.55–123.4). Elsewhere require
  0.10 mm track and space. The project targets 0.505 mm copper to edge.
- Only the 28 JINT overlap lands run close to the edge. Confirm registration,
  solder dam and edge routing. Minimum measured pad-to-via copper gap
  is 0.3177 mm. No castellation or plating of the outline.
- Inspect via-in-pad locations including U4. Require filling and planar
  finishing wherever a via interrupts solderable area. Review stencil and
  mask for U1 and both isolated JPAD anchors. Check ANT_LINK and supplies
  before RF bring-up. JSWD is an exposed, bare pogo field.
- Use BOM-jlcpcb-consolidated.csv with CPL-jlcpcb-gerber-frame.csv.
  BOM-jlcpcb.csv includes mechanical and bare pad references for audit.
  CPL uses absolute board coordinates with north-positive Y. Confirm all
  rotations, connector mouths, LED and diode polarity in assembly preview.
  Verify EVQP7J01P contact rows, travel and FH12-6S-0.5SH(55) cable
  orientation on samples. No stock codes assumed for those two items.

Run sha256sum -c SHA256SUMS in this directory with the source tree present.
