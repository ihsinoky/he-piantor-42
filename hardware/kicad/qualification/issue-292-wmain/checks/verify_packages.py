"""Compare both packages with fresh KiCad 9 exports. Run from the Main directory."""
import csv
from pathlib import Path
import subprocess
import tempfile
import zipfile


def rows(path):
    with path.open(newline="") as stream:
        return list(csv.DictReader(stream))


def normalized(path):
    metadata = (b"CreationDate", b"DRILL file", b"Created by KiCad", b"G04 #@! TF.MD5")
    return [line for line in path.read_bytes().splitlines()
            if not any(key in line for key in metadata)]


def verify(board, package, folder, layers, count):
    subprocess.run(["sha256sum", "-c", "SHA256SUMS"], cwd=package, check=True)
    plots = package / folder
    files = {p.name: p for p in plots.iterdir()}
    with tempfile.TemporaryDirectory(dir=".") as tmp:
        output = Path(tmp).resolve()
        for args in (["gerbers", *layers, "-o", str(output) + "/"],
                     ["drill", *(["--excellon-separate-th"] if board.stem == "wmain" else []), "-o", str(output) + "/"],
                     ["pos", "--format", "csv", "--units", "mm", "-o", output / "pos.csv"]):
            subprocess.run(["kicad-cli", "pcb", "export", *args, board.name],
                           cwd=board.parent, check=True)
        assert set(files) == {p.name for p in output.iterdir()} - {"pos.csv"}
        for name, path in files.items():
            assert normalized(path) == normalized(output / name), name
        positions = {r["Ref"]: r for r in rows(output / "pos.csv")}

    cpl = rows(package / "CPL-jlcpcb-gerber-frame.csv" if board.stem == "wmain" else next(package.glob("CPL*.csv")))
    bom = {r["Designator"]: r for r in rows(package / "BOM-jlcpcb.csv")
           if not r.get("Note", "").startswith("no part")}
    assert len(cpl) == len(bom) == count
    assert set(bom) == {r["Designator"] for r in cpl}
    for row in cpl:
        ref = row["Designator"]
        pos = positions[ref]
        for axis in "XY":
            assert float(pos["Pos" + axis]) == float(row["Mid " + axis].removesuffix("mm")), ref
        assert float(pos["Rot"]) % 360 == float(row["Rotation"]) % 360, ref
        assert row["Layer"] == pos["Side"], ref
        assert bom[ref]["Footprint"] == pos["Package"], ref
        assert pos["Val"] in bom[ref]["Comment"], ref

    if board.stem == "wmain":
        with zipfile.ZipFile(package / "wmain-gerber.zip") as archive:
            assert sorted(archive.namelist()) == sorted(files)
            for name, path in files.items():
                assert archive.read(name) == path.read_bytes(), name
        grouped = []
        for group in rows(package / "BOM-jlcpcb-consolidated.csv"):
            refs = group["Designator"].split(",")
            assert len(refs) == int(group["Quantity"])
            for ref in refs:
                for key in ("Comment", "Footprint", "LCSC Part #"):
                    assert group[key] == bom[ref][key], ref
            grouped.extend(refs)
        assert sorted(grouped) == sorted(bom)
    print(board, len(files), "files and", count, "placements verified")


verify(Path("wmain.kicad_pcb"), Path("manufacturing"), "gerber", [], 46)
power = Path("../issue-303-pwr")
verify(power / "pwr-row.kicad_pcb", power / "manufacturing-row", "gerbers",
       ["-l", "F.Cu,B.Cu,F.Mask,B.Mask,F.Paste,B.Paste,F.Silkscreen,B.Silkscreen,Edge.Cuts"], 2)

# Prototype assembly is the full set less the single hand-fitted connector.
main = Path("manufacturing")
for full, top in (("BOM-jlcpcb-consolidated", "BOM-prototype-top"),
                  ("CPL-jlcpcb-gerber-frame", "CPL-prototype-top")):
    audit = rows(main / (full + ".csv"))
    prototype = rows(main / (top + ".csv"))
    assert [r for r in audit if r["Designator"] != "JPAD"] == prototype
    assert len(audit) == len(prototype) + 1
    if full.startswith("CPL"):
        assert len(prototype) == 45 and all(r["Layer"] == "top" for r in prototype)
        assert next(r for r in audit if r["Designator"] == "JPAD")["Layer"] == "bottom"
    else:
        assert sum(int(r["Quantity"]) for r in prototype) == 45
        assert next(r for r in audit if r["Designator"] == "JPAD")["Comment"] == "FH12-12S-0.5SH(55)"
paste = (main / "gerber/wmain-B_Paste.gbp").read_text()
assert paste.count("D03*") == 14 and "JPAD" in paste and "JINT" not in paste
print("Prototype 45 top placements, JPAD bottom hand-fit, JINT paste-free")
for path in [*main.glob("BOM*.csv"), *main.glob("CPL*.csv"), *main.glob("gerber/*_Paste.*")]:
    assert "JIDC" not in path.read_text(), path
