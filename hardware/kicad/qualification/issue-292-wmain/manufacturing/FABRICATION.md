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

## M1 breakaway tab · hold for CAM and bench qualification

Single PCB design with an electrically connected breakaway bench-test tab on
the west edge. DO NOT depanelize or break off the tab at the factory. Ship
intact as a single unit. No V-score. Keep the same four-layer 1.2 mm stack
throughout. Resolve any Different Design Fee and obtain written CAM acceptance
before lifting the hold.

- Mill the 2.0 mm wide separation slot along JINT_L as an **unplated** CNC
  route from the internal Edge.Cuts loop, like the F-10 slot. Register to
  all 14 mating lands. Do not retract, plate, score or bevel them. Review
  tool access at the southwest turn, R1 ends and registration to pad 14.
- Use wmain-PTH.drl and wmain-NPTH.drl together. Only the latter contains
  the four north and eight southwest Ø0.50 mm unplated perforations on
  1.25 mm pitch. Retain the 0.75 mm webs and intact end margins. Confirm
  nominal 0.250 mm minimum NPTH-to-copper gap at 0.25 mm tracks and
  0.285 mm at 0.18 mm tracks, including drill registration and tool
  tolerance. Do not substitute a denser perforation pattern. Preserve
  both inner-layer setbacks and the four deliberate top mask openings.
- JIDC (DC3-14P, vertical keyed 2×7, 2.54 mm) is DNP for assembly.
  Hand-solder through-hole only for M1. Exclude from SMT BOM, CPL and
  stencil. No paste on either JINT or anywhere on the tab. Exclude
  B.Paste for prototype PCBA. Leave both JINT rows clean and untinned.
- X minimum shifts west to 59.50 mm. Regenerate CPL-jlcpcb-gerber-frame.csv
  and CPL-prototype-top.csv in the absolute Gerber frame. Do not translate
  by the bounding-box change. Check both against the assembly preview,
  especially JPAD and the 45 top placements, before release.

## M1 to M2 checklist

**Bench only while attached. No trial fit to Wing 17L or the case.**
Support the tab during header insertion and cable removal. Verify pin 1
(GND, southeast, stripe), key opening east, pin 14 (HALL_3V3) and straight
1:1 continuity before power. Use a keyed ribbon at most 15 cm long. Leave
Matrix adapter JP_PWR open for independent power. For Main power, isolate
Matrix USB, cells and R_SHUNT before closing JP_PWR. Never hot-plug.

1. Disconnect all cables, cells and supplies. Support Main flat beside
   the cut, support the tab independently and protect the mating lands.
   Under magnification, lightly sever the four exposed F.Cu traces across
   the middle of each CUT BEFORE SNAP window. Start with HALL_3V3.
   Cut only surface copper. Do not score the dielectric. Verify open
   circuit from each JIDC pin to its matching JINT_L pad with a DMM.

   | Net | Pin | Window centre X, Y in KiCad mm |
   |---|---:|---|
   | HALL_3V3 | 14 | 83.600, 79.200 |
   | MUX_OUT_A | 6 | 76.255, 105.543 |
   | MUX_OUT_B | 4 | 74.668, 107.475 |
   | MUX_OUT_C | 2 | 73.081, 109.407 |

2. Wear eye protection. **Never snap, twist or hand-break the board.**
   With the flat face of precision PCB flush cutters against B.Cu,
   cut perpendicular to the board, one 0.75 mm web at a time along
   the dashed lines through the hole centres. Nip the solid end margins
   separately as well. Keep both pieces supported through the last cut.
   Count three north and seven southwest webs. Stop if the tool cannot
   reach without flexing the board. Keep clear of MLCCs and JINT_L.
3. Inspect both faces and cut edges for copper smear and loose glass.
   No metal files. If needed, use two or three light strokes of
   nonconductive #400–600 abrasive normal to the edge, never dragging
   copper between conductors. Clean debris with IPA and dry thoroughly.
   Check underside flatness on glass. Reject downward burrs in the
   0.10 mm Wing gap. Dress outward projections to the nominal outline.
4. Before power, check HALL_3V3 and each output against GND, every adjacent
   pair and both stacked digital pairs (A0/A1 and A2/EN0) for shorts.
   Inspect the four cuts and nearby capacitors. Seal both exposed edges
   and cut sites thinly with insulating varnish or UV solder mask,
   keeping mating faces clean. Recheck flatness and insulation.
5. Only then fit and solder Wing 17L and proceed to case assembly.
   Confirm sensor settling and noise again after conversion. Quarantine
   any sample with damage, uncertain isolation or excess burrs.
