# Wireless Wing 17L / 17R fabrication review · 2026-12-13

**DRAFT / NOT FOR ORDER.** Hold for DFM and engineering review.
**16L and 16R are NOT CURRENT.** Their retained artwork, ZIPs and placement
files are historical. This BOM and these instructions apply only to 17L and 17R.

## Source and artwork

KiCad 9.0.9, two copper layers, 1.2 mm finished thickness, nominal 35 µm
copper. Use the corresponding Edge.Cuts as the routing profile. Each
`wwing-17?-gerber.zip` contains the 26 files under its `gerber/17L` or
`gerber/17R` directory, including a mixed-plating metric Excellon drill file.
Run `sha256sum -c SHA256SUMS` here to verify sources and review files.

| Board | PCB SHA-256 | 0.30 mm plated via drills | 1.70 / 2.20 mm NPTH |
|---|---|---:|---:|
| 17L | `dcb0661499eea3370ec1884773e3a41e84c805bfb08d2ccc6526327f3c5fd8c1` | 301 | 42 / 4 |
| 17R | `146ca9294e122cffdf03b903d7180d3c451314ec84e338922cf1fabb752b4a59` | 424 | 42 / 4 |

## D-069 overlap joint

Precision-route through the 14 JINT lands on F.Cu at the mating edge
(east on 17L, west on 17R). Copper intentionally extends 0.6598 mm and
0.6579 mm respectively beyond the profile so the lands finish flush.
Preserve the 0.8 mm lanes on 1.27 mm pitch. Confirm copper-to-edge
capability and inspect for lifting, burrs and bridges. Keep all other
copper inside the profile. Hand-solder Wing F.Cu to Main B.Cu with Main
above Wing. Verify pin 1 GND and pin 14 HALL_3V3 before joining.

## Assembly

Use `BOM-jlcpcb.csv` per board with its matching
`CPL-jlcpcb-gerber-frame-17L.csv` or `CPL-jlcpcb-gerber-frame-17R.csv`.
48 bottom placements per board include 24 GRM188R71C104KA01D, 21
TMAG5253BA3IQDMRR (BA3 only) and 3 TMUX1208PWR. No substitutions.
Exclude JINT, 15 test lands and 46 mechanical holes from placement.
Coordinates are absolute mm (KiCad X, negative KiCad Y), with KiCad
rotations unchanged. Verify bottom orientation, X2SON pin 1 and centroids
in the assembler preview. Use nonmagnetic fixtures near sensors.

## Release blockers

- KiCad reports 14 intentional JINT edge errors per board. 17R also
  has a B.Cu GND track 0.2574 mm from the edge against a 0.30 mm rule.
- Hole clearance against 0.25 mm fails once on 17L (0.2335 mm) and
  ten times on 17R (minimum 0.1510 mm). Review hole-to-hole warnings
  (1 / 8), including overlapping drills, before fabrication.
- Review dangling tracks and vias, silk over copper, the 17L copper
  sliver, via tenting and pad overlap with the fabricator. Confirm
  the six unconnected MUX pins (3 and 9 on each) with engineering.
  No clearance or drill exceptions have been granted by this package.
