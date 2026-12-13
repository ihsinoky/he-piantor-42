#!/usr/bin/env python3
"""Pad-census equivalence: compare two dump_board.py JSONs.
Usage: compare_census.py <base.json> <new.json> [sanctioned.json]
sanctioned.json (optional): {
  "pad_net_changes": {"REF.PIN": "NEWNET", ...},   # single-pad nets only
  "added_refs": [...], "removed_refs": [...], "moved_refs": [...],
  "value_changes": {"REF": "NEWVALUE", ...}}
Pad nets are compared as multisets per (ref, pad name) so duplicate pad
names (e.g. J_WING MP x2) are handled. Every difference NOT covered by the
sanctioned spec is reported as UNSANCTIONED.
Position tolerance for 'moved' detection: 0.01 mm."""
import json, sys, math
from collections import defaultdict

base = json.load(open(sys.argv[1]))
new = json.load(open(sys.argv[2]))
spec = json.load(open(sys.argv[3])) if len(sys.argv) > 3 else {}
sanc_net = spec.get("pad_net_changes", {})
sanc_add = set(spec.get("added_refs", []))
sanc_rem = set(spec.get("removed_refs", []))
sanc_move = set(spec.get("moved_refs", []))
sanc_val = spec.get("value_changes", {})

def padmap(d):
    m = defaultdict(list)
    for f in d["footprints"]:
        for p in f["pads"]:
            m[(f["ref"], p["name"])].append(p["net"])
    return {k: sorted(v) for k, v in m.items()}

bm, nm = padmap(base), padmap(new)
problems, hits = [], []

for k in sorted(set(bm) | set(nm)):
    ref = k[0]
    if k not in nm:
        if ref not in sanc_rem: problems.append(f"PAD MISSING {k} (was {bm[k]})")
        else: hits.append(f"removed pad {k}")
        continue
    if k not in bm:
        if ref not in sanc_add: problems.append(f"PAD ADDED {k} net {nm[k]}")
        else: hits.append(f"added pad {k} net {nm[k]}")
        continue
    if bm[k] != nm[k]:
        key = f"{k[0]}.{k[1]}"
        if len(bm[k]) == 1 and len(nm[k]) == 1 and sanc_net.get(key) == nm[k][0]:
            hits.append(f"net change {key}: {bm[k][0]} -> {nm[k][0]}")
        else:
            problems.append(f"NET CHANGE {key}: {bm[k]} -> {nm[k]}")

bf = {f["ref"]: f for f in base["footprints"]}
nf = {f["ref"]: f for f in new["footprints"]}
for ref in sorted(set(bf) | set(nf)):
    if ref not in nf:
        if ref not in sanc_rem: problems.append(f"FOOTPRINT REMOVED {ref}")
        continue
    if ref not in bf:
        if ref not in sanc_add: problems.append(f"FOOTPRINT ADDED {ref}")
        continue
    a, c = bf[ref], nf[ref]
    if a["fp"] != c["fp"]:
        problems.append(f"FP CHANGE {ref}: {a['fp']} -> {c['fp']}")
    if a["value"] != c["value"]:
        if sanc_val.get(ref) == c["value"]:
            hits.append(f"value change {ref}: {a['value']} -> {c['value']}")
        else:
            problems.append(f"VALUE CHANGE {ref}: {a['value']} -> {c['value']}")
    if a["dnp"] != c["dnp"]:
        problems.append(f"DNP CHANGE {ref}: {a['dnp']} -> {c['dnp']}")
    if a["side"] != c["side"]:
        problems.append(f"SIDE CHANGE {ref}: {a['side']} -> {c['side']}")
    moved = math.hypot(a["x"] - c["x"], a["y"] - c["y"]) > 0.01 or abs(a["rot"] - c["rot"]) > 0.01
    if moved:
        if ref in sanc_move:
            hits.append(f"moved {ref}: ({a['x']},{a['y']},rot{a['rot']}) -> ({c['x']},{c['y']},rot{c['rot']})")
        else:
            problems.append(f"FOOTPRINT MOVED {ref}: ({a['x']},{a['y']},rot{a['rot']}) -> ({c['x']},{c['y']},rot{c['rot']})")

print(f"base: {len(bf)} fps, {sum(len(v) for v in bm.values())} pads | "
      f"new: {len(nf)} fps, {sum(len(v) for v in nm.values())} pads")
print(f"sanctioned differences applied: {len(hits)}")
for s in hits: print("  S:", s)
print(f"UNSANCTIONED differences: {len(problems)}")
for p in problems: print("  !!", p)
sys.exit(1 if problems else 0)
