"""Compare KiCad XML export to all Wing component values and numbered pads."""
from pathlib import Path
import subprocess
import tempfile
import xml.etree.ElementTree as ET

import pcbnew

ROOT = Path(__file__).resolve().parents[1]


def verify(variant):
    base = ROOT / variant / f'wwing-{variant.lower()}'
    with tempfile.TemporaryDirectory() as tmp:
        xml = Path(tmp) / 'nets.xml'
        subprocess.run(['kicad-cli', 'sch', 'export', 'netlist', '--format',
                        'kicadxml', '-o', xml, base.with_suffix('.kicad_sch')], check=True)
        tree = ET.parse(xml)
    board = pcbnew.LoadBoard(str(base.with_suffix('.kicad_pcb')))
    components = tree.findall('components/comp')
    values = {c.get('ref'): c.findtext('value') for c in components}
    footprints = list(board.GetFootprints())
    assert len(components) == len(values) == len(footprints) == 110
    assert values == {f.GetReference(): f.GetValue() for f in footprints}
    pads = {}
    for f in footprints:
        for pad in f.Pads():
            if pad.GetAttribute() == pcbnew.PAD_ATTRIB_NPTH:
                assert not pad.GetNumber() and not pad.GetNetname()
                continue
            key = f.GetReference(), pad.GetNumber()
            assert key not in pads
            pads[key] = pad.GetNetname()
    pins = {}
    nc = set()
    for net in tree.findall('nets/net'):
        nodes = net.findall('node')
        for node in nodes:
            key = node.get('ref'), node.get('pin')
            assert key not in pins
            name = net.get('name')
            if node.get('pintype', '').endswith('+no_connect'):
                assert len(nodes) == 1 and name.startswith('unconnected-')
                nc.add(key)
                name = ''
            pins[key] = name
    assert nc == {(f'U_MUX_{bank}', pin) for bank in 'ABC' for pin in ('3', '9')}
    assert pins == pads, pins.items() ^ pads.items()
    print(variant, len(values), 'refs', len(pads), 'pads', len(nc), 'explicit NC')


if __name__ == '__main__':
    for variant in ('17L', '17R'):
        verify(variant)
