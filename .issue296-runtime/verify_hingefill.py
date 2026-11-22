"""Issue #296 hinge-closure round verification (hingefill-plan.md,
revised design: notch-span curtain + shell apron).

Pass conditions checked here (arc sweep, stop, pin, cell sweeps,
latch, invariants are covered by re-running verify_hinge.py on
the same BREPs; the lap regression by verify_lap.py):

A. Containment: the analytic curtain solids are fully inside
   centre-infill / tray-left; the analytic apron box is fully
   inside shell-central (modulo the build's own conform trim);
   all three hosts are single solids.
B. Closure: (i) at the notch spans, no void outside the r3.10
   keep-out in the wall band (residual = the 0.40 annulus);
   (ii) shell presence over the former gap bands
   (X -10.5..-2.5 and +1.0..+10.5, Y -0.37..2.30) is complete.
C. Curtain x shelf = 0.000 and apron x shelf = 0.000; the
   shelf is unchanged (volume + bbox vs the pre-round BREP in
   git fc664dd65).
D. Host volume deltas vs pre-round (git fc664dd65).
"""
import build123d as bd
import subprocess
import tempfile
import os

ASM = "./asm3d"
GITDIR = os.path.expanduser("~/workspace/projects/he-piantor-case296b")
AX_Y, AX_Z = -0.57, 19.30


def load(name):
    return bd.import_brep(f"{ASM}/{name}.brep")


def load_old(name):
    with tempfile.TemporaryDirectory() as td:
        p = os.path.join(td, "old.brep")
        data = subprocess.run(
            ["git", "show", f"fc664dd65:.issue296-runtime/asm3d/{name}.brep"],
            capture_output=True, check=True, cwd=GITDIR).stdout
        open(p, "wb").write(data)
        return bd.import_brep(p)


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


def curtain(xa, xb):
    return box(xa, xb, -2.37, -0.37, 15.15, 17.60).cut(xcyl(xa, xb, 3.10))


infill = load("centre-infill")
tray_l = load("tray-left")
shell = load("shell-central")
shelf = load("north-shelf")

print("== A: containment + single solids ==")
curt_infill = curtain(-4.3, 4.3).fuse(curtain(8.6, 10.90))
curt_trayl = curtain(-10.90, -8.6)
print(f"  curtain in infill: vol {vol(curt_infill):.3f}, outside "
      f"{vol(curt_infill.cut(infill)):.4f}, solids {len(infill.solids())}")
print(f"  curtain in tray-left: vol {vol(curt_trayl):.3f}, outside "
      f"{vol(curt_trayl.cut(tray_l)):.4f}, solids {len(tray_l.solids())}")
apron = box(-11.0, 11.0, -0.37, 2.30, 8.90, 10.90)
print(f"  apron in shell: vol {vol(apron):.3f}, outside "
      f"{vol(apron.cut(shell)):.4f}, solids {len(shell.solids())}")

print("== B(i): no void outside r3.10 at the notch spans ==")
for xa, xb in ((-4.3, 4.3), (8.6, 10.90), (-10.90, -8.6)):
    band = box(xa, xb, -2.37, -0.37, 15.15, 17.60)
    void = band
    for s in (shelf, infill, tray_l):
        void = void.cut(s)
    beyond = vol(void.cut(xcyl(xa, xb, 3.10)))
    print(f"  X {xa}..{xb}: void beyond the r3.10 keep-out "
          f"{beyond:.4f} mm3 (0.000 = closed)")

print("== B(ii): shell presence over the former gap bands ==")
miss = 0
tot = 0
for xi in range(-21, 22):
    for yi in range(0, 6):
        x, y = xi * 0.5, -0.2 + yi * 0.5
        rod = bd.Solid.make_cylinder(0.22, 30,
                                     bd.Plane(origin=(x, y, -5)))
        hit = shell.intersect(rod)
        tot += 1
        if hit is None or vol(hit) < 1e-6:
            miss += 1
            print(f"    still open at ({x}, {y})")
print(f"  presence grid: {tot - miss}/{tot} present")

print("== B(iii): flank pockets closed (assembly top coverage) ==")
cover_parts = [shell, load("tray-left"), load("tray-right"), infill,
               load("plate-left"), load("plate-right"),
               load("trackpad-cover")]
miss = 0
tot = 0
for xa, xb in ((-18, -8), (8, 18)):
    for xi in range(xa, xb + 1):
        for yi in range(2, 15):
            x, y = float(xi), float(yi)
            rod = bd.Solid.make_cylinder(0.22, 1.2,
                                         bd.Plane(origin=(x, y, 9.9)))
            tot += 1
            if not any(vol(p.intersect(rod)) > 1e-6 for p in cover_parts):
                miss += 1
                print(f"    still open at ({x}, {y})", flush=True)
print(f"  pocket coverage grid: {tot - miss}/{tot} covered")

print("== C: curtain/apron x shelf; shelf unchanged ==")
curt_all = curt_infill.fuse(curt_trayl)
print(f"  curtain x shelf: {vol(curt_all.intersect(shelf)):.4f}")
print(f"  apron x shelf:   {vol(apron.intersect(shelf)):.4f}")
old_shelf = load_old("north-shelf")
ob, nb = old_shelf.bounding_box(), shelf.bounding_box()
print(f"  shelf vol old {vol(old_shelf):.3f} new {vol(shelf):.3f}")
print(f"  shelf bbox old X {ob.min.X:.2f}..{ob.max.X:.2f} "
      f"Y {ob.min.Y:.2f}..{ob.max.Y:.2f} Z {ob.min.Z:.2f}..{ob.max.Z:.2f}")
print(f"  shelf bbox new X {nb.min.X:.2f}..{nb.max.X:.2f} "
      f"Y {nb.min.Y:.2f}..{nb.max.Y:.2f} Z {nb.min.Z:.2f}..{nb.max.Z:.2f}")

print("== D: host volume deltas vs pre-round (git fc664dd65) ==")
for name, new in (("centre-infill", infill), ("tray-left", tray_l),
                  ("shell-central", shell)):
    old = load_old(name)
    print(f"  {name}: old {vol(old):.3f} new {vol(new):.3f} "
          f"delta {vol(new) - vol(old):+.3f}")
print("done")
