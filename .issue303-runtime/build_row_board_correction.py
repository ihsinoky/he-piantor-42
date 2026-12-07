#!/usr/bin/env python3
"""Issue #303 power-board row CORRECTION build: pwr-row.kicad_pcb rebuilt
with the PO-approved (2026-12-07, option A) grown cell pitch.

Why: the pass-1 independent review (REVIEW-pwr-pass1.md section 3)
FAILED the first row build's joint geometry. Contact faces sit at
centre +/-26.00 (52.0 face-to-face per cell) but the drawn pitch was
50.5, so at each joint the fin landed 2.3-2.5 mm inside the west
cell's body and the west cell's + land sat on the far side of the fin.

Pitch derivation (per joint, along the axis, rel the WEST cell centre):
  west cell body end            +25.25   (IEC AA max 50.5 / 2)
  + contact (5231 [ERRATUM 2026-12-07 / D-065: 5231 is an SMT leaf spring,
    13.84 mm tall, 7.62 mm tail, NOT a positive button; superseded by
    build_row_board_contact_fix.py]) working span +25.25..+26.00 (0.75, Stage 1 datum)
  + face plane                  +26.00
  + land east edge              +26.10   (land spans the face plane)
  fin slot west edge            +26.35   (land-to-slot clearance 0.25)
  fin west face                 +26.72 (t=1.78) .. +26.98 (t=1.52)
  fin east face = east cell - face plane   +28.50
  - contact (209) working span  +28.50..+29.25   (0.75, Stage 1 datum)
  east cell body end            +29.25   (= pitch - 25.25)
  => pitch = 52.00 + gap(0.72..0.98) + fin(1.52..1.78) = 54.50
The fin slot keeps the bay idiom [face-2.15, face+0.50] about the
- face plane (fin east face ON the plane; slot west clearance
2.15 - 1.78 = 0.37 at max fin; slot east edge 0.25 west of the body
end plane, so the ear land ends 0.25 clear of the slot as before).
The + lands of BT1/BT2 use the new CELL_AA_CONTACT_PAIR_JE footprint:
pad 1 trimmed on its EAST side to end 0.25 west of the joint slot
(span rel centre +22.30..+26.10, still spanning the +26.00 face).
The joint lands no longer overlap; each bridge is completed by its
pour wrapping the slot on the north and south sides (0.75 necks).

Board 176.0 x 15.4 mm (PO cap 176), 2 layers, 0.8 mm. Local frame:
origin NW corner, +x east, +y south; row axis local y = 7.7.
asm = local + (-88, -62.2): board asm extent x +/-88.0,
y -62.2..-46.8 (channel band unchanged). Cell centres local
33.5 / 88.0 / 142.5 (asm -54.5 / 0 / +54.5), all + east / - west.

East end zone (east of BT3's + land, local x >= 170.2): F1 shifted
west onto the north strip (169.0, 3.4); J1 south (172.9, 12.3);
J2 rotated 0 deg so its wire pads stack N-S at (174.3, 7.7) --
the E-W pad pair (5.6 span) no longer fits the 5.8 zone with the
0.2 edge clearance. West end zone: TP2 (2.9, 3.4), PACK_NEG pour
and the B.Cu return via (4.2, 14.3). PACK_NEG returns on B.Cu at
y = 14.3 the length of the board, east via at (172.0, 14.3).
"""
import pcbnew, sys, os

ROOT = "/home/hatch/workspace/projects/he-piantor-pwrrow"
LIB = ROOT + "/hardware/kicad/qualification/issue-303-pwr/pwr.pretty"
OUT = ROOT + "/hardware/kicad/qualification/issue-303-pwr/pwr-row.kicad_pcb"
PRO = OUT.replace(".kicad_pcb", ".kicad_pro")
PRL = OUT.replace(".kicad_pcb", ".kicad_prl")
# pcbnew's save cycle rewrites the sibling .kicad_pro from the fresh
# BOARD's (default) design settings. The tuned pwr-row.kicad_pro
# (baseline pwr.kicad_pro + filename field only) is the project of
# record: snapshot it and restore it verbatim after the build, and
# drop the .kicad_prl the save cycle creates.
_pro_snapshot = open(PRO, "rb").read() if os.path.exists(PRO) else None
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

# outline 176.0 x 15.4 + three fin slots
def seg(x1, y1, x2, y2):
    s = pcbnew.PCB_SHAPE(board)
    s.SetShape(pcbnew.SHAPE_T_SEGMENT)
    s.SetStart(V(x1, y1)); s.SetEnd(V(x2, y2))
    s.SetLayer(pcbnew.Edge_Cuts); s.SetWidth(MM(0.05))
    board.Add(s)
for (x1, y1, x2, y2) in [
        (0, 0, 176, 0), (176, 0, 176, 15.4),
        (176, 15.4, 0, 15.4), (0, 15.4, 0, 0)]:
    seg(x1, y1, x2, y2)
SLOTS = [(5.35, 3.2, 8.00, 12.2),      # BT1- (face 7.5)
         (59.85, 3.2, 62.50, 12.2),    # BT2- (face 62.0)
         (114.35, 3.2, 117.00, 12.2)]  # BT3- (face 116.5)
for (sx0, sy0, sx1, sy1) in SLOTS:
    for (x1, y1, x2, y2) in [(sx0, sy0, sx1, sy0), (sx1, sy0, sx1, sy1),
                             (sx1, sy1, sx0, sy1), (sx0, sy1, sx0, sy0)]:
        seg(x1, y1, x2, y2)

FPS = [  # ref, lib name, x, y, rot(deg). BT rot -90: pad1 -> +x (east).
    ("BT1","CELL_AA_CONTACT_PAIR_JE",33.5,7.7,-90),
    ("BT2","CELL_AA_CONTACT_PAIR_JE",88.0,7.7,-90),
    ("BT3","CELL_AA_CONTACT_PAIR",142.5,7.7,-90),
    ("F1","PTC_1206",169.0,3.4,0),
    ("J1","GH_2P",172.9,12.3,0),
    ("J2","SW_PADS_2P",174.3,7.7,0),
    ("TP1","TESTPOINT",166.5,13.0,0),
    ("TP2","TESTPOINT",2.9,3.4,0),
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
exp = {("BT1","1"):(57.7,7.7),("BT1","2"):(9.725,7.7),
       ("BT2","1"):(112.2,7.7),("BT2","2"):(64.225,7.7),
       ("BT3","1"):(167.5,7.7),("BT3","2"):(118.725,7.7),
       ("F1","1"):(168.05,3.4),("F1","2"):(169.95,3.4),
       ("J1","1"):(172.275,12.3),("J1","2"):(173.525,12.3),
       ("J2","1"):(174.3,5.7),("J2","2"):(174.3,9.7),
       ("TP1","1"):(166.5,13.0),("TP2","1"):(2.9,3.4)}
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
zone("PACK_NEG", [(1.0,1.2),(12.3,1.2),(12.3,14.6),(1.0,14.6)])
# BRIDGE_N / BRIDGE_S: the joint lands now stand on opposite sides of
# the joint fin slot; the pour wraps the slot N and S (0.75 necks)
# and joins them into one island per bridge.
zone("BRIDGE_N", [(55.0,2.2),(66.5,2.2),(66.5,13.2),(55.0,13.2)])
zone("BRIDGE_S", [(109.5,2.2),(121.0,2.2),(121.0,13.2),(109.5,13.2)])
# PACK_POS_RAW: BT3's positive land -> F1.1 (north strip of the end zone)
zone("PACK_POS_RAW", [(163.0,0.9),(169.3,0.9),(169.3,6.1),(163.0,6.1)])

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
track("PACK_POS_RAW", [(167.5,9.8),(166.5,13.0)], 0.6, FC)
# PACK_POS_FUSED: F1.2 -> east along the north strip -> south into
# J2.1 (north wire pad of the N-S J2 pair)
track("PACK_POS_FUSED", [(169.95,3.4),(174.3,3.4),(174.3,5.7)], 0.8, FC)
# VBAT_OUT: J2.2 -> west south of BT3's land -> south -> east into
# J1.1 (approaches J1 from the west, clear of J1.2)
track("VBAT_OUT", [(174.3,9.7),(171.5,9.7),(171.5,12.3),(172.275,12.3)], 0.5, FC)
# PACK_NEG: J1.2 -> south -> via -> B.Cu the length of the board ->
# via in the west PACK_NEG pour
track("PACK_NEG", [(173.525,12.3),(173.525,14.3),(172.0,14.3)], 0.8, FC)
via("PACK_NEG", 172.0, 14.3)
track("PACK_NEG", [(172.0,14.3),(4.2,14.3)], 1.0, BC)
via("PACK_NEG", 4.2, 14.3)

# --- silkscreen: cell outlines + polarity marks; notes on Dwgs.User ---
for fp in board.GetFootprints():
    fp.Reference().SetVisible(False)
    fp.Value().SetVisible(False)
for cx in (33.5, 88.0, 142.5):
    r = pcbnew.PCB_SHAPE(board)
    r.SetShape(pcbnew.SHAPE_T_RECT)
    # inset in x so the silk edges clear the contact lands (+/-22.3)
    # and the fin slots (nearest slot edges at cx-28.15 / cx+29.0 rel)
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
text("+", 58.5, 2.3); text("+", 113.0, 2.3); text("+", 165.5, 2.3)  # BT3: west-shifted clear of F1.1's mask opening
text("TP1", 162.0, 13.0, 1.0)
text("TP2", 2.9, 5.9, 1.0)
def drect(x1, y1, x2, y2):
    r = pcbnew.PCB_SHAPE(board)
    r.SetShape(pcbnew.SHAPE_T_RECT)
    r.SetStart(V(x1, y1)); r.SetEnd(V(x2, y2))
    r.SetLayer(pcbnew.Dwgs_User); r.SetWidth(MM(0.1)); r.SetFilled(False)
    board.Add(r)
# tongue strips on both long edges (case snap tongues, follow-up)
drect(0, 0, 176, 0.5); drect(0, 14.9, 176, 15.4)
text("TONGUE KEEP-OUT (PADS/VIAS) N/S EDGES", 88.0, 1.7, 1.0, pcbnew.Dwgs_User)
text("FIN SLOTS x3: CASE FINS ARE THE 209 LANDS", 88.0, 13.9, 1.0, pcbnew.Dwgs_User)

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
if _pro_snapshot is not None:
    open(PRO, "wb").write(_pro_snapshot)
if os.path.exists(PRL):
    os.remove(PRL)
print("saved + filled + 0.8mm stackup", OUT)
