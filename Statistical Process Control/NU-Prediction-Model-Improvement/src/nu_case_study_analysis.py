#!/usr/bin/env python3
"""Reproduce the tables of the NU case study (nu-prediction-model-improvement-case-study-ko.md) from the test dataset.

The test dataset holds the 13-site measured thickness p1..p13 and the Proposed predicted thickness
pred_p1..pred_p13 of 44 wafers. The wafer mean mu and standard deviation sigma are the mean and the sample
standard deviation (ddof = 1) of the 13 sites, and NU = 100 sigma / mu (%). The Baseline predicts the constants
BASELINE_MU and BASELINE_SIGMA (BASELINE_SIGMA / BASELINE_MU = 1.412 %, the median of the per-wafer train NU) for every wafer. The NU error of wafer i is E_i = |sigma_c / mu_a - NU_i| when mu is
taken from a and sigma from c (a, c in {true, Baseline, Proposed}), and D = Q_q of E_i uses the linear interpolation
of numpy ('linear', Hyndman-Fan type 7).

Printed tables:
    Table 2   sigma and mu factors of the P95 improvement: phi^(b), phi^(p), their difference and the share of R
    Table 7   each model's P95 D^(m) split into phi_sigma^(m), phi_mu^(m) against the true values, Eqs. (C1)-(C5) of [1]
    Table 8   mean and stdev of the predicted and measured sigma
    Table 9   largest B_sigma that guarantees P95 D^(m) <= T, Eq. (27) of [1]
    Table 10  accuracy targets: B_mu, B_sigma or B_(sigma^2) and the P95 D^(p) that they guarantee
    Table 11  repeats the reductions and the contributions of Table 2
    R line    P95 R and its 95 % CI (paired bootstrap of the wafers)

Changelog:
    0.33.0  Table 10: Case 4, the Proposed by B_sigma and Eq. (23) of [1]
    0.32.0  Table 10: Case 3, the Proposed
    0.31.0  Table 9: largest B_sigma by T; Table 3 (input and output) removed; tables renumbered
    0.30.0  tables not used by the conclusions removed (B by T, upper bound on Delta D, shares of R by q); P95 only; tables renumbered
    0.29.0  tables not used by the conclusions removed (RPE summary, true mu or sigma, bias by split); tables renumbered
    0.28.0  tables not used by the targets and the factors removed (target check, D^(m) by q, four cases)
    0.27.0  Table 16: accuracy targets; tables renumbered (Table 24 of the document repeats values of Tables 20 and 23)
    0.26.0  tables without a conclusion removed (largest variance RPE, sigma^ range, bound gap, P90/P95 rates); Table 1: shares of P95 D^(p)
    0.25.0  Table 7 back to the RPE only (0.24.0 undone); tables renumbered after the schema table (Table 6) of the document
    0.23.0  linear recalibration removed; Table 2: factors of the P95 improvement; tables renumbered
    0.22.0  symbols without a unit in Table 2 (RPE, R, B, shares) printed as plain numbers instead of %
    0.21.0  Table 23: contributions as shares of R instead of %p
    0.20.0  Table 15: bias, dispersion and improvement by the recalibration; Table 18: target specification check; bound_check allows Eq. (35) below Eq. (23)
    0.19.0  Tables 23-26: four-case calculation of the improvement and error bound check (section 9.4)
    0.18.0  Tables 15-19: bounds from the variance RPE by Eq. (33) of [1] instead of Eqs. (28), (30), (31)
    0.17.0  Table 15: RPE bounds that guarantee a target T; tables renumbered in the order of the Goal of the document
    0.16.0  Table 7 prints the under- and over-prediction limits of e_sigma and marks the one used as U_sigma
    0.15.0  NU Bound (Eq. (29) of [1]) of the Proposed before and after the recalibration
    0.14.0  NU Improvement Bound for any U_(sigma^2) >= 0 (Eqs. (29), (30) of the renumbered [1]) replaces the bound for U_(sigma^2) <= 1
    0.13.0  upper bound on Delta D without the condition U_(sigma^2) <= 1 (Eqs. (30), (31) of [1])
    0.12.0  Tables 6, 11, 12, 13 and 16: error improvement rates, sigma over-prediction and recalibration methods
    0.11.0  Tables 10, 11, 12 and 22: conditions, gap and wafers of the NU Improvement Bound
    0.10.0  Table 18: upper bound on Delta D from the variance RPE bound (Eq. (29) of [1])
"""
__author__ = 'yRocket'
__version__ = "0.33.0+20261224"  # Semantic Versioning: Major.Minor.Patch+YYYYMMDD

import argparse
import csv
import pathlib
import sys

import numpy as np

__all__ = ['load_dataset', 'representative_error', 'shapley_against_truth', 'error_bound',
           'largest_b_variance', 'variance_bound_values', 'change_bound', 'break_even_variance', 'bound_check', 'over_prediction_table', 'report']

SITES: int = 13
BASELINE_MU: float = 617.13
BASELINE_SIGMA: float = 8.714   # 1.412 % (median of the per-wafer train NU) x BASELINE_MU
Q: float = 0.95   # quantile probability of every table
TARGET_STEPS: tuple = (0.5, 1.0, 1.5, 2.0)   # target T (%p) of Table 9
TARGET_T: float = 1.0   # target T (%p) of Table 10
CHECK_B_MU: float = 0.03   # B_mu of Tables 9 and 10


def load_dataset(path: pathlib.Path = None) -> dict:
    """Return the true, Baseline and Proposed (mu, sigma) of every wafer and the true NU (%)."""
    if path is None:
        raise ValueError('path is required.')
    with open(path, encoding='utf-8-sig', newline='') as file:
        rows = list(csv.DictReader(file))
    y = np.array([[float(row[f'p{k}']) for k in range(1, SITES + 1)] for row in rows])
    p = np.array([[float(row[f'pred_p{k}']) for k in range(1, SITES + 1)] for row in rows])
    mu, sigma = y.mean(axis=1), y.std(axis=1, ddof=1)
    return {'wafer': [row['entity_key'] for row in rows],
            't': (mu, sigma),
            'b': (np.full_like(mu, BASELINE_MU), np.full_like(mu, BASELINE_SIGMA)),
            'p': (p.mean(axis=1), p.std(axis=1, ddof=1)),
            'nu': 100.0 * sigma / mu}


def summarize(errors: np.ndarray = None, q: float = None) -> float:
    """Return Q_q of the wafer errors."""
    return float(np.percentile(errors, 100.0 * q))


def representative_error(data: dict = None, a: str = None, c: str = None, q=None) -> float:
    """Return D(mu^a, sigma^c) at q."""
    return summarize(errors=np.abs(100.0 * data[c][1] / data[a][0] - data['nu']), q=q)


def shapley_against_truth(data: dict = None, m: str = None, q=None) -> dict:
    """Return D^(m), D_sigma^(m), D_mu^(m) and phi_mu^(m), phi_sigma^(m), Eqs. (C1)-(C4) of [1]."""
    d_m = representative_error(data, m, m, q)
    d_true_mu = representative_error(data, 't', m, q)
    d_true_sigma = representative_error(data, m, 't', q)
    phi_sigma = 0.5 * (d_true_mu + d_m - d_true_sigma)
    phi_mu = 0.5 * (d_true_sigma + d_m - d_true_mu)
    return {'D': d_m, 'D_true_mu': d_true_mu, 'D_true_sigma': d_true_sigma, 'phi_mu': phi_mu, 'phi_sigma': phi_sigma}


def error_bound(nu: np.ndarray = None, q: float = None, target: float = None, b_mu: float = None) -> dict:
    """Return the largest B_sigma (Eq. (27) of [1]) and the largest B_(sigma^2) (Eq. (37) of [1]) on every wafer that guarantee D <= target."""
    return {'b_sigma': target * (1.0 - b_mu) / summarize(nu, q) - b_mu,
            'b_variance': largest_b_variance(ratio=target / summarize(nu, q), b_mu=b_mu)}


def largest_b_variance(ratio: float = None, b_mu: float = None) -> float:
    """Return the largest B_(sigma^2) >= 0 at which both values in the max of Eq. (35) of [1] are at most ratio, Eq. (37) of [1]."""
    if ratio is None or b_mu is None or not 0.0 <= b_mu < 1.0:
        raise ValueError(f"ratio and 0 <= b_mu < 1 are required: {ratio=}, {b_mu=}")
    over = ((1.0 + ratio) * (1.0 - b_mu)) ** 2 - 1.0
    under = np.inf if ratio >= 1.0 else 1.0 - ((1.0 - ratio) * (1.0 + b_mu)) ** 2
    if min(over, under) < 0.0:
        raise ValueError(f"no B_(sigma^2) >= 0 keeps Eq. (35) within the target: {ratio=}, {b_mu=}")
    return float(min(over, under))


def variance_bound_values(b_variance: float = None, b_mu: float = None) -> tuple:
    """Return the over- and under-prediction values in the max of Eq. (35) of [1]."""
    if b_variance is None or b_mu is None or not b_variance >= 0.0 or not 0.0 <= b_mu < 1.0:
        raise ValueError(f"Eq. (35) needs b_variance >= 0 and 0 <= b_mu < 1: {b_variance=}, {b_mu=}")
    return (float(np.sqrt(1.0 + b_variance) / (1.0 - b_mu) - 1.0),
            float(1.0 - np.sqrt(max(1.0 - b_variance, 0.0)) / (1.0 + b_mu)))


def change_bound(nu: np.ndarray = None, q: float = None, b_variance: float = None, b_mu: float = None,
                 d_baseline: float = None) -> float:
    """Return the upper bound on Delta D (%p), Eq. (35) of [1] minus D^(b); its sign reversed is the Guaranteed Minimum Improvement."""
    return max(variance_bound_values(b_variance=b_variance, b_mu=b_mu)) * summarize(nu, q) - d_baseline


def break_even_variance(nu: np.ndarray = None, q: float = None, b_mu: float = None, d_baseline: float = None) -> float:
    """Return the largest B_(sigma^2) at which the upper bound on Delta D by Eq. (35) of [1] is at most 0."""
    return largest_b_variance(ratio=d_baseline / summarize(nu, q), b_mu=b_mu)


def bound_check(data: dict = None, q: float = None) -> dict:
    """Return the conditions and the upper bound on Delta D for the Proposed.

    B_mu, B_sigma and B_(sigma^2) are the largest abs(e_mu), abs(e_sigma) and abs(e_sigma^2) of the wafers.
    nu_bound is the NU Upper Bound by Eq. (35) of [1].
    bound is nu_bound - D^(b), and -bound is the Guaranteed Minimum Improvement.
    """
    if data is None or q is None:
        raise ValueError('data and q are both required.')
    nu, sigma_p = data['nu'], data['p'][1]
    e_mu, e_sigma = data['p'][0] / data['t'][0] - 1.0, sigma_p / data['t'][1] - 1.0
    e_variance = (1.0 + e_sigma) ** 2 - 1.0
    b_mu, b_sigma, b_variance = (float(np.abs(e).max()) for e in (e_mu, e_sigma, e_variance))
    if b_mu >= 1:
        raise ValueError(f"Eqs. (23) and (35) need B_mu < 1: {b_mu=}")
    d_b, d_p = representative_error(data, 'b', 'b', q), representative_error(data, 'p', 'p', q)
    bound = change_bound(nu=nu, q=q, b_variance=b_variance, b_mu=b_mu, d_baseline=d_b)
    return {'e_mu': e_mu, 'e_sigma': e_sigma, 'e_variance': e_variance, 'b_mu': b_mu, 'b_sigma': b_sigma,
            'b_variance': b_variance, 'above': int(np.sum(np.abs(e_variance) > 1)), 'd_p': d_p, 'delta': d_p - d_b,
            'nu_bound': bound + d_b, 'bound': bound,
            'break_even': break_even_variance(nu=nu, q=q, b_mu=b_mu, d_baseline=d_b)}


def bootstrap_rate(data: dict = None, q=None, resamples: int = 10000, seed: int = 20261220) -> tuple:
    """Return the 2.5 and 97.5 percentiles of R from a paired bootstrap that resamples wafers with replacement."""
    errors = {m: np.abs(100.0 * data[m][1] / data[m][0] - data['nu']) for m in 'bp'}
    index = np.random.default_rng(seed).integers(0, data['nu'].size, (resamples, data['nu'].size))
    d_b, d_p = (np.percentile(errors[m][index], 100.0 * q, axis=1) for m in 'bp')
    rate = 1.0 - d_p / d_b
    return tuple(np.percentile(rate, [2.5, 97.5]))


def over_prediction_table(data: dict = None) -> list:
    """Return the lines of Table 8."""
    sigma, hat = data['t'][1], data['p'][1]
    lines = ['', 'Table 8. Dispersion of predicted and measured sigma', '',
              f'mean {hat.mean():.4g} / {sigma.mean():.4g} = {hat.mean() / sigma.mean():.4g}, '
              f'stdev {hat.std(ddof=1):.4g} / {sigma.std(ddof=1):.4g} = {hat.std() / sigma.std():.4g}']
    return lines


def report(data: dict = None) -> str:
    """Return the tables as markdown text."""
    q, nu = Q, data['nu']
    sb, sp = shapley_against_truth(data, 'b', q), shapley_against_truth(data, 'p', q)
    lines = ['', "Table 7. Split of each model's P95 D^(m) into sigma and mu contributions (%p)", '',
             '| Model | D^(m) | phi_sigma^(m) | phi_mu^(m) |', '|---|---|---|---|']
    for name, x in {'Baseline': sb, 'Proposed': sp}.items():
        lines.append(f"| {name} | {x['D']:.4g} | {x['phi_sigma']:.4g} | {x['phi_mu']:.4g} |")
    lines += ['', 'P95 R {:.4g}, 95 % CI: {:.4g} – {:.4g}'.format(1 - sp['D'] / sb['D'], *bootstrap_rate(data, q))]
    lines += ['', 'Table 2. Improvement of the Proposed over the Baseline at P95 (%p except the contribution)', '',
              '| Factor | Baseline | Proposed | Reduction | Contribution to R |', '|---|---|---|---|---|']
    for name, k in {'sigma prediction': 'phi_sigma', 'mu prediction': 'phi_mu', 'total': 'D'}.items():
        lines.append(f"| {name} | {sb[k]:.4g} | {sp[k]:.4g} | {sb[k] - sp[k]:.4g} | {(sb[k] - sp[k]) / (sb['D'] - sp['D']):.4g} |")
    share = {k: sp[k] / sp['D'] for k in ('phi_sigma', 'phi_mu')}
    lines += ['', f"Shares of P95 D^(p): sigma {share['phi_sigma']:.4g}, mu {share['phi_mu']:.4g}"]
    lines += ['', f'P95 NU {summarize(nu, q):.4g} %']
    lines += ['', 'Table 9. Largest B_sigma that guarantees P95 D^(m) <= T', '', '| T (%p) | B_mu | B_sigma |', '|---|---|---|']
    for target in TARGET_STEPS:
        b_sigma = error_bound(nu=nu, q=q, target=target, b_mu=CHECK_B_MU)['b_sigma']
        if not b_sigma >= 0.0:
            raise ValueError(f"Eq. (27) needs B_sigma >= 0: {target=}")
        lines.append(f'| {target:.1f} | {CHECK_B_MU:.4g} | {b_sigma:.4g} |')
    c = bound_check(data, q)
    limit = break_even_variance(nu=nu, q=q, b_mu=CHECK_B_MU, d_baseline=sb['D'])
    bound_23 = (c['b_sigma'] + c['b_mu']) / (1.0 - c['b_mu']) * summarize(nu, q)  # Eq. (23) of [1]
    lines += ['', 'Table 10. NU accuracy targets at P95', '', '| Case | Target | B_mu | B_sigma | B_(sigma^2) | D^(p) (%p) | I_min (%p) |', '|---|---|---|---|---|---|---|',
              f"| 1 | T = {TARGET_T:.1f} | {CHECK_B_MU:.4g} | {error_bound(nu=nu, q=q, target=TARGET_T, b_mu=CHECK_B_MU)['b_sigma']:.4g} | - | {TARGET_T:.1f} | {sb['D'] - TARGET_T:.4g} |",
              f"| 2 | Baseline (T = {sb['D']:.4g}) | {CHECK_B_MU:.4g} | - | {limit:.4g} | {sb['D']:.4g} | {round(-change_bound(nu=nu, q=q, b_variance=limit, b_mu=CHECK_B_MU, d_baseline=sb['D']), 9) + 0.0:.4g} |",
              f"| 3 | Proposed | {c['b_mu']:.4g} | - | {c['b_variance']:.4g} | {c['nu_bound']:.4g} | {-c['bound']:.4g} |",
              f"| 4 | Proposed | {c['b_mu']:.4g} | {c['b_sigma']:.4g} | - | {bound_23:.4g} | {sb['D'] - bound_23:.4g} |"]
    lines.append('')
    lines.append(f"Proposed: max abs(e_mu) <= {CHECK_B_MU:.4g} {c['b_mu'] <= CHECK_B_MU}, "
                 f"max abs(e_sigma^2) < {limit:.4g} {c['b_variance'] < limit} "
                 f"({int(np.sum(np.abs(c['e_variance']) < limit))} wafers below)")
    lines.append(f"Proposed: B_mu {c['b_mu']:.4g}, max abs(e_sigma) {c['b_sigma']:.4g}, "
                 f"max abs(e_sigma^2) {c['b_variance']:.4g} ({c['above']} wafers above 1), "
                 f"NU Upper Bound by Eq. (35) {c['nu_bound']:.4g} %p, upper bound on Delta D {c['bound']:+.4g} %p, Guaranteed Minimum Improvement {-c['bound']:+.4g} %p, "
                 f"Delta D {c['delta']:+.4g} %p, D^(p) {c['d_p']:.4g} %p, "
                 f"break-even B_(sigma^2) {c['break_even']:.4g}")
    lines.append('Proposed wafers above it: ' + ', '.join(data['wafer'][i] for i in np.argsort(-np.abs(c['e_variance'])) if abs(c['e_variance'][i]) >= limit))
    lines += over_prediction_table(data)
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
