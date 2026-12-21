# Matrix ↔ Main bench fixtures

Use the two KiCad 9 projects independently. Each manufacturing directory contains one bare-board Gerber/drill ZIP. Both are two-layer FR-4 with green mask and white silk. Matrix adapter thickness is 1.6 mm and Main breakout thickness is 1.2 mm. Preserve the Main breakout's exposed copper edge. Confirm fabrication review before ordering.

## Hand assembly

- Fit one vertical keyed DC3-14P (2×7, 2.54 mm, 1 mm holes) on top of each PCB. Match the notch to the silk gap and pin 1 to the red stripe of a straight 14-way, 1.27 mm, 15 cm FC-14P ribbon.
- Align the Main breakout's right edge under the left edge of the bench Main, with 4 mm overlap. Mate F.Cu to B.Cu, 1 to 1 and 14 to 14. Support the breakout while plugging and unplugging.
- Fit Matrix JX as two downward 1×7 male strips 15.24 mm apart, with pin 1 at upper left viewed from the top. Remove XIAO. The IDC projects south. Fit three 100 kΩ 0603 resistors and three 2×3 headers, banks B, A, C from top to bottom. Each bank has two equivalent rows. Use **one horizontal shunt per bank**. Bridge EN to IN for MUX_EN0 or EN to 0 for GND. Never bridge both positions.
- Fit two 1×2 headers on the right. Leave **JP_PWR OPEN** and JOUT disconnected for normal local supply. Disconnect all power before changes. Check continuity, shorts and supply isolation before power-up. Power Main first and shut it down last.
- For mode 2 only, disconnect Matrix supplies and remove Matrix R_SHUNT first. Confirm isolation from the regulator. Wire JOUT + to R_SHUNT.2 or TP_RAIL_N, then close JP_PWR. JOUT G is ground. Remove the shunt cap and wire before restoring R_SHUNT.

Run KiCad ERC and PCB DRC with schematic parity for each project. Run verify.py with KiCad 9 Python and kicad-cli on PATH to compare the hosts, schematic exports, PCB pads and packaged Gerbers. Retain descriptive references when exporting. Physical fit and contacts have yet to be tested.
