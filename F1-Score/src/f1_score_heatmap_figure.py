#!/usr/bin/env python3
"""Draw the F1-score over recall and false positive rate as heatmaps, one panel per anomaly ratio.

The F1-score is computed from recall R, false positive rate f and anomaly ratio p by
F1 = 2 R p / ((1 + R) p + f (1 - p)). Each panel fixes p and colors the (R, f) plane by F1,
with contour lines at a few F1 levels and a marker at R = 95 %, f = 1 %.
"""
__author__ = 'yRocket'
__version__ = "0.0.2+20261214"  # Semantic Versioning: Major.Minor.Patch+YYYYMMDD

import argparse
import pathlib
import sys

import numpy as np
from matplotlib import pyplot as plt
from matplotlib.colors import TABLEAU_COLORS
from matplotlib.transforms import Bbox

__all__ = ['f1_score', 'content_bbox', 'draw_heatmaps']

FIGSIZE: tuple = (11.0, 10.0)
REFERENCE_WIDTH: float = 11.0    # the width FONT_SIZES were chosen for
FONT_SIZES: dict = {'text': 12.0, 'axis_label': 14.0, 'text_box': 12.0, 'pane_caption': 14.0}  # points
DPI: int = 300
ANOMALY_RATIOS: tuple = (0.001, 0.01, 0.1, 0.5)
RECALL_RANGE: tuple = (0.5, 1.0)
FPR_RANGE: tuple = (0.0, 0.05)
GRID_POINTS: int = 301
CONTOUR_LEVELS: tuple = (0.2, 0.4, 0.6, 0.8, 0.9, 0.95)
MARKER_POINT: tuple = (0.95, 0.01)    # (recall, FPR) of the worked example
MARKER_COLOR: str = TABLEAU_COLORS['tab:red']
CMAP: str = 'jet'
FORMATS: tuple = ('svg', 'png')
FILE_STEM: str = 'f1-score-heatmap'


def f1_score(recall: np.ndarray = None, fpr: np.ndarray = None, p: float = None) -> np.ndarray:
    """Return the F1-score from recall, false positive rate and anomaly ratio p."""
    if recall is None or fpr is None or p is None:
        raise ValueError('recall, fpr and p are all required.')
    if not 0.0 < p < 1.0:
        raise ValueError(f"anomaly ratio must lie in (0, 1): {p=}")
    recall, fpr = np.asarray(recall, dtype=float), np.asarray(fpr, dtype=float)
    if np.any((recall < 0) | (recall > 1)) or np.any((fpr < 0) | (fpr > 1)):
        raise ValueError('recall and fpr must lie in [0, 1].')
    denominator = (1.0 + recall) * p + fpr * (1.0 - p)
    if np.any(denominator == 0):
        raise ValueError('F1 is undefined where recall and fpr are both 0.')
    return 2.0 * recall * p / denominator


def content_bbox(fig: plt.Figure = None, margin: float = None) -> Bbox:
    """Return the drawn pixels' extent in inches, widened by margin on all four sides."""
    if fig is None or margin is None:
        raise ValueError('fig and margin are both required.')
    fig.canvas.draw()
    rgba = np.asarray(fig.canvas.buffer_rgba())
    drawn = np.any(rgba[:, :, :3] < 250, axis=2)
    rows, cols = np.nonzero(drawn)
    if rows.size == 0:
        raise ValueError('the figure has no drawn pixels.')
    if rows.min() == 0 or cols.min() == 0 or rows.max() == rgba.shape[0] - 1 or cols.max() == rgba.shape[1] - 1:
        raise ValueError('drawn content touches the figure edge and may be clipped; widen the subplot margins.')
    dpi, height = fig.dpi, rgba.shape[0]
    return Bbox.from_extents(cols.min() / dpi - margin, (height - 1 - rows.max()) / dpi - margin,
                             (cols.max() + 1) / dpi + margin, (height - rows.min()) / dpi + margin)


def draw_heatmaps(output_folder: pathlib.Path = None) -> pathlib.Path:
    """Draw one heatmap panel per anomaly ratio, save the smaller of SVG and PNG, and return its path."""
    if output_folder is None:
        raise ValueError('output_folder is required.')
    output_folder.mkdir(parents=True, exist_ok=True)
    scale = FIGSIZE[0] / REFERENCE_WIDTH
    plt.rcParams.update({'font.size': FONT_SIZES['text'] * scale, 'axes.labelsize': FONT_SIZES['axis_label'] * scale})
    recall = np.linspace(*RECALL_RANGE, GRID_POINTS)
    fpr = np.linspace(*FPR_RANGE, GRID_POINTS)
    rr, ff = np.meshgrid(recall, fpr)
    fig, axes = plt.subplots(nrows=2, ncols=2, figsize=FIGSIZE)
    image = None
    for index, (ax, p) in enumerate(zip(axes.flat, ANOMALY_RATIOS)):
        z = f1_score(recall=rr, fpr=ff, p=p)
        image = ax.imshow(z, origin='lower', aspect='auto', cmap=CMAP, vmin=0.0, vmax=1.0,
                          extent=(RECALL_RANGE[0] * 100, RECALL_RANGE[1] * 100, FPR_RANGE[0] * 100, FPR_RANGE[1] * 100))
        contours = ax.contour(rr * 100, ff * 100, z, levels=CONTOUR_LEVELS, colors='white', linewidths=1.0,
                              linestyles='dashed')
        ax.clabel(contours, fmt='%.2f', fontsize=FONT_SIZES['text_box'] * scale * 0.8)
        f1_marker = float(f1_score(recall=MARKER_POINT[0], fpr=MARKER_POINT[1], p=p))
        ax.plot(MARKER_POINT[0] * 100, MARKER_POINT[1] * 100, 'o', color=MARKER_COLOR, markeredgecolor='white',
                markersize=9)
        ax.annotate(f"F1 = {f1_marker:.3f}", xy=(MARKER_POINT[0] * 100, MARKER_POINT[1] * 100),
                    xytext=(-110, 25), textcoords='offset points', color='white',
                    fontsize=FONT_SIZES['text_box'] * scale, fontweight='bold',
                    bbox={'boxstyle': 'round', 'facecolor': 'black', 'alpha': 0.6, 'edgecolor': 'none'})
        ax.set_xlabel('Recall R (%)')
        ax.set_ylabel('False positive rate f (%)')
        ax.text(0.5, -0.26, f"({chr(ord('a') + index)}) p = {p * 100:g} %", transform=ax.transAxes, ha='center',
                va='top', fontsize=FONT_SIZES['pane_caption'] * scale)
    fig.subplots_adjust(left=0.08, right=0.86, bottom=0.14, top=0.97, wspace=0.28, hspace=0.42)
    cbar_ax = fig.add_axes((0.89, 0.14, 0.025, 0.83))
    fig.colorbar(image, cax=cbar_ax, label='F1-score')
    margin = max(FONT_SIZES.values()) * scale / 72.0    # inch; the largest text size on all four sides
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
                    'Draw F1-score heatmaps over recall and FPR, one panel per anomaly ratio.',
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
    saved = draw_heatmaps(output_folder=arguments.output_folder)
    print(f"saved {saved}")
