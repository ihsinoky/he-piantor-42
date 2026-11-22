"""Ground-truth probes for verify_surface's height flags on the
current build: vertical 0.1x0.1 columns at the flagged cells and
controls; report each part's Z pieces."""
import build123d as bd

ASM = "./asm3d"


def load(n):
    return bd.import_brep(f"{ASM}/{n}.brep")


def box(x0, x1, y0, y1, z0, z1):
    return bd.Solid.make_box(x1 - x0, y1 - y0, z1 - z0,
                             bd.Plane(origin=(x0, y0, z0)))


def pieces(s):
    if s is None:
        return []
    items = list(s) if isinstance(s, (list, bd.ShapeList)) else [s]
    return [c for c in items if c is not None and hasattr(c, "volume")
            and c.volume > 1e-7]


shell = load("shell-central")
infill = load("centre-infill")
trayl = load("tray-left")
trayr = load("tray-right")
shelf = load("north-shelf")

PTS = [(6.0, 6.0), (-6.0, 6.0), (6.0, 1.5), (0.0, 6.0),
       (11.5, 15.5), (-11.5, 15.5), (22.35, 9.0), (15.0, 10.0),
       (6.5, -63.5), (2.0, 6.0), (20.0, 6.0)]
for (x, y) in PTS:
    col = box(x - 0.05, x + 0.05, y - 0.05, y + 0.05, -3.0, 23.0)
    line = [f"({x:+.2f},{y:+.2f})"]
    for nm, s in (("shell", shell), ("infill", infill),
                  ("trayL", trayl), ("trayR", trayr),
                  ("shelf", shelf)):
        ps = pieces(s.intersect(col))
        if ps:
            zs = ", ".join(
                f"{p.bounding_box().min.Z:.2f}..{p.bounding_box().max.Z:.2f}"
                for p in ps)
            line.append(f"{nm}[{zs}]")
    print("  ".join(line))
