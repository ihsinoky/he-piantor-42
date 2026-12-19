# Main D-079 engineering sample · fabrication hold

The 9.20 × 5.50 R1 internal profile is unplated routing in Edge_Cuts.
Do not duplicate as a drill or plate the wall. Confirm finished slot size,
edge insulation and copper web tolerances at CAM review.

Use the four-layer 1.2 mm board identified in SHA256SUMS. The archive contains
the KiCad 9.0.9 layer set, job and drills. Use copper, profile, mask, silk,
paste and drills for fabrication. Drawing and courtyard files are references.
Do not treat the job file as approval to manufacture.
Before power, verify J1 pins 12, 11, 10, 9 and 4 reach JPAD 1, 2, 3, 4 and 9
respectively. Verify all seven isolated ways and both connector faces.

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
- The complete BOM and CPL include hand-installed JPAD on bottom.
  For prototype placement use BOM-prototype-top.csv and CPL-prototype-top.csv
  with top paste only. B.Paste is reference only. Never stencil JINT.
  BOM-jlcpcb.csv includes mechanical and bare pad references for audit.
  CPL uses absolute board coordinates with north-positive Y. Confirm all
  rotations, connector mouths, LED and diode polarity in assembly preview.
  Verify EVQP7J01P contact rows, travel and FH12-12S-0.5SH(55) cable
  orientation on samples. No stock codes assumed for those two items.

Run sha256sum -c SHA256SUMS in this directory with the source tree present.

## SW1 land check

[Panasonic, page 3, EVQP7J01P straight terminals without boss](https://mediap.industry.panasonic.eu/assets/imported/industrial.panasonic.com/ac/cdn/e/control/switch/light-touch/catalog/sw_lt_eng_3529s_side.pdf#page=3)
shows a 5.0 × 2.5 mm outer span and 2.2 × 0.4 mm inner gaps, each
±0.1 mm. The library and placed part both use four 1.40 × 1.05 mm
lands centred at (±1.80, ±0.725) mm. These reproduce all four nominal
dimensions. With the actuator facing +Y, the rear pair is pin 1 (BTN)
and the front pair is pin 2 (GND), consistent with the circuit drawing.
