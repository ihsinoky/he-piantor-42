"""Check this board's metric 4.6 Gerber flashes and strokes as a graph."""
import re
from pathlib import Path
from collections import defaultdict
def data(ext):
    return next(Path('fab').glob('*.'+ext)).read_text()
edges=defaultdict(set)
def connect(a,b):
    edges[a].add(b)
    edges[b].add(a)
for layer in ['gtl','gbl']:
    for x,y,cmd in re.findall(r'X(-?\d+)Y(-?\d+)D0([123])\*',data(layer)):
        here=(layer,int(x),int(y))
        if cmd=='1':
            connect(prev,here)
        if cmd=='3':
            edges[here]
        prev=here
drills=re.findall(r'^X([\d.]+)Y(-?[\d.]+)',data('drl'),re.M)
assert len(set(drills))==len(drills)==5
for x,y in drills:
    pt=tuple(round(float(v)*1e6) for v in (x,y))
    assert all((layer,*pt) in edges for layer in ['gtl','gbl'])
    connect(('gtl',*pt),('gbl',*pt))
def group(pin):
    todo=[pin]
    seen=set()
    while todo:
        p=todo.pop()
        seen.add(p)
        todo.extend(edges[p]-seen)
    return seen
for i,target in enumerate([12,11,9,10,4,11],1):
    start=('gtl',98250000+i*500000,-102200000)
    actual=[j for j in range(1,13) if ('gtl',103250000-j*500000,-97800000) in group(start)]
    assert actual==[target],(i,actual)
assert data('gtp').count('D03*')==22
assert 'T1C0.300' in data('drl') and 'M02*' in data('gbs')
print('PASS six paths, five drills, 22 paste flashes and back mask')
