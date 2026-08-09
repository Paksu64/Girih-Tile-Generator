#!/usr/bin/env python3
"""Enumerate every vertex configuration of a girih tiling and check which ones
the generator produces (Section 3.3 and Table 7 of the paper, version 2.1).

A vertex configuration ("vertex star") is a set of girih tiles that meet edge
to edge at one vertex, fill the full 360 degrees around it, and do not overlap.
The sector-mask model makes the enumeration a short depth-first search: start
at sector 0, choose a tile corner that begins there, move to the next free
sector, and repeat until all ten sectors are covered.

    python reproducibility/vertex_configurations.py
    python reproducibility/vertex_configurations.py --runs 5      # faster
"""
import argparse
import math
from collections import Counter

from shapely.geometry import Polygon

from common import generate, trace
from library.tiles import TILE_ANGLES

LETTER = "DHBRP"   # decagon, elongated Hexagon, Bowtie, Rhombus, Pentagon


def shape_key(vertices):
    return tuple(sorted((round(x, 6) + 0.0, round(y, 6) + 0.0) for x, y in vertices))


def corner_placements(sector):
    """All geometrically distinct tile corners placed at the origin whose first
    edge points along 36 degrees * sector."""
    seen = {}
    for t, angles in enumerate(TILE_ANGLES):
        n = len(angles)
        for o in range(n):
            v = trace(t, o, sector)
            seen.setdefault(shape_key(v), (t, o, angles[(o - 1) % n], v))
    return list(seen.values())


def enumerate_stars():
    placements = {s: corner_placements(s) for s in range(10)}
    stars = []

    def dfs(sector, chosen):
        if sector == 10:
            stars.append(list(chosen))
            return
        for t, o, a, v in placements[sector]:
            if sector + a > 10:
                continue
            poly = Polygon(v)
            if any(poly.intersection(Polygon(w)).area > 1e-9 for *_, w in chosen):
                continue
            chosen.append((t, o, a, v))
            dfs(sector + a, chosen)
            chosen.pop()

    dfs(0, [])
    return stars


def _rot(v, k):
    c, s = math.cos(math.radians(36 * k)), math.sin(math.radians(36 * k))
    return [(x * c - y * s, x * s + y * c) for x, y in v]


def canonical(polys, mirror=True):
    """Canonical form of a vertex star up to rotation (and reflection)."""
    forms = []
    for k in range(10):
        forms.append(tuple(sorted(shape_key(_rot(v, k)) for v in polys)))
        if mirror:
            forms.append(tuple(sorted(shape_key(_rot([(x, -y) for x, y in v], k)) for v in polys)))
    return min(forms)


def necklace(seq):
    return min(tuple(seq[i:] + seq[:i]) for i in range(len(seq)))


def stars_in_design(g):
    """Canonical form of every closed vertex in a generated design."""
    incident = {}
    for t in g.tiles:
        for i in t.pointIndexes:
            incident.setdefault(i, []).append(t)
    out = Counter()
    for i, p in enumerate(g.points):
        if sum(p.mask) != 10:
            continue
        polys = []
        for t in incident[i]:
            n = len(t.pointIndexes)
            k = t.pointIndexes.index(i)
            a, b = g.points[i].coords, g.points[t.pointIndexes[(k + 1) % n]].coords
            sector = round(math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])) / 36) % 10
            polys.append(trace(t.tileType, (k + t.offset) % n, sector))
        out[canonical(polys)] += 1
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--runs", type=int, default=20, help="seeds per strategy for the usage count")
    ap.add_argument("--canvas", type=int, default=700, help="canvas size in mm")
    a = ap.parse_args()

    stars = enumerate_stars()
    by_rot = {canonical([v for *_, v in s], mirror=False) for s in stars}
    classes = {}
    for s in stars:
        classes.setdefault(canonical([v for *_, v in s]), s)
    angle_types = Counter(necklace([c[2] for c in s]) for s in classes.values())

    print("Vertex configurations of girih tilings")
    print(f"  anchored stars found by the search : {len(stars)}")
    print(f"  distinct up to rotation            : {len(by_rot)}")
    print(f"  distinct up to rotation+reflection : {len(classes)}")
    print("  by corner angles (cyclic order):")
    for c, n in sorted(angle_types.items(), key=lambda x: (len(x[0]), x[0])):
        print(f"    {'-'.join(str(36 * x) for x in c):22s} {n:4d}")

    print(f"\nVertex types produced by the generator ({a.runs} seeds each, "
          f"{a.canvas} x {a.canvas} mm, L = 25 mm)")
    union = Counter()
    for label, strat, sym in [("Gen-2", 2, "none"), ("Gen-3", 3, "none"),
                              ("Gen-3 C5", 3, "c5"), ("Gen-3 C10", 3, "c10")]:
        c = Counter()
        for seed in range(1, a.runs + 1):
            g, _ = generate(strat, seed, a.canvas, symmetry=sym)
            c += stars_in_design(g)
        union += c
        print(f"  {label:10s} {len(c):4d} types over {sum(c.values()):6d} closed vertices")
    unknown = [k for k in union if k not in classes]
    print(f"  all strategies: {len(union)} of {len(classes)} types "
          f"({100 * len(union) / len(classes):.0f}%); not in the catalogue: {len(unknown)}")
    top = sum(n for _, n in union.most_common(5)) / sum(union.values())
    print(f"  the five most common types cover {100 * top:.0f}% of closed vertices")

    print("\nTable 7 - coverage by corner angles")
    print(f"  {'corner angles':22s} {'possible':>8s} {'produced':>8s} {'share of vertices':>18s}")
    total = sum(union.values())
    angle_of = {k: necklace([c[2] for c in s]) for k, s in classes.items()}
    for c in sorted(angle_types, key=lambda x: (len(x), x)):
        produced = sum(1 for k in union if angle_of.get(k) == c)
        share = sum(n for k, n in union.items() if angle_of.get(k) == c) / total
        print(f"  {'-'.join(str(36 * x) for x in c):22s} {angle_types[c]:8d} {produced:8d} {100 * share:17.1f}%")


if __name__ == "__main__":
    main()
