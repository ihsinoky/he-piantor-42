"""Check the exported 17 mm gate against the parametric solids."""
from pathlib import Path
import math
import keycap as k

root = Path(__file__).parent
for suffix, depth, diameter in [("-dish035", .35, 0), ("", .5, 0),
                                ("-dish060", .6, 0), ("-vent", .5, 2)]:
    cap = k.build_cap(17, dish_depth=depth, vent_diameter=diameter)
    step = k.bd.import_step(root / f"keycap-p17{suffix}.step")
    for shape in (cap, step):
        assert shape.is_valid and len(shape.solids()) == 1 and shape.volume > 0
    assert abs(step.volume - cap.volume) < .001
    print(suffix or "primary", round(step.volume, 4))
    if not diameter and depth == .5:
        control = step
    if diameter:
        assert abs(control.volume - step.volume - math.pi * (16.5 - k.CAVITY_W)) < .001
        assert step.cut(control).volume < .001
