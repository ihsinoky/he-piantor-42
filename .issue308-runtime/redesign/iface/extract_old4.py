#!/usr/bin/env python3
"""Pad-accurate extraction: centre, size, orientation per pad (rotated rects).
Outputs extract_old4.json: per board {outline, fps:[{ref,pos,rot,bbox,pads:[{num,net,c:[x,y],size:[w,h],rot,F,B,drill}]}]}"""
import json, math, os
import pcbnew

WT = os.path.expanduser("~/workspace/projects/he-piantor-interfacedesign")
PATHS = {"main": f"{WT}/hardware/kicad/qualification/issue-292-wmain/wmain.kicad_pcb",
         "wing_r": f"{WT}/hardware/kicad/qualification/issue-299-wwing/17R/wwing-17r.kicad_pcb",
         "wing_l": f"{WT}/hardware/kicad/qualification/issue-299-wwing/17L/wwing-17l.kicad_pcb"}
MM = 1e6

def outline_sexp(path):
    # reuse study tokenizer approach via importing extract3 module pieces
    import importlib.util
    spec = importlib.util.spec_from_file_location("ex3", os.path.join(os.path.dirname(os.path.abspath(__file__)), "extract3.py"))
    # extract3 runs extraction on import; instead copy the needed fns by exec of its top part
    src = open(spec.origin).read()
    head = src.split("# ---------------- pcbnew extraction")[0]
    ns = {"__file__": spec.origin}
    exec(head, ns)
    root = ns["parse"](ns["tokenize"](open(path).read()))
    loop, areas = ns["outline_from_pcb"](root)
    return [[round(x, 3), round(y, 3)] for x, y in loop]

def extract(path):
    b = pcbnew.LoadBoard(path)
    fps = []
    for fp in b.GetFootprints():
        bb = fp.GetBoundingBox()
        pads = []
        for p in fp.Pads():
            pp = p.GetPosition(); sz = p.GetSize()
            pads.append({"num": str(p.GetNumber()), "net": p.GetNetname(),
                         "c": [round(pp.x / MM, 4), round(pp.y / MM, 4)],
                         "size": [round(sz.x / MM, 4), round(sz.y / MM, 4)],
                         "rot": round(p.GetOrientationDegrees(), 3),
                         "F": bool(p.IsOnLayer(pcbnew.F_Cu)), "B": bool(p.IsOnLayer(pcbnew.B_Cu)),
                         "drill": round(p.GetDrillSize().x / MM, 4)})
        fps.append({"ref": fp.GetReference(), "value": fp.GetValue(),
                    "pos": [round(fp.GetPosition().x / MM, 4), round(fp.GetPosition().y / MM, 4)],
                    "rot": round(fp.GetOrientationDegrees(), 3),
                    "flipped": bool(fp.IsFlipped()),
                    "bbox": [round(bb.GetLeft() / MM, 3), round(bb.GetTop() / MM, 3),
                             round(bb.GetRight() / MM, 3), round(bb.GetBottom() / MM, 3)],
                    "pads": pads})
    return {"outline": outline_sexp(path), "fps": fps}

res = {k: extract(v) for k, v in PATHS.items()}
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "extract_old4.json")
json.dump(res, open(out, "w"))
print("wrote", out, {k: len(v["fps"]) for k, v in res.items()})
