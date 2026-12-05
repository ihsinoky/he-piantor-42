#!/usr/bin/env python3
"""Gate for the interface-overlap pass (Stage 1, Main). Reference = the
Step A baseline census (cleanup state + J2/J3 removed + JINT pad fields +
MH21_L keepout; 16 known overlaps of JINT_L pads vs the old NW fan web,
to be eliminated by the re-lay):
  1. overlaps: candidate overlap keys must be a subset of the Step A
     overlap keys (final target: none)
  2. outside pairs: must exist in the Step A census with |delta d| <= 0.002
  3. FIELD pairs: d < 0.049 -> FAIL; d < 0.0504 must exist in Step A +-0.002
  4. FAN pairs: introduced vs Step A must be >= 0.150; a Step A FAN pair
     worsened by > 0.002 to below 0.150 -> FAIL
  5. drill pairs < 0.25: identities subset of the cleanup board's 9
Usage: mygate2.py <board>   (exit 0 = PASS)"""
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
        x1, y1 = poly[k]; x2, y2 = poly[(k + 1) % n]
        if (y1 > y) != (y2 > y):
            xi = x1 + (y - y1) * (x2 - x1) / (y2 - y1)
            if x < xi: inside = not inside
    return inside

def sig_xy(sig):
    k = sig[0]
    if k == 'pad': return (sig[4] / 1e6, sig[5] / 1e6)
    if k == 'via': return (sig[3] / 1e6, sig[4] / 1e6)
    if k in ('trk', 'arc'): return ((sig[3] + sig[5]) / 2e6, (sig[4] + sig[6]) / 2e6)
    return None

def region(r):
    pts = [sig_xy(r['asig']), sig_xy(r['bsig'])]
    pts = [q for q in pts if q]
    if not pts: return 'unknown'
    for (x, y) in pts:
        if FIELD[0] <= x <= FIELD[2] and FIELD[1] <= y <= FIELD[3]: return 'FIELD'
    for (x, y) in pts:
        if in_poly(x, y, FANPOLY): return 'FAN'
    return 'outside'

def key(r):
    return (tuple(r['asig']), tuple(r['bsig']), r['layer'])

def load(p): return json.load(open(p))

base = load(os.path.join(HERE, 'census-stepA.json'))
bmap = {}
for r in base:
    bmap[key(r)] = r['d']
    bmap[(tuple(r['bsig']), tuple(r['asig']), r['layer'])] = r['d']
base_ov = {key(r) for r in base if r['d'] < 0.001}
base_ov |= {(tuple(r['bsig']), tuple(r['asig']), r['layer']) for r in base if r['d'] < 0.001}

env = dict(os.environ)
KR = os.path.expanduser('~/workspace/projects/he-piantor-42/.issue129-runtime/kicad/usr')
env['PYTHONPATH'] = f"{KR}/lib/python3/dist-packages:{RED}"
env['LD_LIBRARY_PATH'] = f"{KR}/lib/x86_64-linux-gnu:{KR}/lib"
tmp = tempfile.mkdtemp(prefix='mygate2-')
cj = os.path.join(tmp, 'census.json'); dj = os.path.join(tmp, 'drills.json')
subprocess.run(['python3', os.path.join(RED, 'census.py'), BOARD, '0.20', cj, '--refill'], env=env, capture_output=True, text=True, check=True)
subprocess.run(['python3', os.path.join(RED, 'drill_census.py'), BOARD, '0.25', '--json', dj], env=env, capture_output=True, text=True, check=True)
cand = json.load(open(cj)); cdrills = json.load(open(dj))
cleandrills = load(os.path.join(RED, 'tooling', 'drills-cleanup.json'))

fails = []
ov = [r for r in cand if r['d'] < 0.001 and key(r) not in base_ov]
if ov:
    fails.append(f"NEW OVERLAP pairs: {len(ov)} (e.g. {ov[0]['a']}({ov[0]['anet']}) <-> {ov[0]['b']}({ov[0]['bnet']}) {ov[0]['layer']})")
ovn = len([r for r in cand if r['d'] < 0.001])
newout = []
for r in cand:
    if region(r) in ('outside', 'unknown'):
        cd = bmap.get(key(r))
        if cd is None or abs(cd - r['d']) > 0.002:
            newout.append(r)
if newout:
    fails.append(f"NEW/worsened outside pairs vs StepA: {len(newout)} (e.g. {newout[0]['d']:.4f} {newout[0]['a']}({newout[0]['anet']}) <-> {newout[0]['b']}({newout[0]['bnet']}) {newout[0]['layer']})")
fldbad = []
for r in cand:
    if region(r) == 'FIELD':
        if r['d'] < 0.049: fldbad.append(('abs', r))
        elif r['d'] < 0.0504:
            cd = bmap.get(key(r))
            if cd is None or abs(cd - r['d']) > 0.002: fldbad.append(('new', r))
if fldbad:
    fails.append(f"FIELD violations: {len(fldbad)} (e.g. {fldbad[0][0]} {fldbad[0][1]['d']:.4f} {fldbad[0][1]['a']}({fldbad[0][1]['anet']}) <-> {fldbad[0][1]['b']}({fldbad[0][1]['bnet']}) {fldbad[0][1]['layer']})")
fanpairs = [r for r in cand if region(r) == 'FAN']
intro_fan = [r for r in fanpairs if key(r) not in bmap or abs(bmap[key(r)] - r['d']) > 0.002]
if intro_fan and min(r['d'] for r in intro_fan) < 0.150:
    fails.append(f"FAN introduced min {min(r['d'] for r in intro_fan):.4f} < 0.150")
worse = [r for r in fanpairs if key(r) in bmap and r['d'] < bmap[key(r)] - 0.002 and r['d'] < 0.150]
if worse:
    fails.append(f"FAN worsened below 0.150: {len(worse)}")
def dkey(r): return tuple(sorted((r['a'], r['b'])))
ckeys = {dkey(r) for r in cleandrills}
newdr = [r for r in cdrills if dkey(r) not in ckeys]
if newdr:
    fails.append(f"NEW drill pairs: {len(newdr)} (e.g. {newdr[0]})")
print(f"candidate pairs {len(cand)}, overlaps {ovn} (StepA baseline 16), drill pairs {len(cdrills)}")
if fails:
    print("GATE FAIL")
    for f in fails: print(" -", f)
    sys.exit(1)
print("GATE PASS")
