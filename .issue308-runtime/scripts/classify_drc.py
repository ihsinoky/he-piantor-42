#!/usr/bin/env python3
"""Classify a kicad-cli DRC JSON report: counts by type/severity + full
unconnected-item listing (pad-level connectivity evidence).
Usage: classify_drc.py <report.json> [--verbose]"""
import json, sys
from collections import Counter

d = json.load(open(sys.argv[1]))
verbose = "--verbose" in sys.argv
viol = d.get("violations", [])
unc = d.get("unconnected_items", [])
c = Counter((v["type"], v["severity"]) for v in viol)
print("violations by (type, severity):")
for k in sorted(c): print("  ", k, c[k])
print("total violations:", len(viol))
print(f"unconnected items: {len(unc)}")
for u in unc:
    items = u.get("items", [])
    desc = " | ".join(f"{i.get('description','?')} @({i.get('pos',{}).get('x')},{i.get('pos',{}).get('y')})"
                       for i in items)
    print("  UNC:", u.get("type"), "::", desc)
if verbose:
    for v in viol:
        items = v.get("items", [])
        desc = " | ".join(f"{i.get('description','?')} @({i.get('pos',{}).get('x')},{i.get('pos',{}).get('y')})"
                           for i in items)
        print("  VIO:", v["type"], v["severity"], "::", desc)
