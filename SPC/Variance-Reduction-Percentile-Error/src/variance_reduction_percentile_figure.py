#!/usr/bin/env python3
"""Draw the percentile NU prediction absolute error of a proposed model against that of the baseline.

r is the common VRR of the relative prediction errors of the wafer mean and the within-wafer standard
deviation (r_mu = r_sigma). Under proportional error reduction every NU prediction error then shrinks
by sqrt(1 - r), so the q-th percentile of the NU prediction absolute error shrinks by the same factor for every q:
E_model = sqrt(1 - r) E_base and r_P = 1 - sqrt(1 - r). Panel (a) draws E_model over E_base for a few variance reduction ratios with
the worked example of Table 6 marked; panel (b) draws r_P over r with the 50 % and 75 % points marked.
"""
__author__ = 'yRocket'
__version__ = "0.0.6+20261217"  # Semantic Versioning: Major.Minor.Patch+YYYYMMDD

import argparse
import pathlib
import sys

import numpy as np
from matplotlib import pyplot as plt
from matplotlib.colors import TABLEAU_COLORS
from matplotlib.transforms import Bbox

__all__ = ['percentile_ratio', 'percentile_reduction', 'content_bbox', 'draw_figure']

FIGSIZE: tuple = (12.0, 5.5)
REFERENCE_WIDTH: float = 12.0    # the width FONT_SIZES were chosen for
FONT_SIZES: dict = {'text': 12.0, 'axis_label': 14.0, 'text_box': 12.0, 'pane_caption': 14.0}  # points
DPI: int = 300
AXIS_MAX: float = 5.0            # %p
RATIOS: tuple = (0.25, 0.50, 0.75)
EXAMPLE: tuple = (0.52, 2.62)    # (r, baseline percentile NU prediction absolute error in %p), Table 6
MARKED_RATIOS: tuple = (0.50, 0.75)
COLORS: list = list(TABLEAU_COLORS.values())
FORMATS: tuple = ('svg', 'png')
FILE_STEM: str = 'variance-reduction-percentile-error'


def percentile_ratio(r: np.ndarray = None) -> np.ndarray:
    """Return E_model / E_base = sqrt(1 - r), eq. (22)."""
    if r is None:
        raise ValueError('r is required.')
    r = np.asarray(r, dtype=float)
    if np.any((r < 0) | (r > 1)):
        raise ValueError('r must lie in [0, 1].')
    return np.sqrt(1.0 - r)


def percentile_reduction(r: np.ndarray = None) -> np.ndarray:
    """Return r_P = 1 - sqrt(1 - r), eq. (24)."""
    return 1.0 - percentile_ratio(r=r)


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


def draw_figure(output_folder: pathlib.Path = None) -> pathlib.Path:
    """Draw both panels, save the smaller of SVG and PNG, and return its path."""
    if output_folder is None:
        raise ValueError('output_folder is required.')
    output_folder.mkdir(parents=True, exist_ok=True)
    scale = FIGSIZE[0] / REFERENCE_WIDTH
    plt.rcParams.update({'font.size': FONT_SIZES['text'] * scale, 'axes.labelsize': FONT_SIZES['axis_label'] * scale})
    fig, (ax_a, ax_b) = plt.subplots(nrows=1, ncols=2, figsize=FIGSIZE)

    # (a) E_model over E_base
    x = np.array([0.0, AXIS_MAX])
    ax_a.plot(x, x, '--', color='gray', linewidth=1.5, label='No improvement (y = x)')
    for index, r in enumerate(RATIOS):
        ax_a.plot(x, percentile_ratio(r=r) * x, color=COLORS[index], linewidth=2.0, label=f"r = {r * 100:g} %")
    r_ex, e_ex = EXAMPLE
    m_ex = float(percentile_ratio(r=r_ex)) * e_ex
    ax_a.plot(x, percentile_ratio(r=r_ex) * x, color='black', linewidth=1.0, linestyle=':')
    ax_a.plot([e_ex, e_ex], [m_ex, e_ex], color=COLORS[len(RATIOS)], linewidth=3.0)
    ax_a.plot([0, e_ex, e_ex], [m_ex, m_ex, 0], '--', color='steelblue', linewidth=0.8)
    ax_a.plot(e_ex, e_ex, 'o', color='gray', markersize=8)
    ax_a.plot(e_ex, m_ex, 'o', color='black', markersize=9)
    ax_a.annotate(f"r = {r_ex * 100:g} %\nBaseline {e_ex:.3f} %p\nModel {m_ex:.3f} %p\n"
                  f"Reduction {e_ex - m_ex:.3f} %p ({(1 - m_ex / e_ex) * 100:.2f} %)",
                  xy=(e_ex, m_ex), xytext=(25, -85), textcoords='offset points',
                  fontsize=FONT_SIZES['text_box'] * scale * 0.9,
                  bbox={'boxstyle': 'round', 'facecolor': 'white', 'edgecolor': 'gray'},
                  arrowprops={'arrowstyle': '->', 'color': 'gray'})
    ax_a.set_xlim(0, AXIS_MAX)
    ax_a.set_ylim(0, AXIS_MAX)
    ax_a.set_aspect('equal')
    ax_a.grid(alpha=0.3)
    ax_a.set_xlabel(r'Baseline $E^q_{\mathrm{base}}$ (%p)')
    ax_a.set_ylabel(r'Model $E^q_{\mathrm{model}}$ (%p)')
    ax_a.legend(loc='upper left', fontsize=FONT_SIZES['text'] * scale * 0.9)

    # (b) r_P over r
    r_grid = np.linspace(0.0, 1.0, 501)
    ax_b.plot(r_grid * 100, percentile_reduction(r=r_grid) * 100, color=COLORS[0], linewidth=2.0,
              label=r'$r_{P_q} = 1 - \sqrt{1 - r}$')
    ax_b.plot([0, 100], [0, 100], '--', color='gray', linewidth=1.5, label=r'$r_{P_q} = r$')
    for r in MARKED_RATIOS:
        rp = float(percentile_reduction(r=r))
        ax_b.plot([r * 100, r * 100, 0], [0, rp * 100, rp * 100], '--', color='steelblue', linewidth=0.8)
        ax_b.plot(r * 100, rp * 100, 'o', color='black', markersize=8)
        ax_b.annotate(f"({r * 100:g} %, {rp * 100:.2f} %)", xy=(r * 100, rp * 100), xytext=(8, -18),
                      textcoords='offset points', fontsize=FONT_SIZES['text_box'] * scale * 0.9)
    ax_b.set_xlim(0, 100)
    ax_b.set_ylim(0, 100)
    ax_b.set_aspect('equal')
    ax_b.grid(alpha=0.3)
    ax_b.set_xlabel('Variance reduction ratio r (%)')
    ax_b.set_ylabel(r'Percentile NU prediction error reduction $r_{P_q}$ (%)')
    ax_b.legend(loc='upper left', fontsize=FONT_SIZES['text'] * scale * 0.9)

    for index, (ax, caption) in enumerate(zip((ax_a, ax_b), ('Baseline vs. model percentile NU prediction error',
                                                             'Percentile NU prediction error reduction'))):
        ax.text(0.5, -0.17, f"({chr(ord('a') + index)}) {caption}", transform=ax.transAxes, ha='center', va='top',
                fontsize=FONT_SIZES['pane_caption'] * scale)
    fig.subplots_adjust(left=0.07, right=0.97, bottom=0.2, top=0.96, wspace=0.25)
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
                    'Draw the model percentile NU prediction error over the baseline and its reduction over r.',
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
    saved = draw_figure(output_folder=arguments.output_folder)
    print(f"saved {saved}")
