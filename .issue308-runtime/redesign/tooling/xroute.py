#!/usr/bin/env python3
"""Routing support for the tooling pass:
- region_floor_fn: FIELD 0.05 / FAN 0.15 / outside 0.20 (numpy, per-cell)
- XRouter: router.Router + per-layer corridor masks that survive refresh()
- corridor_mask: rasterise reserved polylines + halo into a blocked mask
- simplify: collinear-merge an A* cell path into segments
"""
import numpy as np
import pcbnew as p
from gridworld import World, LAYERS, seg_point_dist
import router as _router
from router import Router, disc_cells

MM = 1e6
FIELD = (69.3, 119.05, 80.9, 128.9)
FANPOLY = [(113.719, 82.158), (115.419, 90.894), (108.351, 92.268), (106.652, 83.532)]

def _in_poly_grid(X, Y, poly):
    inside = np.zeros(X.shape, dtype=bool)
    n = len(poly)
    for k in range(n):
        x1, y1 = poly[k]
        x2, y2 = poly[(k + 1) % n]
        with np.errstate(divide='ignore', invalid='ignore'):
            xi = x1 + (Y - y1) * (x2 - x1) / (y2 - y1)
        cond = ((y1 > Y) != (y2 > Y)) & (X < xi)
        inside ^= cond
    return inside

def region_floor_fn(X, Y):
    fl = np.full(X.shape, 0.20)
    fl[_in_poly_grid(X, Y, FANPOLY)] = 0.15
    fl[(X >= FIELD[0]) & (X <= FIELD[2]) & (Y >= FIELD[1]) & (Y <= FIELD[3])] = 0.05
    return fl

def flat_floor(v):
    return lambda X, Y: np.full(X.shape, v)

class XRouter(Router):
    """Router with per-layer blocked masks (corridor reservation).
    layer_blocked: dict layer_index -> (ny, nx) bool array."""
    def __init__(self, *a, layer_blocked=None, **kw):
        self._lb = layer_blocked or {}
        super().__init__(*a, **kw)
        self._apply_lb()
    def _apply_lb(self):
        for li, m in self._lb.items():
            self.passable[li] &= ~m
    def refresh(self):
        super().refresh()
        self._apply_lb()

def corridor_mask(world, segments, halo):
    """(ny, nx) bool: cells within halo of any (x1, y1, x2, y2) segment."""
    GX, GY = np.meshgrid(world.xs, world.ys)
    d = np.full(GX.shape, 1e9)
    for (x1, y1, x2, y2) in segments:
        d = np.minimum(d, seg_point_dist(GX, GY, x1, y1, x2, y2))
    return d < halo

def simplify(pts):
    """pts: [(x, y), ...] -> collinear-merged [(x, y), ...]"""
    if len(pts) <= 2:
        return list(pts)
    out = [pts[0]]
    for i in range(1, len(pts) - 1):
        ax, ay = out[-1]
        bx, by = pts[i]
        cx, cy = pts[i + 1]
        cross = (bx - ax) * (cy - by) - (by - ay) * (cx - bx)
        if abs(cross) > 1e-9:
            out.append(pts[i])
    out.append(pts[-1])
    return out

def path_segments(world, path):
    """A* path -> (segments, vias) with layer NAMES:
    segments (layer_name, x1, y1, x2, y2), vias (x, y)."""
    from router import path_to_geometry
    LAYN = {0: 'F', 4: 'In1', 6: 'In2', 2: 'B'}
    segs, vias = path_to_geometry(world, path)
    return [(LAYN[L], x1, y1, x2, y2) for (L, x1, y1, x2, y2) in segs], vias
