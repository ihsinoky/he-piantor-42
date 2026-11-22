"""Issue #296 hinge-closure round verification (hingefill-plan.md).

Pass conditions checked here (the rest — arc sweep, stop, pin,
cell sweeps, latch, invariants — are covered by re-running
verify_hinge.py on the same BREPs):

A. The filler exists as designed: the analytic filler solid
   (wall-top box minus the r3.10 axis cylinder, per host slice)
   is fully contained in centre-infill + tray-left, and both
   hosts are single solids.
B. The slot is closed beyond the running clearance: at the
   knuckle stations, inside the wall band (Y -2.37..-0.37,
   Z 15.15..16.60), there is NO void outside the r3.10 keep-out
   cylinder — the residual see-through is exactly the 0.40
   annulus between the wraps (r2.70) and the curtain (r3.10).
C. Filler x shelf (closed) = 0.000, and the shelf is unchanged:
   volume + bbox identical to the pre-round BREP in git
   (fc664dd65).
D. Host volumes grew by the analytic filler volume (within
   fuse tolerance).
"""
import build123d as bd
import subprocess
import tempfile
import os

ASM = "./asm3d"
AX_Y, AX_Z = -0.57, 19.30


def load(name):
    return bd.import_brep(f"{ASM}/{name}.brep")


def cells_of(r):
    if r is None:
        return []
    items = list(r) if isinstance(r, (list, bd.ShapeList)) else [r]
    return [c for c in items if c is not None and hasattr(c, "volume")
            and c.volume > 1e-6]


def vol(r):
    return sum(c.volume for c in cells_of(r))


def box(x0, x1, y0, y1, z0, z1):
    return bd.Solid.make_box(x1 - x0, y1 - y0, z1 - z0,
                             bd.Plane(origin=(x0, y0, z0)))


def xcyl(x0, x1, r):
    return bd.Solid.make_cylinder(
        r, x1 - x0, bd.Plane(origin=(x0, AX_Y, AX_Z),
                             x_dir=(0, 1, 0), z_dir=(1, 0, 0)))


def filler(xa, xb):
    return box(xa, xb, -2.37, -0.37, 15.15, 17.60).cut(xcyl(xa, xb, 3.10))


infill = load("centre-infill")
tray_l = load("tray-left")
shelf = load("north-shelf")

print("== A: filler containment + single solids ==")
for label, host, xa, xb in (("infill", infill, -6.0, 10.90),
                            ("tray-left", tray_l, -10.90, -6.0)):
    f = filler(xa, xb)
    outside = vol(f.cut(host))
    print(f"  {label}: filler vol {vol(f):.3f}, outside host "
          f"{outside:.4f}, host solids {len(host.solids())}")

print("== B: no void outside r3.10 at the knuckle stations ==")
for xa, xb in ((4.3, 8.6), (-8.6, -4.3)):
    throat = box(xa, xb, -2.37, -0.37, 15.15, 16.60)
    void = throat
    for s in (shelf, infill, tray_l):
        void = void.cut(s)
    beyond = vol(void.cut(xcyl(xa, xb, 3.10)))
    print(f"  X {xa}..{xb}: void beyond the r3.10 keep-out "
          f"{beyond:.4f} mm3 (0.000 = closed)")

print("== C: filler x shelf; shelf unchanged ==")
f_all = filler(-6.0, 10.90).fuse(filler(-10.90, -6.0))
print(f"  filler x shelf: {vol(f_all.intersect(shelf)):.4f}")
with tempfile.TemporaryDirectory() as td:
    p = os.path.join(td, "shelf-old.brep")
    data = subprocess.run(
        ["git", "show", "fc664dd65:.issue296-runtime/asm3d/north-shelf.brep"],
        capture_output=True, check=True,
        cwd=os.path.expanduser("~/workspace/projects/he-piantor-case296b")).stdout
    open(p, "wb").write(data)
    old = bd.import_brep(p)
    ob, nb = old.bounding_box(), shelf.bounding_box()
    print(f"  shelf vol old {vol(old):.3f} new {vol(shelf):.3f}")
    print(f"  shelf bbox old X {ob.min.X:.2f}..{ob.max.X:.2f} "
          f"Y {ob.min.Y:.2f}..{ob.max.Y:.2f} Z {ob.min.Z:.2f}..{ob.max.Z:.2f}")
    print(f"  shelf bbox new X {nb.min.X:.2f}..{nb.max.X:.2f} "
          f"Y {nb.min.Y:.2f}..{nb.max.Y:.2f} Z {nb.min.Z:.2f}..{nb.max.Z:.2f}")

print("== D: host volume deltas vs pre-round (git fc664dd65) ==")
for name, new in (("centre-infill", infill), ("tray-left", tray_l)):
    with tempfile.TemporaryDirectory() as td:
        p = os.path.join(td, "old.brep")
        data = subprocess.run(
            ["git", "show",
             f"fc664dd65:.issue296-runtime/asm3d/{name}.brep"],
            capture_output=True, check=True,
            cwd=os.path.expanduser(
                "~/workspace/projects/he-piantor-case296b")).stdout
        open(p, "wb").write(data)
        old = bd.import_brep(p)
        print(f"  {name}: old {vol(old):.3f} new {vol(new):.3f} "
              f"delta {vol(new) - vol(old):+.3f}")
print("done")
