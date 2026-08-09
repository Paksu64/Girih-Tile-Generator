#!/usr/bin/env python3
"""Reproduce Tables 2 and 6 and the run-time measurements of the paper.

    python reproducibility/benchmark_strategies.py            # full run
    python reproducibility/benchmark_strategies.py --quick    # 2 seeds, smaller

Setup (as in the paper): 400 x 400 mm canvas, L = 25 mm, R = 10 retries,
seeds 1-5, iteration limit high enough never to be reached.
Closure rate = share of vertices more than 2L inside the canvas whose mask is
full. Standard deviations are sample standard deviations (n - 1).
Every run is also checked with an exact polygon-intersection test.
"""
import argparse
import itertools
import math

from common import (TILE_NAMES, closure_rate, generate, mean_sd,
                    overlapping_pairs, trace)
from library.tiles import TILE_ANGLES


def table2():
    print("Table 2 - smallest distance between two vertices of the same tile (units of L)")
    for t, name in enumerate(TILE_NAMES):
        v = trace(t, 0, 0)
        d = min(math.dist(a, b) for a, b in itertools.combinations(v, 2))
        print(f"  {name:18s} {d:.3f}")
    print()


def table6(seeds, canvas, overlap_test):
    rows = [("Gen-1 (sequential)", 1, "none"), ("Gen-2 (radial)", 2, "none"),
            ("Gen-3 (queue)", 3, "none"), ("Gen-3, C5", 3, "c5"), ("Gen-3, C10", 3, "c10")]
    print(f"Table 6 - strategy comparison ({canvas} x {canvas} mm, L = 25 mm, R = 10, "
          f"seeds {seeds[0]}-{seeds[-1]}, overlap test: {overlap_test})")
    print(f"  {'strategy':20s} {'tiles':>13s} {'vertices':>10s} {'time (s)':>13s} "
          f"{'closure':>15s} {'overlaps':>8s} {'bowties':>8s}")
    for label, strat, sym in rows:
        res = []
        for s in seeds:
            g, dt = generate(strat, s, canvas, symmetry=sym, overlap_test=overlap_test)
            res.append((len(g.tiles), len(g.points), dt, closure_rate(g), overlapping_pairs(g),
                        sum(t.tileType == 2 for t in g.tiles)))
        t, v, dt, cl = (mean_sd([r[k] for r in res]) for k in range(4))
        ov = sum(r[4] for r in res)
        bw = mean_sd([r[5] for r in res])[0]
        print(f"  {label:20s} {t[0]:6.1f} ± {t[1]:4.1f} {v[0]:5.0f} ± {v[1]:2.0f} "
              f"{dt[0]:6.2f} ± {dt[1]:4.2f} {100*cl[0]:6.1f} ± {100*cl[1]:4.1f}% {ov:8d} {bw:8.1f}")
    print()


def scaling(seeds, sizes):
    print(f"Run time vs canvas size (Gen-3, seeds {seeds[0]}-{seeds[-1]})")
    for size in sizes:
        res = [generate(3, s, size) for s in seeds]
        v = mean_sd([len(g.points) for g, _ in res])[0]
        t = mean_sd([dt for _, dt in res])[0]
        c = mean_sd([closure_rate(g) for g, _ in res])[0]
        print(f"  {size:4d} mm: {v:6.0f} vertices  {t:7.3f} s  closure {100*c:5.1f}%")
    print("  (absolute times depend on the machine)\n")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--quick", action="store_true", help="2 seeds and smaller canvases")
    ap.add_argument("--overlap", choices=["separation", "exact"], default="separation",
                    help="overlap test used by the generator (paper: separation)")
    a = ap.parse_args()
    seeds = [1, 2] if a.quick else [1, 2, 3, 4, 5]
    table2()
    table6(seeds, 300 if a.quick else 400, a.overlap)
    scaling([1, 2] if a.quick else [1, 2, 3], (200, 400) if a.quick else (200, 400, 700))


if __name__ == "__main__":
    main()
