<div align="center">

# Girih Tile Generator

**Procedural girih tilings from the five fundamental girih modules, exported as fabrication-ready DXF, SVG and PNG.**

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.24106235.svg)](https://doi.org/10.5281/zenodo.24106235)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
![Python 3](https://img.shields.io/badge/python-3-blue.svg)

<img src="v2/designs/strapwork_004/design.png" alt="Generated girih design with tenfold rotational symmetry" width="560"><br>
<sub>Design A · C10 symmetry, 710 × 710 mm, 25 mm tiles</sub>

</div>

Girih is the strapwork tradition of Islamic geometric art, documented in sources such as Panel 28 of the Topkapı Scroll. Its patterns are built from five equilateral tiles whose angles are all multiples of 36°, so every tile edge points in one of only ten directions. This is the source of the five- and tenfold order characteristic of decagonal, quasicrystal-like girih designs.

This project grows girih tilings tile by tile, verifying every placement, then draws the decorative strapwork lines across them and exports the result at real physical dimensions, ready for laser cutting, CNC engraving or CAD.

Developed for the **TÜBİTAK 2204-A High School Research Competition** (1st place regional, 3rd place national). The method is described in our [preprint](#paper).

## Contents

- [Gallery](#gallery)
- [The five girih modules](#the-five-girih-modules)
- [How it works](#how-it-works)
- [Getting started](#getting-started)
- [Output](#output)
- [Project structure](#project-structure)
- [Paper](#paper)
- [Authors](#authors)
- [License](#license)

---

## Gallery

<table>
  <tr>
    <td align="center" width="50%">
      <img src="v2/designs/strapwork_001/design.png" alt="Girih tiling with fivefold rotational symmetry" width="100%"><br>
      <sub><b>Design B</b> · C5 symmetry, 700 × 700 mm, 25 mm tiles</sub>
    </td>
    <td align="center" width="50%">
      <img src="v2/designs/strapwork_005/design.png" alt="Strapwork lines of a tenfold symmetric girih design" width="100%"><br>
      <sub><b>Design C</b> · C10 symmetry, strapwork only, 700 × 700 mm</sub>
    </td>
  </tr>
  <tr>
    <td align="center" colspan="2">
      <img src="girih_3D/design.png" alt="Design of the 3D-printed exhibition panel, with strapwork over the tiles" width="100%"><br>
      <sub><b>Exhibition panel</b> · C10 symmetry, 215 × 85 mm, 8 mm tiles, 3D-printed. SolidWorks models in <code>girih_3D/</code></sub>
    </td>
  </tr>
</table>

---

## The five girih modules

All tiles share a common edge length, and every interior angle is a multiple of 36°.

| Module | Interior angles | In 36° units |
|---|---|---|
| Decagon | 144° × 10 | `4 4 4 4 4 4 4 4 4 4` |
| Elongated hexagon | 72°, 144°, 144°, 72°, 144°, 144° | `2 4 4 2 4 4` |
| Bowtie | 72°, 72°, 216°, 72°, 72°, 216° | `2 2 6 2 2 6` |
| Rhombus | 72°, 108°, 72°, 108° | `2 3 2 3` |
| Pentagon | 108° × 5 | `3 3 3 3 3` |

Because 360° / 36° = 10, the full angle around any vertex splits into **10 angular sectors**, and every tile corner fills a whole number of them. That turns the question "does this tile fit here?" into a simple check on a 10-slot sector mask, which is the core idea of the method.

---

## How it works

1. **Seed.** A decagon is placed at the centre of the canvas.
2. **Frontier.** Every vertex whose sector mask is neither empty nor full goes into a first-in-first-out queue of open points.
3. **Fill.** For each open point inside the canvas, the generator takes the first run of free sectors (2 to 8 sectors long) and fills it with randomly chosen tile corners, with several retries per point.
4. **Placement tests.** A candidate tile is accepted only if every one of its corners passes:
   - **Angular compatibility:** its sector mask doesn't overlap the sectors already filled at that vertex, and it never leaves a single 36° gap, since no girih tile has a 36° corner to fill it.
   - **Epsilon (ε) proximity:** a new corner that lands within ε × side length (ε = 0.1) of an existing vertex is merged into it, so floating-point drift doesn't create near-duplicate points.
   - **Spacing (default):** no new vertex lands closer than (1 − ε) × side length to an existing vertex. This is a fast heuristic, not a proof of non-overlap. In every benchmark run an exact polygon check found no overlaps, but the heuristic also rejects some valid placements. Use `--overlap exact` for an exact polygon-intersection test instead.
5. **Merge.** Accepted masks are added into the vertex masks, and the tile's new vertices join the queue. A rejected tile is rolled back cleanly.
6. **Stop.** Generation ends when the queue empties or the iteration limit is reached.
7. **Strapwork.** From the midpoint of every tile edge, two strap lines are drawn inward at 54° and 126° to the edge. Their lengths are exact closed-form values (cos 18°, sin 36°, 1/(4 sin 36°), sin 36°/φ and ½ sin 36°, times the side length), so every junction closes without gaps or overlaps.

Optional **C5 / C10 rotational symmetry** places each tile together with its rotated copies around the canvas centre, giving fivefold or tenfold medallion-style designs.

---

## Getting started

**Requirements:** Python 3.10+ and the packages in `v2/requirements.txt`. The generator itself needs only matplotlib, ezdxf and shapely; opencv-python, numpy and scipy are used by the experimental photo reconstruction.

```bash
git clone https://github.com/Paksu64/Girih-Tile-Generator.git
cd Girih-Tile-Generator/v2
pip install -r requirements.txt
```

### Generate a design

```bash
# 600 × 400 mm panel with 25 mm tile edges
python main.py --width 600mm --height 400mm --side 25mm

# Tenfold rotational symmetry
python main.py --width 600mm --height 600mm --side 25mm --symmetry c10

# Load an existing design and keep growing it
python main.py --load strapwork_001 --continue --iterations 300
```

| Option | Default | Description |
|---|---|---|
| `--width`, `--height` | – | Canvas size in mm (required for new designs) |
| `--side` | – | Tile edge length in mm (required for new designs) |
| `--symmetry` | `none` | `none`, `c5` or `c10` |
| `--iterations` | `400` | Maximum number of points processed |
| `--retries` | `10` | Placement attempts per point |
| `--seed` | random | Fix the random seed for reproducible designs |
| `--load` | – | Load a saved design folder |
| `--continue` | off | Keep generating from a loaded design |
| `--output` | auto | Output folder name inside `designs/` |
| `--overlap` | `separation` | `separation` (heuristic, as in the paper) or `exact` (polygon test; more bowties, fewer closed vertices) |
| `--groove` | `1.5` | Groove width in mm for the engrave DXF |
| `--preview` | `full` | `full` (tiles + strapwork) or `strapwork` only |

Width, height and tile side length accept a positive finite number in millimetres
(with or without the mm suffix). Invalid lengths are reported before generation
or export begins.

To run the physical dimension and CLI regression tests from the repository root:

```bash
python -m unittest discover -s v2/tests
```

### Repeat a design across a larger panel

`pattern_tiling.py` copies an existing design and fuses the copies at their shared edges, merging vertices along every seam.

```bash
# 3 × 2 grid of copies
python pattern_tiling.py --load strapwork_001 --nx 3 --ny 2 --output big_panel

# Rotational arrangement
python pattern_tiling.py --mode rotate --load big_panel --fold 5 --output medallion
```

---

## Output

Every run writes a folder in `v2/designs/`:

| File | Contents |
|---|---|
| `design.json` | Full design: vertices, sector masks, tiles. Can be reloaded and extended |
| `design.dxf` | Tile outlines and strapwork as CAD geometry, in mm |
| `design_engrave.dxf` | Strapwork buffered into closed, non-overlapping groove contours, ready for a SolidWorks extruded cut or deboss |
| `design.svg` | Vector preview |
| `design.png` | Raster preview |
| `design_info.txt` | Canvas size, tile size and tile counts |

---

## Project structure

```text
Girih-Tile-Generator/
├── v2/
│   ├── main.py              # Command-line entry point
│   ├── pattern_tiling.py    # Repeat a design across a grid or around a centre
│   ├── requirements.txt
│   ├── library/
│   │   ├── tiles.py         # Module angles, strapwork proportions, Point and Tile
│   │   ├── masks.py         # Sector-mask compatibility and merging
│   │   ├── generator.py     # Growth algorithm and symmetry modes
│   │   ├── export.py        # JSON, DXF, engrave DXF, SVG and PNG export
│   │   └── units.py         # mm ↔ px conversion and canvas spec
│   ├── experiments/         # Photo-to-design reconstruction (experimental)
│   └── designs/             # Generated designs
├── reproducibility/         # Scripts that regenerate every number in the paper
├── paper/                   # Preprint source (LaTeX), figures and PDF
├── girih_3D/                # SolidWorks models of a fabricated panel
└── legacy/
    └── v1/                  # Version 1 of the generator (kept for reference; not maintained)
```

---

## Experimental: reconstruction from photos

`main.py --reconstruct photo.jpg` attempts to recover a `design.json` from a photo of an existing girih panel by detecting lines and vertices, then classifying faces as girih modules. It supports tile-edge images, periodic strips (`--input-mode periodic`) and rotational medallions (`--input-mode rotational`), and `v2/experiments/` includes validation scripts that test it on synthetic images. It is a work in progress: even on synthetic images it recovers only part of the tiles, and results on real photos aren't reliable yet.

---

## Paper

> P. Aksu, D. Filiz, İ. Gencer. **Angular Structure and Algorithmic Generation of Girih Tilings: A Discrete Angular-Sector Approach.** Preprint, Zenodo, 2026. [doi:10.5281/zenodo.24106235](https://doi.org/10.5281/zenodo.24106235)

The paper shows that every edge of a girih tiling lies in one of ten fixed directions, so the neighbourhood of each vertex can be stored exactly as a 10-bit angular-sector mask. It enumerates the 269 ways girih tiles can meet at a vertex, gives exact closed-form lengths for the strapwork decoration, and describes the generator in this repository. In 34 test runs an exact polygon-intersection check found no overlapping tiles, and the generated designs use 140 of the 269 vertex types.

The LaTeX source and PDF are in [`paper/`](paper/). The code (release v2.1) is archived separately at [doi:10.5281/zenodo.25716265](https://doi.org/10.5281/zenodo.25716265). Every table and number in the paper can be regenerated with the scripts in [`reproducibility/`](reproducibility/README.md):

```bash
python reproducibility/benchmark_strategies.py   # Tables 2, 6 and run times
python reproducibility/vertex_configurations.py  # the 269 vertex configurations, Table 7
python reproducibility/prop2.py                  # the count of 269, step by step
python reproducibility/gap_diagnosis.py          # why gaps remain (Section 7)
python reproducibility/strapwork_check.py        # exact strapwork closure
```

If you use this project, please cite:

```bibtex
@misc{aksu2026girih,
  author    = {Aksu, Poyraz and Filiz, Deniz and Gencer, {\.I}nci},
  title     = {Angular Structure and Algorithmic Generation of Girih Tilings:
               A Discrete Angular-Sector Approach},
  year      = {2026},
  publisher = {Zenodo},
  doi       = {10.5281/zenodo.24106235},
  url       = {https://doi.org/10.5281/zenodo.24106235},
  note      = {Preprint}
}
```

---

## Authors

**Poyraz Aksu**, **Deniz Filiz** and **İnci Gencer**, Özel İzmir Bahçeşehir Koleji 50. Yıl Fen ve Teknoloji Lisesi, İzmir, Türkiye.

---

## License

[MIT](LICENSE) © 2025 Poyraz Aksu, Deniz Filiz and İnci Gencer
