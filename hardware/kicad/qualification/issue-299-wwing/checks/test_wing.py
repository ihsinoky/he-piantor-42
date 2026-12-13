"""Exercise the gate with synthetic failures added to real board copper."""
from shapely.affinity import translate
from wing_containment import ROOT, EDGES, copper, check

for variant, (_, direction, _, _) in EDGES.items():
    board = copper.p.LoadBoard(str(ROOT / variant / f'wwing-{variant.lower()}.kicad_pcb'))
    outline = copper.outline_poly(board)
    items = list(copper.items(board))
    assert check(variant, outline, items)
    pad = next(i for i in items if i.get('ref') == 'JINT')
    assert not check(variant, outline, items + [dict(pad, ref='J2', desc='injected J2')])
    items.remove(pad)
    for changes in [dict(number='15'), dict(layer='B.Cu'),
                    dict(poly=translate(pad['poly'], xoff=direction * .05)),
                    dict(poly=translate(pad['poly'], yoff=-61))]:
        assert not check(variant, outline, items + [dict(pad, **changes)])
