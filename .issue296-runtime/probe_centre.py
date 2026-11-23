"""What does the south sight ray at the centre span hit?
Thin slab probes along Y at (X 0.25, Z 20.0) and (X 0.25, Z 21.0)."""
import build123d as bd

ASM = "./asm3d"
PARTS = ("tray-left", "tray-right", "centre-infill", "shell-central",
         "north-shelf", "plate-left", "plate-right", "plunger-sw1",
         "light-pipe-dled", "latch-slider", "trackpad-cover")


def box(x0, x1, y0, y1, z0, z1):
    return bd.Solid.make_box(x1 - x0, y1 - y0, z1 - z0,
                             bd.Plane(origin=(x0, y0, z0)))


def pieces(s):
    items = list(s) if isinstance(s, (list, bd.ShapeList)) else [s]
    return [c for c in items if c is not None and hasattr(c, "volume")
            and c.volume > 1e-9]


parts = {n: bd.import_brep(f"{ASM}/{n}.brep") for n in PARTS}
for (x, z) in [(0.25, 20.0), (0.25, 21.0), (0.25, 19.5), (-0.2, 20.0)]:
    slab = box(x - 0.05, x + 0.05, -8.0, 8.0, z - 0.05, z + 0.05)
    hits = []
    for n, s in parts.items():
        for p in pieces(s.intersect(slab)):
            bb = p.bounding_box()
            hits.append((bb.max.Y, n, bb.min.Y, bb.max.Y))
    hits.sort(reverse=True)
    desc = "; ".join(f"{n} Y {a:.2f}..{b:.2f}" for (_, n, a, b) in hits[:4])
    print(f"ray X {x:+.2f} Z {z:.1f}: southmost -> {desc or 'NOTHING'}")
