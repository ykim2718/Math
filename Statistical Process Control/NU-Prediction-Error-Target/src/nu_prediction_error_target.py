#!/usr/bin/env python3
"""Compute the target values of the NU prediction error and draw the two charts of nu-prediction-error-target-ko.md.

The tolerance is D = NU i / (2 - i), eq. (4), where i is the improvement to be resolved. The target of the standard
error of prediction is D / k(n), eq. (6), where k(n) is Howe's approximation of the two-sided normal tolerance factor,
eq. (5). Every number is written with the format '.4g'.

Outputs in the output folder:
    tolerance.svg, tolerance.csv        D over the improvement i for each true NU
    sep-target.svg, sep-target.csv      k(n), required sample count and SEP target over the sample count n
    target.csv                          D, acceptance range and SEP target at the reference i and n
"""

import argparse
import math
import pathlib

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.colors import TABLEAU_COLORS
from matplotlib.transforms import Bbox
from scipy.stats import chi2, norm

__author__ = 'yRocket'
__version__ = "0.0.1+20261230"  # Semantic Versioning: Major.Minor.Patch+YYYYMMDD

NU_LEVELS: tuple = (1.0, 2.0, 3.0, 4.0, 5.0)  # true NU, %
IMPROVEMENTS: tuple = tuple(p / 100 for p in range(10, 100, 10))
SAMPLE_COUNTS: tuple = (10, 20, 30, 40, 44, 50, 60, 80, 100, 150, 200)
CURVE_COUNTS: tuple = tuple(range(10, 201))
REFERENCE_IMPROVEMENT: float = 0.5
REFERENCE_COUNT: int = 44
COVERAGE: float = 0.95
CONFIDENCE: float = 0.95
FIGSIZE: tuple = (9.0, 5.2)
REFERENCE_WIDTH: float = 9.0
FONT_SIZES: dict = {'text': 12.0, 'axis_label': 14.0, 'text_box': 12.0}  # points
RASTER_DPI: int = 100


def relative_tolerance(improvement: float) -> float:
    """Return r = i / (2 - i), eq. (3)."""
    if not 0 < improvement < 1:
        raise ValueError(f"improvement must lie in (0, 1): {improvement=}")
    return improvement / (2 - improvement)


def tolerance_factor(count: int) -> float:
    """Return k(n) of Howe's approximation, eq. (5)."""
    if count < 2:
        raise ValueError(f"count must be 2 or more: {count=}")
    z = norm.ppf((1 + COVERAGE) / 2)
    return z * math.sqrt(1 + 1 / count) * math.sqrt((count - 1) / chi2.ppf(1 - CONFIDENCE, count - 1))


def required_count(count: int) -> int:
    """Return the smallest number of samples that is COVERAGE of count or more."""
    return math.ceil(round(COVERAGE * count, 9))


def tolerance_table() -> pd.DataFrame:
    """Return D in %p. Index: RangeIndex. Columns: i, r, NU <level>%."""
    return pd.DataFrame([{'i': i, 'r': relative_tolerance(improvement=i),
                          **{f'NU {nu:g}%': nu * relative_tolerance(improvement=i) for nu in NU_LEVELS}}
                         for i in IMPROVEMENTS])


def sep_table(counts: tuple) -> pd.DataFrame:
    """Return the SEP target in %p. Index: RangeIndex. Columns: n, k, required, NU <level>%."""
    r = relative_tolerance(improvement=REFERENCE_IMPROVEMENT)
    return pd.DataFrame([{'n': n, 'k': tolerance_factor(count=n), 'required': required_count(count=n),
                          **{f'NU {nu:g}%': nu * r / tolerance_factor(count=n) for nu in NU_LEVELS}}
                         for n in counts])


def target_table() -> pd.DataFrame:
    """Return the targets at the references. Index: RangeIndex. Columns: NU, improved, D, lower, upper, SEP."""
    r = relative_tolerance(improvement=REFERENCE_IMPROVEMENT)
    k = tolerance_factor(count=REFERENCE_COUNT)
    return pd.DataFrame([{'NU': nu, 'improved': nu * (1 - REFERENCE_IMPROVEMENT), 'D': nu * r,
                          'lower': nu * (1 - r), 'upper': nu * (1 + r), 'SEP': nu * r / k} for nu in NU_LEVELS])


def save_with_margin(fig: plt.Figure, path: pathlib.Path) -> None:
    """Save fig with the same margin, the largest font size, on the four sides of the drawn pixels."""
    fig.set_dpi(RASTER_DPI)
    fig.canvas.draw()
    drawn = np.asarray(fig.canvas.buffer_rgba())[..., :3].min(axis=2) < 255
    rows, columns = np.flatnonzero(drawn.any(axis=1)), np.flatnonzero(drawn.any(axis=0))
    height, width = drawn.shape
    if rows[0] == 0 or columns[0] == 0 or rows[-1] == height - 1 or columns[-1] == width - 1:
        raise RuntimeError(f"drawing touches the figure edge and would be cut: {path}")
    pad = max(FONT_SIZES.values()) * FIGSIZE[0] / REFERENCE_WIDTH / 72
    fig.savefig(path, bbox_inches=Bbox([[columns[0] / RASTER_DPI - pad, (height - 1 - rows[-1]) / RASTER_DPI - pad],
                                        [(columns[-1] + 1) / RASTER_DPI + pad, (height - rows[0]) / RASTER_DPI + pad]]))
    plt.close(fig)


def draw(table: pd.DataFrame, x: str, x_scale: float, x_label: str, y_label: str,
         reference: float, reference_label: str, markers: bool, path: pathlib.Path) -> None:
    """Draw one line per true NU over column x, with the reference as a dashed vertical line."""
    scale = FIGSIZE[0] / REFERENCE_WIDTH
    plt.rcParams.update({'font.size': FONT_SIZES['text'] * scale, 'axes.labelsize': FONT_SIZES['axis_label'] * scale,
                         'svg.hashsalt': path.stem})
    fig, ax = plt.subplots(figsize=FIGSIZE)
    fig.subplots_adjust(left=0.1, right=0.87, bottom=0.15, top=0.94)
    xs = table[x] * x_scale
    for nu, color in zip(NU_LEVELS, TABLEAU_COLORS.values()):
        ys = table[f'NU {nu:g}%']
        ax.plot(xs, ys, color=color, linewidth=2, marker='o' if markers else None, markersize=6)
        ax.annotate(f'NU {nu:g} %', xy=(xs.iloc[-1], ys.iloc[-1]), xytext=(9, 0), textcoords='offset points',
                    va='center', fontsize=FONT_SIZES['text_box'] * scale)
    ax.axvline(reference * x_scale, color='dimgray', linestyle='--', linewidth=1.2)
    ax.annotate(reference_label, xy=(reference * x_scale, 1), xycoords=('data', 'axes fraction'), xytext=(-6, -4),
                textcoords='offset points', ha='right', va='top', fontsize=FONT_SIZES['text_box'] * scale)
    ax.set_xlabel(x_label)
    ax.set_ylabel(y_label)
    ax.set_ylim(bottom=0)
    ax.grid(axis='y', color='lightgray', linewidth=0.8)
    ax.spines[['top', 'right']].set_visible(False)
    save_with_margin(fig=fig, path=path)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog=pathlib.Path(__file__).name,
        usage=f"{pathlib.Path(__file__).name} {__version__}\n       %(prog)s --output-folder <FOLDER>",
        description="Compute the NU prediction error targets and draw the charts of nu-prediction-error-target-ko.md.")
    parser.add_argument('-v', '--version', action='version', version=__version__)
    parser.add_argument('--output-folder', type=pathlib.Path, required=True, help="folder for the svg and csv files")
    args = parser.parse_args()
    if args.output_folder.exists() and not args.output_folder.is_dir():
        parser.error(f"--output-folder is not a folder: {args.output_folder}")
    return args


if __name__ == '__main__':
    cli = parse_args()
    cli.output_folder.mkdir(parents=True, exist_ok=True)
    outputs = {'tolerance': tolerance_table(), 'sep-target': sep_table(counts=SAMPLE_COUNTS), 'target': target_table()}
    for name, frame in outputs.items():
        frame.to_csv(cli.output_folder / f'{name}.csv', index=False, float_format='%.4g')
        print(f"{name}\n{frame.map(lambda v: f'{v:.4g}').to_string(index=False)}\n")
    draw(table=outputs['tolerance'], x='i', x_scale=100, x_label='Improvement i (%)', y_label='Tolerance D (%p)',
         reference=REFERENCE_IMPROVEMENT, reference_label=f'i = {REFERENCE_IMPROVEMENT * 100:g} %', markers=True,
         path=cli.output_folder / 'tolerance.svg')
    draw(table=sep_table(counts=CURVE_COUNTS), x='n', x_scale=1, x_label='Sample count n', y_label='SEP target (%p)',
         reference=REFERENCE_COUNT, reference_label=f'n = {REFERENCE_COUNT}', markers=False,
         path=cli.output_folder / 'sep-target.svg')
