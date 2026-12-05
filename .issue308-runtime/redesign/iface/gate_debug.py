import json, os, subprocess, tempfile, sys
HERE = os.path.dirname(os.path.abspath(__file__)); RED = os.path.dirname(HERE)
sys.path.insert(0, HERE)

FIELD = (69.3, 119.05, 80.9, 128.9)
FANPOLY = [(113.719, 82.158), (115.419, 90.894), (108.351, 92.268), (106.652, 83.532)]
def in_poly(x, y, poly):
    inside = False; n = len(poly)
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
def key(r): return (tuple(r['asig']), tuple(r['bsig']), r['layer'])
base = json.load(open(os.path.join(HERE, 'census-stepA.json')))
bmap = {}
for r in base:
    bmap[key(r)] = r['d']
    bmap[(tuple(r['bsig']), tuple(r['asig']), r['layer'])] = r['d']

env = dict(os.environ)
KR = os.path.expanduser('~/workspace/projects/he-piantor-42/.issue129-runtime/kicad/usr')
env['PYTHONPATH'] = f"{KR}/lib/python3/dist-packages:{RED}"
env['LD_LIBRARY_PATH'] = f"{KR}/lib/x86_64-linux-gnu:{KR}/lib"
tmp = tempfile.mkdtemp()
cj = os.path.join(tmp, 'c.json')
subprocess.run(['python3', os.path.join(RED, 'census.py'), 'work-se3.kicad_pcb', '0.20', cj, '--refill'], env=env, capture_output=True, text=True, check=True)
cand = json.load(open(cj))
for r in cand:
    rg = region(r)
    if rg in ('outside', 'unknown'):
        cd = bmap.get(key(r))
        if cd is None or abs(cd - r['d']) > 0.002:
            print("NEWOUT", round(r['d'],4), r['a'], r['anet'], r['asig'], "<->", r['b'], r['bnet'], r['bsig'], r['layer'], "region", rg)
    elif rg == 'FIELD' and r['d'] < 0.0504:
        cd = bmap.get(key(r))
        if r['d'] < 0.049 or cd is None or abs(cd - r['d']) > 0.002:
            print("FIELD", round(r['d'],4), r['a'], r['anet'], "<->", r['b'], r['bnet'], r['layer'])
