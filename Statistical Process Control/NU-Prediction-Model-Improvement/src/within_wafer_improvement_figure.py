#!/usr/bin/env python3
"""Draw the representative NU prediction error D^(p) = Q_q of the proposed model over the reduction rate
R_sigma of the standard deviation relative prediction error (RPE), when only the within-wafer prediction is improved (Appendix E).

M wafers are sampled with a fixed seed: NU_true ~ U[2, 4] %, e_mu ~ N(MU_MEAN, MU_SD) shared by both models (eq. (E1)),
e_sigma_b ~ N(SIGMA_MEAN, SIGMA_SD); an RPE of -1 or less is redrawn. Each wafer follows eq. (E4), E_i^(p) = NU_true |(1 - R_sigma) e_sigma_b - e_mu| / (1 + e_mu),
and the wafers are summarized by Q_q of eq. (E5) with the linear interpolation of Appendix A (numpy 'linear').
D^(b), the value at R_sigma = 0, is drawn as a dashed line; the minimizer R_sigma,q* of eq. (E15) is found on a grid
and marked by an arrow whose head touches the minimum of the Proposed line.

The second figure checks the numerical implementation of the upper bound of Delta D, eq. (33), on the same wafers (Appendix E.6). B_mu and B_(sigma^2) are the
largest |e_mu,i| and |e_sigma^2,i| of the wafers at each R_sigma, eqs. (E16) and (E17). The check is repeated on
CHECK_SEEDS simulated test datasets, and a violation of the bound raises an error.

Changelog:
    0.5.0  an RPE of -1 or less is redrawn, so the predicted mean and standard deviation stay positive
    0.4.0  upper bound of Delta D for any U_(sigma^2) >= 0, eqs. (29), (30) of the renumbered document
    0.3.0  split of the gap between the bound and Delta D into three replacements (Table E4)
    0.2.0  second figure and check of the upper bound of Delta D, eq. (29)
"""
__author__ = 'yRocket'
__version__ = "0.5.2+20261223"  # Semantic Versioning: Major.Minor.Patch+YYYYMMDD

import argparse
import pathlib
import sys

import numpy as np
from matplotlib import pyplot as plt
from matplotlib.colors import TABLEAU_COLORS
from matplotlib.transforms import Bbox

__all__ = ['sample_rpe', 'sample_wafers', 'nu_error', 'quantile_curve', 'summary', 'content_bbox', 'save_smaller', 'draw_figure',
           'bound_curve', 'gap_parts', 'check_bound', 'draw_bound_figure']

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
BOUND_FILE_STEM: str = 'delta-d-upper-bound'
R_TABLE: tuple = (0.0, 0.25, 0.50, 0.75, 0.90, 1.0)     # rows of Tables E3 and E4
CHECK_SEEDS: int = 1000
CHECK_GRID: int = 101
TOLERANCE: float = 1e-12              # floating-point tolerance of the inequality, fraction


def sample_rpe(rng: np.random.Generator = None, mean: float = None, sd: float = None, size: int = None) -> np.ndarray:
    """Return size RPEs from N(mean, sd^2), redrawing every value of -1 or less until it exceeds -1."""
    if any(value is None for value in (rng, mean, sd, size)):
        raise ValueError('rng, mean, sd and size are all required.')
    if mean <= -1:
        raise ValueError(f"mean must exceed -1: {mean=}")
    values = rng.normal(mean, sd, size=size)
    while np.any(values <= -1):
        outside = values <= -1
        values[outside] = rng.normal(mean, sd, size=int(outside.sum()))
    return values


def sample_wafers(m: int = None, seed: int = None) -> tuple:
    """Return (nu_true, e_mu, e_sigma_b), each of length m, sampled with the given seed."""
    if m is None or seed is None:
        raise ValueError('m and seed are both required.')
    rng = np.random.default_rng(seed)
    nu_true = rng.uniform(*NU_RANGE, size=m)
    e_mu = sample_rpe(rng=rng, mean=MU_MEAN, sd=MU_SD, size=m)
    e_sigma_b = sample_rpe(rng=rng, mean=SIGMA_MEAN, sd=SIGMA_SD, size=m)
    return nu_true, e_mu, e_sigma_b


def nu_error(nu_true: np.ndarray = None, e_mu: np.ndarray = None, e_sigma_b: np.ndarray = None,
             r_sigma: float = None) -> np.ndarray:
    """Return E_i^(p) of every wafer at r_sigma, eq. (E4)."""
    if any(value is None for value in (nu_true, e_mu, e_sigma_b, r_sigma)):
        raise ValueError('nu_true, e_mu, e_sigma_b and r_sigma are all required.')
    return nu_true * np.abs((1.0 - r_sigma) * e_sigma_b - e_mu) / (1.0 + e_mu)


def quantile_curve(wafers: tuple = None, q: float = None, r_grid: np.ndarray = None) -> np.ndarray:
    """Return D^(p) = Q_q of E_i^(p) over the wafers at every R_sigma of r_grid, eq. (E5)."""
    if wafers is None or q is None or r_grid is None:
        raise ValueError('wafers, q and r_grid are all required.')
    if not 0.0 <= q <= 1.0:
        raise ValueError('q must lie in [0, 1].')
    return np.array([np.quantile(nu_error(*wafers, r_sigma=r), q, method='linear') for r in np.atleast_1d(r_grid)])


def summary(wafers: tuple = None, q: float = None, r_sigma: float = None) -> dict:
    """Return D^(b), D^(p), Delta D, R at r_sigma and R_sigma,q* with its D^(p), all in fractions."""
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
    """Draw D^(p) over R_sigma, save the smaller of SVG and PNG, and return its path."""
    if output_folder is None:
        raise ValueError('output_folder is required.')
    output_folder.mkdir(parents=True, exist_ok=True)
    scale = FIGSIZE[0] / REFERENCE_WIDTH
    plt.rcParams.update({'font.size': FONT_SIZES['text'] * scale, 'axes.labelsize': FONT_SIZES['axis_label'] * scale})
    fig, ax = plt.subplots(figsize=FIGSIZE)

    s = summary(wafers=sample_wafers(m=M, seed=SEED), q=Q, r_sigma=R_EXAMPLE)
    d_curve, d_b, d_ex = s['d_curve'] * 100, s['d_b'] * 100, s['d_p'] * 100      # %p
    r_opt, d_opt = s['r_opt'], s['d_opt'] * 100

    ax.axhline(d_b, color='gray', linestyle='--', linewidth=1.5, label=r'Baseline $D^{(b)}$')
    ax.plot(s['r_grid'] * 100, d_curve, color=COLORS[2], linewidth=2.5, label=r'Proposed $D^{(p)}$')
    ax.plot(R_EXAMPLE * 100, d_ex, 'o', color='black', markersize=8)
    ax.annotate(f"$R_\\sigma$ = {R_EXAMPLE * 100:g} %\nBaseline {d_b:#.4g} %p\nProposed {d_ex:#.4g} %p\n"
                f"Change {d_ex - d_b:+#.4g} %p ({s['r_nu'] * 100:#.4g} %)",
                xy=(R_EXAMPLE * 100, d_ex), xytext=(-170, -110), textcoords='offset points',
                fontsize=FONT_SIZES['text_box'] * scale * 0.9,
                bbox={'boxstyle': 'round', 'facecolor': 'white', 'edgecolor': 'gray'},
                arrowprops={'arrowstyle': '->', 'color': 'gray'})
    # the arrow head touches the minimum of the Proposed line at R_sigma,q*
    ax.annotate(rf"$R^*_{{\sigma,q}}$ = {r_opt * 100:.1f} %", xy=(r_opt * 100, d_opt), xytext=(r_opt * 100, d_opt + d_b * 0.15),
                ha='center', va='bottom', color='steelblue', fontsize=FONT_SIZES['text_box'] * scale * 0.9,
                arrowprops={'arrowstyle': '-|>', 'color': 'steelblue', 'linewidth': 1.5, 'shrinkB': 0})
    ax.set_xlim(0, 100)
    ax.set_ylim(0, d_b * 1.15)
    ax.grid(alpha=0.3)
    ax.set_title(f"M = {M} simulated wafers, q = {Q:.2f}", fontsize=FONT_SIZES['text'] * scale)
    ax.set_xlabel(r'Std. dev. RPE reduction rate $R_\sigma$ (%)')
    ax.set_ylabel(r'$D^{(p)} = Q_q$ of NU APE (%p)')
    ax.legend(loc='upper right', fontsize=FONT_SIZES['text'] * scale * 0.9)

    fig.subplots_adjust(left=0.12, right=0.96, bottom=0.14, top=0.92)
    return save_smaller(fig=fig, output_folder=output_folder, stem=FILE_STEM)


def save_smaller(fig: plt.Figure = None, output_folder: pathlib.Path = None, stem: str = None) -> pathlib.Path:
    """Save fig as SVG and PNG with equal margins, keep the smaller file, and return its path."""
    if fig is None or output_folder is None or not stem:
        raise ValueError('fig, output_folder and stem are all required.')
    margin = max(FONT_SIZES.values()) * FIGSIZE[0] / REFERENCE_WIDTH / 72.0    # inch; the largest text size on all four sides
    bbox = content_bbox(fig=fig, margin=margin)
    paths = []
    for fmt in FORMATS:
        path = output_folder / f"{stem}.{fmt}"
        fig.savefig(path, dpi=DPI, bbox_inches=bbox)
        paths.append(path)
    plt.close(fig)
    kept = min(paths, key=lambda path: path.stat().st_size)
    for path in paths:
        if path != kept:
            path.unlink()
    return kept


def bound_curve(wafers: tuple = None, q: float = None, r_grid: np.ndarray = None) -> dict:
    """Return Delta D and its upper bound of eq. (33) over r_grid, with B_mu (E16) and B_(sigma^2) (E17), all in fractions."""
    if wafers is None or q is None or r_grid is None:
        raise ValueError('wafers, q and r_grid are all required.')
    nu_true, e_mu, e_sigma_b = wafers
    r_grid = np.atleast_1d(r_grid)
    d_b = float(np.quantile(nu_error(*wafers, r_sigma=0.0), q, method='linear'))
    ratio = 1.0 + (1.0 - r_grid[:, None]) * e_sigma_b[None, :]                  # predicted over true std. dev.
    if np.any(ratio < 0):
        raise ValueError('every e_sigma must be at least -1 so that the predicted standard deviation is not negative.')
    errors = nu_true * np.abs(ratio - 1.0 - e_mu) / (1.0 + e_mu)
    delta = np.quantile(errors, q, axis=1, method='linear') - d_b
    b_mu = float(np.max(np.abs(e_mu)))
    b_variance = np.max(np.abs(ratio ** 2 - 1.0), axis=1)
    if b_mu >= 1:
        raise ValueError(f"eq. (33) needs B_mu < 1: {b_mu=}")
    q_nu = float(np.quantile(nu_true, q, method='linear'))
    b_sigma = np.maximum(1.0 - np.sqrt(np.maximum(1.0 - b_variance, 0.0)), np.sqrt(1.0 + b_variance) - 1.0)   # eq. (26)
    bound = (b_sigma + b_mu) / (1.0 - b_mu) * q_nu - d_b
    return {'r_grid': r_grid, 'delta': delta, 'bound': bound, 'b_mu': b_mu, 'b_variance': b_variance, 'd_b': d_b, 'q_nu': q_nu}


def gap_parts(wafers: tuple = None, q: float = None, r_sigma: float = None) -> dict:
    """Split bound - Delta D at r_sigma by replacing the terms of E_i^(p) in the order (B4), (B5), maxima; all in fractions."""
    if wafers is None or q is None or r_sigma is None:
        raise ValueError('wafers, q and r_sigma are all required.')
    nu_true, e_mu, e_sigma_b = wafers
    c = bound_curve(wafers=wafers, q=q, r_grid=np.array([r_sigma]))
    size = np.abs((1.0 - r_sigma) * e_sigma_b) + np.abs(e_mu)
    steps = [float(np.quantile(values, q, method='linear')) for values in
             (nu_error(*wafers, r_sigma=r_sigma), nu_true * size / (1.0 + e_mu), nu_true * size / (1.0 - c['b_mu']))]
    steps.append(float(c['bound'][0]) + c['d_b'])                               # NU Upper Bound, eq. (B7)
    parts = np.diff(steps)
    return {'cancellation': parts[0], 'denominator': parts[1], 'maximum': parts[2], 'gap': steps[-1] - steps[0]}


def check_bound(seeds: range = None, m: int = None, q: float = None) -> dict:
    """Check Delta D <= bound on one simulated test dataset per seed; raise if any point violates it."""
    if seeds is None or m is None or q is None:
        raise ValueError('seeds, m and q are all required.')
    r_grid = np.linspace(0.0, 1.0, CHECK_GRID)
    gaps, violations, b_mu, b_variance = [], 0, 0.0, 0.0
    for seed in seeds:
        c = bound_curve(wafers=sample_wafers(m=m, seed=seed), q=q, r_grid=r_grid)
        gap = c['bound'] - c['delta']
        violations += int(np.sum(gap < -TOLERANCE))
        gaps.append(float(gap.min()))
        b_mu, b_variance = max(b_mu, c['b_mu']), max(b_variance, float(c['b_variance'].max()))
    if violations:
        raise ArithmeticError(f"eq. (33) is violated at {violations} points.")
    return {'datasets': len(gaps), 'points': len(gaps) * CHECK_GRID, 'violations': violations, 'min_gap': min(gaps),
            'b_mu': b_mu, 'b_variance': b_variance}


def draw_bound_figure(output_folder: pathlib.Path = None) -> tuple:
    """Draw Delta D and its upper bound of eq. (33) over R_sigma; return the figure path and the R_sigma from which the bound is negative."""
    if output_folder is None:
        raise ValueError('output_folder is required.')
    output_folder.mkdir(parents=True, exist_ok=True)
    scale = FIGSIZE[0] / REFERENCE_WIDTH
    plt.rcParams.update({'font.size': FONT_SIZES['text'] * scale, 'axes.labelsize': FONT_SIZES['axis_label'] * scale})
    c = bound_curve(wafers=sample_wafers(m=M, seed=SEED), q=Q, r_grid=np.linspace(0.0, 1.0, GRID))
    negative = np.flatnonzero(c['bound'] < 0)
    if negative.size == 0:
        raise ValueError('the upper bound is never negative, so the figure has no point to mark.')
    r_zero = float(c['r_grid'][negative[0]])

    fig, ax = plt.subplots(figsize=FIGSIZE)
    ax.axhline(0, color='gray', linestyle='--', linewidth=1.5)
    ax.plot(c['r_grid'] * 100, c['bound'] * 100, color=COLORS[1], linewidth=2.5, label=r'Upper bound on $\Delta D$, Eq. (33)')
    ax.plot(c['r_grid'] * 100, c['delta'] * 100, color=COLORS[2], linewidth=2.5, label=r'Actual $\Delta D$')
    ax.annotate(f"Bound < 0 from\n$R_\\sigma$ = {r_zero * 100:.1f} %", xy=(r_zero * 100, 0), xytext=(r_zero * 100, 0.45),
                ha='center', va='bottom', color='steelblue', fontsize=FONT_SIZES['text_box'] * scale * 0.9,
                arrowprops={'arrowstyle': '-|>', 'color': 'steelblue', 'linewidth': 1.5, 'shrinkB': 0})
    ax.set_xlim(0, 100)
    ax.grid(alpha=0.3)
    ax.set_title(f"M = {M} simulated wafers, q = {Q:.2f}", fontsize=FONT_SIZES['text'] * scale)
    ax.set_xlabel(r'Std. dev. RPE reduction rate $R_\sigma$ (%)')
    ax.set_ylabel(r'$\Delta D$ (%p)')
    ax.legend(loc='upper right', fontsize=FONT_SIZES['text'] * scale * 0.9)
    fig.subplots_adjust(left=0.12, right=0.96, bottom=0.14, top=0.92)
    return save_smaller(fig=fig, output_folder=output_folder, stem=BOUND_FILE_STEM), r_zero


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=f"{pathlib.Path(__file__).name} {__version__}\n"
                    'Draw the representative NU prediction error Q_q over the std. dev. error reduction rate,\n'
                    'and check the upper bound of Delta D, eq. (33).',
        formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('-v', '--version', action='version', version=__version__)
    parser.add_argument('--output-folder', type=pathlib.Path, help='folder that receives the figures')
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
    table = bound_curve(wafers=sample_wafers(m=M, seed=SEED), q=Q, r_grid=np.array(R_TABLE))
    print(f"B_mu {table['b_mu']:#.4g}, Q_q of NU_true {table['q_nu'] * 100:#.4g} %, D^(b) {table['d_b'] * 100:#.4g} %p")
    for row in zip(table['r_grid'], table['b_variance'], table['bound'] * 100, table['delta'] * 100):
        print('R_sigma {:.2f}  B_(sigma^2) {:#.4g}  bound {:+#.4g} %p  Delta D {:+#.4g} %p'.format(*row))
    sample = sample_wafers(m=M, seed=SEED)
    print(f"e_mu and e_sigma_b of the same sign: {np.mean(sample[1] * sample[2] > 0) * 100:.0f} % of the wafers")
    for r in R_TABLE:
        p = {name: value * 100 for name, value in gap_parts(wafers=sample, q=Q, r_sigma=r).items()}
        print(f"R_sigma {r:.2f}  cancellation {p['cancellation']:#.4g}  denominator {p['denominator']:#.4g}  "
              f"maximum {p['maximum']:#.4g}  gap {p['gap']:#.4g} %p")
    saved, r_negative = draw_bound_figure(output_folder=arguments.output_folder)
    print(f"bound < 0 from R_sigma = {r_negative * 100:.1f} %\nsaved {saved}")
    check = check_bound(seeds=range(1, CHECK_SEEDS + 1), m=M, q=Q)
    print(f"check: {check['datasets']} datasets, {check['points']} points, {check['violations']} violations, "
          f"min gap {check['min_gap'] * 100:#.4g} %p, "
          f"max B_mu {check['b_mu']:#.4g}, max B_(sigma^2) {check['b_variance']:#.4g}")
