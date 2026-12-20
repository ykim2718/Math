#!/usr/bin/env python3
"""Reproduce the tables of the NU case study (nu-prediction-model-improvement-case-study-ko.md) from the test dataset.

The test dataset holds the 13-site measured thickness y_p1..y_p13 and the Proposed predicted thickness
pred_p1..pred_p13 of 44 wafers. The wafer mean mu and standard deviation sigma are the mean and the sample
standard deviation (ddof = 1) of the 13 sites, and NU = 100 sigma / mu (%). The Baseline predicts the constants
BASELINE_MU and BASELINE_SIGMA for every wafer. The NU error of wafer i is E_i = |sigma_c / mu_a - NU_i| when mu is
taken from a and sigma from c (a, c in {true, Baseline, Proposed}), and D = Q_q of E_i uses the linear interpolation
of numpy ('linear', Hyndman-Fan type 7).

Printed tables:
    Table 4   D^(b), D^(p), Delta D, R and the Shapley contributions phi_mu, phi_sigma of Eqs. (C1), (C2)
    Table 5   relative errors e_mu, e_sigma of both models
    Table 17  P95 D^(p) after the LOOCV linear recalibration sigma~ = a + b sigma^ (section 8.1)
    Table 19  R split into the sigma and mu contributions of Eq. (C4)
    Table 20  P95 D^(p) and R when mu or sigma of the Proposed is replaced by the true value or recalibrated
    Table 21  each model's D^(m) split into mu and sigma contributions against the true values
    Table 22  sigma improvement effect against the true values vs between the models
"""
__author__ = 'yRocket'
__version__ = "0.1.0+20261220"  # Semantic Versioning: Major.Minor.Patch+YYYYMMDD

import argparse
import csv
import pathlib
import sys

import numpy as np

__all__ = ['load_dataset', 'representative_error', 'shapley_between', 'shapley_against_truth',
           'loocv_recalibration', 'report']

SITES: int = 13
BASELINE_MU: float = 617.13
BASELINE_SIGMA: float = 10.77
QUANTILES: tuple = (0.50, 0.75, 0.90, 0.95, 0.99, 'mean')
SHAPLEY_QUANTILES: tuple = (0.50, 0.90, 0.95, 0.99, 'mean')


def load_dataset(path: pathlib.Path = None) -> dict:
    """Return the true, Baseline and Proposed (mu, sigma) of every wafer and the true NU (%)."""
    if path is None:
        raise ValueError('path is required.')
    with open(path, encoding='utf-8-sig', newline='') as file:
        rows = list(csv.DictReader(file))
    y = np.array([[float(row[f'y_p{k}']) for k in range(1, SITES + 1)] for row in rows])
    p = np.array([[float(row[f'pred_p{k}']) for k in range(1, SITES + 1)] for row in rows])
    mu, sigma = y.mean(axis=1), y.std(axis=1, ddof=1)
    return {'t': (mu, sigma),
            'b': (np.full_like(mu, BASELINE_MU), np.full_like(mu, BASELINE_SIGMA)),
            'p': (p.mean(axis=1), p.std(axis=1, ddof=1)),
            'nu': 100.0 * sigma / mu}


def summarize(errors: np.ndarray = None, q=None) -> float:
    """Return Q_q of the wafer errors, or their mean when q is 'mean'."""
    return float(errors.mean()) if q == 'mean' else float(np.percentile(errors, 100.0 * q))


def representative_error(data: dict = None, a: str = None, c: str = None, q=None, sigma: np.ndarray = None) -> float:
    """Return D(mu^a, sigma^c) at q; sigma overrides sigma^c when given."""
    mu_a = data[a][0]
    sigma_c = data[c][1] if sigma is None else sigma
    return summarize(errors=np.abs(100.0 * sigma_c / mu_a - data['nu']), q=q)


def shapley_between(data: dict = None, q=None) -> tuple:
    """Return (phi_mu, phi_sigma) of Delta D from the Baseline to the Proposed, Eqs. (C1), (C2) of [1]."""
    d00, d11 = representative_error(data, 'b', 'b', q), representative_error(data, 'p', 'p', q)
    d10, d01 = representative_error(data, 'p', 'b', q), representative_error(data, 'b', 'p', q)
    return 0.5 * ((d10 - d00) + (d11 - d01)), 0.5 * ((d01 - d00) + (d11 - d10))


def shapley_against_truth(data: dict = None, m: str = None, q=None) -> dict:
    """Return D^(m), D(mu*, sigma^m), D(mu^m, sigma*) and the split of D^(m) against the true values."""
    d_m = representative_error(data, m, m, q)
    d_true_mu = representative_error(data, 't', m, q)
    d_true_sigma = representative_error(data, m, 't', q)
    phi_sigma = 0.5 * (d_true_mu + d_m - d_true_sigma)
    phi_mu = 0.5 * (d_true_sigma + d_m - d_true_mu)
    return {'D': d_m, 'D_true_mu': d_true_mu, 'D_true_sigma': d_true_sigma, 'phi_mu': phi_mu, 'phi_sigma': phi_sigma}


def loocv_recalibration(data: dict = None) -> tuple:
    """Return the LOOCV recalibrated sigma~ of the Proposed and the ranges of a and b (section 8.1)."""
    sigma_true, sigma_hat = data['t'][1], data['p'][1]
    recalibrated, coefficients = np.empty_like(sigma_hat), []
    for i in range(sigma_hat.size):
        keep = np.arange(sigma_hat.size) != i
        b, a = np.polyfit(sigma_hat[keep], sigma_true[keep], 1)
        recalibrated[i] = a + b * sigma_hat[i]
        coefficients.append((a, b))
    coefficients = np.array(coefficients)
    return recalibrated, coefficients[:, 0], coefficients[:, 1]


def label(q=None) -> str:
    return '평균' if q == 'mean' else f'{q:.2f}'


def report(data: dict = None) -> str:
    """Return the tables as markdown text."""
    lines = []
    d_b = {q: representative_error(data, 'b', 'b', q) for q in QUANTILES}
    d_p = {q: representative_error(data, 'p', 'p', q) for q in QUANTILES}
    phi = {q: shapley_between(data, q) for q in SHAPLEY_QUANTILES}

    lines += ['Table 4. D_NU and Shapley decomposition by q (%p)', '',
              '| q | D^(b) | D^(p) | Delta D | R | phi_mu | phi_sigma |', '|---|---|---|---|---|---|---|']
    for q in QUANTILES:
        cells = [f'{phi[q][0]:+.3f}', f'{phi[q][1]:+.3f}'] if q in phi else ['', '']
        lines.append(f'| {label(q)} | {d_b[q]:.3f} | {d_p[q]:.3f} | {d_p[q] - d_b[q]:+.3f} | '
                     f'{100 * (1 - d_p[q] / d_b[q]):.1f} % | ' + ' | '.join(cells) + ' |')

    lines += ['', 'Table 5. Relative errors of mu and sigma (%)', '', '| item | Baseline | Proposed |', '|---|---|---|']
    e = {m: (100 * (data[m][0] / data['t'][0] - 1), 100 * (data[m][1] / data['t'][1] - 1)) for m in 'bp'}
    lines.append(f"| e_mu mean / sd | {e['b'][0].mean():+.2f} / {e['b'][0].std(ddof=0):.2f} | "
                 f"{e['p'][0].mean():+.2f} / {e['p'][0].std(ddof=0):.2f} |")
    lines.append(f"| abs(e_mu) P95 | {np.percentile(abs(e['b'][0]), 95):.2f} | {np.percentile(abs(e['p'][0]), 95):.2f} |")
    lines.append(f"| e_sigma mean / sd | {e['b'][1].mean():+.2f} / {e['b'][1].std(ddof=0):.2f} | "
                 f"{e['p'][1].mean():+.2f} / {e['p'][1].std(ddof=0):.2f} |")
    lines.append(f"| abs(e_sigma) mean | {abs(e['b'][1]).mean():.1f} | {abs(e['p'][1]).mean():.1f} |")

    recalibrated, a, b = loocv_recalibration(data)
    d_recal = {q: representative_error(data, 'p', 'p', q, sigma=recalibrated) for q in (0.95, 0.99)}
    lines += ['', 'Table 17. LOOCV linear recalibration of sigma', '',
              f'a range {a.min():.2f}-{a.max():.2f}, b range {b.min():.3f}-{b.max():.3f}, '
              f'P95 D^(p) {d_recal[0.95]:.3f} %p, P99 D^(p) {d_recal[0.99]:.3f} %p']

    lines += ['', 'Table 19. Split of R into sigma and mu contributions', '',
              '| q | D^(b) | phi_sigma | phi_mu | sigma contribution | mu contribution | R |', '|---|---|---|---|---|---|---|']
    for q in SHAPLEY_QUANTILES:
        lines.append(f'| {label(q)} | {d_b[q]:.3f} | {phi[q][1]:+.3f} | {phi[q][0]:+.3f} | '
                     f'{-100 * phi[q][1] / d_b[q]:.1f} % | {-100 * phi[q][0] / d_b[q]:.1f} % | '
                     f'{100 * (1 - d_p[q] / d_b[q]):.1f} % |')

    q = 0.95
    cases = {'current': d_p[q], 'mu true': representative_error(data, 't', 'p', q),
             'sigma true': representative_error(data, 'p', 't', q), 'sigma recalibration (LOOCV)': d_recal[q]}
    lines += ['', 'Table 20. P95 R when the sigma or mu prediction changes', '', '| Proposed | P95 D^(p) | P95 R |', '|---|---|---|']
    for name, value in cases.items():
        lines.append(f'| {name} | {value:.3f} | {100 * (1 - value / d_b[q]):.1f} % |')

    lines += ['', "Table 21. Split of each model's error against the true values (%p)", '',
              '| q | model | D^(m) | D(mu*, sigma^m) | D(mu^m, sigma*) | phi_mu^(m) | phi_sigma^(m) | sigma share |',
              '|---|---|---|---|---|---|---|---|']
    split = {(q, m): shapley_against_truth(data, m, q) for q in SHAPLEY_QUANTILES for m in 'bp'}
    for q in SHAPLEY_QUANTILES:
        for m, name in (('b', 'Baseline'), ('p', 'Proposed')):
            s = split[(q, m)]
            lines.append(f"| {label(q)} | {name} | {s['D']:.3f} | {s['D_true_mu']:.3f} | {s['D_true_sigma']:.3f} | "
                         f"{s['phi_mu']:.3f} | {s['phi_sigma']:.3f} | {100 * s['phi_sigma'] / s['D']:.1f} % |")

    lines += ['', 'Table 22. sigma improvement effect (%p)', '',
              '| q | phi_sigma^(b) | phi_sigma^(p) | difference | / D^(b) | -phi_sigma | / D^(b) |', '|---|---|---|---|---|---|---|']
    for q in SHAPLEY_QUANTILES:
        sb, sp = split[(q, 'b')]['phi_sigma'], split[(q, 'p')]['phi_sigma']
        lines.append(f'| {label(q)} | {sb:.3f} | {sp:.3f} | {sb - sp:.3f} | {100 * (sb - sp) / d_b[q]:.1f} % | '
                     f'{-phi[q][1]:.3f} | {-100 * phi[q][1] / d_b[q]:.1f} % |')
    return '\n'.join(lines)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=f"{pathlib.Path(__file__).name} {__version__}\n"
                    'Reproduce the tables of the NU case study from the test dataset.',
        formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('-v', '--version', action='version', version=__version__)
    parser.add_argument('--data', type=pathlib.Path,
                        default=pathlib.Path(__file__).resolve().parent.parent / 'data' / 'test_actual_and_predictions.csv',
                        help='test dataset CSV (default: ../data/test_actual_and_predictions.csv)')
    args = parser.parse_args()
    if not args.data.is_file():
        parser.error(f"--data is not a file: {args.data}")
    return args


if __name__ == '__main__':
    arguments = parse_args()
    sys.stdout.reconfigure(encoding='utf-8')
    print(report(data=load_dataset(path=arguments.data)))
