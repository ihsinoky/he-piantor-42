# D-079 | F-10 integration drawing and acceptance record

Review candidate only. Dimensions in mm. No sample was available.
Every fitted dimension, insertion, face, notch and tolerance below is a
**pre-fabrication hold** until the actual lot and mating pair are measured.

| Item | Drawing evidence | Remaining hold |
|---|---|---|
| TM040040-2023-302 | Cirque GP-DS-170415 v1.2 pp.6–7 Fig.2, p.15 Table 4. Ø40, total 5.15 ±0.20, PCB 0.74 ±0.125, J1 projection 4.10 | Gauge stack, bow and deflection at Z12.70. Mouth Z7.55 nominal, 7.35 maximum stack, 7.75 minimum. Bare Main gap before milling 0.35 nominal, 0.15 minimum. |
| J1 L × W × H | Cirque pp.8–9 Figs.3–4 Tables 1–2 specify Molex 78127-1128. [Molex 781271002](https://www.ic-components.ru/files/f3/0781271020.pdf#page=4) sheets 1–3, end view, section M-M and [12-way row](https://tz.yic-electronics.com/datasheet/f3/0781271020.pdf#page=6) for 78127-1220 give 7.6 × 3.05 × 4.1 and reference FPC insertion 2.7. Recommended width 6.50 ±0.07 and stiffener ≥4.00 | Confirm fitted 1128 or replacement, terminal span, housing and cable centre offset. Do not transfer the 1220 depth to an uninspected socket. |
| J1 R and clocking | Fig.2 component view, estimated R15–16.5 per Carbon | Measure R and signed angles to all three notch centres, notch width, depth and height. R15.5 is the design datum only. |
| Cable | [Molex SD-15266-001](https://www.molex.com/content/dam/molex/molex-dot-com/products/automated/en-us/salesdrawingpdf/152/15266/152660321_sd.pdf?inline=) selection chart and end views, 12 circuits, 152660117/118 30 ±2 A/D, 119/120 51 ±2 A/D, stiffeners 8 ±2, ends 0.30 ±0.05 | Verify lot, flexible t, width, plating, end tolerance against both sockets and static R_min. Neither stock length released. |
| Both insertions | Measure L_insert separately from each mouth to seated tip. L_stiff is total rigid length per end | Exposed rigid length = max(0, L_stiff − L_insert). Both results unknown. Reject any bend within stiffener. Obtain supplier bend rating and require R ≥ max(2, R_min). |
| Main | [Hirose CL0586-0704-0-55](https://www.hirose.com/product/p/CL0586-0704-0-55), [2D drawing link](https://www.hirose.com/en/product/p/CL0586-0704-0-55/documents?path=%2Fapi%2Fv1%2Fproducts%2FCL0586-0704-0-55%2Fdocuments%2Fdrawing_2d%2Fcontent%3Flang%3DEN) | Confirm latch sweep, entry height, land pattern and pin marking against controlled drawing and sample. |

[JLC outline guide](https://jlcpcb.com/blog/pcb-board-outline) gives Ø0.8 minimum cutter and R0.4 inside corners. Require CAM acceptance of the larger R1 routed window and deburr/insulate its edges.

## Placement and cable section

Use assembly coordinates (+Y south), centre C=(0,48), and
r along (1,1)/√2. Transverse w runs along (−1,1)/√2.
The board origin offset is (+100,+70). With equal absolute radius and
identical radial cable paths the reflected NE and SE concepts have equal
length. The initial 11 × 5.5 rectangular clearance scan found SYS_3V3
at SE and SYS_3V3 plus PAD_EN at NE, with MUX_OUT_A near the NE corner.
NE also displaced vias and their return clearances. Choose SE. The B.Cu
anchor required a separate ADC_A detour. Keep the other B.Cu exclusion
outside the local courtyard opening and all front keepouts.

| Feature | Review geometry |
|---|---|
| J1 / slot centre | r=15.5, w=0, assembly (10.960155,58.960155), PCB (110.960155,128.960155). Use 9.20 along w × 5.50 radial, R1 all corners. |
| Housing limit | Centred 8.10 × 3.70 × 4.10. At maximum stack the model gives 0.558 mm to Main. Check actual eccentricity and router tolerance before machining. |
| JPAD | r=8.50, w=0, assembly (6.010407,54.010407), KiCad B.Cu 45°. Mouth faces −r. Pads and slot long axis parallel. Body gauge r=4.10..11.50, width 12.10, Z4..6. Open actuator clearance box r=3.10..7, width 11, Z2..4. |
| Alignment | Provisional top-view offsets +35°, −25°, +135° from SE give 80°,20°,180°. Key tips R19.65, 0.8 wide, Z12.18. Cover pockets clear keys. Fig.2 and p.12 do not establish the fitted datum here. Validate signed clocking and notch fit before printing. |

[Section through both mouths](../hardware/case/issue-overlap-redesign/renders/render-f10-section.png)
and [solid constructor](../hardware/case/issue-overlap-redesign/f10.py).
The following are design limits for a custom jumper. All points have w=0.
Use 44.00 free between mouths with total cut length 44 + both measured
insertions. Keep flexible thickness ≤0.20, rigid ends ≤0.35 and width ≤7.
Verify end thickness against both manufacturers’ acceptance bands.

1. Descend at r=15.5 from z=7.35, 7.55 or 7.75 to 3.20.
2. Follow the clockwise R2 quadrant centred (13.5,3.2) to (13.5,1.2).
3. Run inward to (u,1.2), then clockwise around the left half of the R2
   circle centred (u,3.2) to (u,5.2).
4. Run outward to (4.1,5.2). Set u=(z−3.2+3π+13.5+4.1−44)/2.
   The same length accommodates all three stacks. Straight legs are
   thickened over their full length to bound stiffeners. Keep exposed
   stiffeners strictly below 4.15 at J1 and 10.31 at JPAD when seated, **2.81 at JPAD during lift**. Compared
   with the direct R2 path the reserve exceeds 30 mm. The [continuous sweep test](../hardware/case/issue-overlap-redesign/verify_f10_lift.py) bounds all intermediate positions during a straight 15 mm lift. Qualify actual
   15 mm lift, insertion force and retention on the bench. No twist.

The 1220 reference insertion gives **3.3 / 5.3 / 7.3 mm** exposed at
6 / 8 / 10 mm stiffener length. Nominal and long 15266 ends fail this
path. A controlled 4–6 mm end merits evaluation only after measuring
insertion. The reference stock jumper is on hold. Use a feed leader and
a deburred insulated slot, engage J1 before seating and close JPAD with
the tray off. The lowest ribbon surface is 1.75 above the floor. A floor
cut gives no required clearance benefit. A fixed rib would limit the
fold's travel. Preserve the floor and test blind tuck and chafe on hardware.
Qualify edge bonding, creep and tap deflection per D-078 and Cirque p.12.

## Polarity and placement drawing

[Cirque GP-DS-170415 pp.8–9, Table 1 and Fig.4](https://www.mouser.com/pdfdocs/TM040040_SPI-I2C-PINNTrackpad_SPEC1-21.pdf)
requires conductors on the pin-1 side. Check the mark in component view.
[KiCad FH12 land](https://raw.githubusercontent.com/KiCad/kicad-footprints/master/Connector_FFC-FPC.pretty/Hirose_FH12-12S-0.5SH_1x12-1MP_P0.50mm_Horizontal.kicad_mod)
uses 0.30 × 1.30 pads from x=−2.75 to +2.75 at y=−1.85 and isolated
1.80 × 2.20 anchors at (±4.65,1.40). The bottom flip puts contact 1 at
assembly (5.374011,57.263098) and 12 at (9.263098,53.374011).

In Cirque GP-DS-170415 v1.2 Fig. 2 (p. 7), looking at the component
side, J1 is on the right with 12 above 1. Fig. 4 (p. 9) places it on
the left with 1 above 12. Both put 1 clockwise from the connector
centre. Looking down from the sensor side reverses handedness. With
+Y south, the counterclockwise tangent at SE is (+1,−1)/√2 = −w.
Thus Table 1 pin n has w = (n−6.5) × 0.50 mm. Projecting the JPAD
coordinates above onto w gives +2.75 for pad 1 and −2.75 for pad 12.
All bends are about w, so each untwisted conductor keeps its transverse
coordinate and J1 n reaches JPAD 13−n. Keep the footprint at 45°.

| J1 and conductor | JPAD | Main |
|---|---|---|
| 1, 2, 3 SCK/MISO/SS | 12, 11, 10 | NC each |
| 4 DR | 9 | PAD_DR |
| 5, 6, 7, 8 MOSI/BTN2/BTN3/BTN1 | 8, 7, 6, 5 | NC each |
| 9 SCL | 4 | PAD_SCL |
| 10 SDA | 3 | PAD_SDA |
| 11 GND | 2 | GND |
| 12 VDD | 1 | PAD_3V3 |

The Hirose product record above specifies bottom contact. The
[FH12 catalogue, p. 4](https://www.hirose.com/en/product/series/FH12/documents?path=%2Fapi%2Fv1%2Fseries%2FFH12%2Fdocuments%2Fproduct_series_catalog%2Fcontent%3Flang%3DEN)
lists 586-0704-0 in the 0.5 mm bottom-contact drawing group. On
2026-12-19 the 2D link yielded only reference notices in extracted text.
No readable drawing could be archived. **Sample-gated hold** on the
assumed MP-side entry (−r), pin mark and contact face. Compare the
controlled drawing and fitted sample before accepting the cable model.

In the (r,Z) section the tangent changes from −Z to +r through −270°.
The outward (+r) face at J1 therefore ends facing +Z at the B.Cu
bottom-contact Hirose. Use same-face A **only if** J1 exposes contacts
outward, opposite-face D if inward. A/D selection preserves conductor order. **Face selection unresolved.**
Verify contact normals and the pin-1 stripe independently and buzz all
12 ways unpowered before connecting supply. Reject reversed VDD/GND or
any commoning of unused ways. Confirm I²C and R1 DNP.

## Ground and routing review

The 11 mm trial slot restricted the via-side return. At 9.20, the
[plane check](../hardware/kicad/qualification/issue-292-wmain/checks/f10_plane.py)
measures 3.0124 and 3.0290 mm continuous strips with round ends
across r=12.75..18.25 at transverse ±6.62. These are nominal CAD
widths. Obtain a tolerance review before release. The 0.5055 mm
In1 clearance and the ground strips leave little manufacturing margin.
Do not widen the slot to accommodate an oversized sample without rerouting
and rechecking the return paths.

Accept the local radial-outer In1 web of 2.64 mm for review only.
The actual contour gap is 2.63655655 mm on both 516783376 and this
revision. The limiting void at PCB (109.535006,137.634519) surrounds
a Ø0.9906 JSWD TC2050 alignment hole. Its radial clearance is only
about 0.25 mm. Recovering 0.3634 mm would intersect the hole even with
zero clearance. Moving the hole alone breaks the probe pattern. Keep
the pattern and clearance intact. In1 remains one polygon, both
transverse paths exceed 3 mm and there is no new USB or U1 return
void. The contour measurement excludes plated GND drill bores, which
are included in the transverse strip checks. Require CAM tolerance
review before release.
