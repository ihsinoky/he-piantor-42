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
    "git", "show", "060bc51d9:hardware/kicad/qualification/issue-292-wmain/wmain.kicad_pcb"
])
fixed = protected(baseline)
assert len(fixed) == 14 and fixed == protected(board.read_bytes()), "JINT or outline changed"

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
              for f in b.GetFootprints() for a in f.Pads() if a.GetNetname()}
    assert schematic == copper and len(copper) == 191, "connected pin mismatch"
    print("191 connected pin assignments match, DRC residuals match reviewed list")
