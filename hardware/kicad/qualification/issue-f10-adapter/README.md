# F-10 engineering sample • HOLD

Main #292 wmain.kicad_pcb JPAD is a generic land at (111.35,96.80), rotation zero. Six 0.30 × 1.80 pads on 0.50 pitch and two 1.00 × 1.20 mounting pads at (±2.20,1.60) relative to the row. [Hirose six-way KiCad land](https://raw.githubusercontent.com/KiCad/kicad-footprints/master/Connector_FFC-FPC.pretty/Hirose_FH12-6S-0.5SH_1x06-1MP_P0.50mm_Horizontal.kicad_mod) requires 0.30 × 1.30 and 1.80 × 2.20 at (±3.15,3.25) relative to its row. With rows aligned, each anchor overlaps by only 0.45 × 0.05 mm. Do not fit FH12 to Main. Adapter uses its own lands from that library and [the 12-way drawing](https://raw.githubusercontent.com/KiCad/kicad-footprints/master/Connector_FFC-FPC.pretty/Hirose_FH12-12S-0.5SH_1x12-1MP_P0.50mm_Horizontal.kicad_mod).

[Cirque specification](https://www.mouser.com/pdfdocs/TM040040_SPI-I2C-PINNTrackpad_SPEC1-21.pdf) ordering table 4 confirms TM040040-2023-302 flat I²C. Figure 3 corroborates the common connector assignments in table 1 (captioned SPI). Figure 4 identifies contact 1. Use 3.3 V gated supply. No protocol translation.

|Main / adapter J1|Signal|Adapter J2 / Cirque J1|
|---|---|---|
|1|PAD_3V3|12|
|2,6|GND|11|
|3|PAD_SCL|9|
|4|PAD_SDA|10|
|5|PAD_DR|4|

Leave module pins 1–3 and 5–8 open. Require pin-preserving harnesses. Check continuity by pin number at both ends before power.

## Assembly and harness trial

Build the sample from fab/ with 0.8 mm FR4, 1 oz outer layers, ENIG, tented vias, top stencil only. Use BOM.csv and placement.csv. Place J1 toward assembly +Y and J2 toward −Y. The silk dots mark pad 1. Check placement origins against connector bodies before machine assembly.

Mount on a 0.25 mm insulating adhesive layer at assembly (0, −14.5), PCB underside Z −0.40. The 15 × 16.5 × 3.05 mm test box includes 0.25 mm component headroom. Run check_case.py with build123d in this directory. The first number after each STEP name is centre Y, the next is minimum distance in mm, then intersection boxes. −24 is the deliberate failure control. At −14.5 the closest surface is the floor, 0.25 mm below the board. This tests the nine static case parts only. The switch, harness sweeps, populated electronics, adhesive bond and assembly access still need a fit trial.

Use 0.50 mm pitch, 0.30 mm reinforced ends. Both adapter sockets engage exposed copper toward the adapter PCB. Trial lengths are end-to-end estimates.

* J1 to Main, 6 ways, 75 mm. Opposite-face ends assuming a bottom-contact socket with the same numbering as J1. Allow a return bend at Main since both mouths face south. JPAD row (11.35,26.8) is about 39 mm from the J1 row. End orientation and length are conditional on a qualified socket.
* J2 to module, 12 ways, 125 mm. Trial opposite-face ends for 1→1. Put exposed copper on the module pin-1 side per Cirque Fig. 4 and §Interface Specifications. [Molex 78127-1128](https://www.digikey.com/en/products/detail/molex/0781271128/2789901) is vertical. Allow a return from the north exit and rise to the island centred at (0,48), about 65 mm south of the adapter row. Verify keyed orientation and actual connector offset on the sample before ordering production cable.

Run sh export.sh with KiCad 9 on PATH. It checks ERC, DRC and parity and recreates the production plots. verify.py independently follows Gerber centre lines through the Excellon holes. It complements KiCad's geometric clearance check.
