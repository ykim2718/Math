#!/usr/bin/env python3
"""Split R2_all of a wafer CSV into the between-wafer R2_avgw and the within-wafer R2_dev.

The CSV holds one wafer per row with columns true_p1..true_pN, pred_p1..pred_pN and pred_avg (the direct prediction of
the wafer average). The script prints the sums of squares, the between-wafer variance fraction f = N SST_avgw / SST_all, R2_all, R2_avgw for
both wafer average predictions (the mean of the location predictions and pred_avg), R2_dev, the two error contributions
(their sum is 1 - R2_all), the two error fractions (their sum is 1), and R2_all of the location predictions reconciled to
pred_avg.

Changelog:
    0.1.0  error contributions replace the shares; error fractions and the reconciled R2_all added.
"""
__author__ = 'yRocket'
__version__ = "0.1.0+20261203"  # Semantic Versioning: Major.Minor.Patch+YYYYMMDD

import argparse
import pathlib
import sys

import numpy as np
import pandas as pd

__all__ = ['load', 'decompose']


def load(csv_path: pathlib.Path = None) -> tuple:
    """Return (y, y_hat, y_hat_w) arrays of shape (M, N), (M, N) and (M,) read from csv_path."""
    if csv_path is None:
        raise ValueError('csv_path is required.')
    frame = pd.read_csv(csv_path)
    true_cols = sorted([c for c in frame.columns if c.startswith('true_p')], key=lambda c: int(c[6:]))
    pred_cols = sorted([c for c in frame.columns if c.startswith('pred_p')], key=lambda c: int(c[6:]))
    if not true_cols or [c[5:] for c in true_cols] != [c[5:] for c in pred_cols] or 'pred_avg' not in frame:
        raise ValueError(f"need matching true_p*/pred_p* columns and pred_avg: {list(frame.columns)}")
    y, y_hat = frame[true_cols].to_numpy(float), frame[pred_cols].to_numpy(float)
    if np.isnan(y).any() or np.isnan(y_hat).any() or frame['pred_avg'].isna().any():
        raise ValueError('the CSV has missing values.')
    return y, y_hat, frame['pred_avg'].to_numpy(float)


def decompose(y: np.ndarray = None, y_hat: np.ndarray = None, y_hat_w: np.ndarray = None) -> dict:
    """Return the sums of squares, f, the R2 values, the error contributions and fractions, and the reconciled R2_all."""
    if y is None or y_hat is None or y_hat_w is None:
        raise ValueError('y, y_hat and y_hat_w are all required.')
    if y.ndim != 2 or y.shape != y_hat.shape or y_hat_w.shape != (y.shape[0],):
        raise ValueError(f"shape mismatch: {y.shape=}, {y_hat.shape=}, {y_hat_w.shape=}")
    n = y.shape[1]
    y_wafer = y.mean(axis=1)
    y_hat_mean = y_hat.mean(axis=1)    # wafer average prediction taken as the mean of the location predictions
    sst_all = ((y - y.mean()) ** 2).sum()
    sst_avgw = ((y_wafer - y.mean()) ** 2).sum()
    sst_dev = ((y - y_wafer[:, None]) ** 2).sum()
    if min(sst_all, sst_avgw, sst_dev) <= 0:
        raise ValueError(f"an SST is not positive: {sst_all=}, {sst_avgw=}, {sst_dev=}")
    sse_dev = (((y - y_wafer[:, None]) - (y_hat - y_hat_mean[:, None])) ** 2).sum()
    f = n * sst_avgw / sst_all
    r2_avgw_mean = 1 - ((y_wafer - y_hat_mean) ** 2).sum() / sst_avgw
    r2_dev = 1 - sse_dev / sst_dev
    sse_all = ((y - y_hat) ** 2).sum()
    if sse_all <= 0:
        raise ValueError(f"the error fractions need SSE_all > 0: {sse_all=}")
    sse_avgw_mean = ((y_wafer - y_hat_mean) ** 2).sum()
    y_hat_rec = y_hat - y_hat_mean[:, None] + y_hat_w[:, None]    # location predictions reconciled to y_hat_w
    return {'SST_all': sst_all, 'SST_avgw': sst_avgw, 'SST_dev': sst_dev, 'SSE_all': ((y - y_hat) ** 2).sum(),
            'SSE_avgw_mean': ((y_wafer - y_hat_mean) ** 2).sum(), 'SSE_avgw_direct': ((y_wafer - y_hat_w) ** 2).sum(),
            'SSE_dev': sse_dev, 'f': f, 'R2_all': 1 - ((y - y_hat) ** 2).sum() / sst_all,
            'R2_avgw_mean': r2_avgw_mean, 'R2_avgw_direct': 1 - ((y_wafer - y_hat_w) ** 2).sum() / sst_avgw,
            'R2_dev': r2_dev, 'contribution_between': f * (1 - r2_avgw_mean),
            'contribution_within': (1 - f) * (1 - r2_dev), 'fraction_between': n * sse_avgw_mean / sse_all,
            'fraction_within': sse_dev / sse_all, 'R2_all_reconciled': 1 - ((y - y_hat_rec) ** 2).sum() / sst_all}


parser = argparse.ArgumentParser(prog=pathlib.Path(__file__).name,
                                 description=f"{pathlib.Path(__file__).name} {__version__}: "
                                             f"split R2_all into between-wafer R2_avgw and within-wafer R2_dev.")
parser.add_argument('-v', '--version', action='version', version=f"%(prog)s {__version__}")
parser.add_argument('csv', type=pathlib.Path, nargs='?',
                    default=pathlib.Path(__file__).resolve().parent.parent / 'data' / 'u0_actuals_and_predictions.csv',
                    help='input CSV')

if __name__ == '__main__':
    args = parser.parse_args()
    result = decompose(*load(args.csv))
    for key, value in result.items():
        print(f"{key:20s} {value:.4f}")
    rhs = result['f'] * result['R2_avgw_mean'] + (1 - result['f']) * result['R2_dev']
    print(f"{'identity rhs':20s} {rhs:.4f}")
    sys.exit(0)
