"""Screw engagement delta at the south pad bosses, old vs new shell."""
import build123d as bd


def cyl(cx, cy, r, z0, z1):
    return bd.Solid.make_cylinder(r, z1 - z0,
                                  bd.Plane(origin=(cx, cy, z0)))


def pieces(s):
    items = list(s) if isinstance(s, (list, bd.ShapeList)) else [s]
    return [c for c in items if c is not None and hasattr(c, "volume")
            and c.volume > 1e-9]


new_shell = bd.import_brep("./asm3d/shell-central.brep")
old_shell = bd.import_brep("./old-shell-central.brep")
for (sx, sy) in [(23.12, 34.65), (-23.12, 34.65), (23.12, 61.35)]:
    shank = cyl(sx, sy, 1.0, 7.60, 11.20)
    for tag, sh in (("old", old_shell), ("new", new_shell)):
        ps = pieces(shank.intersect(sh))
        tot = sum(p.volume for p in ps)
        desc = "; ".join(
            f"X {p.bounding_box().min.X:.2f}..{p.bounding_box().max.X:.2f} "
            f"Y {p.bounding_box().min.Y:.2f}..{p.bounding_box().max.Y:.2f} "
            f"Z {p.bounding_box().min.Z:.2f}..{p.bounding_box().max.Z:.2f} "
            f"v={p.volume:.3f}" for p in ps)
        print(f"({sx},{sy}) {tag}: {tot:.3f}  [{desc}]")
