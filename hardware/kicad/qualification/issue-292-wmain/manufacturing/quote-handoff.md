# D-079 four-board set · review only

No RFQ, upload, procurement or payment. PMO independent review comes first.
The earlier D-058 pricing is obsolete. See [metrology and cable gates](../../../../../docs/f10-optionA.md).

| One each | Package under hardware/kicad/qualification | Assembly |
|---|---|---|
| wmain | issue-292-wmain/manufacturing | 45 top placements. Ship M1 tab intact, JIDC hand-fit for bench only. Hand-solder Hirose FH12-12S-0.5SH(55) on B.Cu, inspect under magnification. |
| 17L | issue-299-wwing/manufacturing, 17L ZIP and CPL | 48, shared Wing BOM |
| 17R | issue-299-wwing/manufacturing, 17R ZIP and CPL | 48, shared Wing BOM |
| pwr-row | issue-303-pwr/manufacturing-row | 2 placements. Retain precision routing and contact bench gates. |

Exclude 16 mm Wings and the retired adapter. The Cirque module and
separate cable are integration parts. Use each package's SHA256SUMS.
Main audit files include all 46 placements in 24 groups. Use the
prototype top-only derivatives for assembly planning. Keep the bottom
paste layer out of the prototype stencil job. Inspect pin 1 and both MP
joints. Do not energize before the 12-conductor continuity check.

After independent clearance, confirm slot CAM, D-058 fine geometry,
JINT edge acceptance and JSWD disposition. Compare top-only plus hand
assembly with two-sided assembly and check dated stock for the actual
Cirque lot, Hirose and qualified cable. No supplier selection yet.
