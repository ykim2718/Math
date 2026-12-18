#!/usr/bin/env python3
"""Draw the wafer-level NU absolute prediction error of the proposed model against the standard deviation
relative prediction error reduction rate R_sigma, when only the within-wafer prediction is improved.

The mean relative prediction error e_mu is shared by both models, so eq. (B4) gives
E_p = NU_true |(1 - R_sigma) e_sigma_b - e_mu| / (1 + e_mu). The baseline error E_b, eq. (B4) at R_sigma = 0, is drawn as a
dashed line, the worked example of Table B2 is marked, and the minimizer R_sigma* of eq. (B9) is marked by an arrow
pointing down at the x-axis inside the axes, since it is an x position only.
"""
__author__ = 'yRocket'
__version__ = "0.0.4+20261218"  # Semantic Versioning: Major.Minor.Patch+YYYYMMDD

import argparse
import pathlib
import sys

import numpy as np
from matplotlib import pyplot as plt
from matplotlib.colors import TABLEAU_COLORS
from matplotlib.transforms import Bbox

__all__ = ['nu_error', 'optimal_reduction', 'content_bbox', 'draw_figure']

FIGSIZE: tuple = (8.0, 5.5)
REFERENCE_WIDTH: float = 8.0     # the width FONT_SIZES were chosen for
FONT_SIZES: dict = {'text': 12.0, 'axis_label': 14.0, 'text_box': 12.0}  # points
DPI: int = 300
EXAMPLE: dict = {'nu_true': 0.028, 'e_mu': -0.065, 'e_sigma_b': -0.160, 'r_sigma': 0.59}  # Table B2
COLORS: list = list(TABLEAU_COLORS.values())
FORMATS: tuple = ('svg', 'png')
FILE_STEM: str = 'within-wafer-improvement'


def nu_error(nu_true: float = None, e_mu: float = None, e_sigma_b: float = None,
             r_sigma: np.ndarray = None) -> np.ndarray:
    """Return E_p = NU_true |(1 - R_sigma) e_sigma_b - e_mu| / (1 + e_mu), eq. (B4)."""
    if any(value is None for value in (nu_true, e_mu, e_sigma_b, r_sigma)):
        raise ValueError('nu_true, e_mu, e_sigma_b and r_sigma are all required.')
    if e_mu <= -1:
        raise ValueError('e_mu must exceed -1 so that the predicted mean is positive.')
    r_sigma = np.asarray(r_sigma, dtype=float)
    return nu_true * np.abs((1.0 - r_sigma) * e_sigma_b - e_mu) / (1.0 + e_mu)


def optimal_reduction(e_mu: float = None, e_sigma_b: float = None) -> float:
    """Return R_sigma* = 1 - e_mu / e_sigma_b clipped to [0, 1], eq. (B9)."""
    if e_mu is None or e_sigma_b is None:
        raise ValueError('e_mu and e_sigma_b are both required.')
    if e_sigma_b == 0:
        raise ValueError('e_sigma_b must be nonzero.')
    return float(np.clip(1.0 - e_mu / e_sigma_b, 0.0, 1.0))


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
    """Draw E_p over R_sigma, save the smaller of SVG and PNG, and return its path."""
    if output_folder is None:
        raise ValueError('output_folder is required.')
    output_folder.mkdir(parents=True, exist_ok=True)
    scale = FIGSIZE[0] / REFERENCE_WIDTH
    plt.rcParams.update({'font.size': FONT_SIZES['text'] * scale, 'axes.labelsize': FONT_SIZES['axis_label'] * scale})
    fig, ax = plt.subplots(figsize=FIGSIZE)

    nu_true, e_mu, e_sigma_b, r_ex = (EXAMPLE[key] for key in ('nu_true', 'e_mu', 'e_sigma_b', 'r_sigma'))
    r_grid = np.linspace(0.0, 1.0, 1001)
    e_p = nu_error(nu_true=nu_true, e_mu=e_mu, e_sigma_b=e_sigma_b, r_sigma=r_grid) * 100     # %p
    e_b = float(nu_error(nu_true=nu_true, e_mu=e_mu, e_sigma_b=e_sigma_b, r_sigma=0.0)) * 100
    e_ex = float(nu_error(nu_true=nu_true, e_mu=e_mu, e_sigma_b=e_sigma_b, r_sigma=r_ex)) * 100
    r_opt = optimal_reduction(e_mu=e_mu, e_sigma_b=e_sigma_b)

    ax.axhline(e_b, color='gray', linestyle='--', linewidth=1.5, label=r'Baseline $E^{(b)}_{\mathrm{NU},i}$')
    ax.plot(r_grid * 100, e_p, color=COLORS[2], linewidth=2.5, label=r'Proposed $E^{(p)}_{\mathrm{NU},i}$')
    # R_sigma* is an x position only: an arrow inside the axes points down at it on the x-axis
    ax.annotate(rf"$R^*_{{\sigma,i}}$ = {r_opt * 100:.1f} %", xy=(r_opt * 100, 0), xytext=(r_opt * 100, e_b * 0.32),
                ha='center', va='bottom', color='steelblue', fontsize=FONT_SIZES['text_box'] * scale * 0.9,
                arrowprops={'arrowstyle': '-|>', 'color': 'steelblue', 'linewidth': 1.5,
                             'shrinkB': 7})    # points; the head stops outside the example marker (markersize 8)
    ax.plot(r_ex * 100, e_ex, 'o', color='black', markersize=8)
    ax.annotate(f"$R_\\sigma$ = {r_ex * 100:g} %\nBaseline {e_b:.3f} %p\nProposed {e_ex:.3f} %p\n"
                f"Change {e_ex - e_b:+.3f} %p ({(1 - e_ex / e_b) * 100:.1f} %)",
                xy=(r_ex * 100, e_ex), xytext=(15, 150), textcoords='offset points',
                fontsize=FONT_SIZES['text_box'] * scale * 0.9,
                bbox={'boxstyle': 'round', 'facecolor': 'white', 'edgecolor': 'gray'},
                arrowprops={'arrowstyle': '->', 'color': 'gray'})
    ax.set_xlim(0, 100)
    ax.set_ylim(0, e_b * 1.15)
    ax.grid(alpha=0.3)
    ax.set_xlabel(r'Std. dev. relative prediction error reduction rate $R_\sigma$ (%)')
    ax.set_ylabel(r'NU absolute prediction error $E_{\mathrm{NU},i}$ (%p)')
    ax.legend(loc='upper right', fontsize=FONT_SIZES['text'] * scale * 0.9)

    fig.subplots_adjust(left=0.12, right=0.96, bottom=0.14, top=0.96)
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
                    'Draw the wafer-level NU absolute prediction error over the std. dev. error reduction rate.',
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
