"""Where does the pin overlap the remodelled shelf?"""
import build123d as bd

AX_Y, AX_Z = -0.57, 19.30


def one_pin(sgn):
    shaft = bd.Solid.make_cylinder(
        1.0, 10.3, bd.Plane(origin=(0.5 if sgn > 0 else -10.80,
                                    AX_Y, AX_Z),
                            x_dir=(0, 1, 0), z_dir=(1, 0, 0)))
    head = bd.Solid.make_cylinder(
        1.7, 0.4, bd.Plane(origin=(0.1 if sgn > 0 else -0.5,
                                   AX_Y, AX_Z),
                           x_dir=(0, 1, 0), z_dir=(1, 0, 0)))
    return shaft.fuse(head)


pin = one_pin(+1).fuse(one_pin(-1))
shelf = bd.import_brep("./asm3d/north-shelf.brep")
ov = pin.intersect(shelf)
items = list(ov) if isinstance(ov, (list, bd.ShapeList)) else [ov]
tot = 0.0
for s in items:
    if s is None or not hasattr(s, "volume") or s.volume < 1e-9:
        continue
    bb = s.bounding_box()
    tot += s.volume
    print(f"overlap {s.volume:9.4f} mm3  X {bb.min.X:7.3f}..{bb.max.X:7.3f}"
          f"  Y {bb.min.Y:7.3f}..{bb.max.Y:7.3f}  Z {bb.min.Z:7.3f}..{bb.max.Z:7.3f}")
print(f"total {tot:.4f}")
