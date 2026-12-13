from build123d import Box, Pos, import_step
from pathlib import Path
# 0.25 adhesive, 0.8 FR4, 2.0 connector + 0.25 allowance
for path in sorted(Path('../../../case/issue-overlap-redesign').glob('*.step')):
    part=import_step(path)
    for y in [-14.5,-24]:
        box=Pos(0,y,1.125)*Box(15,16.5,3.05)
        print(path.name,y,round(part.distance_to(box),4),[str(s.bounding_box()) for s in hit.solids()] if (hit:=part & box) else [],flush=True)
