#!/usr/bin/env python3
"""Plot the U1 field SW corner (74..86, 119..130): pads + tracks per layer."""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle
import pcbnew as p

MM = 1e6
b = p.LoadBoard(os.path.expanduser("~/workspace/projects/he-piantor-interfacedesign/.issue308-runtime/redesign/iface/work-en0p.kicad_pcb"))
LAY = {0: "F", 2: "B", 4: "In1", 6: "In2"}
COL = {"F": "#c04040", "In1": "#40a040", "In2": "#4040c0", "B": "#c08000"}
fig, axes = plt.subplots(1, 3, figsize=(16, 7), sharex=True, sharey=True)
for ax, layname in zip(axes, ("F", "In2", "B")):
    ax.set_xlim(73, 87); ax.set_ylim(130.5, 118.5); ax.set_aspect("equal"); ax.set_title(layname); ax.grid(True, lw=0.2)
    for t in b.GetTracks():
        if LAY.get(t.GetLayer()) != layname: continue
        if t.Type() == p.PCB_VIA_T:
            pos = t.GetPosition()
            ax.add_patch(Circle((pos.x / MM, pos.y / MM), 0.3, color="#999", alpha=0.8))
            continue
        s, e = t.GetStart(), t.GetEnd()
        net = str(t.GetNetname())
        ax.plot([s.x / MM, e.x / MM], [s.y / MM, e.y / MM], color=COL[layname], lw=max(0.4, t.GetWidth() / MM * 2), alpha=0.75)
        if net in ("MUX_EN0", "VBUS", "VBAT_GATE_M"):
            ax.annotate(net, ((s.x + e.x) / 2 / MM, (s.y + e.y) / 2 / MM), fontsize=5)
    for fp in b.GetFootprints():
        for pad in fp.Pads():
            pos = pad.GetPosition()
            if not (73 <= pos.x / MM <= 87 and 118.5 <= pos.y / MM <= 130.5): continue
            lays = [LAY[l] for l in (0, 2, 4, 6) if pad.IsOnLayer(l)]
            if layname not in lays: continue
            sz = pad.GetSize()
            hl = str(fp.GetReference()) in ("U1",) and str(pad.GetNetname()) in ("MUX_EN0", "GND")
            ax.add_patch(Rectangle((pos.x / MM - sz.x / MM / 2, pos.y / MM - sz.y / MM / 2), sz.x / MM, sz.y / MM,
                                   facecolor="#2020c0" if hl else "#777", alpha=0.9 if hl else 0.45))
            if str(fp.GetReference()) == "U1":
                ax.annotate(str(pad.GetNumber()), (pos.x / MM, pos.y / MM), fontsize=4.5, ha="center")
plt.tight_layout()
plt.savefig(os.path.join(os.path.dirname(os.path.abspath(__file__)), "field_sw.png"), dpi=150)
print("saved")
