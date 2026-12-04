#!/usr/bin/env python3
"""STEP 2 verification (b): can the router see the 0.25 mm pad-row gap that
BTN's escape uses (centred x=73.475 dive between the ADC_A/ADC_B pads)?
Old tooling (0.05 grid, MARGIN 0.012) vs new (0.025 grid, MARGIN 0.004),
same board (cleanup), same F-only A* from the BTN pad to (73.95, 120.00)."""
import numpy as np
import pcbnew as p
from gridworld import World
import router as _router
from router import Router, disc_cells, shape_cells, path_to_geometry
from xroute import region_floor_fn

b = p.LoadBoard('base-cleanup.kicad_pcb')
WIN = (71.0, 118.5, 76.5, 123.5)
GOAL = (73.95, 120.00)
padshape = None
for fp in b.GetFootprints():
    for pad in fp.Pads():
        if f"{fp.GetReference()}.{pad.GetNumber()}" == 'U1.47':
            padshape = pad.GetEffectiveShape(p.F_Cu)

def trial(cell, margin):
    _router.MARGIN = margin
    w = World(b, *WIN, cell=cell)
    r = Router(w, 'BTN', 0.10, region_floor_fn, via_penalty=0.9,
               via_blocked=np.ones((w.ny, w.nx), dtype=bool))
    start = np.zeros((3, w.ny, w.nx), dtype=bool)
    for (j, i) in shape_cells(w, padshape, 0.05):
        start[0, j, i] = True
    goal = np.zeros((3, w.ny, w.nx), dtype=bool)
    for (j, i) in disc_cells(w, GOAL[0], GOAL[1], 0.10):
        goal[0, j, i] = True
    res = r.astar(start, goal)
    return res, w

for (cell, margin, name) in [(0.05, 0.012, 'OLD 0.05/MARGIN 0.012'), (0.025, 0.004, 'NEW 0.025/MARGIN 0.004')]:
    res, w = trial(cell, margin)
    if res is None:
        print(f"{name}: NO PATH (gap invisible)")
    else:
        path, cost = res
        segs, vias = path_to_geometry(w, path)
        print(f"{name}: PATH FOUND, {len(path)} cells, {len(segs)} segments, vias {vias}")
        for s in segs:
            print(f"   layer {s[0]} ({s[1]:.3f},{s[2]:.3f})->({s[3]:.3f},{s[4]:.3f})")
