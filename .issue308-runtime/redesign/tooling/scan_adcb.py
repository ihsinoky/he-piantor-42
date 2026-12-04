#!/usr/bin/env python3
"""Scan via candidates for ADC_B south of U1.46, print least-violating."""
import pcbnew as p
from xcheck import XCheck

xc = XCheck('s1c.kicad_pcb')
best = []
for iy in range(25):
    for ix in range(53):
        x = round(72.55 + ix * 0.05, 3)
        y = round(119.90 + iy * 0.05, 3)
        v = xc.check('ADC_B', [('F', 73.80, 121.10, x, y, 0.10)], [(x, y)], margin=0.0)
        worst = min((r['req'] - r['d'] for r in v), default=-1.0)
        desc = [(r['kind'], r.get('onet', ''), round(r['d'], 3)) for r in v[:3]]
        best.append((len(v), round(worst, 4), x, y, desc))
best.sort()
for row in best[:15]:
    print(row)
