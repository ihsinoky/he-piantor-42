#!/usr/bin/env python3
"""Assembly renders: final Main (g21) + imported natural-outline Wings in pose (slide 8.5)."""
import math
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as MplPoly
import pcbnew as p

MM = 1e6
WMAIN = "/home/hatch/workspace/projects/he-piantor-interfacedesign/hardware/kicad/qualification/issue-292-wmain/wmain.kicad_pcb"
WR = "/home/hatch/workspace/projects/he-piantor-interfacedesign/hardware/kicad/qualification/issue-299-wwing/17R/wwing-17r.kicad_pcb"
WL = "/home/hatch/workspace/projects/he-piantor-interfacedesign/hardware/kicad/qualification/issue-299-wwing/17L/wwing-17l.kicad_pcb"
OUTD = "/home/hatch/workspace/projects/he-piantor-interfacedesign/hardware/kicad/qualification/issue-292-wmain/"

def outline_pts(board):
    pts = []
    for d in board.GetDrawings():
        if d.GetLayer() == p.Edge_Cuts:
            try:
                pts.append((d.GetStart().x/MM, d.GetStart().y/MM))
            except Exception:
                pass
    # use outline polygon instead
    out = board.GetBoardEdgesBoundingBox()
    return out

def board_outline(board):
    """Return list of (x,y) polygons from the board outline chain."""
    shape = p.SHAPE_POLY_SET()
    board.GetBoardOutline() if hasattr(board, 'GetBoardOutline') else None
    # fallback: collect edge segments
    segs = []
    for d in board.GetDrawings():
        if d.GetLayer() == p.Edge_Cuts and d.Type() == p.PCB_SHAPE_T:
            s = d.GetStart(); e = d.GetEnd()
            segs.append(((s.x/MM, s.y/MM), (e.x/MM, e.y/MM)))
    return segs

def pads_of(board, refprefix):
    out = []
    for fp in board.GetFootprints():
        if fp.GetReference().startswith(refprefix):
            for pad in fp.Pads():
                pos = pad.GetPosition()
                out.append((pos.x/MM, pos.y/MM, pad.GetSize().x/MM, pad.GetSize().y/MM))
    return out

def rot(deg):
    a = math.radians(deg)
    return np.array([[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]])

R_W = rot(-11.0)
anchor_b = np.array([40.80, 88.00]); anchor_a = np.array([34.092, 11.098])
T_W = anchor_a - R_W @ anchor_b
def main_asm(pt): return (pt[0] - 100.0, pt[1] - 70.0)
def wingr_asm(pt): return tuple(R_W @ np.array(pt) + T_W)
def wingl_asm(pt):
    q = wingr_asm((200.0 - pt[0], pt[1])); return (-q[0], q[1])

bm = p.LoadBoard(WMAIN); br = p.LoadBoard(WR); bl = p.LoadBoard(WL)

def draw_board(ax, board, tf, color, label):
    for (s, e) in board_outline(board):
        xs = [tf(s)[0], tf(e)[0]]; ys = [-tf(s)[1], -tf(e)[1]]
        ax.plot(xs, ys, color=color, lw=0.8)
    ax.plot([], [], color=color, label=label)

fig, ax = plt.subplots(figsize=(14, 7))
draw_board(ax, bm, main_asm, "#1f77b4", "Main (final, Stage-1 state)")
draw_board(ax, br, wingr_asm, "#d62728", "Wing 17R (natural outline, as imported)")
draw_board(ax, bl, wingl_asm, "#2ca02c", "Wing 17L (natural outline, as imported)")
for (x, y, sx, sy) in pads_of(bm, "JINT_R"):
    cx, cy = main_asm((x, y))
    ax.add_patch(plt.Rectangle((cx - 0.4, -cy - 2.3), 0.8, 4.6, color="#d62728", alpha=0.55))
for (x, y, sx, sy) in pads_of(bm, "JINT_L"):
    cx, cy = main_asm((x, y))
    ax.add_patch(plt.Rectangle((cx - 0.4, -cy - 2.3), 0.8, 4.6, color="#2ca02c", alpha=0.55))
ax.set_aspect("equal"); ax.legend(loc="upper left", fontsize=8)
ax.set_title("Overlap-solder interface — assembly pose (slide 8.5 mm), Main final Stage-1 state + Wings as imported")
ax.set_xlabel("assembly X (mm)"); ax.set_ylabel("assembly Y (mm, north up)")
fig.tight_layout(); fig.savefig(OUTD + "render-assembly.png", dpi=150)
print("saved render-assembly.png")

# Wing current-state top views (Stage 2 starting point; pad field NOT yet added)
for name, board in [("17R", br), ("17L", bl)]:
    fig, ax = plt.subplots(figsize=(8, 8))
    for (s, e) in board_outline(board):
        ax.plot([s[0], e[0]], [-s[1], -e[1]], color="#333333", lw=0.9)
    for fp in board.GetFootprints():
        pos = fp.GetPosition()
        ax.plot(pos.x/MM, -pos.y/MM, marker="s", ms=2.5, color="#1f77b4", alpha=0.6)
    ax.set_aspect("equal")
    ax.set_title(f"Wing {name} — current outline as imported (natural outline; Stage 2 not started, no pad field yet)")
    ax.set_xlabel("board X (mm)"); ax.set_ylabel("board Y (mm, north up)")
    fig.tight_layout(); fig.savefig(OUTD + f"render-wing{name}-current.png", dpi=150)
    print("saved render-wing" + name + "-current.png")
