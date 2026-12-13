#!/usr/bin/env python3
"""Issue #303 power-board contact fix pass: rebuild pwr-row.kicad_pcb
implementing PO-adopted (2026-12-07) Candidate 1 (round-2 study neon):

1. Contact method (Candidate 1 — Retained Fin-Clip Monolithic Bridge):
   - 3x Keystone 209 (Fins 1-3 through unchanged Slots 1-3) + 1x Keystone 228
     (positive button with location facility, on new side-wall-supported East
     Fin 4 at local X [168.10, 169.75] nom / [168.10, 169.88] max, Y [3.20, 12.20],
     Z [0.25, 10.50] — zero 4th PCB slot).
   - At inter-cell Joints 1 & 2, each Keystone 209 is a monolithic series bridge
     (east leaf = next cell -, west back leg = prev cell + through 0.80 mm PETG
     Ø6.5 mm keying aperture closing audit item C8).
   - All under-cell contact pads (BT1/BT2/BT3 CELL_AA_CONTACT_PAIR[_JE]) and
     F.Cu BRIDGE_N / BRIDGE_S pours are removed (0.00 mm cell lift).
   - Outer-end wire pads (pwr:CELL_AA_END_WIRE_PAD, 2.00 x 3.40 mm, no paste)
     placed in cell-free end zones:
       BT1_NEG_PAD at local (3.20, 9.60)  [net PACK_NEG]
       BT3_POS_PAD at local (171.80, 5.20) [net PACK_POS_RAW]
     connected via two ~12 mm 22 AWG silicone jumpers to Fin 1 (209) and Fin 4 (228).

2. F1 <-> BT3 overlap resolved:
   - F1 (PTC_1206, 1206L050/24WR) moved from (169.00, 3.40) to (171.60, 1.65)
     rot 0 deg: clears BT3 cylinder (167.75) by +2.25 mm body / +2.35 mm pad,
     clears East Fin 4 (169.88, Y >= 3.20), clears N tongue (0.50) by +0.35 mm.

3. PACK_NEG B.Cu return widened to full-width copper pour:
   - Replaces 1.00 mm B.Cu track with B.Cu zone local X [1.50, 171.50],
     Y [1.20, 14.65] (0.25 mm clearance around Slots 1-3; >= 13.45 mm across
     all inter-slot spans, >= 1.75 mm N / >= 2.20 mm S necks around slots).
   - Stitched via arrays: 4x 0.60/0.30 mm west, 2x 0.60/0.30 mm east.

4. Real BM02B-GHS-TBT footprint (Carbon F-06, power-board side):
   - Replaces GH_2P placeholder with pwr:JST_GH_BM02B-GHS-TBT (official JST eGH
     datasheet pp. 2-3: signal pads 0.6 x 1.7 at (+/-0.625, 0), reinforcement
     tabs 1.0 x 2.8 at (+/-2.475, -3.35), asymmetric body 5.75 x 4.25 mm).
   - Placed at (171.03, 11.725) rot -90 deg (geometrically forced: 5.95 mm
     E-W span at 0 deg collides with East Fin 4 + Keystone 228 inside the 176 mm
     board). Signal pads face west, asymmetric body + tabs extend east to
     175.78 (0.22 mm from east edge), south tab to 14.70 (0.20 mm from S tongue).
   - Harness pin mapping unchanged: J1.1 = VBAT_OUT, J1.2 = PACK_NEG;
     J2.1 = PACK_POS_FUSED, J2.2 = VBAT_OUT.

5. Invariants preserved:
   - Board 176.0 x 15.4 x 0.8 mm; pitch 54.50 mm; cell centres asm -54.5 / 0 / +54.5;
     Fin Slots 1-3 unchanged in Edge.Cuts; Z ceiling and 15.4 mm width unchanged;
     pwr-row.kicad_pro snapshotted and restored byte-identically.
"""
import hashlib
import os
import pcbnew

ROOT = "/home/hatch/workspace/projects/he-piantor-pwrrow"
LIB = ROOT + "/hardware/kicad/qualification/issue-303-pwr/pwr.pretty"
OUT = ROOT + "/hardware/kicad/qualification/issue-303-pwr/pwr-row.kicad_pcb"
PRO = OUT.replace(".kicad_pcb", ".kicad_pro")
PRL = OUT.replace(".kicad_pcb", ".kicad_prl")

_pro_snapshot = open(PRO, "rb").read() if os.path.exists(PRO) else None
_pro_hash_before = hashlib.sha256(_pro_snapshot).hexdigest() if _pro_snapshot else None

MM = pcbnew.FromMM
def V(x, y):
    return pcbnew.VECTOR2I(MM(x), MM(y))

board = pcbnew.BOARD()
ds = board.GetDesignSettings()
nc = board.GetAllNetClasses()["Default"]
nc.SetClearance(MM(0.2))
nc.SetTrackWidth(MM(0.4))
nc.SetViaDiameter(MM(0.6))
nc.SetViaDrill(MM(0.3))
ds.m_CopperEdgeClearance = MM(0.2)

NETS = {}
def net(name):
    if name not in NETS:
        n = pcbnew.NETINFO_ITEM(board, name)
        board.Add(n)
        NETS[name] = n
    return NETS[name]

# Board-side pad -> net map under Candidate 1:
# Inter-cell BRIDGE_N (BT1+ <-> BT2-) and BRIDGE_S (BT2+ <-> BT3-) are off-board
# monolithic Keystone 209 clips above the PCB (zero inter-cell PCB pads/pours).
CONN = {
    ("BT1_NEG_PAD", "1"): "PACK_NEG",
    ("BT3_POS_PAD", "1"): "PACK_POS_RAW",
    ("F1", "1"): "PACK_POS_RAW",
    ("F1", "2"): "PACK_POS_FUSED",
    ("J1", "1"): "VBAT_OUT",
    ("J1", "2"): "PACK_NEG",
    ("J2", "1"): "PACK_POS_FUSED",
    ("J2", "2"): "VBAT_OUT",
    ("TP1", "1"): "PACK_POS_RAW",
    ("TP2", "1"): "PACK_NEG",
}

# --- Edge.Cuts: 176.0 x 15.4 mm outline + three unchanged fin slots ---
def seg(x1, y1, x2, y2):
    s = pcbnew.PCB_SHAPE(board)
    s.SetShape(pcbnew.SHAPE_T_SEGMENT)
    s.SetStart(V(x1, y1))
    s.SetEnd(V(x2, y2))
    s.SetLayer(pcbnew.Edge_Cuts)
    s.SetWidth(MM(0.05))
    board.Add(s)

for (x1, y1, x2, y2) in [
    (0, 0, 176, 0), (176, 0, 176, 15.4),
    (176, 15.4, 0, 15.4), (0, 15.4, 0, 0),
]:
    seg(x1, y1, x2, y2)

SLOTS = [
    (5.35, 3.2, 8.00, 12.2),      # Slot 1: BT1- (fin east face 7.50)
    (59.85, 3.2, 62.50, 12.2),    # Slot 2: BT2- / Joint 1 (fin east face 62.00)
    (114.35, 3.2, 117.00, 12.2),  # Slot 3: BT3- / Joint 2 (fin east face 116.50)
]
for (sx0, sy0, sx1, sy1) in SLOTS:
    for (x1, y1, x2, y2) in [
        (sx0, sy0, sx1, sy0), (sx1, sy0, sx1, sy1),
        (sx1, sy1, sx0, sy1), (sx0, sy1, sx0, sy0),
    ]:
        seg(x1, y1, x2, y2)

# --- Footprints ---
FPS = [
    # ref, lib_name, x, y, rot_deg, value
    ("BT1_NEG_PAD", "CELL_AA_END_WIRE_PAD", 3.20, 9.60, 0, "PACK_NEG_WIRE_PAD"),
    ("BT3_POS_PAD", "CELL_AA_END_WIRE_PAD", 171.80, 5.20, 0, "PACK_POS_WIRE_PAD"),
    ("F1", "PTC_1206", 171.60, 1.65, 0, "1206L050/24WR"),
    ("J1", "JST_GH_BM02B-GHS-TBT", 171.03, 11.725, -90, "BM02B-GHS-TBT"),
    ("J2", "SW_PADS_2P", 174.60, 4.65, 0, "SW_LOOP_TO_WALL_SWITCH"),
    ("TP1", "TESTPOINT", 168.95, 13.70, 0, "TP_PACK_POS"),
    ("TP2", "TESTPOINT", 2.90, 3.40, 0, "TP_PACK_NEG"),
]

placed = {}
for ref, lib, x, y, rot, val in FPS:
    fp = pcbnew.FootprintLoad(LIB, lib)
    assert fp is not None, lib
    fp.SetReference(ref)
    fp.SetValue(val)
    fp.SetPosition(V(x, y))
    fp.SetOrientationDegrees(rot)
    board.Add(fp)
    placed[ref] = fp
    for pad in fp.Pads():
        num = pad.GetNumber()
        if num == "":
            # Mechanical reinforcement anchor pad (unnumbered, no net)
            continue
        pad.SetNet(net(CONN[(ref, num)]))

# --- Pad placement assertions ---
def padpos(ref, num):
    for pad in placed[ref].Pads():
        if pad.GetNumber() == num:
            p = pad.GetPosition()
            return (pcbnew.ToMM(p.x), pcbnew.ToMM(p.y))
    raise KeyError((ref, num))

exp = {
    ("BT1_NEG_PAD", "1"): (3.20, 9.60),
    ("BT3_POS_PAD", "1"): (171.80, 5.20),
    ("F1", "1"): (170.65, 1.65),
    ("F1", "2"): (172.55, 1.65),
    ("J1", "1"): (171.03, 11.10),
    ("J1", "2"): (171.03, 12.35),
    ("J2", "1"): (174.60, 2.65),
    ("J2", "2"): (174.60, 6.65),
    ("TP1", "1"): (168.95, 13.70),
    ("TP2", "1"): (2.90, 3.40),
}
for k, (ex, ey) in exp.items():
    ax, ay = padpos(*k)
    assert abs(ax - ex) < 0.01 and abs(ay - ey) < 0.01, (k, ax, ay, ex, ey)
print("pad placement assertions: PASS")

# --- Zones ---
def zone(netname, pts, layer, prio=0, clearance=0.25):
    z = pcbnew.ZONE(board)
    z.SetLayer(layer)
    z.SetNet(net(netname))
    z.SetLocalClearance(MM(clearance))
    z.SetMinThickness(MM(0.25))
    z.SetAssignedPriority(prio)
    z.SetPadConnection(pcbnew.ZONE_CONNECTION_FULL)
    out = z.Outline()
    out.NewOutline()
    for (x, y) in pts:
        out.Append(MM(x), MM(y))
    board.Add(z)
    return z

FC, BC = pcbnew.F_Cu, pcbnew.B_Cu

# West PACK_NEG F.Cu pour (100% west of Slot 1, zero copper under BT1)
zone("PACK_NEG", [(1.00, 1.20), (4.90, 1.20), (4.90, 14.40), (1.00, 14.40)], FC)

# Full-length B.Cu PACK_NEG return pour (carves cleanly around Slots 1-3,
# >= 13.45 mm wide across all inter-slot spans, >= 1.75 mm N / >= 2.20 mm S necks)
zone("PACK_NEG", [(1.50, 1.20), (171.50, 1.20), (171.50, 14.65), (1.50, 14.65)], BC)

# --- Tracks & Vias ---
def track(netname, pts, width, layer):
    for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
        t = pcbnew.PCB_TRACK(board)
        t.SetStart(V(x1, y1))
        t.SetEnd(V(x2, y2))
        t.SetWidth(MM(width))
        t.SetLayer(layer)
        t.SetNet(net(netname))
        board.Add(t)

def via(netname, x, y):
    v = pcbnew.PCB_VIA(board)
    v.SetPosition(V(x, y))
    v.SetWidth(MM(0.6))
    v.SetDrill(MM(0.3))
    v.SetLayerPair(FC, BC)
    v.SetNet(net(netname))
    board.Add(v)

# West PACK_NEG stitched vias (4x inside west F.Cu & B.Cu pours)
for (vx, vy) in [(2.20, 13.20), (3.20, 13.20), (4.20, 13.20), (4.20, 12.20)]:
    via("PACK_NEG", vx, vy)

# East PACK_NEG stitched vias (2x, clear of J1 body, TP1, and south tongue) -> J1.2
for (vx, vy) in [(170.60, 13.45), (170.60, 14.35)]:
    via("PACK_NEG", vx, vy)
track("PACK_NEG", [(170.60, 14.35), (170.60, 13.45), (171.03, 12.35)], 0.80, FC)

# PACK_POS_RAW: BT3_POS_PAD -> F1.1 (1.00 mm heavy F.Cu), and sense stub -> TP1 (0.50 mm F.Cu)
track("PACK_POS_RAW", [(171.80, 5.20), (170.65, 4.05), (170.65, 1.65)], 1.00, FC)
track("PACK_POS_RAW", [(171.80, 5.20), (168.95, 8.05), (168.95, 13.70)], 0.50, FC)

# PACK_POS_FUSED: F1.2 -> J2.1 (0.80 mm F.Cu)
track("PACK_POS_FUSED", [(172.55, 1.65), (174.60, 1.65), (174.60, 2.65)], 0.80, FC)

# VBAT_OUT: J2.2 -> J1.1 (0.80 mm F.Cu, clean channel between POS_PAD and J1.T1)
track("VBAT_OUT", [(174.60, 6.65), (173.40, 7.85), (171.03, 7.85),
                   (171.03, 11.10)], 0.80, FC)

# --- Silkscreen & Dwgs.User ---
for fp in board.GetFootprints():
    fp.Reference().SetVisible(False)
    fp.Value().SetVisible(False)

# Cell silkscreen outlines (unchanged cell centres 33.5 / 88.0 / 142.5)
for cx in (33.5, 88.0, 142.5):
    r = pcbnew.PCB_SHAPE(board)
    r.SetShape(pcbnew.SHAPE_T_RECT)
    r.SetStart(V(cx - 22.0, 0.6))
    r.SetEnd(V(cx + 22.0, 14.8))
    r.SetLayer(pcbnew.F_SilkS)
    r.SetWidth(MM(0.12))
    r.SetFilled(False)
    board.Add(r)

def text(txt, x, y, size=1.2, layer=pcbnew.F_SilkS):
    t = pcbnew.PCB_TEXT(board)
    t.SetText(txt)
    t.SetPosition(V(x, y))
    t.SetLayer(layer)
    t.SetTextSize(V(size, size))
    t.SetTextThickness(MM(0.2))
    board.Add(t)
    return t

# Polarity marks (+ east for all 3 cells; BT3 shifted west clear of Fin 4)
text("+", 58.5, 2.3)
text("+", 113.0, 2.3)
text("+", 166.0, 2.3)
text("TP1", 166.2, 13.7, 0.9)
text("TP2", 2.9, 5.9, 1.0)
text("-", 3.2, 12.2, 1.0)

def drect(x1, y1, x2, y2):
    r = pcbnew.PCB_SHAPE(board)
    r.SetShape(pcbnew.SHAPE_T_RECT)
    r.SetStart(V(x1, y1))
    r.SetEnd(V(x2, y2))
    r.SetLayer(pcbnew.Dwgs_User)
    r.SetWidth(MM(0.1))
    r.SetFilled(False)
    board.Add(r)

# Snap-tongue keep-out strips on both long edges
drect(0, 0, 176, 0.5)
drect(0, 14.9, 176, 15.4)
# Case East Fin 4 reference envelope (elevated Z 0.25..10.50, no PCB slot)
drect(168.10, 3.20, 169.75, 12.20)
text("TONGUE KEEP-OUT (PADS/VIAS) N/S EDGES", 88.0, 1.7, 1.0, pcbnew.Dwgs_User)
text("FIN SLOTS x3 (209 MONOLITHIC BRIDGES) + EAST FIN 4 (228, Z>=0.25)", 88.0, 13.9, 0.9, pcbnew.Dwgs_User)

pcbnew.SaveBoard(OUT, board)

# Reload -> Zone Fill -> 0.80 mm stackup -> Verify -> Restore .kicad_pro
board2 = pcbnew.LoadBoard(OUT)
filler = pcbnew.ZONE_FILLER(board2)
ok = filler.Fill(board2.Zones())
assert ok, "zone fill failed"
board2.GetDesignSettings().m_HasStackup = True
pcbnew.SaveBoard(OUT, board2)

txt = open(OUT).read()
assert "(thickness 1.6)" in txt and "(thickness 1.51)" in txt
txt = txt.replace("(thickness 1.6)", "(thickness 0.8)", 1)
txt = txt.replace("(thickness 1.51)", "(thickness 0.71)", 1)
open(OUT, "w").write(txt)

b3 = pcbnew.LoadBoard(OUT)
assert len(list(b3.GetFootprints())) == 7, len(list(b3.GetFootprints()))

if _pro_snapshot is not None:
    open(PRO, "wb").write(_pro_snapshot)
    _pro_hash_after = hashlib.sha256(open(PRO, "rb").read()).hexdigest()
    assert _pro_hash_after == _pro_hash_before, "pwr-row.kicad_pro hash mismatch!"
if os.path.exists(PRL):
    os.remove(PRL)

pcb_hash = hashlib.sha256(open(OUT, "rb").read()).hexdigest()
print(f"saved + filled + 0.8mm stackup: {OUT}")
print(f"pwr-row.kicad_pcb SHA-256: {pcb_hash}")
print(f"pwr-row.kicad_pro SHA-256: {_pro_hash_after} (byte-identical)")
