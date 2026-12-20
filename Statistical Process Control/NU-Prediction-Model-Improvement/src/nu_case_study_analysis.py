#!/usr/bin/env python3
"""Reproduce the tables of the NU case study (nu-prediction-model-improvement-case-study-ko.md) from the test dataset.

The test dataset holds the 13-site measured thickness p1..p13 and the Proposed predicted thickness
pred_p1..pred_p13 of 44 wafers. The wafer mean mu and standard deviation sigma are the mean and the sample
standard deviation (ddof = 1) of the 13 sites, and NU = 100 sigma / mu (%). The Baseline predicts the constants
BASELINE_MU and BASELINE_SIGMA for every wafer. The NU error of wafer i is E_i = |sigma_c / mu_a - NU_i| when mu is
taken from a and sigma from c (a, c in {true, Baseline, Proposed}), and D = Q_q of E_i uses the linear interpolation
of numpy ('linear', Hyndman-Fan type 7).

Printed tables:
    Table 4   D^(b), D^(p), Delta D and R by q, with the 95 % CI of R from a paired bootstrap of the wafers
    Table 5   relative errors e_mu, e_sigma of both models
    Table 14  each model's D^(m) split into phi_sigma^(m), phi_mu^(m) against the true values, Eqs. (C1)-(C5) of [1],
              and R split into the sigma and mu contributions (%p) of Eq. (C6) of [1]
    Table 15  P95 D^(p) and R when mu or sigma of the Proposed is replaced by the true value or recalibrated
    Table 19  P95 D^(p) after the LOOCV linear recalibration sigma~ = a + b sigma^ (section 9.1)
    Table 20  linearity check of the recalibration: quadratic term, LOOCV of degree 1 and 2, binned residuals
    Table C1  P95 D^(p) when e_sigma^(p) is scaled by (1 - r_sigma), and the r_sigma that reaches a target T
    Table C2  current and target levels of the Proposed model for each T, with the bounds eps_sigma, eps_sigma^2
              of Eq. (T3) and the exact range of e_sigma^2 that is equivalent to abs(e_sigma) <= eps_sigma
"""
__author__ = 'yRocket'
__version__ = "0.6.1+20261221"  # Semantic Versioning: Major.Minor.Patch+YYYYMMDD

import argparse
import csv
import pathlib
import sys

import numpy as np

__all__ = ['load_dataset', 'representative_error', 'shapley_against_truth', 'loocv_recalibration', 'linearity_check', 'self_referenced_curve', 'error_bound', 'report']

SITES: int = 13
BASELINE_MU: float = 617.13
BASELINE_SIGMA: float = 10.77
QUANTILES: tuple = (0.50, 0.75, 0.90, 0.95, 0.99, 'mean')
SHAPLEY_QUANTILES: tuple = (0.50, 0.90, 0.95, 0.99, 'mean')
R_SIGMA_STEPS: tuple = (0.0, 0.25, 0.50, 0.75, 0.90, 1.0)
TARGETS: tuple = (1.0, 0.5, 0.3)   # NU target T (%p) of Table C1
C2_TARGETS: tuple = (1.5, 1.0, 0.5, 0.3)   # NU target T (%p) of Table C2


def load_dataset(path: pathlib.Path = None) -> dict:
    """Return the true, Baseline and Proposed (mu, sigma) of every wafer and the true NU (%)."""
    if path is None:
        raise ValueError('path is required.')
    with open(path, encoding='utf-8-sig', newline='') as file:
        rows = list(csv.DictReader(file))
    y = np.array([[float(row[f'p{k}']) for k in range(1, SITES + 1)] for row in rows])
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


def shapley_against_truth(data: dict = None, m: str = None, q=None) -> dict:
    """Return D^(m), D_sigma^(m), D_mu^(m) and phi_mu^(m), phi_sigma^(m), Eqs. (C1)-(C4) of [1]."""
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


def linearity_check(data: dict = None) -> dict:
    """Return the checks of E[sigma | sigma^] = a + b sigma^ used by the linear recalibration (section 8.1)."""
    sigma_true, sigma_hat = data['t'][1], data['p'][1]
    b, a = np.polyfit(sigma_hat, sigma_true, 1)
    residual = sigma_true - (a + b * sigma_hat)
    x = np.column_stack([np.ones_like(sigma_hat), sigma_hat, sigma_hat ** 2])
    beta = np.linalg.lstsq(x, sigma_true, rcond=None)[0]
    residual_2 = sigma_true - x @ beta
    covariance = residual_2 @ residual_2 / (sigma_hat.size - 3) * np.linalg.inv(x.T @ x)
    loocv = {}
    for degree in (1, 2):
        predicted = np.empty_like(sigma_hat)
        for i in range(sigma_hat.size):
            keep = np.arange(sigma_hat.size) != i
            predicted[i] = np.polyval(np.polyfit(sigma_hat[keep], sigma_true[keep], degree), sigma_hat[i])
        loocv[degree] = {q: representative_error(data, 'p', 'p', q, sigma=predicted) for q in (0.95, 0.99)}
    bins = np.array_split(np.argsort(sigma_hat), 4)
    return {'r2_linear': 1 - residual.var() / sigma_true.var(), 'r2_quadratic': 1 - residual_2.var() / sigma_true.var(),
            't_quadratic': beta[2] / np.sqrt(covariance[2, 2]), 'loocv': loocv,
            'bins': [(sigma_hat[k].min(), sigma_hat[k].max(), residual[k].mean()) for k in bins],
            'corr_abs_residual': np.corrcoef(np.abs(residual), sigma_hat)[0, 1],
            'range': (sigma_hat.min(), sigma_hat.max())}


def self_referenced_curve(data: dict = None, q: float = None, r_sigma: np.ndarray = None) -> np.ndarray:
    """Return Q_q of the Proposed NU error when e_sigma^(p) is scaled by (1 - r_sigma) and mu^(p) is kept."""
    (mu, sigma), (mu_hat, sigma_hat) = data['t'], data['p']
    e_mu, e_sigma = mu_hat / mu - 1.0, sigma_hat / sigma - 1.0
    return np.array([summarize(data['nu'] * np.abs((1.0 - r) * e_sigma - e_mu) / (1.0 + e_mu), q) for r in r_sigma])


def error_bound(data: dict = None, q: float = None, target: float = None) -> dict:
    """Return eps_mu (max of abs e_mu^(p) over the wafers), Q_q of NU and the eps_sigma, eps_sigma^2 that guarantee D <= target."""
    eps_mu = float(np.abs(data['p'][0] / data['t'][0] - 1.0).max())
    nu_q = summarize(data['nu'], q)
    eps_sigma = target * (1.0 - eps_mu) / nu_q - eps_mu
    return {'eps_mu': eps_mu, 'nu_q': nu_q, 'eps_sigma': eps_sigma, 'eps_variance': 2.0 * eps_sigma - eps_sigma ** 2}


def bootstrap_rate(data: dict = None, q=None, resamples: int = 10000, seed: int = 20261220) -> tuple:
    """Return the 2.5 and 97.5 percentiles of R from a paired bootstrap that resamples wafers with replacement."""
    errors = {m: np.abs(100.0 * data[m][1] / data[m][0] - data['nu']) for m in 'bp'}
    index = np.random.default_rng(seed).integers(0, data['nu'].size, (resamples, data['nu'].size))
    if q == 'mean':
        d_b, d_p = errors['b'][index].mean(axis=1), errors['p'][index].mean(axis=1)
    else:
        d_b, d_p = (np.percentile(errors[m][index], 100.0 * q, axis=1) for m in 'bp')
    rate = 100.0 * (1.0 - d_p / d_b)
    return tuple(np.percentile(rate, [2.5, 97.5]))


def label(q=None) -> str:
    return '평균' if q == 'mean' else f'{q:.2f}'


def report(data: dict = None) -> str:
    """Return the tables as markdown text."""
    lines = []
    d_b = {q: representative_error(data, 'b', 'b', q) for q in QUANTILES}
    d_p = {q: representative_error(data, 'p', 'p', q) for q in QUANTILES}

    lines += ['Table 4. D^(m) by q (%p); R 95 % CI from a paired bootstrap of the wafers', '',
              '| q | D^(b) | D^(p) | Delta D | R | R 95 % CI |', '|---|---|---|---|---|---|']
    for q in QUANTILES:
        low, high = bootstrap_rate(data, q)
        lines.append(f'| {label(q)} | {d_b[q]:.3f} | {d_p[q]:.3f} | {d_p[q] - d_b[q]:+.3f} | '
                     f'{100 * (1 - d_p[q] / d_b[q]):.1f} % | {low:.1f} – {high:.1f} % |')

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
    lines += ['', 'Table 19. LOOCV linear recalibration of sigma', '',
              f'a range {a.min():.2f}-{a.max():.2f}, b range {b.min():.3f}-{b.max():.3f}, '
              f'P95 D^(p) {d_recal[0.95]:.3f} %p, P99 D^(p) {d_recal[0.99]:.3f} %p']

    check = linearity_check(data)
    lines += ['', 'Table 20. Linearity check of the recalibration', '',
              f"sigma^ range {check['range'][0]:.1f}-{check['range'][1]:.1f}",
              f"quadratic term t {check['t_quadratic']:.2f}, R^2 {check['r2_linear']:.3f} -> {check['r2_quadratic']:.3f}",
              f"LOOCV P95 / P99 D^(p): degree 1 {check['loocv'][1][0.95]:.3f} / {check['loocv'][1][0.99]:.3f}, "
              f"degree 2 {check['loocv'][2][0.95]:.3f} / {check['loocv'][2][0.99]:.3f}",
              'mean residual by sigma^ quartile: ' + ', '.join(f'{lo:.1f}-{hi:.1f}: {m:+.2f}' for lo, hi, m in check['bins']),
              f"corr(abs residual, sigma^) {check['corr_abs_residual']:.2f}"]

    lines += ['', 'Table 14. Split of each model error and of R into sigma and mu contributions', '',
              '| q | D^(b) | phi_sigma^(b) | phi_mu^(b) | D^(p) | phi_sigma^(p) | phi_mu^(p) '
              '| sigma contribution | mu contribution | R |', '|---|---|---|---|---|---|---|---|---|---|']
    for q in SHAPLEY_QUANTILES:
        sb, sp = shapley_against_truth(data, 'b', q), shapley_against_truth(data, 'p', q)
        sigma_part = 100 * (sb['phi_sigma'] - sp['phi_sigma']) / sb['D']
        mu_part = 100 * (sb['phi_mu'] - sp['phi_mu']) / sb['D']
        lines.append(f"| {label(q)} | {sb['D']:.3f} | {sb['phi_sigma']:.3f} | {sb['phi_mu']:.3f} | "
                     f"{sp['D']:.3f} | {sp['phi_sigma']:.3f} | {sp['phi_mu']:.3f} | "
                     f"{sigma_part:.1f} %p | {mu_part:.1f} %p | {100 * (1 - sp['D'] / sb['D']):.1f} % |")

    q = 0.95
    cases = {'current': d_p[q], 'mu true': representative_error(data, 't', 'p', q),
             'sigma true': representative_error(data, 'p', 't', q), 'sigma recalibration (LOOCV)': d_recal[q]}
    lines += ['', 'Table 15. P95 R when the sigma or mu prediction changes', '', '| Proposed | P95 D^(p) | P95 R |', '|---|---|---|']
    for name, value in cases.items():
        lines.append(f'| {name} | {value:.3f} | {100 * (1 - value / d_b[q]):.1f} % |')
    grid = np.linspace(0.0, 1.0, 100001)
    curve = self_referenced_curve(data, q, grid)
    rows = [(r, value, '') for r, value in zip(R_SIGMA_STEPS, self_referenced_curve(data, q, np.array(R_SIGMA_STEPS)))]
    rows += [(grid[np.argmax(curve <= target)], target, f'r_sigma for T = {target:.1f} %p') for target in TARGETS]
    lines += ['', 'Table C1. P95 D^(p) by the self-referenced r_sigma and the r_sigma required for T', '',
              '| r_sigma | P95 D^(p) | note |', '|---|---|---|']
    for r, value, note in sorted(rows):
        lines.append(f'| {100 * r:.1f} % | {value:.3f} | {note} |')
    e_sigma = data['p'][1] / data['t'][1] - 1.0
    abs_e_sigma, abs_e_variance = np.abs(e_sigma), np.abs((1.0 + e_sigma) ** 2 - 1.0)
    abs_e_mu = np.abs(data['p'][0] / data['t'][0] - 1.0)
    lines.append(f'current abs(e_sigma^(p)) P95 {100 * np.percentile(abs_e_sigma, 95):.1f} %, max {100 * abs_e_sigma.max():.1f} %')
    lines += ['', 'Table C2. Current and target levels of the Proposed model (P95)', '',
              '| item | current | ' + ' | '.join(f'T = {t:.1f}' for t in C2_TARGETS) + ' |', '|---|---|' + '---|' * len(C2_TARGETS),
              f'| D^(p) | {d_p[q]:.3f} | ' + ' | '.join(f'{t:.1f}' for t in C2_TARGETS) + ' |',
              '| r_sigma | 0 % | ' + ' | '.join(f'{100 * grid[np.argmax(curve <= t)]:.1f} %' for t in C2_TARGETS) + ' |',
              f'| eps_sigma | max {100 * abs_e_sigma.max():.1f} % | '
              + ' | '.join(f"{100 * error_bound(data, q, t)['eps_sigma']:.1f} %" for t in C2_TARGETS) + ' |',
              f'| eps_sigma^2 | max {100 * abs_e_variance.max():.1f} % | '
              + ' | '.join(f"{100 * error_bound(data, q, t)['eps_variance']:.1f} %" for t in C2_TARGETS) + ' |',
              '| e_sigma^2 equivalent range | - | ' + ' | '.join(
                  f"{-100 * (2 * e - e * e):.1f} to +{100 * (2 * e + e * e):.1f} %"
                  for e in (error_bound(data, q, t)['eps_sigma'] for t in C2_TARGETS)) + ' |',
              f'| eps_mu | max {100 * abs_e_mu.max():.2f} % | ' + ' | '.join(f'{100 * abs_e_mu.max():.2f} %' for _ in C2_TARGETS) + ' |']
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
