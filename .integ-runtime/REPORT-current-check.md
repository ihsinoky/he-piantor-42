# Wireless copper DC trial · 2026-12-17

**Engineering hold.** Neither HALL_5V nor VBUS exists on the three specified
boards at integration-20261213 a06644a3d663d1f9e98860cd0c1dd8aa55045dbb.
Their drops are unavailable, never zero by assumption. Four-layer Main
excluded. No board change indicated by this screen. No push, order or payment.

## Board SHA-256

```text
65dac67236110e52991b5c5f0e34fa5f8d474e5a54f84ed5f767897370cd1599  hardware/kicad/qualification/issue-299-wwing/17L/wwing-17l.kicad_pcb
1089c6802b33bd8c2ceaa218975a8aa1dd21ee54f539d15cdb5837d3bb3d695e  hardware/kicad/qualification/issue-299-wwing/17R/wwing-17r.kicad_pcb
81b307e1f65c4ce3f23bd09ec4ae09d0a5a3888661d5d76303694c2e0266e3d3  hardware/kicad/qualification/issue-303-pwr/pwr-row.kicad_pcb
```

## Trial and fallback

Git clone failed at hatch-egress-proxy port 3128. GitHub file access
recovered the [MIT solver](https://github.com/hminhphi/kicad-pcb-workflow/blob/main/skills/pcb-current-check/scripts/current_check.py)
and skill instructions. Local source copy SHA-256
56d5d71eaa505ad428c9ac9560c71ed502026adc5b61393ea124bcbe1eea25c8.
KiCad Python imported pcbnew and NumPy. pip found no PyMuPDF distribution
and automatic approval rejected both escalated retries. Even --help
stopped at the pymupdf/fitz imports. **No upstream solver run.**

Source inspection found a DC sheet grid on F.Cu and B.Cu only, with
25 µm barrel walls and an extra 50 S for plated component holes. This
copy does not solve inner planes. No thermal, transient or measured result.

The independent [fallback](current_estimate.py) uses KiCad polygons from
stored fills, pads and tracks, Pillow rasterization and a SciPy sparse
conductance solve. Both Wing boards are 1.2 mm and the power row is
0.8 mm, all two-layer. Assume 35 µm Cu, 20 °C, ρ = 1.72 × 10⁻⁸ Ω m,
25 µm cylindrical via/PTH plating over board thickness, no solder shunt.
Point contacts at pad centers and solid annulus centers approximate
current spreading. Grid rounding can close gaps or lose narrow traces.
0.20 and 0.15 mm trials lost connections on 17L. All loads connected at
0.10 mm. Mesh convergence unproven. Treat figures as screening estimates.

## Results at 127 mA per board

| Wing | HALL_3V3 max | GND max | Worst paired loop |
|---|---:|---:|---:|
| 17L | 2.45 mV HA6 | 2.30 mV HA4 | 4.55 mV HA4 |
| 17R | 2.65 mV HA5 | 2.47 mV HC3 | 5.02 mV HC3 |

JINT.14 feeds 21 U_H sensors equally (6.048 mA each, pin 1).
Return via pin 2 to ideal common JINT pins 1/3/5/7/11/13, solved
by reciprocity. Pin 5 copper retained. No separate MUX draw.
Paired maxima sum feed and return at the same device. The historical
127 mA is a trial load, not a verified wireless operating maximum.

Power row uses the same illustrative current independently of conversion
ratio. BT3.1 → F1.1 RAW 0.245 mV, F1.2 → J2.1 FUSED 0.208 mV,
J2.2 → J1.1 VBAT_OUT 0.550 mV, J1.2 → BT1.1 PACK_NEG 1.333 mV.
Total 2.335 mV excluding fuse, external switch, wires and contact losses.
Independent FUSED trace check uses two 0.8 mm wide segments of 1.00
and 2.05 mm. ρL/(wt) gives 1.87 mΩ or 0.238 mV, about 14% above
the grid result, consistent with wider pad copper and grid rounding.

## Decision

[Issue 157](../docs/issue-157-main-dual-wing-stage1.md) used 125 °C and
20% width reduction on the legacy dual-Wing design. The 51.34 mV
old Main HALL branch and 64.60 mV VBUS loss take the modeled sensor
from 4.51948 to 4.46814 to 4.40354 V, below 4.50 V. Those upstream
paths differ from today's downstream wireless copper. Do not add these
figures to the wireless estimates or infer that the old deficit is fixed.

Updated the current [Wing release blockers](../hardware/kicad/qualification/issue-299-wwing/manufacturing/FABRICATION.md)
and its checksum, leaving historical #147 unchanged. Proposed 33 mV
Wing allocation (1% of nominal) passes at nominal only. Verify worst
source, load minima, process corners and joint losses before sign-off.
Keep D-073 contact qualification separate.

## Reproduction

From repo root with the integration KiCad environment available, run

```sh
source .integ-runtime/xenv
sha256sum -c .integ-runtime/current.sha
OPENBLAS_NUM_THREADS=1 python3 .integ-runtime/current_estimate.py 0.1
```

[Results](current-results.txt) omit KiCad debug chatter. Incremental
current-final.bundle exposes current-check over a06644a3d from the
separate integration Git directory. Earlier bundles are checkpoints.
Token usage unavailable from this runtime.
