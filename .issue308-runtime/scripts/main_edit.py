#!/usr/bin/env python3
"""Main redesign stage 1: J2/J3 relocation, new outline, LED trio fitting
(clone R_0603 lands; centre pair shifts to exact centre and keeps LED_DRV),
SW1 value population, rip of link/LED nets. Run AFTER main_sch_edit.py.
Usage: main_edit.py <wmain.kicad_pcb>"""
import sys, os, json, math, hashlib
import pcbnew

MM = 1e6
def V(x, y): return pcbnew.VECTOR2I(int(round(x * MM)), int(round(y * MM)))
def mm(v): return v / MM

board_path = sys.argv[1]
RT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RT, "pylib"))
from shapely.geometry import Polygon as SPolygon

b = pcbnew.LoadBoard(board_path)
pro_path = board_path.replace(".kicad_pcb", ".kicad_pro")
pro_before = hashlib.sha256(open(pro_path, "rb").read()).hexdigest()

def fp(ref):
    f = b.FindFootprintByReference(ref)
    assert f is not None, ref
    return f

def get_net(name):
    net = b.GetNetInfo().GetNetItem(name)
    if net is None or str(net.GetNetname()) != name:
        net = pcbnew.NETINFO_ITEM(b, name)
        b.Add(net)
    return net

# ---- J2 / J3 relocation (flip state untouched) ----
j3 = fp("J3"); j3.SetPosition(V(113.98, 86.64)); j3.SetOrientationDegrees(101.0)
j2 = fp("J2"); j2.SetPosition(V(83.71, 86.19)); j2.SetOrientationDegrees(-101.0)
for ref, f in (("J3", j3), ("J2", j2)):
    ps = [p for p in f.Pads() if str(p.GetNumber()) != "MP"]
    cx = sum(mm(p.GetPosition().x) for p in ps) / len(ps)
    cy = sum(mm(p.GetPosition().y) for p in ps) / len(ps)
    print(f"{ref} -> ({mm(f.GetPosition().x)},{mm(f.GetPosition().y)}) rot {f.GetOrientationDegrees()} "
          f"pad centroid ({cx:.2f},{cy:.2f}) asm ({cx - 100:.2f},{cy - 70:.2f})")

# ---- LED trio: move centre pair, add L/R pairs ----
dled, rled = fp("DLED"), fp("RLED")
dled.SetPosition(V(98.25, 83.0))
rled.SetPosition(V(101.75, 83.0))
pretty = os.path.join(os.path.dirname(board_path), "wmain.pretty")

def add_led_pair(led_ref, r_ref, led_x, r_x, drv_net, a_net):
    for src_ref, new_ref, x, val, n1, n2 in (
            ("DLED", led_ref, led_x, "LED green", a_net, "GND"),
            ("RLED", r_ref, r_x, "1k", drv_net, a_net)):
        nf = pcbnew.FootprintLoad(pretty, "R_0603")
        assert nf is not None
        nf.SetReference(new_ref)
        nf.SetValue(val)
        nf.SetPosition(V(x, 83.0))
        nf.SetOrientationDegrees(0.0)
        for p in nf.Pads():
            p.SetNet(get_net(n1 if str(p.GetNumber()) == "1" else n2))
        b.Add(nf)
        print(f"added {new_ref} at ({x},83) pads 1->{n1} 2->{n2}")

add_led_pair("DLED_L", "RLED_L", 90.25, 93.75, "LED_DRV_L", "LED_A_L")
add_led_pair("DLED_R", "RLED_R", 106.25, 109.75, "LED_DRV_R", "LED_A_R")

# U1 driver pads 55 (P1.08) / 63 (P1.04)
u1 = fp("U1")
for p in u1.Pads():
    if str(p.GetNumber()) == "55": p.SetNet(get_net("LED_DRV_L"))
    if str(p.GetNumber()) == "63": p.SetNet(get_net("LED_DRV_R"))
print("U1.55 -> LED_DRV_L, U1.63 -> LED_DRV_R")

# ---- SW1 population (PCB value follows schematic) ----
fp("SW1").SetValue("TACT")
print("SW1 value -> TACT")

# ---- new outline (study main_board, DP-simplified 0.05 mm) ----
study = json.load(open(os.path.join(RT, "study_polygons.json")))
sp = SPolygon([tuple(p) for p in study["main_board"]])
simp = sp.simplify(0.05, preserve_topology=True)
pts = [tuple(c) for c in simp.exterior.coords]
print(f"main outline: study {len(study['main_board'])} pts -> simplified {len(pts)} pts, "
      f"area {sp.area:.1f} -> {simp.area:.1f}")
edge_w = None
for dr in list(b.GetDrawings()):
    if dr.GetLayer() == pcbnew.Edge_Cuts:
        edge_w = dr.GetWidth()
        b.Remove(dr)
n = len(pts)
for i in range(n):
    x1, y1 = pts[i]; x2, y2 = pts[(i + 1) % n]
    if math.hypot(x2 - x1, y2 - y1) < 1e-9: continue
    s = pcbnew.PCB_SHAPE(b)
    s.SetShape(pcbnew.SHAPE_T_SEGMENT)
    s.SetStart(V(x1, y1)); s.SetEnd(V(x2, y2))
    s.SetLayer(pcbnew.Edge_Cuts)
    if edge_w: s.SetWidth(edge_w)
    b.Add(s)
print("outline replaced")
pcbnew.SaveBoard(board_path, b)
print("phase A saved (rip runs as separate process: main_rip.py)")
after = hashlib.sha256(open(pro_path, "rb").read()).hexdigest()
print("kicad_pro changed:", after != pro_before)
