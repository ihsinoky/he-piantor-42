#!/usr/bin/env python3
"""Delete ALL segment/via blocks of one net (file level).
Usage: file_delete_net.py <in> <out> <net>"""
import sys, re

SRC, OUT, NET = sys.argv[1], sys.argv[2], sys.argv[3]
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

def netname(block, text):
    m = re.search(r'\(net (\d+)\)', block)
    if not m:
        return None
    nid = m.group(1)
    nm = re.search(r'\(net ' + nid + r' "([^"]*)"\)', text)
    return nm.group(1) if nm else None

kill = [(st, en) for (st, en, bl) in blocks(txt) if netname(bl, txt) == NET]
print(f"deleting {len(kill)} {NET} blocks")
for (st, en) in sorted(kill, reverse=True):
    txt = txt[:st] + txt[en + 1:] if txt[en:en + 1] == '\n' else txt[:st] + txt[en:]
open(OUT, 'w').write(txt)
print("written", OUT)
