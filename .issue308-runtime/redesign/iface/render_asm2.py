#!/usr/bin/env python3
"""Assembly renders v2: final Main + imported Wings in the design.json v2 pose."""
import json, math
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pcbnew as p

MM = 1e6
D = json.load(open("design.json"))
WMAIN = "/home/hatch/workspace/projects/he-piantor-interfacedesign/hardware/kicad/qualification/issue-292-wmain/wmain.kicad_pcb"
WR = "/home/hatch/workspace/projects/he-piantor-interfacedesign/hardware/kicad/qualification/issue-299-wwing/17R/wwing-17r.kicad_pcb"
WL = "/home/hatch/workspace/projects/he-piantor-interfacedesign/hardware/kicad/qualification/issue-299-wwing/17L/wwing-17l.kicad_pcb"
OUTD = "/home/hatch/workspace/projects/he-piantor-interfacedesign/hardware/kicad/qualification/issue-292-wmain/"

def rot(deg):
    a = math.radians(deg)
    return np.array([[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]])
R_W = rot(-11.0)
anchor_b = np.array([40.80, 88.00]); anchor_a = np.array([34.092, 11.098])
T_W = anchor_a - R_W @ anchor_b
SHIFT_R = np.array(D["shift_r"]); SHIFT_L = np.array(D["shift_l"])
def main_asm(pt): return np.array([pt[0] - 100.0, pt[1] - 70.0])
def wingr_asm(pt): return R_W @ np.array(pt) + T_W + SHIFT_R
def wingl_asm(pt):
    q = R_W @ np.array([200.0 - pt[0], pt[1]]) + T_W
    return np.array([-q[0] + SHIFT_L[0], q[1] + SHIFT_L[1]])

# verify pad coincidence from design.json
for side, tf in [("R", wingr_asm), ("L", wingl_asm)]:
    errs = []
    for pad in D["sides"][side]["pads"]:
        a = main_asm(pad["centre_main"]); w = tf(pad["centre_wing"])
        errs.append(float(np.linalg.norm(a - w)))
    print(side, "pad coincidence max err (mm):", round(max(errs), 5))

def edges(board):
    segs = []
    for d in board.GetDrawings():
        if d.GetLayer() == p.Edge_Cuts and d.Type() == p.PCB_SHAPE_T:
            s = d.GetStart(); e = d.GetEnd()
            segs.append(((s.x/MM, s.y/MM), (e.x/MM, e.y/MM)))
    return segs

bm = p.LoadBoard(WMAIN); br = p.LoadBoard(WR); bl = p.LoadBoard(WL)
fig, ax = plt.subplots(figsize=(14, 7.5))
def draw(board, tf, color, label):
    for (s, e) in edges(board):
        a, bq = tf(s), tf(e)
        ax.plot([a[0], bq[0]], [-a[1], -bq[1]], color=color, lw=0.8)
    ax.plot([], [], color=color, label=label)
draw(bm, main_asm, "#1f77b4", "Main (final Stage-1 state)")
draw(br, wingr_asm, "#d62728", "Wing 17R (natural outline, as imported)")
draw(bl, wingl_asm, "#2ca02c", "Wing 17L (natural outline, as imported)")
for side, tf, col in [("R", wingr_asm, "#d62728"), ("L", wingl_asm, "#2ca02c")]:
    for pad in D["sides"][side]["pads"]:
        c = tf(pad["centre_wing"])
        ax.add_patch(plt.Rectangle((c[0] - 2.3, -c[1] - 0.4), 4.6, 0.8, color=col, alpha=0.5))
ax.set_aspect("equal"); ax.legend(loc="upper left", fontsize=8)
ax.set_title("Overlap-solder interface - assembly pose (design v2, slide 8.5 mm): Main pad fields coincide with Wing west-edge pad rows")
ax.set_xlabel("assembly X (mm)"); ax.set_ylabel("assembly Y (mm, north up)")
fig.tight_layout(); fig.savefig(OUTD + "render-assembly.png", dpi=150)
print("saved render-assembly.png")

for side, tf, col, xlim in [("R", wingr_asm, "#d62728", (0, 45)), ("L", wingl_asm, "#2ca02c", (-45, 0))]:
    fig, ax = plt.subplots(figsize=(7, 7))
    def draw2(board, tf2, color):
        for (s, e) in edges(board):
            a, bq = tf2(s), tf2(e)
            ax.plot([a[0], bq[0]], [-a[1], -bq[1]], color=color, lw=0.9)
    draw2(bm, main_asm, "#1f77b4"); draw2(br if side == "R" else bl, tf, col)
    for pad in D["sides"][side]["pads"]:
        c = tf(pad["centre_wing"])
        ax.add_patch(plt.Rectangle((c[0] - 2.3, -c[1] - 0.4), 4.6, 0.8, color=col, alpha=0.5))
        m = main_asm(pad["centre_main"])
        ax.add_patch(plt.Rectangle((m[0] - 0.4, -m[1] - 2.3), 0.8, 4.6, color="#1f77b4", alpha=0.35))
    ax.set_aspect("equal"); ax.set_xlim(*xlim); ax.set_ylim(-40, 5)
    ax.set_title(f"Joint band {side}: Wing pad row (edge-reaching) under Main pad field")
    ax.set_xlabel("assembly X (mm)"); ax.set_ylabel("assembly Y (mm, north up)")
    fig.tight_layout(); fig.savefig(OUTD + f"render-joint-{side}.png", dpi=150)
    print("saved render-joint-" + side + ".png")
