#!/usr/bin/env python3
"""Plot NE and NW edge regions: JINT pads, dangling fan copper by layer."""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle
import pcbnew as p

BOARD = os.path.expanduser("~/workspace/projects/he-piantor-interfacedesign/hardware/kicad/qualification/issue-292-wmain/wmain.kicad_pcb")
MM = 1e6
b = p.LoadBoard(BOARD)
LAY = {0: "F", 2: "B", 4: "In1", 6: "In2"}
COL = {"F": "#c04040", "In1": "#40a040", "In2": "#4040c0", "B": "#c08000"}
NETS = {"GND", "MUX_OUT_A", "MUX_OUT_B", "MUX_OUT_C", "MUX_A0", "MUX_A1", "MUX_A2", "MUX_EN0", "MUX_EN1", "HALL_3V3"}

fig, axes = plt.subplots(1, 2, figsize=(15, 8))
for ax, (x0, x1, title) in zip(axes, [(104, 136, "NE / JINT_R"), (64, 96, "NW / JINT_L")]):
    ax.set_xlim(x0, x1); ax.set_ylim(140, 74); ax.set_aspect("equal"); ax.set_title(title)
    ax.grid(True, lw=0.2)
    # outline
    for d in b.GetDrawings():
        if d.GetLayer() == p.Edge_Cuts:
            try:
                s, e = d.GetStart(), d.GetEnd()
                ax.plot([s.x / MM, e.x / MM], [s.y / MM, e.y / MM], color="k", lw=0.8)
            except Exception:
                pass
    for t in b.GetTracks():
        net = str(t.GetNetname())
        lay = LAY.get(t.GetLayer())
        if t.Type() == p.PCB_VIA_T:
            pos = t.GetPosition()
            if x0 - 2 <= pos.x / MM <= x1 + 2:
                ax.add_patch(Circle((pos.x / MM, pos.y / MM), t.GetWidth() / MM / 2,
                                    color="#888", alpha=0.7, zorder=1))
            continue
        if lay is None: continue
        s, e = t.GetStart(), t.GetEnd()
        if not (x0 - 2 <= s.x / MM <= x1 + 2 or x0 - 2 <= e.x / MM <= x1 + 2): continue
        emph = net in NETS
        ax.plot([s.x / MM, e.x / MM], [s.y / MM, e.y / MM], color=COL[lay],
                lw=(t.GetWidth() / MM) * 2.2 if emph else 0.5, alpha=0.9 if emph else 0.25, zorder=3 if emph else 2)
    for fp in b.GetFootprints():
        ref = str(fp.GetReference())
        for pad in fp.Pads():
            pos = pad.GetPosition()
            if not (x0 - 1 <= pos.x / MM <= x1 + 1 and 74 <= pos.y / MM <= 140): continue
            sz = pad.GetSize()
            isj = ref.startswith("JINT")
            ax.add_patch(Rectangle((pos.x / MM - 0.3, pos.y / MM - 0.3), 0.6, 0.6,
                                   facecolor="#2020c0" if isj else "#666", alpha=0.95 if isj else 0.5, zorder=5))
            if isj:
                ax.annotate(f"{ref[-1]}{pad.GetNumber()}:{str(pad.GetNetname())}", (pos.x / MM, pos.y / MM), fontsize=4.5, zorder=6)
            elif ref in ("RFA", "RFB", "RFC", "CFA", "CFB", "CFC", "U3", "RPD2", "RPD3", "TP3", "CHOUT"):
                ax.annotate(f"{ref}.{pad.GetNumber()}", (pos.x / MM, pos.y / MM), fontsize=5, color="#000", zorder=6)
plt.tight_layout()
plt.savefig(os.path.join(os.path.dirname(os.path.abspath(__file__)), "regions.png"), dpi=150)
print("saved regions.png")
