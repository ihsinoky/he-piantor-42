"""D-069 containment gate. Run with 17L or 17R from any directory."""
from pathlib import Path
import sys

from shapely.geometry import box, LineString

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT.parent / 'issue-292-wmain/checks'))
import copper_containment as copper

# As-saved mating Edge.Cuts X, outward direction, pin 1 Y, footprint
EDGES = {'17L': (163.1994, 1, 109.2711, 'OVERLAP14WM'),
         '17R': (36.8006, -1, 109.2411, 'OVERLAP14W')}
PINS = {str(i) for i in range(1, 15)}


def allowed(item, outline, variant):
    x, direction, first_y, footprint = EDGES[variant]
    if (item['kind'] != 'pad' or item['layer'] != 'F.Cu'
            or item['ref'] != 'JINT' or item['number'] not in PINS
            or item['footprint'] != footprint):
        return False
    y = first_y - (int(item['number']) - 1) * 1.27
    edge = LineString([(x, y - .4), (x, y + .4)])
    outside = item['poly'].difference(outline)
    limit = x + direction * .70
    strip = box(min(x, limit), y - .400000001, max(x, limit), y + .400000001)
    return (outline.boundary.covers(edge) and item['poly'].intersects(edge)
            and strip.covers(outside))


def check(variant, outline, items):
    accepted = set()
    other = invalid = touches = 0
    for item in items:
        kind, distance, area = copper.classify(item['poly'], outline)
        if not kind:
            continue
        if kind == 'CROSSING':
            if item.get('ref') != 'JINT':
                other += 1
            elif allowed(item, outline, variant) and item['number'] not in accepted:
                accepted.add(item['number'])
                kind = 'D-069'
            else:
                invalid += 1
        elif kind == 'TOUCHING':
            touches += 1
        print(kind, item['desc'], item['layer'], 'distance', distance, 'outside mm²', area)
    print(f'non-JINT crossings={other} invalid JINT={invalid} '
          f'touches={touches} accepted={len(accepted)}')
    return other == 0 and invalid == 0 and touches == 0 and accepted == PINS


if __name__ == '__main__':
    variant = sys.argv[1]
    if variant not in EDGES:
        sys.exit('Expected 17L or 17R')
    board = copper.p.LoadBoard(str(ROOT / variant / f'wwing-{variant.lower()}.kicad_pcb'))
    sys.exit(0 if check(variant, copper.outline_poly(board), copper.items(board)) else 1)
