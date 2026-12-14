#!/usr/bin/env python3
"""Draw the 2 x 2 confusion matrix of TP, FN, FP and TN as a table.

Rows are the actual class (abnormal, normal) and columns the judged class (abnormal, normal).
Each cell shows its count name and meaning. Row sums give pN and (1 - p)N, and the ratios
recall R, false positive rate F and precision Prec are drawn beside the row or column they read.
"""
__author__ = 'yRocket'
__version__ = "0.0.0+20261214"  # Semantic Versioning: Major.Minor.Patch+YYYYMMDD

import argparse
import pathlib
import sys

from matplotlib import pyplot as plt
from matplotlib.colors import TABLEAU_COLORS
from matplotlib.patches import Rectangle

from f1_score_heatmap_figure import content_bbox

__all__ = ['draw_confusion_matrix']

FIGSIZE: tuple = (10.0, 6.0)
REFERENCE_WIDTH: float = 10.0    # the width FONT_SIZES were chosen for
FONT_SIZES: dict = {'text': 12.0, 'header': 14.0, 'cell_name': 20.0}  # points
DPI: int = 300
CELL_W: float = 3.0
CELL_H: float = 1.6
HEADER: float = 1.0
CELLS: dict = {  # (row, column) -> (name, meaning, color)
    (0, 0): ('TP', 'true positive', TABLEAU_COLORS['tab:green']),
    (0, 1): ('FN', 'false negative', TABLEAU_COLORS['tab:orange']),
    (1, 0): ('FP', 'false positive', TABLEAU_COLORS['tab:red']),
    (1, 1): ('TN', 'true negative', TABLEAU_COLORS['tab:blue']),
}
CLASSES: tuple = ('Abnormal', 'Normal')
ROW_NOTES: tuple = ('TP + FN = pN\nR = TP / (TP + FN)', 'FP + TN = (1 - p)N\nF = FP / (FP + TN)')
COLUMN_NOTE: str = 'Prec = TP / (TP + FP)'
FORMATS: tuple = ('svg', 'png')
FILE_STEM: str = 'confusion-matrix'


def draw_confusion_matrix(output_folder: pathlib.Path = None) -> pathlib.Path:
    """Draw the confusion matrix table, save the smaller of SVG and PNG, and return its path."""
    if output_folder is None:
        raise ValueError('output_folder is required.')
    output_folder.mkdir(parents=True, exist_ok=True)
    scale = FIGSIZE[0] / REFERENCE_WIDTH
    size = {key: value * scale for key, value in FONT_SIZES.items()}
    fig, ax = plt.subplots(figsize=FIGSIZE)
    left, top = 2 * HEADER, 2 * HEADER    # room for the two header bands
    for (row, col), (name, meaning, color) in CELLS.items():
        x, y = left + col * CELL_W, -(top + (row + 1) * CELL_H)
        ax.add_patch(Rectangle((x, y), CELL_W, CELL_H, facecolor=color, alpha=0.25, edgecolor='black', linewidth=1.5))
        ax.text(x + CELL_W / 2, y + CELL_H * 0.62, name, ha='center', va='center', fontsize=size['cell_name'],
                fontweight='bold')
        ax.text(x + CELL_W / 2, y + CELL_H * 0.28, meaning, ha='center', va='center', fontsize=size['text'])
    ax.text(left + CELL_W, -HEADER / 2, 'Judged class', ha='center', va='center', fontsize=size['header'],
            fontweight='bold')
    ax.text(HEADER / 2, -(top + CELL_H), 'Actual class', ha='center', va='center', rotation=90,
            fontsize=size['header'], fontweight='bold')
    for index, label in enumerate(CLASSES):
        ax.text(left + (index + 0.5) * CELL_W, -1.5 * HEADER, label, ha='center', va='center', fontsize=size['header'])
        ax.text(1.5 * HEADER, -(top + (index + 0.5) * CELL_H), label, ha='center', va='center', rotation=90,
                fontsize=size['header'])
        ax.text(left + 2 * CELL_W + 0.3, -(top + (index + 0.5) * CELL_H), ROW_NOTES[index], ha='left', va='center',
                fontsize=size['text'], linespacing=1.6)
    ax.text(left + 0.5 * CELL_W, -(top + 2 * CELL_H) - 0.4, COLUMN_NOTE, ha='center', va='top', fontsize=size['text'])
    ax.set_xlim(0, left + 2 * CELL_W + 3.2)
    ax.set_ylim(-(top + 2 * CELL_H) - 1.0, 0)
    ax.set_aspect('equal')
    ax.axis('off')
    fig.subplots_adjust(left=0.02, right=0.98, bottom=0.02, top=0.98)
    margin = max(size.values()) / 72.0    # inch; the largest text size on all four sides
    bbox = content_bbox(fig=fig, margin=margin)
    paths = []
    for fmt in FORMATS:
        path = output_folder / f"{FILE_STEM}.{fmt}"
        fig.savefig(path, dpi=DPI, bbox_inches=bbox)
        paths.append(path)
    plt.close(fig)
    kept = min(paths, key=lambda path: path.stat().st_size)
    for path in paths:
        if path != kept:
            path.unlink()
    return kept


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=f"{pathlib.Path(__file__).name} {__version__}\n"
                    'Draw the confusion matrix of TP, FN, FP and TN as a table.',
        formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('-v', '--version', action='version', version=__version__)
    parser.add_argument('--output-folder', type=pathlib.Path, help='folder that receives the figure')
    if len(sys.argv) == 1:
        parser.print_help()
        sys.exit(0)
    args = parser.parse_args()
    if args.output_folder is None:
        parser.error('--output-folder is required.')
    if args.output_folder.exists() and not args.output_folder.is_dir():
        parser.error(f"--output-folder is not a folder: {args.output_folder}")
    return args


if __name__ == '__main__':
    arguments = parse_args()
    saved = draw_confusion_matrix(output_folder=arguments.output_folder)
    print(f"saved {saved}")
