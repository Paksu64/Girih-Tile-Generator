#!/usr/bin/env python3
"""Check that the strapwork closes exactly (Section 5, version 2.1).

For generated designs, every strapwork segment must end where a partner
segment of the same tile ends, and no segment may leave its tile.

    python reproducibility/strapwork_check.py
"""
import math

from shapely.geometry import Point as SPoint
from shapely.geometry import Polygon

from common import generate
from library.export import _strap_segments
from library.tiles import C_BOW, C_DEC, C_HALF, C_PENT, C_S36


def main():
    print("Strapwork lengths (units of L):")
    for name, v, expr in [("C_DEC", C_DEC, "cos 18°"), ("C_S36", C_S36, "sin 36°"),
                          ("C_PENT", C_PENT, "1/(4 sin 36°)"), ("C_BOW", C_BOW, "sin 36°/φ"),
                          ("C_HALF", C_HALF, "(sin 36°)/2")]:
        print(f"  {name:7s} = {expr:14s} = {v:.4f}")
    # 1) Single tiles with exact coordinates: with the closed-form lengths, the
    #    end of every segment coincides with the end of its partner segment.
    from library.tiles import DLENS, TILE_ANGLES
    from common import TILE_NAMES, trace
    print("\nSingle tiles (exact coordinates):")
    for t, name in enumerate(TILE_NAMES):
        V = trace(t, 1, 0)       # offset 1: vertex k has the corner TILE_ANGLES[t][k]
        n = len(V)
        ends = []
        for k in range(n):       # edge k runs from corner k to corner k+1 (DLENS order)
            (x1, y1), (x2, y2) = V[k], V[(k + 1) % n]
            mx, my = (x1 + x2) / 2, (y1 + y2) / 2
            base = math.atan2(y2 - y1, x2 - x1)
            for ang, d in zip((54, 126), DLENS[t][k]):
                r = base + math.radians(ang)
                ends.append((mx + d * math.cos(r), my + d * math.sin(r)))
        worst = max(min(math.dist(e, f) for b, f in enumerate(ends) if b != a)
                    for a, e in enumerate(ends))
        print(f"  {name:18s} largest gap between partner ends = {worst:.1e} L")

    # 2) Generated designs.
    gap = out = 0.0
    nseg = 0
    for sym in ("none", "c5", "c10"):
        for seed in (1, 2, 3):
            g, _ = generate(3, seed, 400, symmetry=sym)
            L = g.sideLength
            segs = _strap_segments(g)
            k = 0
            for t in g.tiles:
                n = len(t.pointIndexes)
                ts = segs[k:k + 2 * n]
                k += 2 * n
                poly = Polygon([g.points[i].coords for i in t.pointIndexes]).buffer(1e-9 * L)
                ends = [s[1] for s in ts]
                for a, e in enumerate(ends):
                    gap = max(gap, min(math.dist(e, f) for b, f in enumerate(ends) if b != a) / L)
                    if not poly.contains(SPoint(e)):
                        out = max(out, poly.exterior.distance(SPoint(e)) / L)
            nseg += len(segs)
    print(f"\n{nseg} segments in 9 designs: largest gap between partner ends = {gap:.1e} L, "
          f"largest protrusion outside a tile = {out:.1e} L")


if __name__ == "__main__":
    main()
