"""Shared helpers for the reproducibility scripts.

The scripts import the generator from ../v2/library, so run them from any
directory, e.g.  python reproducibility/benchmark_strategies.py
"""
import math
import os
import random
import sys
import time

# Windows consoles and pipes may use a legacy code page that can't print "φ".
for _stream in (sys.stdout, sys.stderr):
    if hasattr(_stream, "reconfigure"):
        _stream.reconfigure(encoding="utf-8", errors="replace")

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "v2"))

from library.generator import GirihGenerator  # noqa: E402
from library.tiles import TILE_ANGLES  # noqa: E402
from library.units import mm_to_px  # noqa: E402

TILE_NAMES = ["decagon", "elongated hexagon", "bowtie", "rhombus", "pentagon"]


def generate(strategy, seed, canvas_mm=400, side_mm=25, retries=10,
             symmetry="none", overlap_test="separation"):
    """Run one generation until it stops by itself. Returns (generator, seconds)."""
    random.seed(seed)
    g = GirihGenerator(
        width=mm_to_px(canvas_mm), height=mm_to_px(canvas_mm),
        sideLength=mm_to_px(side_mm), iterations=10**9, retries=retries,
        symmetry_mode=symmetry, overlap_test=overlap_test,
    )
    t0 = time.perf_counter()
    getattr(g, f"runGen{strategy}")()
    return g, time.perf_counter() - t0


def interior_points(g, margin_sides=2.0):
    """Vertices lying more than `margin_sides` side lengths inside the canvas."""
    m = margin_sides * g.sideLength
    return [p for p in g.points
            if abs(p.coords[0]) <= g.width / 2 - m and abs(p.coords[1]) <= g.height / 2 - m]


def closure_rate(g):
    pts = interior_points(g)
    return sum(sum(p.mask) == 10 for p in pts) / len(pts)


def overlapping_pairs(g):
    """Exact check: number of tile pairs whose interiors overlap."""
    from shapely.geometry import Polygon
    from shapely.strtree import STRtree
    polys = [Polygon([g.points[i].coords for i in t.pointIndexes]) for t in g.tiles]
    tree = STRtree(polys)
    tol = 1e-6 * g.sideLength ** 2
    return sum(1 for i, p in enumerate(polys) for j in tree.query(p)
               if j > i and p.intersection(polys[j]).area > tol)


def trace(tile_type, offset, sector, side=1.0, origin=(0.0, 0.0)):
    """Vertices of a tile traced exactly as the generator does it: starting at
    `origin` along direction 36°*sector. The corner at the origin has angle
    TILE_ANGLES[tile_type][offset-1]."""
    a = TILE_ANGLES[tile_type]
    n = len(a)
    x, y = origin
    al = 36 * sector
    out = []
    for i in range(n):
        out.append((x, y))
        r = math.radians(al)
        x += math.cos(r) * side
        y += math.sin(r) * side
        al += 180 - a[(i + offset) % n] * 36
    return out


def mean_sd(values):
    """Mean and sample standard deviation (n - 1)."""
    n = len(values)
    m = sum(values) / n
    sd = math.sqrt(sum((v - m) ** 2 for v in values) / (n - 1)) if n > 1 else 0.0
    return m, sd
