"""Confirm each retained dangling warning individually protects connectivity."""
import csv
from pathlib import Path
import pcbnew

with Path(__file__).with_name("respin-residuals.csv").open() as stream:
    rows = [row for row in csv.DictReader(stream) if row["type"].endswith("_dangling")]

for row in rows:
    board = pcbnew.LoadBoard("wmain.kicad_pcb")
    assert not board.GetConnectivity().GetUnconnectedCount(False)
    track = next(t for t in board.GetTracks() if t.m_Uuid.AsString() == row["uuid"])
    board.Delete(track)
    board.BuildConnectivity()
    assert board.GetConnectivity().GetUnconnectedCount(False) == 1, row
print(f"All {len(rows)} independent deletions created one open each")
