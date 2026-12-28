# Reproducibility

These scripts regenerate every number in the paper from the code in `v2/library`.
Install the requirements once (`pip install -r v2/requirements.txt`), then run them from the repository root.

| Script | Reproduces | Run time* |
|---|---|---|
| `benchmark_strategies.py` | Table 2, Table 6 and the run-time scaling (Section 6.4) | ~10 s |
| `benchmark_strategies.py --overlap exact` | Table 8 (separation test vs exact test) | ~15 s |
| `vertex_configurations.py` | Section 3.3: the 269 vertex configurations, and Table 7 | ~2 min |
| `prop2.py` | Section 3.3: the count of 269, step by step | ~5 s |
| `gap_diagnosis.py` | Section 7: why open vertices stay open | ~10 s |
| `strapwork_check.py` | Section 5: exact strapwork lengths and closure | ~5 s |

\*On one core of a cloud Linux machine with Python 3.13. Absolute times differ between machines. Tile counts, vertex counts and closure rates do not, because every run uses a fixed random seed.

Setup used throughout: canvas 400 × 400 mm (700 mm where stated), side length L = 25 mm, R = 10 retries, seeds 1–5, and an iteration limit high enough that it is never reached. The closure rate is the share of vertices lying more than 2L inside the canvas whose sector mask is full. Standard deviations are sample standard deviations (n − 1). Each run is also checked for overlapping tiles with an exact polygon-intersection test.
