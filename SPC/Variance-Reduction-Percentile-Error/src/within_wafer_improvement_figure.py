#!/usr/bin/env python3
"""Draw the representative NU prediction error D_NU = Q_q of the proposed model over the standard deviation
relative prediction error reduction rate R_sigma, when only the within-wafer prediction is improved (Appendix B).

M wafers are sampled with a fixed seed: NU_true ~ U[2, 4] %, e_mu ~ N(MU_MEAN, MU_SD) shared by both models (eq. (B1)),
e_sigma_b ~ N(SIGMA_MEAN, SIGMA_SD). Each wafer follows eq. (B4), E_p = NU_true |(1 - R_sigma) e_sigma_b - e_mu| / (1 + e_mu),
and the wafers are summarized by Q_q of eq. (B5) with the linear interpolation of Appendix A (numpy 'linear').
D_b, the value at R_sigma = 0, is drawn as a dashed line; the minimizer R_sigma,q* of eq. (B11) is found on a grid
and marked by an arrow pointing down at the x-axis, since it is an x position only.
"""
__author__ = 'yRocket'
__version__ = "0.1.0+20261218"  # Semantic Versioning: Major.Minor.Patch+YYYYMMDD

import argparse
import pathlib
import sys

import numpy as np
from matplotlib import pyplot as plt
from matplotlib.colors import TABLEAU_COLORS
from matplotlib.transforms import Bbox

__all__ = ['sample_wafers', 'nu_error', 'quantile_curve', 'summary', 'content_bbox', 'draw_figure']

FIGSIZE: tuple = (8.0, 5.5)
REFERENCE_WIDTH: float = 8.0     # the width FONT_SIZES were chosen for
FONT_SIZES: dict = {'text': 12.0, 'axis_label': 14.0, 'text_box': 12.0}  # points
DPI: int = 300
SEED: int = 1
M: int = 100
NU_RANGE: tuple = (0.02, 0.04)        # NU_true ~ U[2, 4] %
MU_MEAN, MU_SD = -0.03, 0.03          # e_mu ~ N(-3 %, 3 %)
SIGMA_MEAN, SIGMA_SD = -0.10, 0.10    # e_sigma_b ~ N(-10 %, 10 %)
Q: float = 0.95                       # q of Q_q, section 3.2
R_EXAMPLE: float = 0.50
GRID: int = 1001
COLORS: list = list(TABLEAU_COLORS.values())
FORMATS: tuple = ('svg', 'png')
FILE_STEM: str = 'within-wafer-improvement'


def sample_wafers(m: int = None, seed: int = None) -> tuple:
    """Return (nu_true, e_mu, e_sigma_b), each of length m, sampled with the given seed."""
    if m is None or seed is None:
        raise ValueError('m and seed are both required.')
    rng = np.random.default_rng(seed)
    nu_true = rng.uniform(*NU_RANGE, size=m)
    e_mu = rng.normal(MU_MEAN, MU_SD, size=m)
    e_sigma_b = rng.normal(SIGMA_MEAN, SIGMA_SD, size=m)
    if np.any(e_mu <= -1):
        raise ValueError('every e_mu must exceed -1 so that the predicted mean is positive.')
    return nu_true, e_mu, e_sigma_b


def nu_error(nu_true: np.ndarray = None, e_mu: np.ndarray = None, e_sigma_b: np.ndarray = None,
             r_sigma: float = None) -> np.ndarray:
    """Return E_p of every wafer at r_sigma, eq. (B4)."""
    if any(value is None for value in (nu_true, e_mu, e_sigma_b, r_sigma)):
        raise ValueError('nu_true, e_mu, e_sigma_b and r_sigma are all required.')
    return nu_true * np.abs((1.0 - r_sigma) * e_sigma_b - e_mu) / (1.0 + e_mu)


def quantile_curve(wafers: tuple = None, q: float = None, r_grid: np.ndarray = None) -> np.ndarray:
    """Return D_p = Q_q of E_p over the wafers at every R_sigma of r_grid, eq. (B5)."""
    if wafers is None or q is None or r_grid is None:
        raise ValueError('wafers, q and r_grid are all required.')
    if not 0.0 <= q <= 1.0:
        raise ValueError('q must lie in [0, 1].')
    return np.array([np.quantile(nu_error(*wafers, r_sigma=r), q, method='linear') for r in np.atleast_1d(r_grid)])


def summary(wafers: tuple = None, q: float = None, r_sigma: float = None) -> dict:
    """Return D_b, D_p, Delta D, R_NU at r_sigma and R_sigma,q* with its D_p, all in fractions."""
    r_grid = np.linspace(0.0, 1.0, GRID)
    d_p = quantile_curve(wafers=wafers, q=q, r_grid=r_grid)
    d_b = d_p[0]
    d_r = float(quantile_curve(wafers=wafers, q=q, r_grid=r_sigma)[0])
    k_opt = int(np.argmin(d_p))
    return {'r_grid': r_grid, 'd_curve': d_p, 'd_b': d_b, 'd_p': d_r, 'delta': d_r - d_b,
            'r_nu': 1.0 - d_r / d_b if d_b > 0 else np.nan, 'r_opt': r_grid[k_opt], 'd_opt': d_p[k_opt]}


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
    """Draw D_p over R_sigma, save the smaller of SVG and PNG, and return its path."""
    if output_folder is None:
        raise ValueError('output_folder is required.')
    output_folder.mkdir(parents=True, exist_ok=True)
    scale = FIGSIZE[0] / REFERENCE_WIDTH
    plt.rcParams.update({'font.size': FONT_SIZES['text'] * scale, 'axes.labelsize': FONT_SIZES['axis_label'] * scale})
    fig, ax = plt.subplots(figsize=FIGSIZE)

    s = summary(wafers=sample_wafers(m=M, seed=SEED), q=Q, r_sigma=R_EXAMPLE)
    d_curve, d_b, d_ex = s['d_curve'] * 100, s['d_b'] * 100, s['d_p'] * 100      # %p
    r_opt, d_opt = s['r_opt'], s['d_opt'] * 100

    ax.axhline(d_b, color='gray', linestyle='--', linewidth=1.5, label=r'Baseline $D^{(b)}_{\mathrm{NU}}$')
    ax.plot(s['r_grid'] * 100, d_curve, color=COLORS[2], linewidth=2.5, label=r'Proposed $D^{(p)}_{\mathrm{NU}}$')
    ax.plot(R_EXAMPLE * 100, d_ex, 'o', color='black', markersize=8)
    ax.annotate(f"$R_\\sigma$ = {R_EXAMPLE * 100:g} %\nBaseline {d_b:.3f} %p\nProposed {d_ex:.3f} %p\n"
                f"Change {d_ex - d_b:+.3f} %p ({s['r_nu'] * 100:.1f} %)",
                xy=(R_EXAMPLE * 100, d_ex), xytext=(-170, -110), textcoords='offset points',
                fontsize=FONT_SIZES['text_box'] * scale * 0.9,
                bbox={'boxstyle': 'round', 'facecolor': 'white', 'edgecolor': 'gray'},
                arrowprops={'arrowstyle': '->', 'color': 'gray'})
    # R_sigma,q* is an x position only: an arrow inside the axes points down at it on the x-axis
    ax.annotate(rf"$R^*_{{\sigma,q}}$ = {r_opt * 100:.1f} %", xy=(r_opt * 100, 0), xytext=(r_opt * 100, d_b * 0.12),
                ha='center', va='bottom', color='steelblue', fontsize=FONT_SIZES['text_box'] * scale * 0.9,
                arrowprops={'arrowstyle': '-|>', 'color': 'steelblue', 'linewidth': 1.5})
    ax.set_xlim(0, 100)
    ax.set_ylim(0, d_b * 1.15)
    ax.grid(alpha=0.3)
    ax.set_title(f"M = {M} simulated wafers, q = {Q:.2f}", fontsize=FONT_SIZES['text'] * scale)
    ax.set_xlabel(r'Std. dev. relative prediction error reduction rate $R_\sigma$ (%)')
    ax.set_ylabel(r'$D_{\mathrm{NU}} = Q_q$ of NU absolute prediction error (%p)')
    ax.legend(loc='upper right', fontsize=FONT_SIZES['text'] * scale * 0.9)

    fig.subplots_adjust(left=0.12, right=0.96, bottom=0.14, top=0.92)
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
                    'Draw the representative NU prediction error Q_q over the std. dev. error reduction rate.',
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
