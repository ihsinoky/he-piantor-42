"""D-079. Run with pcbnew and Shapely 2 from the wmain directory."""
from pathlib import Path
import json, re, subprocess
import shapely as s
from shapely.affinity import rotate, translate
import pcbnew as pcb

def ground(text):
    # Only Main's connected In1 polygon carries the F-10 return path.
    pours = []
    for zone in text.split('\n\t(zone')[1:]:
        header, *fills = zone.split('(filled_polygon')
        if '(net_name "GND")' not in header:
            continue
        for fill in fills:
            fill = fill.split('\n\t\t)')[0]
            if 'In1.Cu' in fill:
                xy = re.findall(r'\(xy ([\d.]+) ([\d.]+)\)', fill)
                pours.append(s.Polygon([(float(x), float(y)) for x, y in xy]).buffer(0))
    main, = [p for p in pours if p.bounds[2] > 110]
    assert main.geom_type == 'Polygon'
    return main

def local(g):
    return rotate(translate(g,-100,-118),-45,(0,0))

def xy(v):
    return (v.x/1e6,v.y/1e6)

src = 'wmain.kicad_pcb'
original = subprocess.check_output(['git','show',
    '3ba01f6d6:hardware/kicad/qualification/issue-292-wmain/'+src],text=True)
now = ground(Path(src).read_text())
lost = ground(original).difference(now)
board = pcb.LoadBoard(src)
data = json.loads(Path('../../../case/issue-overlap-redesign/inputs.json').read_text())
slot = translate(s.Polygon(data['main_slot']),100,70)
assert all(abs(a-b)<.001 for a,b in zip(local(slot).bounds,(12.75,-4.6,18.25,4.6)))
print('In1 single polygon mm2',now.area,'slot gap',slot.distance(now))
assert slot.distance(now) >= .5
# Include GND drill voids even where the zone contour fills to the pad.
holes = []
usb = []
for item in board.GetTracks():
    if isinstance(item,pcb.PCB_VIA):
        copper = s.Point(xy(item.GetPosition())).buffer(item.GetWidth(0)/2e6)
        holes.append(s.Point(xy(item.GetPosition())).buffer(item.GetDrillValue()/2e6))
    else:
        copper = s.LineString([xy(item.GetStart()),xy(item.GetEnd())]).buffer(item.GetWidth()/2e6)
    assert copper.distance(slot)>=.5
    if item.GetNetname() in ('USB_DP','USB_DM'):
        usb.append(copper)
for fp in board.GetFootprints():
    for pad in fp.Pads():
        if pad.GetDrillSize().x:
            holes.append(s.Point(xy(pad.GetPosition())).buffer(max(pad.GetDrillSize())/2e6))
    if fp.GetLayer()==pcb.F_Cu:
        assert not (fp.GetReference()=='JPAD')
    if fp.GetReference()=='U1':
        bounds=fp.GetBoundingBox()
        rf=s.box(bounds.GetLeft()/1e6,bounds.GetTop()/1e6,bounds.GetRight()/1e6,bounds.GetBottom()/1e6)
assert usb and lost.intersection(s.union_all(usb)).area<1e-7
assert lost.intersection(rf).area<1e-7
print('No new return voids under USB traces or U1')
plane = local(now.difference(s.union_all(holes)))
for y in (-6.62,6.62):
    path = s.LineString([(12.75,y),(18.25,y)])
    assert plane.contains(path)
    width = 2*path.distance(plane.boundary)
    print('Continuous In1 return strip with round ends at', y, 'width',width)
    assert width>=3

# Measure actual pour boundaries separately from plated GND drill voids.
slot_ring = next(r for r in now.interiors if s.Polygon(r).contains(slot))
locator = s.Point(109.535006, 137.634519)
jswd_ring = next(r for r in now.interiors if s.Polygon(r).contains(locator))
web = slot_ring.distance(jswd_ring)
print("In1 slot to JSWD NPTH clearance contour, mm", web)
assert web >= 2.6365565  # D-079 no regression from measured 516783376 contour
