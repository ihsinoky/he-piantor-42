"""Run with KiCad 9 Python and kicad-cli on PATH. Only reads host boards."""
import hashlib
import re
import subprocess
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path
from zipfile import ZipFile

import pcbnew

BASE = Path(__file__).resolve().parent
BUS = "GND MUX_OUT_C GND MUX_OUT_B GND MUX_OUT_A GND MUX_EN0 MUX_A2 MUX_A1 GND MUX_A0 GND HALL_3V3".split()


def board(file, digest=None):
    if digest:
        assert hashlib.sha256(file.read_bytes()).hexdigest() == digest
        print(file.name, digest)
    return pcbnew.LoadBoard(str(file))


def pads(b):
    return {(f.GetReference(), int(p.GetNumber())): p
            for f in b.GetFootprints() for p in f.Pads() if p.GetNumber().isdigit()}


def xy(pad):
    return tuple(pad.GetPosition())


def check(actual, expected):
    assert actual == expected, actual.items() ^ expected.items()


def verify(name, matrix, host):
    folder = BASE / name
    pcb = board(folder / (name + ".kicad_pcb"))
    assert pcb.GetCopperLayerCount() == 2
    assert pcb.GetDesignSettings().GetBoardThickness() == (1600000 if matrix else 1200000)
    assert {pcb.GetLayerName(z.GetLayer()) for z in pcb.Zones() if z.GetNetname() == "GND" and z.GetFilledPolysList(z.GetLayer()).OutlineCount() > 0} == {"F.Cu", "B.Cu"}
    actual = pads(pcb)
    expected = {("JIDC", i): net for i, net in enumerate(BUS, 1)}
    if matrix:
        for i, pin in [(2, 3), (4, 2), (6, 1), (9, 9), (10, 8), (12, 7), (1, 13)]:
            net = BUS[i-1]
            assert host["U_XIAO", pin].GetNetname() == net.replace("MUX_OUT_", "MUX") + ("_OUT" if i in (2,4,6) else "")
            expected["JX", pin] = net
        for pin in (5, 6, 12, 14):
            expected["JX", pin] = f"unconnected-(JX-Pad{pin})"
        for bank, pin in zip("ABC", [10, 11, 4]):
            en = "EN_" + bank
            assert host["U_XIAO", pin].GetNetname() == en
            expected["JX", pin] = expected["R"+bank, 1] = en
            expected["R"+bank, 2] = "GND"
            for i, net in enumerate(["GND", "GND", en, en, "MUX_EN0", "MUX_EN0"], 1):
                expected["JP_EN"+bank, i] = net
        expected["JP_PWR", 1] = "HALL_3V3"
        expected["JP_PWR", 2] = expected["JOUT", 1] = "MODE2"
        expected["JOUT", 2] = "GND"
        for i in range(1, 15):
            x, y = xy(actual["JX", i])
            assert (x+44380000, y+116380000) == xy(host["U_XIAO", i])
        for target in [("TP_RAIL_N", 1), ("R_SHUNT", 2)]:
            assert host[target].GetNetname() == "HALL_3V3"
    else:
        for i, net in enumerate(BUS, 1):
            k = "JINT_L", i
            assert host[k].GetNetname() == net and host[k].IsOnLayer(pcbnew.B_Cu)
            expected[k] = net
            assert actual[k].IsOnLayer(pcbnew.F_Cu)
            assert tuple(actual[k].GetSize()) == tuple(reversed(tuple(host[k].GetSize()))) == (4600000, 800000)
            assert xy(actual[k]) == (19700000, 22755000-(i-1)*1270000)
            # Transform Main pad centres to breakout axes, allowing original rounding.
            import math
            a = math.radians(11)
            x, y = xy(host[k])
            dx, dy = x-79956900, y-89790700
            assert abs(dx*math.cos(a)+dy*math.sin(a)-2300000) < 10
            assert abs(dy*math.cos(a)-dx*math.sin(a)-(8255000-(i-1)*1270000)) < 10
    check({k: p.GetNetname() for k,p in actual.items()}, expected)
    with tempfile.TemporaryDirectory(dir=folder) as tmp:
        path = Path(tmp)/"net.xml"
        subprocess.run(["kicad-cli","sch","export","netlist","--format","kicadxml","-o",str(path),
                        str(folder/(name+".kicad_sch"))], check=True)
        xml = ET.parse(path)
        nets = {(n.get("ref"), int(n.get("pin"))): net.get("name")
                for net in xml.findall("./nets/net") for n in net.findall("node")}
        check(nets, expected)
        if matrix:
            for bank in "ABC":
                assert xml.findtext(f"./components/comp[@ref='R{bank}']/value") == "100k"
        for i,j in [(2,6),(1,14)]:
            bad = nets.copy()
            bad["JIDC",i],bad["JIDC",j] = bad["JIDC",j],bad["JIDC",i]
            try:
                check(bad, expected)
            except AssertionError:
                print(name, "rejected swap", i, j)
            else:
                raise RuntimeError("swap passed")
    archive = folder/"manufacturing"/(name+"-gerber.zip")
    with ZipFile(archive) as z:
        files = {Path(f).suffix:z.read(f).decode() for f in z.namelist()}
        assert len(z.namelist()) == 7 and set(files) == set(".gtl .gbl .gto .gts .gbs .gm1 .drl".split())
        # X2 attributes persist until replaced or cleared by TD.
        flashes = []
        for block in files[".gtl"].split("%TD*%"):
            net = None
            for r,i,label,x,y in re.findall(
                    r"%TO.P,(\w+),(\d+)\*%\n(?:%TO.N,([^*]+)\*%\n)?X(\d+)Y-(\d+)D03", block):
                net = label or net
                flashes.append((r,i,net,x,y))
        assert len(flashes) == len(actual)
        check({(r,int(i)):net for r,i,net,x,y in flashes},expected)
        for r,i,net,x,y in flashes:
            assert xy(actual[r,int(i)]) == (int(x),int(y))
        drills = {(round(float(x)*1e6),round(float(y)*1e6)) for x,y in
                  re.findall(r"^X([.\d]+)Y-([.\d]+)",files[".drl"],re.M)}
        assert drills == {xy(p) for p in actual.values() if p.GetDrillSize().x}
        assert len(drills) == (50 if matrix else 14)
        print(name, len(expected), "pads match XML, PCB and Gerber X2,", len(drills), "drills")
        print(archive.name, hashlib.sha256(archive.read_bytes()).hexdigest())
    for i in range(14):
        x,y = xy(actual["JIDC",i+1])
        assert (x,y) == ((6880000+2540000*(i//2),31070000-2540000*(i%2)) if matrix else
                         (10500000-2540000*(i%2),22120000-2540000*(i//2)))
        print(name, i+1, nets["JIDC",i+1], sorted(f"{r}.{p}" for (r,p),v in nets.items()
                                                if v==BUS[i] and r!="JIDC"))


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Assertions required")
    main = board(BASE.parent/"issue-292-wmain/wmain.kicad_pcb",
                 "121e8be60888eab2aba351f8e96e87a41bb48371d70efe8b2d68bef09879c53c")
    matrix = board(BASE.parent/"issue-288-wmatrix/wmatrix.kicad_pcb",
                   "5baf83c84f938b4acd787bd2694bd3b6434984dcc2c31410396b3081a113d6e7")
    verify("main-jint-breakout", False, pads(main))
    verify("matrix-adapter", True, pads(matrix))
