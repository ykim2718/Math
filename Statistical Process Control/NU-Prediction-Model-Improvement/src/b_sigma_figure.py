#!/usr/bin/env python3
"""Draw B_sigma over B_(sigma^2), eq. (26) of nu-prediction-model-improvement.md (Fig 3).

B_sigma is 1 for every B_(sigma^2) from 1 to 3, so the inverse of eq. (26) is not unique there, and the largest
B_(sigma^2) at B_sigma = 1 is 3, eq. (28).
"""
__author__ = 'yRocket'
__version__ = "0.0.2+20261224"  # Semantic Versioning: Major.Minor.Patch+YYYYMMDD

import argparse
import pathlib

import numpy as np
from matplotlib import pyplot as plt

from within_wafer_improvement_case_study_figure import COLORS, FIGSIZE, FONT_SIZES, save_smaller

__all__ = ['sigma_bound', 'draw_sigma_bound']

B_VARIANCE_MAX: float = 8.0
FILE_STEM: str = 'b-sigma-vs-b-variance'


def sigma_bound(b_variance: np.ndarray = None) -> np.ndarray:
    """Return B_sigma for every B_(sigma^2) >= 0, eq. (26)."""
    if b_variance is None or np.any(np.asarray(b_variance) < 0):
        raise ValueError('b_variance is required and must not be negative.')
    b_variance = np.asarray(b_variance, dtype=float)
    return np.maximum(1.0 - np.sqrt(np.maximum(1.0 - b_variance, 0.0)), np.sqrt(1.0 + b_variance) - 1.0)


def draw_sigma_bound(output_folder: pathlib.Path = None) -> pathlib.Path:
    """Draw eq. (26) with the range where B_sigma = 1, save the smaller of SVG and PNG, and return its path."""
    if output_folder is None:
        raise ValueError('output_folder is required.')
    output_folder.mkdir(parents=True, exist_ok=True)
    plt.rcParams.update({'font.size': FONT_SIZES['text'], 'axes.labelsize': FONT_SIZES['axis_label']})
    x = np.unique(np.concatenate([np.linspace(0.0, 1.0, 401), np.linspace(1.0, B_VARIANCE_MAX, 401)]))
    fig, ax = plt.subplots(figsize=FIGSIZE)
    ax.axvspan(1.0, 3.0, color=COLORS[1], alpha=0.12, linewidth=0)
    ax.plot(x, sigma_bound(x), color=COLORS[0], linewidth=2.5)
    ax.plot([1.0, 3.0], sigma_bound([1.0, 3.0]), 'o', color=COLORS[1], markersize=8)
    ax.text(2.0, 1.08, r'$B_\sigma = 1$', ha='center', va='bottom', color=COLORS[1], fontsize=FONT_SIZES['axis_label'])
    ax.set_xlim(0, B_VARIANCE_MAX)
    ax.set_ylim(0, 2.1)
    ax.grid(alpha=0.3)
    ax.set_xlabel(r'Upper bound on the variance RPE $B_{\sigma^2}$')
    ax.set_ylabel(r'Upper bound on the std. dev. RPE $B_\sigma$')
    fig.subplots_adjust(left=0.12, right=0.95, bottom=0.14, top=0.94)
    return save_smaller(fig=fig, output_folder=output_folder, stem=FILE_STEM)


def parse_args() -> argparse.Namespace:
    """Parse the command line."""
    parser = argparse.ArgumentParser(description=f"{pathlib.Path(__file__).name} {__version__}\nDraw B_sigma over B_(sigma^2).",
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('-v', '--version', action='version', version=__version__)
    parser.add_argument('--output-folder', type=pathlib.Path, required=True, help='folder that receives the figure')
    return parser.parse_args()


if __name__ == '__main__':
    print(f"saved {draw_sigma_bound(output_folder=parse_args().output_folder)}")
