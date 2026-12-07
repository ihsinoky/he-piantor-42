#!/usr/bin/env python3
"""Issue #303 power-board row redesign: build pwr-row.kicad_pcb from the
Stage 1 schematic's net assignment (schematic unchanged -- same refs,
same nets, same series topology; this is a mechanical re-layout).

Design basis: STUDY-main-impact-v6-revision.md (interface-overlap-solder)
candidate (a), PO-approved: a long board under the north battery row,
doubling as the row's support floor.

Board-local frame: origin NW corner, +x east, +y south.
Board 170.0 x 15.4 mm, 2 layers, 0.8 mm thick (same stackup edit as the
bay board). Row axis at local y = 7.7 (asm y -54.5); board asm extent
x +/-85, y -62.2..-46.8 -- inside the feasibility study's row channel
band (asm y -62.4..-46.7). asm = local + (-85, -62.2).

Cells lie E-W, centres local x = 34.5 / 85 / 135.5 (asm -50.5/0/+50.5),
ALL oriented + east / - west (a series row: facing ends at the two
joints are + of the west cell against - of the east cell). Contact
faces at centre +/-26.00 (IEC AA max 50.5 + 0.75/end allowance, the
Stage 1 datum). Springs (Keystone 209, pad 2) on all three negative
(west) ends; buttons (Keystone 5231 [ERRATUM 2026-12-07 / D-065: 5231 is an
SMT leaf spring, 13.84 mm tall, 7.62 mm tail, NOT a positive button; superseded
by build_row_board_contact_fix.py], pad 1) on all three positive
(east) ends -- the Stage 1 keying idiom.

Negative ends keep the bay board's fin idiom: a case fin rises through
a board slot, the fin's cell-side face ON the -26.00 plane, the ear
land ending 0.25 clear of the slot edge. Slot = [face-2.15, face+0.50]
x y [3.2, 12.2] (fin 1.52-1.78 thick + clearances, as the bay slots).
At the two joints the neighbour's positive land would be milled by the
slot, so BT1/BT2 use CELL_AA_CONTACT_PAIR_J (pad 1 trimmed to end
0.25 east of the slot edge, still spanning the +26.00 face); the joint
lands of the two facing contacts then overlap into a single bridge
island (BRIDGE_N / BRIDGE_S), fatted by a pour each.

East end zone (x >= 163.2, east of BT3's positive land) carries
F1 / J2 / J1 -- the first sites not covered by the cell row (the
cells cover x 9.25..160.75 at |dy| <= 7.25). PACK_NEG returns from
BT1's west end to J1.2 on B.Cu along y = 14.3 (south of all slots).
"""
import pcbnew, sys

ROOT = "/home/hatch/workspace/projects/he-piantor-pwrrow"
LIB = ROOT + "/hardware/kicad/qualification/issue-303-pwr/pwr.pretty"
OUT = ROOT + "/hardware/kicad/qualification/issue-303-pwr/pwr-row.kicad_pcb"
MM = pcbnew.FromMM
def V(x, y): return pcbnew.VECTOR2I(MM(x), MM(y))

board = pcbnew.BOARD()
ds = board.GetDesignSettings()
try:
    nc = board.GetAllNetClasses()['Default']
    nc.SetClearance(MM(0.2))
    nc.SetTrackWidth(MM(0.4))
    nc.SetViaDiameter(MM(0.6))
    nc.SetViaDrill(MM(0.3))
except Exception as e:
    print("netclass setup:", e)
try:
    ds.m_CopperEdgeClearance = MM(0.2)
except Exception as e:
    print("edge clearance:", e)

NETS = {}
def net(name):
    if name not in NETS:
        n = pcbnew.NETINFO_ITEM(board, name)
        board.Add(n)
        NETS[name] = n
    return NETS[name]

CONN = {  # schematic pad->net (Stage 1 topology proof, unchanged)
    ("BT1","1"):"BRIDGE_N", ("BT1","2"):"PACK_NEG",
    ("BT2","1"):"BRIDGE_S", ("BT2","2"):"BRIDGE_N",
    ("BT3","1"):"PACK_POS_RAW", ("BT3","2"):"BRIDGE_S",
    ("F1","1"):"PACK_POS_RAW", ("F1","2"):"PACK_POS_FUSED",
    ("J1","1"):"VBAT_OUT", ("J1","2"):"PACK_NEG",
    ("J2","1"):"PACK_POS_FUSED", ("J2","2"):"VBAT_OUT",
    ("TP1","1"):"PACK_POS_RAW", ("TP2","1"):"PACK_NEG",
}

# outline 170.0 x 15.4 + three fin slots
def seg(x1, y1, x2, y2):
    s = pcbnew.PCB_SHAPE(board)
    s.SetShape(pcbnew.SHAPE_T_SEGMENT)
    s.SetStart(V(x1, y1)); s.SetEnd(V(x2, y2))
    s.SetLayer(pcbnew.Edge_Cuts); s.SetWidth(MM(0.05))
    board.Add(s)
for (x1, y1, x2, y2) in [
        (0, 0, 170, 0), (170, 0, 170, 15.4),
        (170, 15.4, 0, 15.4), (0, 15.4, 0, 0)]:
    seg(x1, y1, x2, y2)
SLOTS = [(6.35, 3.2, 9.00, 12.2),      # BT1- (face 8.5)
         (56.85, 3.2, 59.50, 12.2),    # BT2- (face 59.0)
         (107.35, 3.2, 110.00, 12.2)]  # BT3- (face 109.5)
for (sx0, sy0, sx1, sy1) in SLOTS:
    for (x1, y1, x2, y2) in [(sx0, sy0, sx1, sy0), (sx1, sy0, sx1, sy1),
                             (sx1, sy1, sx0, sy1), (sx0, sy1, sx0, sy0)]:
        seg(x1, y1, x2, y2)

FPS = [  # ref, lib name, x, y, rot(deg). BT rot -90: pad1 -> +x (east).
    ("BT1","CELL_AA_CONTACT_PAIR_J",34.5,7.7,-90),
    ("BT2","CELL_AA_CONTACT_PAIR_J",85.0,7.7,-90),
    ("BT3","CELL_AA_CONTACT_PAIR",135.5,7.7,-90),
    ("F1","PTC_1206",166.0,3.4,0),
    ("J1","GH_2P",166.8,12.3,0),
    ("J2","SW_PADS_2P",166.6,7.7,90),
    ("TP1","TESTPOINT",159.5,13.0,0),
    ("TP2","TESTPOINT",3.2,3.4,0),
]
placed = {}
for ref, lib, x, y, rot in FPS:
    fp = pcbnew.FootprintLoad(LIB, lib)
    assert fp is not None, lib
    fp.SetReference(ref)
    fp.SetPosition(V(x,y))
    fp.SetOrientationDegrees(rot)
    board.Add(fp)
    placed[ref] = fp
    for pad in fp.Pads():
        num = pad.GetNumber()
        pad.SetNet(net(CONN[(ref,num)]))

# --- assertions on placed geometry (mm) ---
def padpos(ref, num):
    for pad in placed[ref].Pads():
        if pad.GetNumber() == num:
            p = pad.GetPosition()
            return (pcbnew.ToMM(p.x), pcbnew.ToMM(p.y))
    raise KeyError((ref,num))
exp = {("BT1","1"):(60.975,7.7),("BT1","2"):(10.725,7.7),
       ("BT2","1"):(111.475,7.7),("BT2","2"):(61.225,7.7),
       ("BT3","1"):(160.5,7.7),("BT3","2"):(111.725,7.7),
       ("F1","1"):(165.05,3.4),("F1","2"):(166.95,3.4),
       ("J1","1"):(166.175,12.3),("J1","2"):(167.425,12.3),
       ("J2","1"):(164.6,7.7),("J2","2"):(168.6,7.7),
       ("TP1","1"):(159.5,13.0),("TP2","1"):(3.2,3.4)}
for k, (ex, ey) in exp.items():
    ax, ay = padpos(*k)
    assert abs(ax-ex) < 0.01 and abs(ay-ey) < 0.01, (k, ax, ay, ex, ey)
print("pad placement assertions: PASS")

# --- zones (F.Cu) ---
def zone(netname, pts, prio=0):
    z = pcbnew.ZONE(board)
    z.SetLayer(pcbnew.F_Cu)
    z.SetNet(net(netname))
    z.SetLocalClearance(MM(0.25))
    z.SetMinThickness(MM(0.25))
    z.SetAssignedPriority(prio)
    z.SetPadConnection(pcbnew.ZONE_CONNECTION_FULL)
    out = z.Outline()
    out.NewOutline()
    for (x,y) in pts:
        out.Append(MM(x), MM(y))
    board.Add(z)
    return z

# PACK_NEG: west end -- TP2, the B.Cu return via, BT1's ear land.
# Fill carves around fin slot S1 (0.25 zone clearance).
zone("PACK_NEG", [(1.2,1.2),(13.5,1.2),(13.5,14.6),(1.2,14.6)])
# BRIDGE_N / BRIDGE_S: the facing joint lands overlap into one island;
# the pour fattens it and wraps the joint fin slot's east side.
zone("BRIDGE_N", [(55.0,3.4),(64.0,3.4),(64.0,12.0),(55.0,12.0)])
zone("BRIDGE_S", [(105.0,3.4),(114.0,3.4),(114.0,12.0),(105.0,12.0)])
# PACK_POS_RAW: BT3's positive land -> F1.1 (north strip of the end zone)
zone("PACK_POS_RAW", [(156.5,0.9),(166.3,0.9),(166.3,6.1),(156.5,6.1)])

# --- tracks & vias ---
def track(netname, pts, width, layer):
    for (x1,y1),(x2,y2) in zip(pts, pts[1:]):
        t = pcbnew.PCB_TRACK(board)
        t.SetStart(V(x1,y1)); t.SetEnd(V(x2,y2))
        t.SetWidth(MM(width)); t.SetLayer(layer); t.SetNet(net(netname))
        board.Add(t)
def via(netname, x, y):
    v = pcbnew.PCB_VIA(board)
    v.SetPosition(V(x,y))
    v.SetWidth(MM(0.6)); v.SetDrill(MM(0.3))
    v.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu)
    v.SetNet(net(netname))
    board.Add(v)

FC, BC = pcbnew.F_Cu, pcbnew.B_Cu
# TP1 stub off BT3's positive land (PACK_POS_RAW)
track("PACK_POS_RAW", [(160.5,10.2),(159.5,13.0)], 0.6, FC)
# PACK_POS_FUSED: F1.2 -> east, south, west into J2.1 (end zone, F.Cu)
track("PACK_POS_FUSED", [(166.95,3.4),(168.6,3.4),(168.6,5.6),(164.6,7.7)], 0.8, FC)
# VBAT_OUT: J2.2 -> west/south around J1 -> J1.1 (F.Cu)
track("VBAT_OUT", [(168.6,7.7),(165.0,9.6),(165.0,12.3),(166.175,12.3)], 0.5, FC)
# PACK_NEG: J1.2 -> south -> via -> B.Cu the length of the board ->
# via in the west PACK_NEG pour
track("PACK_NEG", [(167.425,12.3),(167.425,14.3),(165.2,14.3)], 0.8, FC)
via("PACK_NEG", 165.2, 14.3)
track("PACK_NEG", [(165.2,14.3),(5.0,14.3)], 1.0, BC)
via("PACK_NEG", 5.0, 14.3)

# --- silkscreen: cell outlines + polarity marks; notes on Dwgs.User ---
for fp in board.GetFootprints():
    fp.Reference().SetVisible(False)
    fp.Value().SetVisible(False)
for cx in (34.5, 85.0, 135.5):
    r = pcbnew.PCB_SHAPE(board)
    r.SetShape(pcbnew.SHAPE_T_RECT)
    # inset in x so the silk edges clear the contact lands (+/-22.3)
    # and the fin slots (nearest slot edges at cx-25.5 / cx+24.85 rel)
    r.SetStart(V(cx-22.0, 0.6)); r.SetEnd(V(cx+22.0, 14.8))
    r.SetLayer(pcbnew.F_SilkS); r.SetWidth(MM(0.12)); r.SetFilled(False)
    board.Add(r)
def text(txt, x, y, size=1.2, layer=pcbnew.F_SilkS):
    t = pcbnew.PCB_TEXT(board)
    t.SetText(txt); t.SetPosition(V(x,y))
    t.SetLayer(layer)
    t.SetTextSize(V(size, size)); t.SetTextThickness(MM(0.2))
    board.Add(t)
    return t
# positive-end marks (all + ends face east, just north of each + land)
text("+", 59.5, 2.3); text("+", 110.0, 2.3); text("+", 160.5, 2.3)
text("TP1", 155.0, 13.0, 1.0)
text("TP2", 3.2, 5.9, 1.0)
def drect(x1, y1, x2, y2):
    r = pcbnew.PCB_SHAPE(board)
    r.SetShape(pcbnew.SHAPE_T_RECT)
    r.SetStart(V(x1, y1)); r.SetEnd(V(x2, y2))
    r.SetLayer(pcbnew.Dwgs_User); r.SetWidth(MM(0.1)); r.SetFilled(False)
    board.Add(r)
# tongue strips on both long edges (case snap tongues, follow-up)
drect(0, 0, 170, 0.5); drect(0, 14.9, 170, 15.4)
text("TONGUE KEEP-OUT (PADS/VIAS) N/S EDGES", 85.0, 1.7, 1.0, pcbnew.Dwgs_User)
text("FIN SLOTS x3: CASE FINS ARE THE 209 LANDS", 85.0, 13.9, 1.0, pcbnew.Dwgs_User)

pcbnew.SaveBoard(OUT, board)
# ZONE_FILLER segfaults on a freshly constructed BOARD in this kicad build;
# save -> LoadBoard -> Fill is the proven path (same as earlier rounds).
board2 = pcbnew.LoadBoard(OUT)
filler = pcbnew.ZONE_FILLER(board2)
ok = filler.Fill(board2.Zones())
assert ok, "zone fill failed"
board2.GetDesignSettings().m_HasStackup = True
pcbnew.SaveBoard(OUT, board2)
# 0.8 mm board: general thickness 1.6 -> 0.8, stackup core 1.51 -> 0.71
# (0.01 mask + 0.035 Cu + 0.71 core + 0.035 Cu + 0.01 mask = 0.80)
txt = open(OUT).read()
assert "(thickness 1.6)" in txt and "(thickness 1.51)" in txt
txt = txt.replace("(thickness 1.6)", "(thickness 0.8)", 1)
txt = txt.replace("(thickness 1.51)", "(thickness 0.71)", 1)
open(OUT, "w").write(txt)
b3 = pcbnew.LoadBoard(OUT)  # parse check after text edits
assert len(list(b3.GetFootprints())) == 8
print("saved + filled + 0.8mm stackup", OUT)
