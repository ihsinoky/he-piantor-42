"""Top-view figure of the v6 case with all boards placed (bake-off 3).

Plan view, asm frame, north up (asm +Y south -> axis inverted). Draws the
built envelope (.bakeoff3-runtime/asm3d/params.json), the inner wall, Main,
Wing R/L, the row power board, the three AA cells, Fins 1-4 + keying
shrouds, jumper / J1 envelopes, the harness corridor, key caps (16.5 mm),
trackpad island, bosses (Main H1-H3, Wing H*) and SW1. Run with cad-venv.
"""
import json, math, os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Polygon as MP, Rectangle
from shapely.geometry import Polygon, box as sbox
from shapely.affinity import rotate

HERE = os.path.dirname(os.path.abspath(__file__))
ASM = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".bakeoff3-runtime", "asm3d"))
INP = json.load(open(os.path.join(HERE, "inputs.json")))
PAR = json.load(open(os.path.join(ASM, "params.json")))
OUT = os.path.join(HERE, "renders", "render-top-v6.png")

fig, ax = plt.subplots(figsize=(15, 8.4), dpi=130)
def poly(pts, **kw):
    ax.add_patch(MP(pts, closed=True, **kw))
ENV = PAR["env_poly"]
poly(ENV, fc="#f3f1ea", ec="#222", lw=1.6, zorder=1)
env = Polygon(ENV)
ein = env.buffer(-2.0)
x, y = ein.exterior.xy
ax.plot(x, y, color="#999", lw=0.8, ls="--", zorder=2)
poly(INP["wing_r_outline"], fc="#cfe3f5", ec="#2a6fb0", lw=1.0, alpha=0.8, zorder=3)
poly(INP["wing_l_outline"], fc="#cfe3f5", ec="#2a6fb0", lw=1.0, alpha=0.8, zorder=3)
poly(INP["main_outline"], fc="#cfeccf", ec="#2f7d32", lw=1.2, alpha=0.85, zorder=4)
poly(INP["pwr_outline"], fc="#f6d9b0", ec="#b36b00", lw=1.2, zorder=5)
for cx in (-54.5, 0.0, 54.5):
    ax.add_patch(Rectangle((cx - 25.25, -61.75), 50.5, 14.5, fc="#ffe680",
                           ec="#8a6d00", lw=1.0, alpha=0.9, zorder=6))
for e in (-80.5, -26.0, 28.5):
    ax.add_patch(Rectangle((e - 1.65, -59), 1.65, 9, fc="#444", zorder=7))
ax.add_patch(Rectangle((80.1, -62.37), 1.65, 12.37, fc="#444", zorder=7))
for sx in (-28.75, 25.75):
    ax.add_patch(Rectangle((sx, -59), 0.8, 9, fc="#a33", zorder=7))
ax.add_patch(Rectangle((-86.5, -54.7), 3.85, 4.2, fc="none", ec="#a33", ls=":", zorder=7))
ax.add_patch(Rectangle((82.13, -59.0), 3.07, 4.1, fc="none", ec="#a33", ls=":", zorder=7))
ax.add_patch(Rectangle((83.23, -53.35), 4.25, 5.75, fc="#8888ff", alpha=0.7, zorder=7))
hr = PAR["harness"]
ax.plot([p[0] for p in hr], [p[1] for p in hr], color="#c00", lw=2.2, zorder=8)
# keycaps
def cap(c, a):
    p = rotate(sbox(c[0]-8.25, c[1]-8.25, c[0]+8.25, c[1]+8.25), a, origin=tuple(c))
    return list(p.exterior.coords)
for c in INP["keys_r"]:
    poly(cap(c, -11), fc="#ffffff", ec="#555", lw=0.6, zorder=9)
for c in INP["keys_l"]:
    poly(cap(c, 11), fc="#ffffff", ec="#555", lw=0.6, zorder=9)
ax.add_patch(Circle((0, 48), 23.5, fc="#dddddd", ec="#333", lw=1.0, alpha=0.7, zorder=10))
ax.add_patch(Circle((0, 48), 27.55, fc="none", ec="#333", lw=0.8, ls="--", zorder=10))
# bosses / holes
for ref, i in INP["main_fp"].items():
    if ref.startswith("H"):
        ax.add_patch(Circle(i["asm"], 1.1, fc="#2f7d32", zorder=11))
        ax.text(i["asm"][0], i["asm"][1] - 2.0, "Main " + ref, ha="center", fontsize=6, zorder=12)
for side, fp in (("R", INP["wing_r_fp"]), ("L", INP["wing_l_fp"])):
    for ref, i in fp.items():
        if ref.startswith("H"):
            ax.add_patch(Circle(i["asm"], 1.1, fc="#2a6fb0", zorder=11))
ax.add_patch(Circle((-5.0, 70.0), 6.0, fc="none", ec="#d02090", lw=1.2, zorder=11))
ax.text(-5.0, 70.0, "SW1", ha="center", va="center", fontsize=7, color="#d02090", zorder=12)
jb = INP["main_fp"]["JBATT"]["asm"]
ax.plot([jb[0]], [jb[1]], "s", color="#e08000", zorder=12)
ax.text(jb[0] + 1.5, jb[1], "JBATT", fontsize=6, zorder=12)
ax.text(0, -66.8, "north battery row: 3 x AA on the row power board (asm x +-88)",
        ha="center", fontsize=8)
ax.set_xlim(-152, 152); ax.set_ylim(84, -70)
ax.set_aspect("equal")
ax.set_title("he-piantor-42 case, v6 outline (R 29.9 south arc about (0, 48)) with all boards placed — "
             "bake-off 3, Sonnet; envelope %.0f mm2 raw, span %.2f x %.2f" %
             (PAR["env_raw_area"], PAR["env_span"][0], PAR["env_span"][1]), fontsize=9)
ax.grid(alpha=0.2)
fig.savefig(OUT, bbox_inches="tight")
print("wrote", OUT)
