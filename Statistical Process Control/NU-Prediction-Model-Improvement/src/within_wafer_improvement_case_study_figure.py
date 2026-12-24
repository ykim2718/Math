#!/usr/bin/env python3
"""Draw the representative NU prediction error D^(p) = Q_q of the proposed model over the reduction rate
R_sigma of the standard deviation relative prediction error (RPE), when only the within-wafer prediction is improved
(within-wafer-improvement-case-study.md). Eqs. (1) to (11) are those of within-wafer-improvement-case-study.md.

M wafers are sampled with a fixed seed: NU_true ~ U[2, 4] %, e_mu ~ N(MU_MEAN, MU_SD) shared by both models (eq. (1)),
e_sigma_b ~ N(SIGMA_MEAN, SIGMA_SD); an RPE of -1 or less is redrawn. Each wafer follows eq. (5), E_i^(p) = NU_true |(1 - R_sigma) e_sigma_b - e_mu| / (1 + e_mu),
and the wafers are summarized by Q_q of eq. (6) with the linear interpolation (numpy 'linear').
The minimizer R_sigma,q* of eq. (8) is found on a grid and marked by an arrow whose head touches the minimum of the line.

At R_sigma = R_sigma,q*, ratio_table gives the NU Upper Bound T(kappa) of eqs. (9) to (11) and the GMI, D^(b) - T(kappa),
at the target standard deviation ratios KAPPA_TABLE, with the same mean thickness on every wafer.

The shift figure (Fig 2) shows, at each ratio of KAPPA_TABLE, how far eq. (10) moves each predicted standard deviation and the RPE size that follows.

The second figure checks the numerical implementation of the GMI, eq. (31), on the same wafers
(eqs. (31), (33) and (34) are those of nu-prediction-model-improvement.md): Delta D <= A - D^(b) = -I_min.
B_(mu,i) and B_(sigma,i) are the RPE sizes of each wafer at each R_sigma, and A is Q_q of the wafer bounds A_i, eqs. (33) and (34).
The check is repeated on CHECK_SEEDS simulated test datasets, and a violation of the bound raises an error.

Changelog:
    0.9.0  the shift figure draws every ratio of KAPPA_TABLE, now 0.8 and 0.6; KAPPA_SHIFT removed
    0.8.0  third figure, the move of each predicted standard deviation toward the mean at 0.8
    0.7.0  ratio_table, the NU Upper Bound T(kappa) at the target standard deviation ratios; Fig 1 shows D^(p) only
    0.6.0  the upper bound of Delta D uses wafer-wise RPE bounds, eqs. (33), (34); the gap is split into two replacements
    0.5.0  an RPE of -1 or less is redrawn, so the predicted mean and standard deviation stay positive
    0.4.0  upper bound of Delta D for any U_(sigma^2) >= 0, eqs. (29), (30) of the renumbered document
    0.3.0  split of the gap between the bound and Delta D into three replacements (Table E4, removed in 0.6.0)
    0.2.0  second figure and check of the upper bound of Delta D, eq. (29)
"""
__author__ = 'yRocket'
__version__ = "0.9.0+20261224"  # Semantic Versioning: Major.Minor.Patch+YYYYMMDD

import argparse
import pathlib
import sys

import numpy as np
from matplotlib import pyplot as plt
from matplotlib.colors import TABLEAU_COLORS
from matplotlib.transforms import Bbox

__all__ = ['sample_rpe', 'sample_wafers', 'nu_error', 'quantile_curve', 'summary', 'ratio_prediction', 'ratio_table', 'content_bbox', 'save_smaller', 'draw_figure', 'draw_shift_figure',
           'wafer_limits', 'bound_curve', 'gap_parts', 'check_bound', 'draw_bound_figure']

FIGSIZE: tuple = (8.0, 5.5)
REFERENCE_WIDTH: float = 8.0     # the width FONT_SIZES were chosen for
FONT_SIZES: dict = {'text': 12.0, 'axis_label': 14.0, 'text_box': 12.0}  # points
DPI: int = 300
SEED: int = 1
M: int = 100
NU_RANGE: tuple = (0.02, 0.04)        # NU_true ~ U[2, 4] %
NU_RANGE_PERCENT: tuple = tuple(100 * v for v in NU_RANGE)
MU_MEAN, MU_SD = -0.03, 0.03          # e_mu ~ N(-3 %, 3 %)
SIGMA_MEAN, SIGMA_SD = -0.10, 0.10    # e_sigma_b ~ N(-10 %, 10 %)
Q: float = 0.95                       # q of Q_q
KAPPA_TABLE: tuple = (0.8, 0.6)  # target standard deviation ratios below the current one, in descending order
GRID: int = 1001
COLORS: list = list(TABLEAU_COLORS.values())
FORMATS: tuple = ('svg', 'png')
FILE_STEM: str = 'within-wafer-improvement'
SHIFT_FILE_STEM: str = 'standard-deviation-ratio-shift'
SHIFT_FIGSIZE: tuple = (10.0, 5.4)
SHIFT_COLORS: tuple = ('#0173b2', '#de8f05', '#029e73')   # current ratio, then KAPPA_TABLE; Seaborn colorblind
BOUND_FILE_STEM: str = 'delta-d-upper-bound'
R_TABLE: tuple = (0.0, 0.25, 0.50, 0.75, 0.90, 1.0)     # R_sigma of the printed check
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
    """Return E_i^(p) of every wafer at r_sigma, eq. (5)."""
    if any(value is None for value in (nu_true, e_mu, e_sigma_b, r_sigma)):
        raise ValueError('nu_true, e_mu, e_sigma_b and r_sigma are all required.')
    return nu_true * np.abs((1.0 - r_sigma) * e_sigma_b - e_mu) / (1.0 + e_mu)


def quantile_curve(wafers: tuple = None, q: float = None, r_grid: np.ndarray = None) -> np.ndarray:
    """Return D^(p) = Q_q of E_i^(p) over the wafers at every R_sigma of r_grid, eq. (6)."""
    if wafers is None or q is None or r_grid is None:
        raise ValueError('wafers, q and r_grid are all required.')
    if not 0.0 <= q <= 1.0:
        raise ValueError('q must lie in [0, 1].')
    return np.array([np.quantile(nu_error(*wafers, r_sigma=r), q, method='linear') for r in np.atleast_1d(r_grid)])


def summary(wafers: tuple = None, q: float = None) -> dict:
    """Return the curve of D^(p), D^(b) (the value at R_sigma = 0) and R_sigma,q* with its D^(p), all in fractions."""
    r_grid = np.linspace(0.0, 1.0, GRID)
    d_p = quantile_curve(wafers=wafers, q=q, r_grid=r_grid)
    k_opt = int(np.argmin(d_p))
    return {'r_grid': r_grid, 'd_curve': d_p, 'd_b': d_p[0], 'd_full': d_p[-1], 'r_opt': r_grid[k_opt], 'd_opt': d_p[k_opt]}


def ratio_prediction(nu_true: np.ndarray = None, e_sigma_b: np.ndarray = None, r_sigma: float = None,
                     kappa: float = None) -> tuple:
    """Return (kappa^(p), the predicted standard deviations over the common mean thickness) at kappa, eqs. (9) and (10).

    kappa None keeps the current ratio kappa^(p).
    """
    if nu_true is None or e_sigma_b is None or r_sigma is None:
        raise ValueError('nu_true, e_sigma_b and r_sigma are all required.')
    predicted = nu_true * (1.0 + (1.0 - r_sigma) * e_sigma_b)
    if np.ptp(nu_true) == 0 or np.ptp(predicted) == 0:
        raise ValueError('eq. (9) needs true and predicted standard deviations that differ between the wafers.')
    current = float(np.std(predicted) / np.std(nu_true))
    if kappa is None:
        return current, predicted
    if not 0.0 <= kappa <= current:
        raise ValueError(f"kappa must lie in [0, {current:.4g}]: {kappa=}")
    return current, predicted.mean() + kappa / current * (predicted - predicted.mean())


def ratio_table(wafers: tuple = None, q: float = None, r_sigma: float = None, kappas: tuple = None) -> list:
    """Return (kappa, T(kappa), D^(b) - T(kappa)) at the current ratio kappa^(p) and at every kappa, eqs. (9) to (11).

    Every wafer has the same mean thickness, so sigma_i is proportional to NU_true and nu_true stands for it.
    """
    if wafers is None or q is None or r_sigma is None or kappas is None:
        raise ValueError('wafers, q, r_sigma and kappas are all required.')
    nu_true, e_mu, e_sigma_b = wafers
    b_mu = np.abs(e_mu)
    if np.any(b_mu >= 1):
        raise ValueError(f"eq. (11) needs |e_mu| < 1: {b_mu.max()=}")
    current, _ = ratio_prediction(nu_true=nu_true, e_sigma_b=e_sigma_b, r_sigma=r_sigma)
    d_b = float(quantile_curve(wafers=wafers, q=q, r_grid=0.0)[0])
    rows = []
    for kappa in (current, *kappas):
        e_kappa = ratio_prediction(nu_true=nu_true, e_sigma_b=e_sigma_b, r_sigma=r_sigma, kappa=kappa)[1] / nu_true - 1.0
        bound = float(np.quantile(nu_true * (np.abs(e_kappa) + b_mu) / (1.0 - b_mu), q, method='linear'))
        rows.append((kappa, bound, d_b - bound))
    return rows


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

    s = summary(wafers=sample_wafers(m=M, seed=SEED), q=Q)
    d_curve, r_opt, d_opt = s['d_curve'] * 100, s['r_opt'], s['d_opt'] * 100      # %p, fraction, %p
    d_max = float(d_curve.max())

    ax.plot(s['r_grid'] * 100, d_curve, color=COLORS[2], linewidth=2.5)
    # the arrow head touches the minimum of the line at R_sigma,q*
    ax.annotate(rf"$R^*_{{\sigma,q}}$ = {r_opt * 100:.4g} %", xy=(r_opt * 100, d_opt), xytext=(r_opt * 100, d_opt + d_max * 0.15),
                ha='center', va='bottom', color='steelblue', fontsize=FONT_SIZES['text_box'] * scale * 0.9,
                arrowprops={'arrowstyle': '-|>', 'color': 'steelblue', 'linewidth': 1.5, 'shrinkB': 0})
    ax.set_xlim(0, 100)
    ax.set_ylim(0, d_max * 1.15)
    ax.grid(alpha=0.3)
    ax.set_title(f"M = {M} simulated wafers, q = {Q:.2f}", fontsize=FONT_SIZES['text'] * scale)
    ax.set_xlabel(r'Std. dev. RPE reduction rate $R_\sigma$ (%)')
    ax.set_ylabel(r'$D^{(p)} = Q_q$ of NU APE (%p)')

    fig.subplots_adjust(left=0.12, right=0.96, bottom=0.14, top=0.92)
    return save_smaller(fig=fig, output_folder=output_folder, stem=FILE_STEM)


def draw_shift_figure(output_folder: pathlib.Path = None) -> pathlib.Path:
    """Draw the predicted standard deviations and RPE sizes at kappa^(p) and KAPPA_TABLE over the true NU; return the path."""
    if output_folder is None:
        raise ValueError('output_folder is required.')
    output_folder.mkdir(parents=True, exist_ok=True)
    plt.rcParams.update({'font.size': FONT_SIZES['text'], 'axes.labelsize': FONT_SIZES['text']})
    wafers = sample_wafers(m=M, seed=SEED)
    nu_true, _, e_sigma_b = wafers
    r_opt = summary(wafers=wafers, q=Q)['r_opt']
    current, before = ratio_prediction(nu_true=nu_true, e_sigma_b=e_sigma_b, r_sigma=r_opt)
    predictions = [before] + [ratio_prediction(nu_true=nu_true, e_sigma_b=e_sigma_b, r_sigma=r_opt, kappa=kappa)[1]
                              for kappa in KAPPA_TABLE]
    x = nu_true * 100
    labels = [rf"$\kappa$ = {current:.4g} (current)"] + [rf"$\kappa$ = {kappa:g}" for kappa in KAPPA_TABLE]

    fig, (left, right) = plt.subplots(1, 2, figsize=SHIFT_FIGSIZE)
    left.plot(NU_RANGE_PERCENT, NU_RANGE_PERCENT, color='gray', linewidth=1.2, label='Predicted = true')
    left.axhline(before.mean() * 100, color='gray', linestyle='--', linewidth=1.2, label='Mean of the predictions')
    left.vlines(x, before * 100, predictions[-1] * 100, color='silver', linewidth=1.0, zorder=1)
    for values, color, label in zip(predictions, SHIFT_COLORS, labels, strict=True):
        left.scatter(x, values * 100, s=14, color=color, label=label, zorder=2)
        right.scatter(x, np.abs(values / nu_true - 1.0), s=14, color=color, label=label)
    left.set_ylabel('Predicted std. dev. / mean thickness (%)')
    right.set_ylabel(r'Size of the std. dev. RPE')
    for ax, name in ((left, '(a) Move toward the mean'), (right, '(b) Std. dev. RPE')):
        ax.set_xlabel(r'True NU (%)')
        ax.grid(alpha=0.3)
        ax.text(0.5, -0.2, name, transform=ax.transAxes, ha='center', va='top')
    left.legend(loc='upper left', fontsize=FONT_SIZES['text'] * 0.8)
    right.legend(loc='upper center', fontsize=FONT_SIZES['text'] * 0.8)
    fig.subplots_adjust(left=0.08, right=0.97, bottom=0.24, top=0.95, wspace=0.26)
    return save_smaller(fig=fig, output_folder=output_folder, stem=SHIFT_FILE_STEM)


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


def wafer_limits(wafers: tuple = None, r_grid: np.ndarray = None) -> np.ndarray:
    """Return A_i of eq. (33), one row per R_sigma, with the RPE sizes as B_(mu,i) and B_(sigma,i)."""
    if wafers is None or r_grid is None:
        raise ValueError('wafers and r_grid are both required.')
    nu_true, e_mu, e_sigma_b = wafers
    b_mu = np.abs(e_mu)
    if np.any(b_mu >= 1):
        raise ValueError(f"eq. (33) needs B_(mu,i) < 1: {b_mu.max()=}")
    b_sigma = np.abs((1.0 - np.atleast_1d(r_grid)[:, None]) * e_sigma_b[None, :])
    return nu_true * (b_sigma + b_mu) / (1.0 - b_mu)


def bound_curve(wafers: tuple = None, q: float = None, r_grid: np.ndarray = None) -> dict:
    """Return A of eq. (34), Delta D and its upper bound A - D^(b) = -I_min over r_grid, all in fractions."""
    if wafers is None or q is None or r_grid is None:
        raise ValueError('wafers, q and r_grid are all required.')
    r_grid = np.atleast_1d(r_grid)
    d_p = quantile_curve(wafers=wafers, q=q, r_grid=r_grid)
    d_b = float(quantile_curve(wafers=wafers, q=q, r_grid=0.0)[0])
    a = np.quantile(wafer_limits(wafers=wafers, r_grid=r_grid), q, axis=1, method='linear')
    return {'r_grid': r_grid, 'delta': d_p - d_b, 'bound': a - d_b, 'a': a, 'd_b': d_b}


def gap_parts(wafers: tuple = None, q: float = None, r_sigma: float = None) -> dict:
    """Split bound - Delta D at r_sigma by replacing the terms of E_i^(p) in the order (B4), (B5); all in fractions."""
    if wafers is None or q is None or r_sigma is None:
        raise ValueError('wafers, q and r_sigma are all required.')
    nu_true, e_mu, e_sigma_b = wafers
    size = np.abs((1.0 - r_sigma) * e_sigma_b) + np.abs(e_mu)
    steps = [float(np.quantile(values, q, method='linear')) for values in
             (nu_error(*wafers, r_sigma=r_sigma), nu_true * size / (1.0 + e_mu), wafer_limits(wafers=wafers, r_grid=r_sigma)[0])]
    parts = np.diff(steps)
    return {'cancellation': parts[0], 'denominator': parts[1], 'gap': steps[-1] - steps[0]}


def check_bound(seeds: range = None, m: int = None, q: float = None) -> dict:
    """Check Delta D <= bound on one simulated test dataset per seed; raise if any point violates it."""
    if seeds is None or m is None or q is None:
        raise ValueError('seeds, m and q are all required.')
    r_grid = np.linspace(0.0, 1.0, CHECK_GRID)
    gaps, violations = [], 0
    for seed in seeds:
        c = bound_curve(wafers=sample_wafers(m=m, seed=seed), q=q, r_grid=r_grid)
        gap = c['bound'] - c['delta']
        violations += int(np.sum(gap < -TOLERANCE))
        gaps.append(float(gap.min()))
    if violations:
        raise ArithmeticError(f"eq. (31) is violated at {violations} points.")
    return {'datasets': len(gaps), 'points': len(gaps) * CHECK_GRID, 'violations': violations, 'min_gap': min(gaps)}


def draw_bound_figure(output_folder: pathlib.Path = None) -> tuple:
    """Draw Delta D and its upper bound A - D^(b) = -I_min over R_sigma; return the figure path and the R_sigma from which the bound is negative."""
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
    ax.plot(c['r_grid'] * 100, c['bound'] * 100, color=COLORS[1], linewidth=2.5, label=r'Upper bound on $\Delta D$, $-I_{\mathrm{min}}$')
    ax.plot(c['r_grid'] * 100, c['delta'] * 100, color=COLORS[2], linewidth=2.5, label=r'Actual $\Delta D$')
    ax.annotate(f"Bound < 0 from\n$R_\\sigma$ = {r_zero * 100:.4g} %", xy=(r_zero * 100, 0), xytext=(r_zero * 100, 0.12),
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
                    'and check the upper bound of Delta D from the GMI, eq. (31).',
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
    print(f"saved {draw_shift_figure(output_folder=arguments.output_folder)}")
    best = summary(wafers=sample_wafers(m=M, seed=SEED), q=Q)
    print(f"R_sigma,q* {best['r_opt'] * 100:.4g} %  D^(p) {best['d_opt'] * 100:.4g} %p  at 100 % {best['d_full'] * 100:.4g} %p")
    for row in ratio_table(wafers=sample_wafers(m=M, seed=SEED), q=Q, r_sigma=best['r_opt'], kappas=KAPPA_TABLE):
        print('kappa {:.4g}  T(kappa) {:.4g} %p  GMI {:.4g} %p'.format(row[0], row[1] * 100, row[2] * 100))
    table = bound_curve(wafers=sample_wafers(m=M, seed=SEED), q=Q, r_grid=np.array(R_TABLE))
    print(f"D^(b) {table['d_b'] * 100:.4g} %p")
    for row in zip(table['r_grid'], table['a'] * 100, table['bound'] * 100, table['delta'] * 100):
        print('R_sigma {:.2f}  A {:.4g} %p  bound {:+.4g} %p  Delta D {:+.4g} %p'.format(*row))
    sample = sample_wafers(m=M, seed=SEED)
    print(f"e_mu and e_sigma_b of the same sign: {np.mean(sample[1] * sample[2] > 0) * 100:.0f} % of the wafers")
    for r in R_TABLE:
        p = {name: value * 100 for name, value in gap_parts(wafers=sample, q=Q, r_sigma=r).items()}
        print(f"R_sigma {r:.2f}  cancellation {p['cancellation']:.4g}  denominator {p['denominator']:.4g}  "
              f"gap {p['gap']:.4g} %p")
    saved, r_negative = draw_bound_figure(output_folder=arguments.output_folder)
    print(f"bound < 0 from R_sigma = {r_negative * 100:.4g} %\nsaved {saved}")
    check = check_bound(seeds=range(1, CHECK_SEEDS + 1), m=M, q=Q)
    print(f"check: {check['datasets']} datasets, {check['points']} points, {check['violations']} violations, "
          f"min gap {check['min_gap'] * 100:.4g} %p")
