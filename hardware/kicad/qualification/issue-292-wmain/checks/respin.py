"""Run with KiCad 9 pcbnew Python from the wmain directory."""
from pathlib import Path
import csv
import json
import math
import re
import subprocess
import tempfile
import xml.etree.ElementTree as ET

import pcbnew as pcb

board = Path("wmain.kicad_pcb").resolve()
root = Path(__file__).parent


def protected(data):
    blocks = re.findall(rb'\n\t\((?:footprint|gr_\w+).*?\n\t\)', data, re.S)
    return [b for b in blocks if b'"JINT_' in b or b'"Edge.Cuts"' in b]


baseline = subprocess.check_output([
    "git", "show", "3ba01f6d6:hardware/kicad/qualification/issue-292-wmain/wmain.kicad_pcb"
])
fixed = protected(baseline)
current = protected(board.read_bytes())
assert len(fixed) == 14 and len(current) == 22
assert [b for b in current if b in fixed] == fixed, "JINT or outer outline changed"
slot = [b for b in current if b not in fixed]
assert sum(b"gr_arc" in item for item in slot) == 4
assert sum(b"gr_line" in item for item in slot) == 4
for item in re.findall(rb'\n\t\((?:footprint|zone).*?\n\t\)', baseline, re.S):
    if re.search(rb'"(?:H[123]|U1|MODULE_FIELD_FINE|ANTENNA_KEEP_OUT)"', item):
        assert item in board.read_bytes(), item[:140]
print("Outer edges, JINT, H1-H3, U1 and RF rules byte-identical")
def front(text):
    return sorted(item for item in re.findall(rb"\n\t\(footprint .*?\n\t\)",text,re.S)
                  if b'(layer "F.Cu")' in item.split(b"(uuid")[0] and b'"JPAD"' not in item)

assert front(baseline) == front(board.read_bytes()) and front(baseline)
print("All other front footprints identical. No additions in trackpad exclusion.")
b = pcb.LoadBoard(str(board))
vias = [v for v in b.GetTracks() if isinstance(v, pcb.PCB_VIA)]
for f in b.GetFootprints():
    if f.GetReference() not in ("JINT_L", "JINT_R"):
        continue
    gaps = []
    for pad in f.Pads():
        w, h = pad.GetSize()
        theta = math.radians(pad.GetOrientationDegrees())
        c, s = math.cos(theta), math.sin(theta)
        for via in vias:
            x, y = via.GetPosition() - pad.GetPosition()
            gap = math.hypot(max(0, abs(c*x-s*y)-w/2), max(0, abs(s*x+c*y)-h/2))
            gaps.append((gap - via.GetWidth(0)/2) / 1e6)
    print(f.GetReference(), "minimum via gap (mm)", min(gaps))
    assert min(gaps) >= 0.30

with tempfile.TemporaryDirectory(dir=".") as tmp:
    report = Path(tmp) / "drc.json"
    subprocess.run(["kicad-cli", "pcb", "drc", "--all-track-errors", "--format", "json",
                    "-o", report, board], check=True)
    drc = json.loads(report.read_text())
    assert not drc["unconnected_items"]
    actual = sorted((i["type"], j["uuid"], j["description"]) for i in drc["violations"]
                    for j in i["items"] if j["description"] not in
                    ("Segment on Edge.Cuts", "Arc on Edge.Cuts"))
    with (root / "respin-residuals.csv").open() as stream:
        expected = sorted((r["type"], r["uuid"], r["item"]) for r in csv.DictReader(stream))
    assert len(drc["violations"]) == len(expected) and actual == expected, "DRC set changed"
    sch = board.with_suffix(".kicad_sch")
    subprocess.run(["kicad-cli", "sch", "erc", "--exit-code-violations", "-o",
                    Path(tmp) / "erc.rpt", sch], check=True)
    net = Path(tmp) / "net.xml"
    subprocess.run(["kicad-cli", "sch", "export", "netlist", "--format", "kicadxml",
                    "-o", net, sch], check=True)
    schematic = {(a.get("ref"), a.get("pin")): n.get("name").lstrip("/")
                 for n in ET.parse(net).iter("net") for a in n.findall("node")
                 if not n.get("name").startswith("unconnected-")}
    copper = {(f.GetReference(), a.GetNumber()): a.GetNetname()
              for f in b.GetFootprints() for a in f.Pads() if a.GetNetname() and not a.GetNetname().startswith("unconnected-")}
    nc = {int(a.GetNumber()) for a in b.FindFootprintByReference("JPAD").Pads()
          if a.GetNetname().startswith("unconnected-")}
    assert nc == {5, 6, 7, 8, 10, 11, 12}
    # Cirque Figs. 2 and 4 put J1.1 at -w in assembly view.
    jpad = b.FindFootprintByReference("JPAD")
    signals = {4: "PAD_DR", 9: "PAD_SCL", 10: "PAD_SDA", 11: "GND", 12: "PAD_3V3"}
    for pin in range(1, 13):
        pad = jpad.FindPadByNumber(str(13 - pin))
        x, y = pad.GetPosition() - jpad.GetPosition()
        w = (y - x) / (1e6 * math.sqrt(2))
        assert abs(w - (pin - 6.5) * .5) < .00001
        assert pad.GetNetname() == signals.get(pin, f"unconnected-(JPAD-Pad{13-pin})")
    print("All 12 J1 conductor positions and JPAD nets match")
    print("Pin counts",len(schematic),len(copper))
    assert schematic == copper and len(copper) == 190, "connected pin mismatch"
    print("190 connected pin assignments match, DRC residuals match reviewed list")
