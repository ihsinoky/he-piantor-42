#!/usr/bin/env python3
"""Transplant one net's copper (tracks/vias with bbox left <= xmax) from
an OLD board file into the CURRENT board file, if the whole set passes
stitch.py validation against the current board. Copper already present
(same geometry) is skipped.
Usage: transplant.py <current.kicad_pcb> <old.kicad_pcb> <NET> <xmax> [--apply]"""
import sys, os, json, subprocess, tempfile
import pcbnew

MM = 1e6
def mm(v): return v / MM

cur_path, old_path, NET, xmax = sys.argv[1], sys.argv[2], sys.argv[3], float(sys.argv[4])
APPLY = "--apply" in sys.argv
RT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
STITCH = os.path.join(RT, "scripts", "stitch.py")
LAYNAME = {pcbnew.F_Cu: "F.Cu", pcbnew.In1_Cu: "In1.Cu", pcbnew.In2_Cu: "In2.Cu", pcbnew.B_Cu: "B.Cu"}

def key_track(t, b):
    return ("t", b.GetLayerName(t.GetLayer()),
            (round(mm(t.GetStart().x), 3), round(mm(t.GetStart().y), 3)),
            (round(mm(t.GetEnd().x), 3), round(mm(t.GetEnd().y), 3)), round(mm(t.GetWidth()), 3))
def key_via(t):
    return ("v", (round(mm(t.GetPosition().x), 3), round(mm(t.GetPosition().y), 3)))

cur = pcbnew.LoadBoard(cur_path)
have = set()
for t in cur.GetTracks():
    if str(t.GetNetname()) != NET: continue
    have.add(key_via(t) if isinstance(t, pcbnew.PCB_VIA) else key_track(t, cur))

old = pcbnew.LoadBoard(old_path)
ops = []
for t in old.GetTracks():
    if str(t.GetNetname()) != NET: continue
    bb = t.GetBoundingBox()
    if bb.GetLeft() / MM > xmax: continue
    if isinstance(t, pcbnew.PCB_VIA):
        if key_via(t) in have: continue
        ops.append({"net": NET, "type": "via", "at": [round(mm(t.GetPosition().x), 3), round(mm(t.GetPosition().y), 3)]})
    else:
        if key_track(t, old) in have: continue
        ops.append({"net": NET, "type": "track", "layer": LAYNAME[t.GetLayer()],
                    "a": [round(mm(t.GetStart().x), 3), round(mm(t.GetStart().y), 3)],
                    "b": [round(mm(t.GetEnd().x), 3), round(mm(t.GetEnd().y), 3)],
                    "width": round(mm(t.GetWidth()), 3)})
print(f"{NET}: {len(ops)} ops to transplant")
if not ops: sys.exit(0)

def run_stitch(ops, apply):
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, dir=os.path.dirname(cur_path)) as fh:
        json.dump({"ops": ops}, fh); pf = fh.name
    try:
        cmd = [sys.executable, STITCH, cur_path, pf] + ([] if apply else ["--dry"])
        r = subprocess.run(cmd, capture_output=True, text=True)
        return r.returncode, (r.stdout + r.stderr)
    finally:
        os.unlink(pf)

def op_key_str(op):
    if op["type"] == "via":
        return f"@({op['at'][0]:g}, {op['at'][1]:g})"
    return f"({op['a'][0]:g}, {op['a'][1]:g})->({op['b'][0]:g}, {op['b'][1]:g})"

for _ in range(12):
    rc, out = run_stitch(ops, False)
    if rc == 0: break
    bad = [l for l in out.splitlines() if "!!" in l]
    keys = {op_key_str(op) for op in ops}
    hit = set()
    for l in bad:
        for k in keys:
            if k in l: hit.add(k)
    if not hit:
        print("unresolvable violations:"); print("\n".join(bad[:6])); sys.exit(1)
    before = len(ops)
    ops = [op for op in ops if op_key_str(op) not in hit]
    print(f"pruned {before - len(ops)} conflicting ops, {len(ops)} remain")
    if not ops: print("nothing transplantable"); sys.exit(0)
rc, out = run_stitch(ops, APPLY)
print("\n".join([l for l in out.splitlines() if "clean" in l or "wrote" in l][:4]))
print("final rc:", rc, f"({len(ops)} ops)")
