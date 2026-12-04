#!/usr/bin/env python3
"""Delete track/via blocks from a .kicad_pcb by net name + geometry, at the
s-expression text level (b.Remove() corrupts the track list on
session-added tracks in this pcbnew build).
Usage: file_delete.py <in> <out> <net> <coords...>
coords: seg x1 y1 x2 y2 (either orientation) | via x y"""
import sys, re

SRC, OUT, NET = sys.argv[1], sys.argv[2], sys.argv[3]
raw = sys.argv[4:]
want = []
i = 0
while i < len(raw):
    if raw[i] == 'via':
        want.append(('via', float(raw[i + 1]), float(raw[i + 2])))
        i += 3
    else:
        want.append(('seg',) + tuple(float(v) for v in raw[i:i + 4]))
        i += 4

txt = open(SRC).read()

def blocks(text):
    out = []
    for m in re.finditer(r'\n\t\((segment|via)\n', text):
        start = m.start() + 1
        depth = 0
        j = start
        while True:
            c = text[j]
            if c == '(':
                depth += 1
            elif c == ')':
                depth -= 1
                if depth == 0:
                    break
            j += 1
        out.append((start, j + 1, text[start:j + 1]))
    return out

def coords(block):
    s = re.search(r'\(start ([\d.]+) ([\d.]+)\)', block)
    e = re.search(r'\(end ([\d.]+) ([\d.]+)\)', block)
    a = re.search(r'\(at ([\d.]+) ([\d.]+)\)', block)
    if s and e:
        return ('seg', float(s.group(1)), float(s.group(2)), float(e.group(1)), float(e.group(2)))
    if a:
        return ('via', float(a.group(1)), float(a.group(2)))
    return None

def netname(block, text):
    m = re.search(r'\(net (\d+)\)', block)
    if not m:
        return None
    nid = m.group(1)
    nm = re.search(r'\(net ' + nid + r' "([^"]*)"\)', text)
    return nm.group(1) if nm else None

def close(c, k, tol=0.011):
    if c is None or c[0] != k[0]:
        return False
    if c[0] == 'via':
        return abs(c[1] - k[1]) < tol and abs(c[2] - k[2]) < tol
    fwd = all(abs(a - b) < tol for a, b in zip(c[1:], k[1:]))
    rev = all(abs(a - b) < tol for a, b in zip(c[1:], (k[3], k[4], k[1], k[2])))
    return fwd or rev

kill = []
for (st, en, bl) in blocks(txt):
    if netname(bl, txt) != NET:
        continue
    c = coords(bl)
    if any(close(c, k) for k in want):
        kill.append((st, en))
print(f"deleting {len(kill)} {NET} blocks (wanted {len(want)})")
assert len(kill) == len(want), "count mismatch — aborting"
for (st, en) in sorted(kill, reverse=True):
    txt = txt[:st] + txt[en + 1:] if txt[en:en + 1] == '\n' else txt[:st] + txt[en:]
open(OUT, 'w').write(txt)
print("written", OUT)
