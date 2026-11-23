"""Identify the shelf x shell stop-contact feature, old vs new."""
import build123d as bd
import subprocess, sys

AX_Y, AX_Z = -0.57, 19.30


def rot(s, deg):
    return s.moved(bd.Location((0, AX_Y, AX_Z))
                   * bd.Location((0, 0, 0), (-deg, 0, 0))
                   * bd.Location((0, -AX_Y, -AX_Z)))


def show(tag, a, b):
    ov = a.intersect(b)
    items = list(ov) if isinstance(ov, (list, bd.ShapeList)) else [ov]
    tot = 0.0
    for s in items:
        if s is None or not hasattr(s, "volume") or s.volume < 1e-9:
            continue
        bb = s.bounding_box()
        tot += s.volume
        print(f"  [{tag}] {s.volume:9.4f} mm3  X {bb.min.X:7.3f}..{bb.max.X:7.3f}"
              f"  Y {bb.min.Y:7.3f}..{bb.max.Y:7.3f}  Z {bb.min.Z:7.3f}..{bb.max.Z:7.3f}")
    print(f"  [{tag}] total {tot:.4f}")


for name in ("north-shelf", "shell-central"):
    data = subprocess.run(
        ["git", "-C", "..", "show",
         f"88e581cff:.issue296-runtime/asm3d/{name}.brep"],
        capture_output=True, check=True).stdout
    open(f"old-{name}.brep", "wb").write(data)

new_shelf = bd.import_brep("./asm3d/north-shelf.brep")
new_shell = bd.import_brep("./asm3d/shell-central.brep")
old_shelf = bd.import_brep("./old-north-shelf.brep")
old_shell = bd.import_brep("./old-shell-central.brep")

for deg in (94.0, 94.5, 95.0):
    show(f"new @{deg}", rot(new_shelf, deg), new_shell)
for deg in (94.5, 95.0):
    show(f"old @{deg}", rot(old_shelf, deg), old_shell)
