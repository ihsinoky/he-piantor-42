"""M1 physical and pin gates. Run from the wmain directory after plotting."""
import math
from pathlib import Path
import re
import subprocess
import sys

import pcbnew as pcb
import shapely as sh
from copper_containment import classify, items, outline_poly

case = Path("../../../case/issue-overlap-redesign").resolve()
sys.path.insert(0, str(case))
import extract_boards as extract

source = Path("wmain.kicad_pcb")
board = pcb.LoadBoard(str(source))
outline = outline_poly(board)
assert len(outline.interiors) == 2
xmin, ymin, xmax, ymax = outline.bounds
assert xmax-xmin <= 85 and ymax-ymin <= 75
print("M1 envelope mm", xmax-xmin, ymax-ymin)
loops, _ = extract.loops_from_pcb(extract.parse(extract.tokenize(source.read_text())))
restored, _ = extract.depanel_main(loops)
original = subprocess.check_output(["git", "show", "df9a74cbd:"+extract.MAIN_PATH], text=True)
baseline, _ = extract.loops_from_pcb(extract.parse(extract.tokenize(original)))
for name, old, new in zip(("Main", "F-10"), baseline, restored, strict=True):
    delta = max(math.dist(a, b) for a, b in zip(old, new, strict=True))
    error = sh.Polygon(old).symmetric_difference(sh.Polygon(new)).area
    print(name, len(new), "vertices, max delta mm", delta, "area mm²",
          sh.Polygon(new).area, "symmetric difference", error)
    assert delta <= .001 and error <= .01
assert sh.Polygon(loops[2]).contains(sh.Point(79.4, 87.5))
assert classify(sh.Point(79.4, 87.5).buffer(.1), outline)[0] == "CROSSING"

# Link plan §4.3, indexed independently of the schematic and the PCB.
expected = "GND MUX_OUT_C GND MUX_OUT_B GND MUX_OUT_A GND MUX_EN0 MUX_A2 MUX_A1 GND MUX_A0 GND HALL_3V3".split()
def xy(v):
    return v.x/1e6, v.y/1e6


def pads(ref):
    return list(board.FindFootprintByReference(ref).Pads())


def by_pin(ref):
    data = sorted(pads(ref), key=lambda p: int(p.GetNumber()))
    assert [int(p.GetNumber()) for p in data] == list(range(1, 15))
    return data


def compare(nets):
    assert nets == expected


header = by_pin("JIDC")
actual = [p.GetNetname() for p in header]
compare(actual)
compare([p.GetNetname() for p in by_pin("JINT_L")])
for a, b in [(2, 6), (1, 14)]:
    wrong = actual.copy()
    wrong[a-1], wrong[b-1] = wrong[b-1], wrong[a-1]
    try:
        compare(wrong)
    except AssertionError:
        print("Rejected pin swap", a, b)
    else:
        raise AssertionError("pin mutation escaped")

copper = list(items(board))
def point(z):
    return z.real, z.imag


def strip(a, u, left, right):
    return sh.Polygon([point(a+u*(s+1j*d)) for s, d in
                       [(left, -.5), (right, -.5), (right, .5), (left, .5)]])


holes = []
A, B, C = 82.882+74.734j, 77.874+100.5j, 63.5+118j
for ref, a, b, offset, rows in [
    ("MBN", A, B, 1.4, [(14,), (1, 1), (12, 10)]),
    ("MBS", B, C, 1.8, [(9, 8), (1, 1), (6,), (1, 1), (4,), (1, 1), (2,)])]:
    u = (b-a)/abs(b-a)
    drills = sorted(pads(ref), key=lambda p: p.GetPosition().y)
    assert len(drills) == len(rows)+1
    for i, pad in enumerate(drills):
        assert pad.GetAttribute() == pcb.PAD_ATTRIB_NPTH
        assert xy(pad.GetDrillSize()) == (.5, .5)
        pos = xy(pad.GetPosition())
        assert math.dist(pos, point(a+u*(offset+1.25*i))) < .000002
        holes.append(pos)
    start, stop = (0, 6.67) if ref == "MBN" else (.53, 11.65)
    seam = sh.LineString([point(a+u*d) for d in (start, stop)])
    setback = min(seam.distance(x["poly"]) for x in copper if x["layer"].startswith("In"))
    print(ref, "inner copper setback including both end margins", setback)
    assert setback >= .50
    area = strip(a, u, offset-.3, offset+1.25*len(rows)+.3)
    near = [x for x in copper if x["poly"].intersects(area)]
    for i, row in enumerate(rows):
        s = offset + 1.25*i
        web = strip(a, u, s, s+1.25)
        found = sorted((x["layer"], x["net"]) for x in near if web.intersects(x["poly"]))
        wanted = sorted((l, expected[n-1]) for l, n in zip(("F.Cu", "B.Cu"), row))
        assert found == wanted, (ref, i+1, found, wanted)
        for x in near:
            if web.intersects(x["poly"]):
                assert x["kind"] == "track"
                section = web.intersection(x["poly"])
                width = .25 if x["net"] in ("HALL_3V3", "GND") else .18
                assert abs(section.area-width) < .00001
        print(ref, i+1, found)
    assert len(near) == sum(map(len, rows))
    assert not any(x["layer"].startswith("In") for x in near)

gap = min(sh.MultiPoint(holes).distance(x["poly"]) for x in copper) - .25
print("NPTH to copper minimum mm", gap)
assert gap >= .25 - .000002
# Four exposed, single-track knife windows on the retained side.
cuts = []
for drawing in board.GetDrawings():
    if drawing.GetLayer() != pcb.F_Mask:
        continue
    axis = sh.LineString([xy(drawing.GetStart()), xy(drawing.GetEnd())])
    assert abs(axis.length-1) < .00001
    window = axis.buffer(drawing.GetWidth()/2e6)
    touched = [x for x in copper if x["layer"] == "F.Cu" and x["poly"].intersects(window)]
    assert len({x["net"] for x in touched}) == 1
    assert sum(x["poly"].covers(axis) for x in touched) == 1
    cuts.append(touched[0]["net"])
    print("Knife", cuts[-1], axis.centroid.coords[0])
assert sorted(cuts) == ["HALL_3V3", "MUX_OUT_A", "MUX_OUT_B", "MUX_OUT_C"]

plots = Path("manufacturing/gerber")
def drill_points(kind, diameter):
    data = (plots / f"wmain-{kind}.drl").read_text()
    code, = re.findall(r"^(T[0-9]+)C"+re.escape(diameter)+r"$", data, re.M)
    group = data.split("\n"+code+"\n")[1].split("\nT")[0]
    return [(float(x), -float(y)) for x, y in re.findall(r"X([\d.]+)Y(-[\d.]+)", group)]


def match(points, positions):
    assert len(points) == len(positions)
    for pos in positions:
        assert sum(math.dist(p, pos) < .00072 for p in points) == 1


match(drill_points("NPTH", "0.500"), holes)
match(drill_points("PTH", "1.000"), [xy(p.GetPosition()) for p in header])
for side, ext in (("F", "gtl"), ("B", "gbl")):
    data = (plots/f"wmain-{side}_Cu.{ext}").read_text()
    flashes = re.findall(r"%TO.P,JIDC,(\d+)\*%\s+%TO.N,([^*]+)\*%\s+X(\d+)Y(-\d+)D03", data)
    assert len(flashes) == 14
    assert {int(i) for i, *_ in flashes} == set(range(1, 15))
    for i, net, x, y in flashes:
        p = header[int(i)-1]
        assert net == expected[int(i)-1]
        assert xy(p.GetPosition()) == (int(x)/1e6, -int(y)/1e6)
        if side == "F":
            print("X2 JIDC", i, net, xy(p.GetPosition()))
for paste in plots.glob("*_Paste.*"):
    assert not re.search("JIDC|JINT_|MBN|MBS", paste.read_text())
print("Both X2 faces, PTH and NPTH coordinates match")

# Deleting each physical crossing must create exactly one new open.
# This catches accidental parallel routes that could bypass the cut.
seams = [sh.LineString([point(a), point(b)]) for a, b in
         [(A, A+(B-A)*.25), (B+(C-B)*.04, B+(C-B)*.50)]]
signals = set(expected) - {"GND"}
crossings = []
for t in board.GetTracks():
    if t.GetNetname() in signals and type(t).__name__ == "PCB_TRACK":
        path = sh.LineString([xy(t.GetStart()), xy(t.GetEnd())])
        if any(path.crosses(seam) for seam in seams):
            crossings.append((t.GetNetname(), t.m_Uuid.AsString()))
assert sorted(n for n, _ in crossings) == sorted(signals)
for net, uid in crossings:
    test = pcb.LoadBoard(str(source))
    assert test.GetConnectivity().GetUnconnectedCount(False) == 0
    track = next(t for t in test.GetTracks() if t.m_Uuid.AsString() == uid)
    test.Delete(track)
    test.BuildConnectivity()
    count = test.GetConnectivity().GetUnconnectedCount(False)
    print("Deleted", net, "crossing, opens", count)
    assert count == 1
