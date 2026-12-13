#!/bin/sh
set -eu
K=${KICAD_CLI:-kicad-cli}
"$K" sch erc --exit-code-violations -o erc.txt adapter.kicad_sch
"$K" pcb drc --all-track-errors --schematic-parity --exit-code-violations -o drc.txt adapter.kicad_pcb
"$K" pcb export gerbers -l F.Cu,B.Cu,F.Mask,B.Mask,F.Silkscreen,F.Paste,Edge.Cuts -o fab/ adapter.kicad_pcb
"$K" pcb export drill -o fab/ adapter.kicad_pcb
"$K" pcb export pos --format csv --units mm -o placement.csv adapter.kicad_pcb
"$K" sch export pdf -o schematic.pdf adapter.kicad_sch
python3 verify.py
