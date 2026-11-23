"""Issue #296 ZONE REMODEL round — visible-surface gate.

Implements the Opus consultation Q3-5 discipline: the owner's
standard is "flush, clean surface", so in addition to the
interference suites this gate measures VISIBLE SURFACE QUALITY
against the DESIGN (parameter block below, mirrored in
build_case3d.py after the remodel; on the pre-remodel build the
same design intent is what the hinge-fill round approximated).

Two tests:

1. HEIGHT MAP (top-down). The assembled case (+ hinge pins as
   context solids) is tessellated from the asm3d BREPs and
   rasterised at 0.25 mm. Cells are compared with the DESIGNED
   level map:
     - zone field wire (see FIELD_WIRE) ......... 10.90
     - centre field |X| <= 41.5, Y 20..69.7 ..... 10.90
     - shelf top over the closed shelf footprint  22.00
   FAIL: a connected depression (designed - actual > 0.30)
   with area > 0.25 mm2 outside the seam registry.

2. HINGE SIGHT LINES. Rays from due south at elevations 0 and
   30 deg over the hinge grid (X -11.2..11.2 offset samples,
   Z 11.0..21.75). The first-hit distance is compared with the
   DESIGNED hinge profile (2D shapes in the Y-Z plane, built
   from the parameter block per X-span kind: boss / knuckle /
   gap / centre). FAIL: recess beyond the designed face
   > 0.30 (Y-equivalent) over a connected patch > 0.25 mm2.
   This is the test that reads the hinge the way the owner
   does in po-annotated-2.jpg.

SEAM REGISTRY (designed features; excluded from the height
test, with location + nominal size):
  R1 hinge zone box |X| <= 11.6, Y -3.8..2.8 — running
     clearance r WRAP_R..WRAP_R+RUN_CLR about the axis +
     knuckle under-barrel working space; governed by test 2.
  R2 latch groove in the shelf top: X -2.3..26.3,
     Y -63.35..-56.75, floor 19.80 (slider + grip grooves).
  R3 Main H2/H3 screw-access holes O5.1 at (+/-31.89, 64.40):
     mask discs r 2.6.
  R4 DLED hole O2.1 at (-4.0, 13.00): mask disc r 1.1.
  R5 SW1 plunger disc at (-15.5, 64.50): mask r 2.6 (also
     inside R6; verify_lap governs the cover notch there).
  R6 trackpad cover + shiplap zone: disc r 28.1 about
     (0, 48) — window, seat, rabbet channel (0.45 wide,
     floor 10.30) and flange are designed profiles, governed
     by verify_lap; excluded here.
  R7 plate footprints dilated 0.75 — switch holes and the
     Wing band hairline (<= 0.30) are by design; governed by
     the plate / winglap suites; excluded here.
  R8 hinge mating-gap Z band 15.10..15.40 (the 0.20 lid/wall
     gap): sight-test rows inside it are skipped.
  R9 latch stem slot in the shelf: X 5.8..18.2,
     Y -63.80..-61.80, cut from Z 12.90 (the slider's stem +
     bar travel through the lid) — designed; masked in the
     shelf test. (Added after the first gate run flagged it:
     probe_gateflags.py reads shelf top 12.90 there, the
     slot's floor.)

Run: cad-venv python verify_surface.py [--tag NAME]
Writes gate-<tag>.log data to stdout; meshes cached in
gate-mesh/ (invalidated by BREP mtime).
"""
import build123d as bd
import numpy as np
import os, sys, json, math, struct
from scipy import ndimage

RT = os.path.dirname(os.path.abspath(__file__))
ASM = os.path.join(RT, "asm3d")
MESH = os.path.join(RT, "gate-mesh")
os.makedirs(MESH, exist_ok=True)

# ---------------------------------------------------------------
# Design parameter block (mirror of build_case3d.py ZONE PARAMS)
# ---------------------------------------------------------------
ZW_X = 21.4
WALL_IN_Y = -2.37
WALL_OUT_Y = -0.37
LID_EDGE_Y = -0.57
AX_Y, AX_Z = LID_EDGE_Y, 19.30
WRAP_R = 2.70
RUN_CLR = 0.40
BOSS_SPANS = [(0.5, 4.0), (8.9, 10.9)]
KNUCKLE_SPANS = [(4.3, 8.6)]
HINGE_END = 11.2
FIELD_TOP = 10.90
FIELD_BOT = 8.90
SHELF_TOP = 22.00
PAD_C = (0.0, 48.0)
PAD_RABBET_R = 28.0

PARTS = ("tray-left", "tray-right", "centre-infill", "shell-central",
         "north-shelf", "plate-left", "plate-right", "plunger-sw1",
         "light-pipe-dled", "latch-slider", "trackpad-cover")

# ---------------------------------------------------------------
# Mesh loading (binary STL via build123d export, cached)
# ---------------------------------------------------------------
def stl_tris(path):
    with open(path, "rb") as f:
        data = f.read()
    n = struct.unpack("<I", data[80:84])[0]
    dt = np.dtype([("n", "<f4", (3,)), ("v", "<f4", (3, 3)),
                   ("a", "<u2")])
    arr = np.frombuffer(data[84:84 + 50 * n], dtype=dt)
    return arr["v"].astype(np.float64)


def part_mesh(name):
    brep = os.path.join(ASM, name + ".brep")
    stl = os.path.join(MESH, name + ".stl")
    if (not os.path.exists(stl)
            or os.path.getmtime(stl) < os.path.getmtime(brep)):
        s = bd.import_brep(brep)
        try:
            bd.export_stl(s, stl, tolerance=0.01,
                          angular_tolerance=0.05)
        except TypeError:
            bd.export_stl(s, stl)
    return stl_tris(stl)


def pin_mesh():
    stl = os.path.join(MESH, "pins.stl")
    tag = os.path.join(MESH, "pins.tag")
    if not os.path.exists(stl):
        def xcyl(r, x0, x1):
            return bd.Solid.make_cylinder(
                r, x1 - x0, bd.Plane(origin=(x0, AX_Y, AX_Z),
                                     x_dir=(0, 1, 0),
                                     z_dir=(1, 0, 0)))
        pins = None
        for sgn in (+1, -1):
            shaft = xcyl(1.0, 0.5, 10.80) if sgn > 0 \
                else xcyl(1.0, -10.80, -0.5)
            head = xcyl(1.7, 0.1, 0.5) if sgn > 0 \
                else xcyl(1.7, -0.5, -0.1)
            p = shaft.fuse(head)
            pins = p if pins is None else pins.fuse(p)
        try:
            bd.export_stl(pins, stl, tolerance=0.01,
                          angular_tolerance=0.05)
        except TypeError:
            bd.export_stl(pins, stl)
        open(tag, "w").write("pins v1")
    return stl_tris(stl)


# ---------------------------------------------------------------
# Height map rasterisation (0.25 mm)
# ---------------------------------------------------------------
CELL = 0.25
GX0, GX1 = -156.0, 156.0
GY0, GY1 = -66.0, 83.0
NX = int(round((GX1 - GX0) / CELL))
NY = int(round((GY1 - GY0) / CELL))


def rasterise(tris_list):
    """H[j, i] = top Z at cell centre (x = GX0+(i+.5)*CELL,
    y = GY0+(j+.5)*CELL); OCC[j, i] per-part occupancy is
    returned separately by rasterise_occ."""
    H = np.full((NY, NX), -1e9)
    for tris in tris_list:
        for t in tris:
            (ax, ay, az), (bx, by, bz), (cx, cy, cz) = t
            area2 = (bx - ax) * (cy - ay) - (cx - ax) * (by - ay)
            if abs(area2) < 1e-10:
                continue  # vertical wall: no cell-centre coverage
            i0 = max(int((min(ax, bx, cx) - GX0) / CELL), 0)
            i1 = min(int((max(ax, bx, cx) - GX0) / CELL), NX - 1)
            j0 = max(int((min(ay, by, cy) - GY0) / CELL), 0)
            j1 = min(int((max(ay, by, cy) - GY0) / CELL), NY - 1)
            if i1 < i0 or j1 < j0:
                continue
            xs = GX0 + (np.arange(i0, i1 + 1) + 0.5) * CELL
            ys = GY0 + (np.arange(j0, j1 + 1) + 0.5) * CELL
            xx, yy = np.meshgrid(xs, ys)
            w0 = ((bx - ax) * (yy - ay) - (by - ay) * (xx - ax)) / area2
            w1 = ((xx - ax) * (cy - ay) - (cx - ax) * (yy - ay)) / area2
            w2 = 1.0 - w0 - w1
            inside = (w0 >= -1e-9) & (w1 >= -1e-9) & (w2 >= -1e-9)
            if not inside.any():
                continue
            # barycentric weights: w1 = weight of B, w0 = weight
            # of C, w2 = weight of A (see derivations above).
            zz = w2 * az + w1 * bz + w0 * cz
            sub = H[j0:j1 + 1, i0:i1 + 1]
            upd = inside & (zz > sub)
            sub[upd] = zz[upd]
    return H


def cell_xy():
    xs = GX0 + (np.arange(NX) + 0.5) * CELL
    ys = GY0 + (np.arange(NY) + 0.5) * CELL
    return np.meshgrid(xs, ys)


def report_components(mask, dep, label):
    """Connected components of mask; print those with
    area > 0.25 mm2; return list of (area, bbox, maxdep)."""
    lab, n = ndimage.label(mask)
    out = []
    if n:
        areas = ndimage.sum(mask, lab, range(1, n + 1)) * CELL * CELL
        for k in range(1, n + 1):
            if areas[k - 1] <= 0.25:
                continue
            ys, xs = np.where(lab == k)
            out.append((areas[k - 1],
                        (GX0 + xs.min() * CELL, GX0 + (xs.max() + 1) * CELL,
                         GY0 + ys.min() * CELL, GY0 + (ys.max() + 1) * CELL),
                        float(dep[lab == k].max())))
    out.sort(reverse=True)
    for a, bb, md in out:
        print(f"    [{label}] depression {a:8.2f} mm2  "
              f"X {bb[0]:7.2f}..{bb[1]:7.2f}  Y {bb[2]:7.2f}..{bb[3]:7.2f}"
              f"  max depth {md:6.2f}")
    return out


# ---------------------------------------------------------------
# Ray casting (Moller-Trumbore, X-column buckets)
# ---------------------------------------------------------------
class RayCaster:
    def __init__(self, tris_list):
        self.tris = np.concatenate(tris_list, axis=0)
        self.bmin = self.tris.min(axis=1)
        self.bmax = self.tris.max(axis=1)
        self.buckets = {}
        for idx in range(len(self.tris)):
            x0 = int(self.bmin[idx, 0] // 2.0)
            x1 = int(self.bmax[idx, 0] // 2.0)
            for bx in range(x0, x1 + 1):
                self.buckets.setdefault(bx, []).append(idx)
        for bx in self.buckets:
            self.buckets[bx] = np.array(self.buckets[bx])

    def cast(self, origins, dirs):
        """First-hit distance per ray (inf if none)."""
        res = np.full(len(origins), np.inf)
        for r in range(len(origins)):
            o = origins[r]; d = dirs[r]
            cand = set()
            # rays here never travel in X: bucket by origin X
            xa = int((o[0] - 0.01) // 2.0); xb = int((o[0] + 0.01) // 2.0)
            for bx in range(xa, xb + 1):
                if bx in self.buckets:
                    cand.update(self.buckets[bx].tolist())
            if not cand:
                continue
            ci = np.array(sorted(cand))
            t0 = self.tris[ci, 0]; t1 = self.tris[ci, 1]; t2 = self.tris[ci, 2]
            e1 = t1 - t0; e2 = t2 - t0
            p = np.cross(d, e2)
            det = np.einsum("ij,ij->i", e1, p)
            ok = np.abs(det) > 1e-12
            if not ok.any():
                continue
            inv = np.zeros_like(det); inv[ok] = 1.0 / det[ok]
            tv = o - t0
            u = np.einsum("ij,ij->i", tv, p) * inv
            q = np.cross(tv, e1)
            v = np.einsum("j,ij->i", d, q) * inv
            t = np.einsum("ij,ij->i", e2, q) * inv
            hit = ok & (u >= -1e-9) & (v >= -1e-9) & (u + v <= 1 + 1e-9) \
                & (t > 1e-6)
            if hit.any():
                res[r] = t[hit].min()
        return res


# ---------------------------------------------------------------
# Designed hinge profile (2D, Y-Z plane) per span kind
# shapes: ("rect", y0, y1, z0, z1) / ("disc", cy, cz, r)
# ---------------------------------------------------------------
def profile_shapes(kind):
    """Designed 2D (Y-Z) profile per span kind. Shape kinds:
    rect / disc = material (first hit = near surface);
    backwall = the far side of a clearance-envelope VOID —
    the notch's back wall: the ray enters the void (no hit)
    and meets material again at the far cylinder surface.
    At centre / gap spans the notch is exactly the envelope
    void with the pin inside it (head r 1.7 / shaft r 1.0 as
    material); the first remodel gate run modelled the centre
    void's NEAR surface as the designed hit and flagged the
    back wall (probe_centre.py: actual back wall at the
    r 2.10 cylinder, Y -2.53 at Z 20 vs cylinder -2.55)."""
    wall = ("rect", WALL_IN_Y, WALL_OUT_Y, -2.65, 15.15)
    field = ("rect", WALL_OUT_Y, 45.0, FIELD_BOT, FIELD_TOP)
    lid = ("rect", -64.37, LID_EDGE_Y, 15.35, 22.00)
    wrap = ("disc", AX_Y, AX_Z, WRAP_R)
    if kind == "boss":
        post = ("rect", WALL_IN_Y, WALL_OUT_Y, 4.0, AX_Z)
        web = ("rect", WALL_OUT_Y, AX_Y + WRAP_R, FIELD_TOP, AX_Z)
        return [wall, field, lid, post, web, wrap]
    if kind == "knuckle":
        return [wall, field, lid, wrap]
    if kind in ("centre", "centre-gap"):
        # the lid's south face is void inside the envelope
        # band |dz| <= 1.7 + RUN_CLR: split the lid rect.
        rv = 1.7 + RUN_CLR
        lid_lo = ("rect", -64.37, LID_EDGE_Y, 15.35, AX_Z - rv)
        lid_hi = ("rect", -64.37, LID_EDGE_Y, AX_Z + rv, 22.00)
        back = ("backwall", AX_Y, AX_Z, rv)
        if kind == "centre-gap":
            return [wall, field, lid_lo, lid_hi, back]
        head = ("disc", AX_Y, AX_Z, 1.7)
        return [wall, field, lid_lo, lid_hi, head, back]
    if kind == "end":
        # hinge end strip (boss2 end + end clearance): no pin
        # reaches here (shaft tip 10.80, blind floor 10.85) and
        # no envelope cuts the lid — the lid edge is the
        # designed surface.
        return [wall, field, lid]
    # gap: pin shaft (material) inside its envelope void
    rv = 1.0 + RUN_CLR
    lid_lo = ("rect", -64.37, LID_EDGE_Y, 15.35, AX_Z - rv)
    lid_hi = ("rect", -64.37, LID_EDGE_Y, AX_Z + rv, 22.00)
    shaft = ("disc", AX_Y, AX_Z, 1.0)
    back = ("backwall", AX_Y, AX_Z, rv)
    return [wall, field, lid_lo, lid_hi, shaft, back]


def span_kind(x):
    ax = abs(x)
    if ax < 0.1:
        return "centre-gap"   # between the two pin heads
    if ax <= 0.5:
        return "centre"
    for (a, b) in BOSS_SPANS:
        if a - 1e-9 <= ax <= b + 1e-9:
            return "boss"
    for (a, b) in KNUCKLE_SPANS:
        if a - 1e-9 <= ax <= b + 1e-9:
            return "knuckle"
    if ax > BOSS_SPANS[-1][1] and ax <= HINGE_END + 1e-9:
        return "end"
    if ax <= HINGE_END + 1e-9:
        return "gap"
    return None


def designed_southmost(kind, z):
    """Max Y of the designed profile at height z (elev-0 rays)."""
    best = -1e18
    for sh in profile_shapes(kind):
        if sh[0] == "rect":
            _, y0, y1, z0, z1 = sh
            if z0 - 1e-9 <= z <= z1 + 1e-9:
                best = max(best, y1)
        elif sh[0] == "disc":
            _, cy, cz, r = sh
            dz = z - cz
            if abs(dz) <= r:
                best = max(best, cy + math.sqrt(r * r - dz * dz))
        else:  # backwall: far side of the envelope void
            _, cy, cz, r = sh
            dz = z - cz
            if abs(dz) <= r:
                best = max(best, cy - math.sqrt(r * r - dz * dz))
    return best


def _ray_rect(o, d, y0, y1, z0, z1):
    tmin, tmax = 0.0, np.inf
    for oc, dc, lo, hi in ((o[0], d[0], y0, y1), (o[1], d[1], z0, z1)):
        if abs(dc) < 1e-12:
            if oc < lo or oc > hi:
                return np.inf
        else:
            ta = (lo - oc) / dc; tb = (hi - oc) / dc
            if ta > tb:
                ta, tb = tb, ta
            tmin = max(tmin, ta); tmax = min(tmax, tb)
            if tmin > tmax:
                return np.inf
    return tmin


def _ray_disc(o, d, cy, cz, r, far=False):
    oy, oz = o[0] - cy, o[1] - cz
    b = oy * d[0] + oz * d[1]
    c = oy * oy + oz * oz - r * r
    disc = b * b - c
    if disc < 0:
        return np.inf
    t = -b + math.sqrt(disc) if far else -b - math.sqrt(disc)
    return t if t >= 0 else np.inf


def designed_first_hit(kind, o_yz, d_yz):
    best = np.inf
    for sh in profile_shapes(kind):
        if sh[0] == "rect":
            _, y0, y1, z0, z1 = sh
            best = min(best, _ray_rect(o_yz, d_yz, y0, y1, z0, z1))
        elif sh[0] == "disc":
            _, cy, cz, r = sh
            best = min(best, _ray_disc(o_yz, d_yz, cy, cz, r))
        else:  # backwall
            _, cy, cz, r = sh
            best = min(best, _ray_disc(o_yz, d_yz, cy, cz, r, far=True))
    return best


# ---------------------------------------------------------------
def main():
    tag = "run"
    if "--tag" in sys.argv:
        tag = sys.argv[sys.argv.index("--tag") + 1]
    print(f"== verify_surface [{tag}] ==")
    meshes = {n: part_mesh(n) for n in PARTS}
    pins = pin_mesh()
    all_tris = [meshes[n] for n in PARTS] + [pins]
    print(f"  triangles: {sum(len(t) for t in all_tris)}")

    # ---------- test 1: height map ----------
    H = rasterise(all_tris)
    H_shelf = rasterise([meshes["north-shelf"]])
    H_plates = rasterise([meshes["plate-left"], meshes["plate-right"]])
    XX, YY = cell_xy()
    fails = []

    def disc(cx, cy, r):
        return (XX - cx) ** 2 + (YY - cy) ** 2 <= r * r

    def rect(x0, x1, y0, y1):
        return (XX >= x0) & (XX <= x1) & (YY >= y0) & (YY <= y1)

    hinge_box = rect(-11.6, 11.6, -3.8, 2.8)                    # R1
    plate_occ = H_plates > -1e8
    plate_mask = ndimage.binary_dilation(plate_occ, iterations=3)  # R7
    # zone field wire: north edge WALL_OUT_Y, sides +/-ZW_X,
    # south = rabbet arc r28 about PAD_C
    yc = PAD_C[1] - np.sqrt(np.maximum(
        PAD_RABBET_R ** 2 - np.clip(XX, -PAD_RABBET_R, PAD_RABBET_R) ** 2, 0))
    zone = (np.abs(XX) <= ZW_X) & (YY >= WALL_OUT_Y) & (YY <= yc)
    zone &= ~hinge_box
    zone &= ~disc(-4.0, 13.0, 1.1)                              # R4
    zone &= ~plate_mask                                         # R7
    dep = FIELD_TOP - H
    fails += report_components(zone & (dep > 0.30), dep, "zone field")
    centre = rect(-41.5, 41.5, 20.0, 69.7)
    centre &= ~disc(PAD_C[0], PAD_C[1], PAD_RABBET_R + 0.1)     # R6
    centre &= ~disc(31.89, 64.40, 2.6) & ~disc(-31.89, 64.40, 2.6)  # R3
    centre &= ~disc(-15.5, 64.50, 2.6)                          # R5
    centre &= ~plate_mask
    fails += report_components(centre & (dep > 0.30), dep, "centre field")

    shelf_occ = H_shelf > -1e8
    shelf_m = shelf_occ & ~hinge_box
    shelf_m &= ~rect(-2.3, 26.3, -63.35, -56.75)                # R2
    shelf_m &= ~rect(5.8, 18.2, -63.80, -61.80)                 # R9
    dep_s = SHELF_TOP - H
    fails += report_components(shelf_m & (dep_s > 0.30), dep_s, "shelf top")

    n_height_fail = len(fails)
    print(f"  height test: {'FAIL' if n_height_fail else 'PASS'} "
          f"({n_height_fail} unregistered depressions)")

    # ---------- test 2: hinge sight lines ----------
    rc = RayCaster(all_tris)
    xs = np.arange(-11.2 + 0.125, 11.2, 0.25)
    zs = np.array([z for z in np.arange(11.0, 21.76, 0.25)
                   if not (15.10 < z < 15.40)])                # R8
    sight_fail = []
    for elev_deg in (0.0, 30.0):
        el = math.radians(elev_deg)
        d3 = np.array([0.0, -math.cos(el), -math.sin(el)])
        rec = np.zeros((len(zs), len(xs)))
        for i, z in enumerate(zs):
            for j, x in enumerate(xs):
                kind = span_kind(x)
                if kind is None:
                    rec[i, j] = -1
                    continue
                if elev_deg == 0.0:
                    o3 = np.array([x, 60.0, z])
                    t = rc.cast(o3[None, :], d3[None, :])[0]
                    y_hit = 60.0 - t if np.isfinite(t) else -1e18
                    rec[i, j] = designed_southmost(kind, z) - y_hit
                else:
                    L = 40.0
                    o3 = np.array([x, (AX_Y + WRAP_R) + L * math.cos(el),
                                   z + L * math.sin(el)])
                    t = rc.cast(o3[None, :], d3[None, :])[0]
                    t_des = designed_first_hit(
                        kind, (o3[1], o3[2]), (d3[1], d3[2]))
                    rec[i, j] = (t - t_des) * math.cos(el) \
                        if np.isfinite(t) else -9
        bad = (rec > 0.30)
        lab, n = ndimage.label(bad)
        for k in range(1, n + 1):
            area = float((lab == k).sum()) * CELL * CELL
            if area <= 0.25:
                continue
            ys_, xs_ = np.where(lab == k)
            sight_fail.append((elev_deg, area,
                               xs[xs_.min()], xs[xs_.max()],
                               zs[ys_.min()], zs[ys_.max()],
                               float(rec[lab == k].max())))
        for (e, a, x0, x1, z0, z1, md) in sight_fail:
            if e == elev_deg:
                print(f"    [sight {e:4.0f}deg] recess {a:8.2f} mm2  "
                      f"X {x0:7.2f}..{x1:7.2f}  Z {z0:6.2f}..{z1:6.2f}"
                      f"  max recess {md:6.2f}")
    print(f"  sight test: {'FAIL' if sight_fail else 'PASS'} "
          f"({len(sight_fail)} unregistered recess patches)")
    ok = (n_height_fail == 0 and not sight_fail)
    print(f"== verify_surface [{tag}]: {'PASS' if ok else 'FAIL'} ==")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
