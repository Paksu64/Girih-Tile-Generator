import math
from dataclasses import dataclass, field
from typing import List, Tuple, Dict

Vec2 = Tuple[float, float]

# (36° units)
TILE_ANGLES = [
    [4,4,4,4,4,4,4,4,4,4],      # decagon
    [2,4,4,2,4,4],              # elongated hex
    [2,2,6,2,2,6],              # bowtie
    [2,3,2,3],                  # rhombus
    [3,3,3,3,3],                # pentagon
]

# Strapwork segment lengths, in units of the side length L (version 2.1).
#
# From the midpoint of every edge two segments are drawn into the tile, at
# 54 degrees (first value) and 126 degrees (second value) to the edge.  Edge k
# runs from the corner with angle TILE_ANGLES[t][k] to the corner with angle
# TILE_ANGLES[t][k+1], in counter-clockwise order.  Each length is exact: the
# segment ends where it meets its partner segment, so every junction closes.
# Two kinds of junction occur:
#   * two segments meet inside the tile (C_DEC, C_S36, C_BOW, C_PENT), or
#   * at a 72-degree corner the segments of the two edges lie on the chord
#     joining the edge midpoints, and each covers half of it (C_HALF).
# Version 2.0 used one rounded length per tile (0.96, 0.61, 0.38, 0.44, 0.44):
# segments overshot their meeting points by up to 0.022 L, and at 72-degree
# corners the two segments on each chord overlapped as duplicates.
_S36 = math.sin(math.radians(36))
_PHI = (1 + math.sqrt(5)) / 2
C_DEC  = math.cos(math.radians(18))   # 0.9511  decagon rosette
C_S36  = _S36                          # 0.5878  elongated-hexagon centre
C_BOW  = _S36 / _PHI                   # 0.3633  bowtie quadrilaterals
C_PENT = 1 / (4 * _S36)                # 0.4253  pentagon star, rhombus centre
C_HALF = _S36 / 2                      # 0.2939  half-chord at a 72-degree corner

DLENS = [
    [[C_DEC, C_DEC]] * 10,                                          # decagon
    [[C_S36, C_HALF], [C_S36, C_S36], [C_HALF, C_S36],
     [C_S36, C_HALF], [C_S36, C_S36], [C_HALF, C_S36]],             # elongated hexagon
    [[C_HALF, C_HALF], [C_BOW, C_HALF], [C_HALF, C_BOW],
     [C_HALF, C_HALF], [C_BOW, C_HALF], [C_HALF, C_BOW]],           # bowtie
    [[C_PENT, C_HALF], [C_HALF, C_PENT], [C_PENT, C_HALF],
     [C_HALF, C_PENT]],                                             # rhombus
    [[C_PENT, C_PENT]] * 5,                                         # pentagon
]


def strap_edge_index(tile, i):
    """Index into DLENS[tile.tileType] for the edge that the exporters visit as
    loop index i (that edge starts at tile.pointIndexes[(i - offset - 1) % n])."""
    return (i - 2) % len(tile.pointIndexes)


@dataclass
class Point:
    coords: Vec2
    mask: List[int] = field(default_factory=lambda: [0]*10)

    def maskSum(self) -> int:
        return sum(self.mask)


@dataclass
class Tile:
    tileType: int                  # 0..4
    pointIndexes: List[int]        # indices into points list
    offset: int
    sideLength: float
    rotationDeg: float
    masks: Dict[int, List[int]]    # pointIndex -> mask
