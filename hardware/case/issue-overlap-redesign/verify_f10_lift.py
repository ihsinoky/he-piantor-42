"""Bound all intermediate ribbon poses during a straight 15 mm service lift.

Run after build_case_overlap.py and verify_case_overlap.py. The cover is
removed and J1 rises with the module. This tests cable space only.
"""
from pathlib import Path
import json
import build123d as bd
from shapely.geometry import Polygon
from f10 import loop, radial, cable, MOUTH, R, FREE

HERE = Path(__file__).resolve().parent
ASM = HERE.parents[2] / ".followup3-runtime/asm3d"
inputs = json.loads((HERE / "inputs.json").read_text())

def box(a,b,c,d,e,f):
    return bd.Solid.make_box(b-a,d-c,f-e,bd.Plane(origin=(a,c,e)))

def board(name,z,h):
    def prism(points):
        wire = bd.Wire.make_polygon([(x,y,z) for x,y in list(Polygon(points).exterior.coords)[:-1]])
        return bd.Solid.extrude(bd.Face(wire),(0,0,h))
    solid = prism(inputs[name+"_outline"])
    if name=="main":
        solid = solid.cut(prism(inputs["main_slot"]))
    return solid

fixed = {name: bd.import_brep(str(ASM / (name+".brep"))) for name in
         ("shell-central","tray-left","tray-right","north-shelf","centre-infill",
          "latch-slider","sw1-plunger","plate-left","plate-right","trackpad-cover")}
fixed.update(Main=board("main",6,1.2), Left=board("wing_l",4.7,1.2),
             Right=board("wing_r",4.7,1.2), Row=board("pwr",-.65,.8),
             latch=radial(box(3.1,7,-5.5,5.5,2,4)),
             JPAD=radial(box(MOUTH,11.5,-6.05,6.05,4,6)))
# In the fixed-length construction du/dz = 1/2. The U bend translates
# without rotation, the lower and upper straights only shorten. All new
# points fall inside one of these boxes, including the rising vertical leg.
low, high = 7.35, 7.75+15
sweep = [radial(box(loop(low)-R-.1,loop(high),-3.5,3.5,1.1,5.375)),
         radial(box(15.325,15.675,-3.5,3.5,low,high))]
for envelope in sweep:
    for name, part in fixed.items():
        common = part.intersect(envelope)
        assert common is None or sum(s.volume for s in common.solids()) < 1e-7,name
        assert part.distance_to(envelope) >= .5-1e-6,name
for z in (low,7.55,7.75,low+15,7.55+15,high):
    shape = cable(box,z)
    assert shape.is_valid and len(shape.solids()) == 1
    assert abs(z-3.2+3*3.141592653589793+13.5+MOUTH-2*loop(z)-FREE)<1e-7
print("15 mm cable lift swept bounds PASS, min straight J1 / JPAD",low-3.2,MOUTH-loop(high))
