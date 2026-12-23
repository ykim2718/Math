#!/usr/bin/env python3
"""Draw the figures of the NU case study (nu-prediction-model-improvement-case-study-ko.md) from the test dataset.

Figures:
    case-study-d-vs-q.svg        D^(b) and D^(p) over q, Eq. (12) of [1] (section 9.1)
    case-study-e-sigma-by-wafer.svg  e_sigma^(b) and e_sigma^(p) of every wafer, Eq. (16) of [1] (section 6.1)
    case-study-recalibration.svg  OLS line of sigma on sigma^(p) and sigma^(p) before and after the linear recalibration (section 7.2)
    case-study-bound-vs-b-variance.svg  upper bound on Delta D, Eq. (35) of [1] minus D^(b), over B_(sigma^2) at the measured B_mu, with its
                                 value for the Proposed and the actual Delta D of the Proposed before and after the linear recalibration (section 8.3)
    case-study-d-vs-r-sigma.svg  P95 D^(p)(R_sigma) from the measured Baseline errors with Eqs. (E1), (E3) of [1],
                                 with the measured D^(p), its equivalent R_sigma and R_sigma* of Eq. (E11) (Appendix C)

The dataset and the Baseline constants are those of nu_case_study_analysis.py.

Changelog:
    0.6.0  figure of the linear recalibration
    0.5.0  figure of e_sigma by wafer
    0.4.0  one curve of the NU Improvement Bound, Eq. (30) of the renumbered [1], with its value for the Proposed
    0.3.0  bound of Eq. (31) of [1] over U_(sigma^2) > 1 in the figure of the NU Improvement Bound
    0.2.0  figure of the NU Improvement Bound over U_(sigma^2)
"""
__author__ = 'yRocket'
__version__ = "0.6.0+20261223"  # Semantic Versioning: Major.Minor.Patch+YYYYMMDD

import argparse
import pathlib
import sys

import numpy as np
from matplotlib import pyplot as plt

from nu_case_study_analysis import bound_check, change_bound, load_dataset, loocv_recalibration, representative_error
from within_wafer_improvement_figure import content_bbox

__all__ = ['relative_errors', 'curve_over_r_sigma', 'draw_d_vs_q', 'draw_e_sigma_by_wafer', 'draw_recalibration',
           'draw_bound_vs_b_variance', 'draw_d_vs_r_sigma']

FIGSIZE: tuple = (8.0, 5.0)
FONT_SIZE: float = 12.0   # points
Q: float = 0.95
B_VARIANCE_MAX: float = 2.0   # right end of the B_(sigma^2) axis
Q_GRID: np.ndarray = np.linspace(0.0, 1.0, 201)
R_GRID: np.ndarray = np.linspace(0.0, 1.0, 1001)
BASELINE_COLOR, PROPOSED_COLOR, MEASURED_COLOR = 'gray', 'royalblue', 'darkorange'
RECALIBRATED_COLOR: str = 'seagreen'


def relative_errors(data: dict = None, m: str = None) -> tuple:
    """Return e_mu^(m), e_sigma^(m) of every wafer, Eqs. (15), (16) of [1]."""
    (mu, sigma), (mu_hat, sigma_hat) = data['t'], data[m]
    return mu_hat / mu - 1.0, sigma_hat / sigma - 1.0


def curve_over_r_sigma(data: dict = None, q: float = None) -> np.ndarray:
    """Return D^(p)(R_sigma) on R_GRID with e_mu^(p) = e_mu^(b) and e_sigma^(p) = (1 - R_sigma) e_sigma^(b)."""
    e_mu, e_sigma = relative_errors(data, 'b')
    nu = data['nu']
    return np.array([np.percentile(nu * np.abs((1.0 - r) * e_sigma - e_mu) / (1.0 + e_mu), 100.0 * q) for r in R_GRID])


def save(fig: plt.Figure = None, path: pathlib.Path = None) -> pathlib.Path:
    """Save fig as SVG cropped to its drawn content."""
    fig.savefig(path, bbox_inches=content_bbox(fig=fig, margin=FONT_SIZE / 72.0))
    plt.close(fig)
    return path


def draw_d_vs_q(data: dict = None, folder: pathlib.Path = None) -> pathlib.Path:
    """Draw D^(b) and D^(p) over q and mark q = Q."""
    d_b = np.array([representative_error(data, 'b', 'b', q) for q in Q_GRID])
    d_p = np.array([representative_error(data, 'p', 'p', q) for q in Q_GRID])
    b_q, p_q = representative_error(data, 'b', 'b', Q), representative_error(data, 'p', 'p', Q)
    fig, ax = plt.subplots(figsize=FIGSIZE)
    ax.plot(Q_GRID, d_b, color=BASELINE_COLOR, linestyle='--', linewidth=2, label=r'Baseline $D^{(b)}$')
    ax.plot(Q_GRID, d_p, color=PROPOSED_COLOR, linewidth=2, label=r'Proposed $D^{(p)}$')
    ax.plot([Q, Q], [b_q, p_q], 'o', color=MEASURED_COLOR, markersize=8,
            label=f"q = {Q:.4g}: {b_q:.4g} → {p_q:.4g} %p ($R$ = {100 * (1 - p_q / b_q):.4g} %)")
    ax.set_xlim(0, 1)
    ax.set_ylim(0, None)
    ax.grid(alpha=0.3)
    ax.set_title(f"Test dataset, {data['nu'].size} wafers", fontsize=FONT_SIZE)
    ax.set_xlabel('$q$')
    ax.set_ylabel(r'$D^{(m)} = Q_q(\{E_i^{(m)}\}_{i=1}^{M})$ (%p)')
    ax.legend(loc='upper left', fontsize=FONT_SIZE * 0.9)
    fig.subplots_adjust(left=0.11, right=0.97, bottom=0.12, top=0.92)
    return save(fig, folder / 'case-study-d-vs-q.svg')


def draw_e_sigma_by_wafer(data: dict = None, folder: pathlib.Path = None) -> pathlib.Path:
    """Draw e_sigma^(b) and e_sigma^(p) of every wafer, sorted by e_sigma^(p)."""
    e_b, e_p = 100 * relative_errors(data, 'b')[1], 100 * relative_errors(data, 'p')[1]
    order, rank = np.argsort(e_p), np.arange(1, e_p.size + 1)

    def legend_label(name: str, m: str, e: np.ndarray) -> str:
        return f"{name} (mean {e.mean():+.4g} %, max $|e_{{\\sigma,i}}^{{({m})}}|$ {np.abs(e).max():.4g} %)".replace('-', '−')

    fig, ax = plt.subplots(figsize=FIGSIZE)
    ax.axhline(0, color='black', linewidth=1)
    ax.plot(rank, e_b[order], 's', color=BASELINE_COLOR, markersize=6, label=legend_label('Baseline', 'b', e_b))
    ax.vlines(rank, 0, e_p[order], color=PROPOSED_COLOR, linewidth=1.5, alpha=0.5)
    ax.plot(rank, e_p[order], 'o', color=PROPOSED_COLOR, markersize=7, label=legend_label('Proposed', 'p', e_p))
    ax.set_xlim(0, e_p.size + 1)
    ax.set_ylim(-90, 90)
    if max(np.abs(e_b).max(), np.abs(e_p).max()) > 90:
        raise ValueError(f"an e_sigma is outside the figure: {np.abs(e_b).max()=}, {np.abs(e_p).max()=}")
    ax.grid(alpha=0.3)
    ax.set_title(f"Test dataset, {e_p.size} wafers", fontsize=FONT_SIZE)
    ax.set_xlabel(r'Wafer, sorted by $e_{\sigma,i}^{(p)}$')
    ax.set_ylabel(r'Std. dev. RPE $e_{\sigma,i}^{(m)}$ (%)')
    ax.legend(loc='upper left', fontsize=FONT_SIZE * 0.9)
    fig.subplots_adjust(left=0.12, right=0.97, bottom=0.15, top=0.92)
    return save(fig, folder / 'case-study-e-sigma-by-wafer.svg')


def draw_recalibration(data: dict = None, folder: pathlib.Path = None) -> pathlib.Path:
    """Draw (a) the OLS line of sigma on sigma^(p) and (b) the move of every wafer from sigma^(p) to sigma~ = a + b sigma^(p)."""
    sigma, hat = data['t'][1], data['p'][1]
    b, a = np.polyfit(hat, sigma, 1)
    tilde, fixed = a + b * hat, a / (1.0 - b)
    end = 60.0
    if max(sigma.max(), hat.max(), tilde.max()) > end:
        raise ValueError(f"a sigma is outside the figure: {sigma.max()=}, {hat.max()=}, {tilde.max()=}")
    line = np.array([0.0, end])
    fig, axes = plt.subplots(1, 2, figsize=(12.0, 6.8))
    for ax in axes:
        ax.plot(line, line, color='black', linestyle='--', linewidth=1.2, label='Prediction = measurement')
        ax.set_xlim(0, end)
        ax.set_ylim(0, end)
        ax.set_aspect('equal')
        ax.grid(alpha=0.3)
        ax.set_ylabel(r'Measured $\sigma_i$')
    axes[0].plot(hat, sigma, 'o', color=PROPOSED_COLOR, markersize=6, alpha=0.8, label=r'Before, $\hat{\sigma}_i^{(p)}$')
    axes[0].plot(line, a + b * line, color=RECALIBRATED_COLOR, linewidth=2, label=f"OLS line, $a$ = {a:.4g}, $b$ = {b:.4g}")
    axes[0].plot(fixed, fixed, 'D', color=MEASURED_COLOR, markersize=8, label=f"$a/(1-b)$ = {fixed:.4g}")
    axes[0].set_xlabel(r'Predicted $\hat{\sigma}_i^{(p)}$')
    axes[1].hlines(sigma, np.minimum(hat, tilde), np.maximum(hat, tilde), color='gray', linewidth=1, alpha=0.7)
    axes[1].plot(hat, sigma, 'o', color=PROPOSED_COLOR, markersize=6, markerfacecolor='white', label=r'Before, $\hat{\sigma}_i^{(p)}$')
    axes[1].plot(tilde, sigma, 'o', color=RECALIBRATED_COLOR, markersize=6, label=r'After, $\tilde{\sigma}_i = a + b\,\hat{\sigma}_i^{(p)}$')
    axes[1].set_xlabel(r'Predicted $\hat{\sigma}_i^{(p)}$ or $\tilde{\sigma}_i$')
    for ax, name in zip(axes, ('(a)', '(b)')):
        ax.legend(loc='upper left', fontsize=FONT_SIZE * 0.9)
        ax.text(0.5, -0.15, name, transform=ax.transAxes, ha='center', va='top')
    fig.subplots_adjust(left=0.07, right=0.98, bottom=0.17, top=0.97, wspace=0.18)
    print(f"mean: sigma {sigma.mean():.4g}, sigma^ {hat.mean():.4g}, sigma~ {tilde.mean():.4g}; SD: sigma {sigma.std(ddof=1):.4g}, "
          f"sigma^ {hat.std(ddof=1):.4g}, sigma~ {tilde.std(ddof=1):.4g}; reduced wafers {(tilde < hat).sum()}, raised {(tilde > hat).sum()}; "
          f"largest {hat.max():.4g} -> {tilde[hat.argmax()]:.4g}, measured {sigma[hat.argmax()]:.4g}, {data['wafer'][hat.argmax()]}; "
          f"closer to sigma {(np.abs(tilde - sigma) < np.abs(hat - sigma)).sum()}")
    return save(fig, folder / 'case-study-recalibration.svg')


def draw_bound_vs_b_variance(data: dict = None, folder: pathlib.Path = None) -> pathlib.Path:
    """Draw the upper bound on Delta D over B_(sigma^2) at the measured B_mu and the actual Delta D of the Proposed."""
    before, after = bound_check(data, Q), bound_check(data, Q, sigma=loocv_recalibration(data)[0])
    if max(before['b_variance'], after['b_variance']) > B_VARIANCE_MAX:
        raise ValueError(f"a variance RPE is outside the figure: {before['b_variance']=}, {after['b_variance']=}")
    d_b, b_mu = representative_error(data, 'b', 'b', Q), before['b_mu']
    u = np.linspace(0.0, B_VARIANCE_MAX, 1001)
    bound = [change_bound(nu=data['nu'], q=Q, b_variance=x, b_mu=b_mu, d_baseline=d_b) for x in u]
    fig, ax = plt.subplots(figsize=FIGSIZE)
    ax.axhline(0, color=BASELINE_COLOR, linestyle='--', linewidth=1.5)
    ax.plot(100 * u, bound, color=PROPOSED_COLOR, linewidth=2, label=f"Upper bound on $\\Delta D$, $B_\\mu$ = {100 * b_mu:.4g} %")
    ax.plot(100 * before['break_even'], 0, 'o', color=PROPOSED_COLOR, markersize=8,
            label=f"Bound = 0 at $B_{{\\sigma^2}}$ = {100 * before['break_even']:.4g} %")
    ax.plot(100 * before['b_variance'], before['bound'], 's', color=PROPOSED_COLOR, markersize=9,
            label=f"Bound, Proposed ({before['bound']:+.4g} %p)")
    ax.plot(100 * before['b_variance'], before['delta'], 's', color=MEASURED_COLOR, markersize=9,
            label=f"Actual $\\Delta D$, Proposed ({before['delta']:+.4g} %p)")
    ax.plot(100 * after['b_variance'], after['delta'], 'D', color=RECALIBRATED_COLOR, markersize=8,
            label=f"Actual $\\Delta D$, recalibrated ({after['delta']:+.4g} %p)")
    ax.set_xlim(0, 100 * B_VARIANCE_MAX)
    ax.grid(alpha=0.3)
    ax.set_title(f"Test dataset, {data['nu'].size} wafers, q = {Q:.4g}", fontsize=FONT_SIZE)
    ax.set_xlabel(r'Largest variance RPE $B_{\sigma^2}$ (%)')
    ax.set_ylabel(r'$\Delta D$ (%p)')
    ax.legend(loc='lower right', fontsize=FONT_SIZE * 0.8)
    fig.subplots_adjust(left=0.11, right=0.96, bottom=0.13, top=0.92)
    return save(fig, folder / 'case-study-bound-vs-b-variance.svg')


def draw_d_vs_r_sigma(data: dict = None, folder: pathlib.Path = None) -> pathlib.Path:
    """Draw P95 D^(p)(R_sigma), the measured D^(b), D^(p), the equivalent R_sigma and R_sigma*."""
    curve = curve_over_r_sigma(data, Q)
    d_b, d_p = representative_error(data, 'b', 'b', Q), representative_error(data, 'p', 'p', Q)
    k_opt = int(np.argmin(curve))
    k_eq = int(np.argmin(np.abs(curve[:k_opt + 1] - d_p)))
    fig, ax = plt.subplots(figsize=FIGSIZE)
    ax.axhline(d_b, color=BASELINE_COLOR, linestyle='--', linewidth=1.5, label=f"Baseline $D^{{(b)}}$ = {d_b:.4g} %p")
    ax.axhline(d_p, color=MEASURED_COLOR, linestyle=':', linewidth=2, label=f"Proposed measured $D^{{(p)}}$ = {d_p:.4g} %p")
    ax.plot(R_GRID * 100, curve, color=PROPOSED_COLOR, linewidth=2, label=r'$D^{(p)}(R_\sigma)$ by (E1), (E3)')
    ax.plot(R_GRID[k_eq] * 100, curve[k_eq], 'D', color=MEASURED_COLOR, markersize=8,
            label=f"Equivalent $R_\\sigma$ = {R_GRID[k_eq] * 100:.4g} %")
    ax.plot(R_GRID[k_opt] * 100, curve[k_opt], 'o', color=PROPOSED_COLOR, markersize=9,
            label=f"$R_\\sigma^*$ = {R_GRID[k_opt] * 100:.4g} %, $D^{{(p)}}$ = {curve[k_opt]:.4g} %p (E11)")
    ax.set_xlim(0, 100)
    ax.set_ylim(0, d_b * 1.15)
    ax.grid(alpha=0.3)
    ax.set_title(f"Test dataset, {data['nu'].size} wafers, q = {Q:.4g}", fontsize=FONT_SIZE)
    ax.set_xlabel(r'Std. dev. RPE reduction rate $R_\sigma$ (%)')
    ax.set_ylabel(f"$D^{{(p)}}$ at P{Q * 100:.0f} (%p)")
    ax.legend(loc='lower left', fontsize=FONT_SIZE * 0.85)
    fig.subplots_adjust(left=0.11, right=0.97, bottom=0.12, top=0.92)
    print(f"D^(b) {d_b:.4g}, D^(p) {d_p:.4g}, D^(p)(100 %) {curve[-1]:.4g}, equivalent R_sigma {R_GRID[k_eq] * 100:.4g} %, "
          f"R_sigma* {R_GRID[k_opt] * 100:.4g} % with D^(p) {curve[k_opt]:.4g}")
    return save(fig, folder / 'case-study-d-vs-r-sigma.svg')


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=f"{pathlib.Path(__file__).name} {__version__}\nDraw the figures of the NU case study.",
        formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('-v', '--version', action='version', version=__version__)
    here = pathlib.Path(__file__).resolve().parent
    parser.add_argument('--data', type=pathlib.Path, default=here.parent / 'data' / 'test_actual_and_predictions.csv',
                        help='test dataset (default: ../data/test_actual_and_predictions.csv)')
    parser.add_argument('--output-folder', type=pathlib.Path,
                        default=here.parent / 'nu-prediction-model-improvement-case-study_fig',
                        help='folder that receives the figures (default: ../nu-prediction-model-improvement-case-study_fig)')
    return parser.parse_args()


if __name__ == '__main__':
    arguments = parse_args()
    plt.rcParams.update({'font.size': FONT_SIZE, 'svg.hashsalt': 'nu-case-study'})
    arguments.output_folder.mkdir(parents=True, exist_ok=True)
    dataset = load_dataset(arguments.data)
    for saved in (draw_d_vs_q(dataset, arguments.output_folder), draw_e_sigma_by_wafer(dataset, arguments.output_folder),
                  draw_recalibration(dataset, arguments.output_folder), draw_bound_vs_b_variance(dataset, arguments.output_folder),
                  draw_d_vs_r_sigma(dataset, arguments.output_folder)):
        print(f"saved {saved}")
    sys.exit(0)
