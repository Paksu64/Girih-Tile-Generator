#!/usr/bin/env python3
"""Proposition 2, step by step: how the 269 vertex configurations are found.

Run from the repository root:   python reproducibility/prop2.py

Each step prints one number, so the reasoning can be followed from the
simplest count to the final answer:

    step 1   ways to fill 360 degrees with corner SIZES only      -> 2374
    step 2   ... with real tile shapes, rejecting overlaps        -> 1959
    step 3   ... counting turned copies as one                    -> 478
    step 4   ... counting mirror images as one                    -> 269
"""
import math

from shapely.geometry import Polygon

from common import trace
from library.tiles import TILE_ANGLES

TILE_NAMES = ["decagon", "hexagon", "bowtie", "rhombus", "pentagon"]


# ---------------------------------------------------------------------------
# Step 0.  The distinct corners of the five tiles.
#
# A corner is (tile, offset): which tile, and which of its corners sits at the
# vertex. Turning a tile onto itself shows that some corners are the same, so
# we keep one representative of each kind (10 in total, see the paper).
# ---------------------------------------------------------------------------
def shape_key(vertices):
    """A fingerprint of a polygon that ignores the order of its vertices."""
    return tuple(sorted((round(x, 6) + 0.0, round(y, 6) + 0.0) for x, y in vertices))


def corners_at(sector):
    """The geometrically different tile corners whose first edge points along
    36 degrees * sector. Returns (tile, offset, size, polygon) for each."""
    seen = {}
    for tile, angles in enumerate(TILE_ANGLES):
        n = len(angles)
        for offset in range(n):
            poly = trace(tile, offset, sector)          # the tile, drawn from this corner
            size = angles[(offset - 1) % n]             # how many sectors the corner covers
            seen.setdefault(shape_key(poly), (tile, offset, size, poly))
    return list(seen.values())


CORNERS = {s: corners_at(s) for s in range(10)}


# ---------------------------------------------------------------------------
# Step 1.  Sizes only: in how many ways can 10 sectors be filled?
# ---------------------------------------------------------------------------
SIZES = [c[2] for c in CORNERS[0]]         # the 10 corner sizes


def count_sizes(remaining):
    if remaining == 0:
        return 1                            # nothing left to fill: one way
    return sum(count_sizes(remaining - s) for s in SIZES if s <= remaining)


# ---------------------------------------------------------------------------
# Step 2.  Real shapes: the same search, but reject a corner whose tile would
# overlap a tile that is already placed.
# ---------------------------------------------------------------------------
def find_stars():
    stars = []

    def search(sector, placed):
        if sector == 10:                    # all ten sectors are covered
            stars.append(list(placed))
            return
        for tile, offset, size, poly in CORNERS[sector]:
            if sector + size > 10:          # does not fit in the space left
                continue
            overlaps = any(Polygon(poly).intersection(Polygon(other[3])).area > 1e-9
                           for other in placed)    # touching edges have area 0: allowed
            if overlaps:
                continue
            placed.append((tile, offset, size, poly))
            search(sector + size, placed)
            placed.pop()

    search(0, [])
    return stars


# ---------------------------------------------------------------------------
# Steps 3 and 4.  Remove copies: a star that is only turned (or mirrored) is
# not a new configuration. We turn it by every multiple of 36 degrees (and
# mirror it), and keep the smallest result as its canonical form.
# ---------------------------------------------------------------------------
def turned(poly, k):
    c, s = math.cos(math.radians(36 * k)), math.sin(math.radians(36 * k))
    return [(x * c - y * s, x * s + y * c) for x, y in poly]


def canonical(star, mirror):
    forms = []
    for k in range(10):
        forms.append(tuple(sorted(shape_key(turned(c[3], k)) for c in star)))
        if mirror:
            forms.append(tuple(sorted(shape_key(turned([(x, -y) for x, y in c[3]], k))
                                      for c in star)))
    return min(forms)


def main():
    print("The 10 distinct corners (tile, offset, size) at sector 0:")
    for tile, offset, size, _ in CORNERS[0]:
        print(f"  {TILE_NAMES[tile]:9s} corner {offset}  covers {size} sectors")

    print(f"\nStep 1  sizes only                       : {count_sizes(10)}")

    stars = find_stars()
    print(f"Step 2  real shapes, no overlaps         : {len(stars)}")

    turns = {canonical(s, mirror=False) for s in stars}
    print(f"Step 3  turned copies counted once       : {len(turns)}")

    both = {canonical(s, mirror=True) for s in stars}
    print(f"Step 4  mirror images counted once too   : {len(both)}")


if __name__ == "__main__":
    main()
