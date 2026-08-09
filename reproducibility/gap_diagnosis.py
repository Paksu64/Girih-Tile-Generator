#!/usr/bin/env python3
"""Why does the generator leave gaps? (Section 7 of the paper, version 2.1)

For every vertex that is still open when a run ends (more than 2L inside the
canvas), this script asks two questions:

 1. Can ANY single tile still be placed there under the generator's own tests?
    (deterministic: every tile corner that fits the first free run is tried)
 2. Can a tile be placed there under an EXACT test (no overlap, no T-junction,
    compatible sector masks)?

It also reports how close (in units of L) a valid new vertex comes to an
existing one, which is where the vertex-separation test (Eq. 7) goes wrong.

    python reproducibility/gap_diagnosis.py
"""
import argparse
import math
from collections import Counter

from shapely.geometry import Point as SPoint
from shapely.geometry import Polygon
from shapely.strtree import STRtree

from common import generate, interior_points, trace
from library.masks import masksCompatible
from library.tiles import TILE_ANGLES


def first_free_run(mask):
    for s in range(10):
        if mask[s] == 0 and mask[(s - 1) % 10] == 1:
            g = 0
            while g < 10 and mask[(s + g) % 10] == 0:
                g += 1
            return s, g
    return None


def candidates(sector, run):
    seen = {}
    for t, angles in enumerate(TILE_ANGLES):
        n = len(angles)
        for o in range(n):
            a = angles[(o - 1) % n]
            if a <= run and run - a != 1:
                v = trace(t, o, sector)
                seen.setdefault(tuple(sorted((round(x, 6), round(y, 6)) for x, y in v)), (t, o, a))
    return list(seen.values())


def placeable_by_generator(g, idx):
    """Try every candidate with the generator itself, then undo."""
    x, y = g.points[idx].coords
    s, run = first_free_run(g.points[idx].mask)
    for t, o, a in candidates(s, run):
        n_tiles, n_pts = len(g.tiles), len(g.points)
        if g.addTile(t, o, g.sideLength, x, y, s * 36) >= 0:
            for tile in g.tiles[n_tiles:]:
                for pid, m in tile.masks.items():
                    for k in range(10):
                        if m[k]:
                            g.points[pid].mask[k] = 0
            del g.tiles[n_tiles:]
            del g.points[n_pts:]
            g.pointDistances = [(i, d) for i, d in g.pointDistances if i < n_pts]
            return True
    return False


def exact_ok(g, t, o, x, y, s, polys, tree):
    L = g.sideLength
    V = trace(t, o, s, L, (x, y))
    Q = Polygon(V)
    for j in tree.query(Q.buffer(1e-3 * L)):
        if Q.intersection(polys[j]).area > 1e-6 * L * L:
            return False, None
    n, al, new = len(V), 36 * s, []
    for i, v in enumerate(V):
        corner = TILE_ANGLES[t][(i + o - 1) % n]
        m = [0] * 10
        for k in range(corner):
            m[(round(al / 36) + k) % 10] = 1
        match = [p for p in g.points if abs(p.coords[0] - v[0]) < 0.1 * L and abs(p.coords[1] - v[1]) < 0.1 * L]
        if match:
            if not masksCompatible(match[0].mask, m):
                return False, None
        else:
            new.append(v)
            for j in tree.query(SPoint(v).buffer(1e-3 * L)):
                if polys[j].exterior.distance(SPoint(v)) < 1e-3 * L:
                    return False, None
        al += 180 - TILE_ANGLES[t][(i + o) % n] * 36
    for p in g.points:
        if Q.exterior.distance(SPoint(p.coords)) < 1e-3 * L and not any(math.dist(p.coords, v) < 0.1 * L for v in V):
            return False, None
    closest = min((math.dist(v, p.coords) / L for v in new for p in g.points), default=None)
    return True, closest


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--seeds", type=int, default=3)
    a = ap.parse_args()
    seeds = range(1, a.seeds + 1)
    dist = Counter()
    print(f"Open interior vertices at the end of a run (L = 25 mm, seeds 1-{a.seeds})")
    for canvas, strat, sym in [(400, 3, "none"), (400, 2, "none"), (400, 3, "c10"), (700, 3, "none")]:
        total = by_gen = by_exact = 0
        for seed in seeds:
            g, _ = generate(strat, seed, canvas, symmetry=sym)
            polys = [Polygon([g.points[i].coords for i in t.pointIndexes]) for t in g.tiles]
            tree = STRtree(polys)
            inner = {id(p) for p in interior_points(g)}
            open_idx = [i for i, p in enumerate(g.points) if id(p) in inner and 0 < sum(p.mask) < 10]
            for idx in open_idx:
                total += 1
                by_gen += placeable_by_generator(g, idx)
                x, y = g.points[idx].coords
                s, run = first_free_run(g.points[idx].mask)
                ok_any = False
                for t, o, _ in candidates(s, run):
                    ok, d = exact_ok(g, t, o, x, y, s, polys, tree)
                    if ok:
                        ok_any = True
                        if d is not None:
                            dist[round(d, 3)] += 1
                by_exact += ok_any
        print(f"  {canvas} mm Gen-{strat} {sym:4s}: {total:4d} open; a tile passes the generator's "
              f"tests at {by_gen} ({100*by_gen/max(total,1):.0f}%); an exactly valid tile exists at "
              f"{by_exact} ({100*by_exact/max(total,1):.0f}%)")
    print("\nClosest distance from a valid new vertex to an existing vertex (units of L):")
    for d, n in sorted(dist.items())[:8]:
        print(f"  {d:.3f}  x{n}")
    print("  Eq. (7) rejects every value below 0.9.")


if __name__ == "__main__":
    main()
