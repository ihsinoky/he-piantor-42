#!/usr/bin/env python3
"""Summarise a census json + conn2 output: overlaps, sub-0.049 pairs,
open nets. Usage: summarise.py <census.json> <conn.txt>"""
import sys, json
from collections import Counter

cj = json.load(open(sys.argv[1]))
ov = [r for r in cj if r['d'] < 0.001]
sub49 = [r for r in cj if r['d'] < 0.049]
print(f"pairs<0.20: {len(cj)}  overlaps(<0.001): {len(ov)}  sub-0.049: {len(sub49)}")
c = Counter()
for r in ov:
    c[tuple(sorted((r['anet'], r['bnet'])))] += 1
for k, v in c.most_common():
    print(f"  OV {v:3d}  {k[0]} <-> {k[1]}")
opens = []
cur = None
for line in open(sys.argv[2]):
    if line and not line.startswith(' ') and ':' in line:
        cur = line.split(':')[0]
        if 'pad-groups' in line:
            n = int(line.split(':')[1].split()[0])
            if n > 1:
                opens.append((cur, n))
print("open nets:", opens if opens else "none")
