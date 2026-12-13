#!/usr/bin/env python3
"""Import a freerouting SES, refill zones, save. Separate process.
Usage: import_ses.py <board.kicad_pcb> <file.ses>"""
import sys, hashlib, os
import pcbnew

board_path, ses = sys.argv[1], sys.argv[2]
pro_path = board_path.replace(".kicad_pcb", ".kicad_pro")
pro_before = hashlib.sha256(open(pro_path, "rb").read()).hexdigest()
b = pcbnew.LoadBoard(board_path)
ok = pcbnew.ImportSpecctraSES(b, ses)
print("SES import:", ok)
filler = pcbnew.ZONE_FILLER(b)
filler.Fill(b.Zones())
print("zones refilled:", len(b.Zones()))
pcbnew.SaveBoard(board_path, b)
after = hashlib.sha256(open(pro_path, "rb").read()).hexdigest()
print("kicad_pro changed:", after != pro_before)
print("saved", board_path)
