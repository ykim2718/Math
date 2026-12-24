#!/usr/bin/env python3
"""Draw the figures of the NU case study (nu-prediction-model-improvement-case-study-ko.md) from the test dataset.

Figures:
    case-study-e-sigma-by-wafer.svg  e_sigma^(b) and e_sigma^(p) of every wafer, Eq. (16) of [1] (section 6.1)

The dataset and the Baseline constants are those of nu_case_study_analysis.py.

Changelog:
    0.10.0  figures of D^(m) over q and of the upper bound on Delta D removed
    0.9.0  figure of D^(p)(R_sigma) removed
    0.8.0  linear recalibration removed
    0.7.0  symbols without a unit in Table 2 (R, e_sigma, B, R_sigma) drawn as plain numbers instead of %
    0.6.0  figure of the linear recalibration
    0.5.0  figure of e_sigma by wafer
    0.4.0  one curve of the NU Improvement Bound, Eq. (30) of the renumbered [1], with its value for the Proposed
    0.3.0  bound of Eq. (31) of [1] over U_(sigma^2) > 1 in the figure of the NU Improvement Bound
    0.2.0  figure of the NU Improvement Bound over U_(sigma^2)
"""
__author__ = 'yRocket'
__version__ = "0.10.0+20261224"  # Semantic Versioning: Major.Minor.Patch+YYYYMMDD

import argparse
import pathlib
import sys

import numpy as np
from matplotlib import pyplot as plt

from nu_case_study_analysis import load_dataset
from within_wafer_improvement_figure import content_bbox

__all__ = ['relative_errors', 'draw_e_sigma_by_wafer']

FIGSIZE: tuple = (8.0, 5.0)
FONT_SIZE: float = 12.0   # points
BASELINE_COLOR, PROPOSED_COLOR = 'gray', 'royalblue'


def relative_errors(data: dict = None, m: str = None) -> tuple:
    """Return e_mu^(m), e_sigma^(m) of every wafer, Eqs. (15), (16) of [1]."""
    (mu, sigma), (mu_hat, sigma_hat) = data['t'], data[m]
    return mu_hat / mu - 1.0, sigma_hat / sigma - 1.0


def save(fig: plt.Figure = None, path: pathlib.Path = None) -> pathlib.Path:
    """Save fig as SVG cropped to its drawn content."""
    fig.savefig(path, bbox_inches=content_bbox(fig=fig, margin=FONT_SIZE / 72.0))
    plt.close(fig)
    return path


def draw_e_sigma_by_wafer(data: dict = None, folder: pathlib.Path = None) -> pathlib.Path:
    """Draw e_sigma^(b) and e_sigma^(p) of every wafer, sorted by e_sigma^(p)."""
    e_b, e_p = relative_errors(data, 'b')[1], relative_errors(data, 'p')[1]
    order, rank = np.argsort(e_p), np.arange(1, e_p.size + 1)

    def legend_label(name: str, m: str, e: np.ndarray) -> str:
        return f"{name} (mean {e.mean():+.4g}, max $|e_{{\\sigma,i}}^{{({m})}}|$ {np.abs(e).max():.4g})".replace('-', '−')

    fig, ax = plt.subplots(figsize=FIGSIZE)
    ax.axhline(0, color='black', linewidth=1)
    ax.plot(rank, e_b[order], 's', color=BASELINE_COLOR, markersize=6, label=legend_label('Baseline', 'b', e_b))
    ax.vlines(rank, 0, e_p[order], color=PROPOSED_COLOR, linewidth=1.5, alpha=0.5)
    ax.plot(rank, e_p[order], 'o', color=PROPOSED_COLOR, markersize=7, label=legend_label('Proposed', 'p', e_p))
    ax.set_xlim(0, e_p.size + 1)
    ax.set_ylim(-0.9, 0.9)
    if max(np.abs(e_b).max(), np.abs(e_p).max()) > 0.9:
        raise ValueError(f"an e_sigma is outside the figure: {np.abs(e_b).max()=}, {np.abs(e_p).max()=}")
    ax.grid(alpha=0.3)
    ax.set_title(f"Test dataset, {e_p.size} wafers", fontsize=FONT_SIZE)
    ax.set_xlabel(r'Wafer, sorted by $e_{\sigma,i}^{(p)}$')
    ax.set_ylabel(r'Std. dev. RPE $e_{\sigma,i}^{(m)}$')
    ax.legend(loc='upper left', fontsize=FONT_SIZE * 0.9)
    fig.subplots_adjust(left=0.12, right=0.97, bottom=0.15, top=0.92)
    return save(fig, folder / 'case-study-e-sigma-by-wafer.svg')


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
    print(f"saved {draw_e_sigma_by_wafer(dataset, arguments.output_folder)}")
    sys.exit(0)
