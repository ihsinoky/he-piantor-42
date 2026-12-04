#!/usr/bin/env python3
"""Gate for the tooling pass. Compares a candidate board against the
CLEANUP baseline census (the zero-defect state this pass starts from):
  1. any overlap (d < 0.001) pair -> FAIL
  2. outside/FAN-unknown region pairs: must exist in the cleanup census
     with |delta d| <= 0.002 (no new, no worsened)
  3. FIELD pairs with d < 0.0504: must exist in the cleanup census with
     |delta d| <= 0.002; absolute FIELD floor: d < 0.049 -> FAIL
  4. FAN pairs: introduced vs the D-068 baseline census must be >= 0.150;
     a cleanup/field5 FAN pair worsened by > 0.002 to below 0.150 -> FAIL
  5. drill pairs < 0.25: identities must be a subset of the cleanup
     board's drill pairs (== the D-068 baseline's 9), count <= 9
Usage: mygate.py <board>
Exit 0 = PASS, 1 = FAIL."""
import sys, os, json, subprocess, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
RED = os.path.dirname(HERE)
BOARD = sys.argv[1]

FIELD = (69.3, 119.05, 80.9, 128.9)
FANPOLY = [(113.719, 82.158), (115.419, 90.894), (108.351, 92.268), (106.652, 83.532)]

def in_poly(x, y, poly):
    inside = False
    n = len(poly)
    for k in range(n):
        x1, y1 = poly[k]
        x2, y2 = poly[(k + 1) % n]
        if (y1 > y) != (y2 > y):
            xi = x1 + (y - y1) * (x2 - x1) / (y2 - y1)
            if x < xi:
                inside = not inside
    return inside

def sig_xy(sig):
    k = sig[0]
    if k == 'pad':
        return (sig[4] / 1e6, sig[5] / 1e6)
    if k == 'via':
        return (sig[3] / 1e6, sig[4] / 1e6)
    if k in ('trk', 'arc'):
        return ((sig[3] + sig[5]) / 2e6, (sig[4] + sig[6]) / 2e6)
    return None

def region(r):
    pts = [sig_xy(r['asig']), sig_xy(r['bsig'])]
    pts = [q for q in pts if q]
    if not pts:
        return 'unknown'
    for (x, y) in pts:
        if FIELD[0] <= x <= FIELD[2] and FIELD[1] <= y <= FIELD[3]:
            return 'FIELD'
    for (x, y) in pts:
        if in_poly(x, y, FANPOLY):
            return 'FAN'
    return 'outside'

def key(r):
    return (tuple(r['asig']), tuple(r['bsig']), r['layer'])

def load(p):
    return json.load(open(p))

clean = load(os.path.join(HERE, 'census-cleanup.json'))
base = load(os.path.join(RED, 'census-baseline.json'))
f5 = load(os.path.join(RED, 'census-field5.json'))
cmap = {}
for r in clean:
    cmap[key(r)] = r['d']
    cmap[(tuple(r['bsig']), tuple(r['asig']), r['layer'])] = r['d']
bmap = {}
for r in base:
    bmap[key(r)] = r['d']
    bmap[(tuple(r['bsig']), tuple(r['asig']), r['layer'])] = r['d']
f5map = {}
for r in f5:
    f5map[key(r)] = r['d']
    f5map[(tuple(r['bsig']), tuple(r['asig']), r['layer'])] = r['d']

env = dict(os.environ)
KR = os.path.expanduser('~/workspace/projects/he-piantor-42/.issue129-runtime/kicad/usr')
env['PYTHONPATH'] = f"{KR}/lib/python3/dist-packages:{RED}"
env['LD_LIBRARY_PATH'] = f"{KR}/lib/x86_64-linux-gnu:{KR}/lib"

tmp = tempfile.mkdtemp(prefix='mygate-')
cj = os.path.join(tmp, 'census.json')
dj = os.path.join(tmp, 'drills.json')
subprocess.run(['python3', os.path.join(RED, 'census.py'), BOARD, '0.20', cj, '--refill'],
               env=env, capture_output=True, text=True, check=True)
subprocess.run(['python3', os.path.join(RED, 'drill_census.py'), BOARD, '0.25', '--json', dj],
               env=env, capture_output=True, text=True, check=True)
cand = json.load(open(cj))
cdrills = json.load(open(dj))
cleandrills = load(os.path.join(HERE, 'drills-cleanup.json'))

fails = []

# 1. overlaps
ov = [r for r in cand if r['d'] < 0.001]
if ov:
    fails.append(f"OVERLAP pairs: {len(ov)} (e.g. {ov[0]['a']}({ov[0]['anet']}) <-> {ov[0]['b']}({ov[0]['bnet']}) {ov[0]['layer']} @ {ov[0]['d']})")

# 2. outside pairs new/worsened vs cleanup
newout = []
for r in cand:
    if region(r) in ('outside', 'unknown'):
        cd = cmap.get(key(r))
        if cd is None or abs(cd - r['d']) > 0.002:
            newout.append(r)
if newout:
    fails.append(f"NEW/worsened outside pairs vs cleanup: {len(newout)} (e.g. {newout[0]['d']:.4f} {newout[0]['a']}({newout[0]['anet']}) <-> {newout[0]['b']}({newout[0]['bnet']}) {newout[0]['layer']})")

# 3. FIELD
fld = [r for r in cand if region(r) == 'FIELD']
fldbad = []
for r in fld:
    if r['d'] < 0.049:
        fldbad.append(('abs', r))
    elif r['d'] < 0.0504:
        cd = cmap.get(key(r))
        if cd is None or abs(cd - r['d']) > 0.002:
            fldbad.append(('new', r))
if fldbad:
    fails.append(f"FIELD violations: {len(fldbad)} (e.g. {fldbad[0][0]} {fldbad[0][1]['d']:.4f} {fldbad[0][1]['a']}({fldbad[0][1]['anet']}) <-> {fldbad[0][1]['b']}({fldbad[0][1]['bnet']}) {fldbad[0][1]['layer']})")

# 4. FAN
fanpairs = [r for r in cand if region(r) == 'FAN']
intro_fan = [r for r in fanpairs if key(r) not in bmap or abs(bmap[key(r)] - r['d']) > 0.002]
if intro_fan and min(r['d'] for r in intro_fan) < 0.150:
    fails.append(f"FAN introduced min {min(r['d'] for r in intro_fan):.4f} < 0.150")
worse = [r for r in fanpairs if key(r) in f5map and r['d'] < f5map[key(r)] - 0.002 and r['d'] < 0.150]
if worse:
    fails.append(f"FAN worsened below 0.150: {len(worse)}")

# 5. drills
def dkey(r):
    return tuple(sorted((r['a'], r['b'])))
ckeys = {dkey(r) for r in cleandrills}
newdr = [r for r in cdrills if dkey(r) not in ckeys]
if newdr:
    fails.append(f"NEW drill pairs vs cleanup: {len(newdr)} (e.g. {newdr[0]['a']} <-> {newdr[0]['b']} edge {newdr[0]['edge']:+.4f})")
if len(cdrills) > 9:
    fails.append(f"drill pairs {len(cdrills)} > 9")

# summary
newpairs = [r for r in cand if key(r) not in cmap or abs(cmap[key(r)] - r['d']) > 0.002]
from collections import Counter
regs = Counter(region(r) for r in newpairs)
mins = {reg: round(min((r['d'] for r in newpairs if region(r) == reg), default=9), 4) for reg in ('FIELD', 'FAN', 'outside')}
print(f"total {len(cand)} new-vs-cleanup {len(newpairs)} by region {dict(regs)} mins {mins}")
print(f"overlaps {len(ov)}; drills {len(cdrills)} pairs, {len(newdr)} new; FAN introduced min "
      f"{round(min((r['d'] for r in intro_fan), default=9), 4)}")
if fails:
    print("GATE FAIL:")
    for f in fails:
        print("  -", f)
    sys.exit(1)
print("GATE PASS")
