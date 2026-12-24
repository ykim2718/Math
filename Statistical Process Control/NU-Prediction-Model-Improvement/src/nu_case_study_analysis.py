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
    Table 9   T and GMI of the Proposed when the stdev ratio of Table 8 is reduced
    Table 10  largest B_sigma that guarantees P95 D^(m) <= T, Eq. (27) of [1]
    Table 11  accuracy targets: B_mu, B_sigma, the P95 NU APE that they guarantee and the GMI
    Table 12  largest wafer-wise RPE bounds, NU Upper Bound and P95 NU APE of the Baseline and the Proposed
    Table 13  repeats the reductions and the contributions of Table 2
    R line    P95 R and its 95 % CI (paired bootstrap of the wafers)

Changelog:
    0.37.0  Table 9: T and GMI of the Proposed by the stdev ratio of the predicted sigma; Tables 9-12 renumbered to 10-13
    0.36.0  Table 11: wafer-wise RPE bounds of the Baseline and the Proposed; bound_check takes the model; Table 11 renumbered to 12
    0.35.0  Table 10: NU Upper Bound and GMI of the Proposed by the variance RPE, Eq. (B15) of [1]
    0.34.0  GMI from the wafer-wise RPE bounds, Eqs. (30), (33), (34) of [1]; Table 10: the bounds from the variance RPE removed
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
__version__ = "0.37.1+20261224"  # Semantic Versioning: Major.Minor.Patch+YYYYMMDD

import argparse
import csv
import pathlib
import sys

import numpy as np

__all__ = ['load_dataset', 'representative_error', 'shapley_against_truth', 'error_bound',
           'wafer_limits', 'bound_check', 'over_prediction_table', 'report']

SITES: int = 13
BASELINE_MU: float = 617.13
BASELINE_SIGMA: float = 8.714   # 1.412 % (median of the per-wafer train NU) x BASELINE_MU
Q: float = 0.95   # quantile probability of every table
TARGET_STEPS: tuple = (0.5, 1.0, 1.5, 2.0)   # target T (%p) of Table 10
RATIO_STEPS: tuple = (1.4, 1.3, 1.25, 1.2, 1.1)   # stdev ratio of predicted to measured sigma of Table 9
TARGET_T: float = 1.0   # target T (%p) of Table 11
CHECK_B_MU: float = 0.03   # B_mu of Tables 10 and 11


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


def error_bound(nu: np.ndarray = None, q: float = None, target: float = None, b_mu: float = None) -> float:
    """Return the largest B_sigma on every wafer that guarantees D <= target, Eq. (27) of [1]."""
    b_sigma = target * (1.0 - b_mu) / summarize(nu, q) - b_mu
    if not b_sigma >= 0.0:
        raise ValueError(f"Eq. (27) needs B_sigma >= 0: {target=}, {b_mu=}")
    return b_sigma


def wafer_limits(nu: np.ndarray = None, b_mu: np.ndarray = None, b_sigma: np.ndarray = None) -> np.ndarray:
    """Return the upper bound A_i (%p) on the NU APE of every wafer, Eq. (33) of [1]."""
    if nu is None or b_mu is None or b_sigma is None:
        raise ValueError('nu, b_mu and b_sigma are all required.')
    b_mu, b_sigma = np.broadcast_to(b_mu, nu.shape), np.broadcast_to(b_sigma, nu.shape)
    if not (np.all(b_mu >= 0.0) and np.all(b_mu < 1.0) and np.all(b_sigma >= 0.0)):
        raise ValueError('Eq. (33) needs 0 <= B_mu,i < 1 and B_sigma,i >= 0 on every wafer.')
    return nu * (b_sigma + b_mu) / (1.0 - b_mu)


def variance_wafer_limits(nu: np.ndarray = None, b_mu: np.ndarray = None, b_var: np.ndarray = None) -> np.ndarray:
    """Return the upper bound (%p) on the NU APE of every wafer from the variance RPE bound, left side of Eq. (B15) of [1]."""
    if nu is None or b_mu is None or b_var is None:
        raise ValueError('nu, b_mu and b_var are all required.')
    if not (np.all(b_mu >= 0.0) and np.all(b_mu < 1.0) and np.all(b_var >= 0.0)):
        raise ValueError('Eq. (B15) needs 0 <= B_mu,i < 1 and B_(sigma^2),i >= 0 on every wafer.')
    over = np.sqrt(1.0 + b_var) / (1.0 - b_mu) - 1.0
    under = 1.0 - np.sqrt(np.maximum(1.0 - b_var, 0.0)) / (1.0 + b_mu)
    return nu * np.maximum(over, under)


def bound_check(data: dict = None, q: float = None, m: str = 'p') -> dict:
    """Return the NU Upper Bound A and the GMI of model m ('b' or 'p') with its RPE sizes on each wafer as the bounds.

    b_mu and b_sigma are abs(e_mu,i) and abs(e_sigma,i), limits is A_i of Eq. (33), nu_bound is A = Q_q of A_i,
    Eq. (34), and gmi is D^(b) - A, Eq. (30) of [1].
    """
    if data is None or q is None:
        raise ValueError('data and q are both required.')
    if m not in ('b', 'p'):
        raise ValueError(f"m must be 'b' or 'p': {m=}")
    e_mu, e_sigma = data[m][0] / data['t'][0] - 1.0, data[m][1] / data['t'][1] - 1.0
    limits = wafer_limits(nu=data['nu'], b_mu=np.abs(e_mu), b_sigma=np.abs(e_sigma))
    errors = np.abs(100.0 * data[m][1] / data[m][0] - data['nu'])
    if np.any(errors > limits + 1e-9):
        raise ValueError('the NU APE of a wafer exceeds A_i of Eq. (33).')
    d_b, d_m = representative_error(data, 'b', 'b', q), representative_error(data, m, m, q)
    nu_bound = summarize(limits, q)
    return {'e_mu': e_mu, 'e_sigma': e_sigma, 'limits': limits, 'errors': errors, 'd_m': d_m,
            'reduction': d_b - d_m, 'nu_bound': nu_bound, 'gmi': d_b - nu_bound}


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


def dispersion_table(data: dict = None, q: float = None) -> list:
    """Return the lines of Table 9: T(kappa) of Eq. (41) and the GMI of Eq. (30) of [1] by the stdev ratio.

    Every predicted sigma of the Proposed moves toward its mean over the wafers by the same factor, so the mean
    ratio of Table 8 stays the same. This is an assumption for the calculation, not a recalibration method.
    """
    if data is None or q is None:
        raise ValueError('data and q are both required.')
    mu, hat = data['p']
    now = hat.std(ddof=1) / data['t'][1].std(ddof=1)
    lines = ['', 'Table 9. T of the Proposed by the stdev ratio', '', '| Stdev ratio | T (%p) | I_min (%p) | D^(p) (%p) |', '|---|---|---|---|']
    for ratio in (now, *RATIO_STEPS):
        x = bound_check({**data, 'p': (mu, hat.mean() + (hat - hat.mean()) * ratio / now)}, q)
        lines.append(f"| {ratio:.4g} | {x['nu_bound']:.4g} | {x['gmi']:.4g} | {x['d_m']:.4g} |")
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
    lines += ['', 'Table 10. Largest B_sigma that guarantees P95 D^(m) <= T', '', '| T (%p) | B_mu | B_sigma |', '|---|---|---|']
    for target in TARGET_STEPS:
        b_sigma = error_bound(nu=nu, q=q, target=target, b_mu=CHECK_B_MU)
        lines.append(f'| {target:.1f} | {CHECK_B_MU:.4g} | {b_sigma:.4g} |')
    c = bound_check(data, q)
    lines += ['', 'Table 11. NU accuracy targets at P95', '', '| Case | Target | B_mu | B_sigma | P95 NU APE (%p) | I_min (%p) |', '|---|---|---|---|---|---|']
    notes = []
    for case, (name, target) in enumerate({f'T = {TARGET_T:.1f}': TARGET_T, f"Baseline (T = {sb['D']:.4g})": sb['D']}.items(), start=1):
        b_sigma = error_bound(nu=nu, q=q, target=target, b_mu=CHECK_B_MU)
        gmi = sb['D'] - summarize(wafer_limits(nu=nu, b_mu=CHECK_B_MU, b_sigma=b_sigma), q)
        above = int(np.sum((np.abs(c['e_mu']) > CHECK_B_MU) | (np.abs(c['e_sigma']) > b_sigma)))
        lines.append(f'| {case} | {name} | {CHECK_B_MU:.4g} | {b_sigma:.4g} | {target:.4g} | {round(gmi, 9) + 0.0:.4g} |')
        notes.append(f'Case {case}: {above} Proposed wafers above the bounds')
    lines.append(f"| 3 | Proposed (T = {c['nu_bound']:.4g}) | abs(e_mu,i) | abs(e_sigma,i) | {c['nu_bound']:.4g} | {c['gmi']:.4g} |")
    lines += ['', *notes, f"Proposed: max abs(e_mu) {np.abs(c['e_mu']).max():.4g}, max abs(e_sigma) {np.abs(c['e_sigma']).max():.4g}, "
                  f"D^(p) {c['d_m']:.4g} %p, D^(b) - D^(p) {c['reduction']:.4g} %p"]
    v_limits = variance_wafer_limits(nu=nu, b_mu=np.abs(c['e_mu']), b_var=np.abs((1.0 + c['e_sigma']) ** 2 - 1.0))
    larger, over = v_limits > c['limits'] + 1e-9, c['e_sigma'] > 0.0
    lines.append(f"Proposed by the variance RPE, Eq. (B15): A {summarize(v_limits, q):.4g} %p, I_min {sb['D'] - summarize(v_limits, q):.4g} %p, "
                 f"limit above A_i on {int(np.sum(larger & over))} of {int(over.sum())} over-predicted and "
                 f"{int(np.sum(larger & ~over))} of {int(np.sum(~over))} other wafers")
    base = bound_check(data, q, 'b')
    lines += ['', 'Table 12. Wafer-wise RPE bounds and P95 NU APE of the Baseline and the Proposed', '',
              '| Model | max B_mu,i | max B_sigma,i | NU Upper Bound (%p) | P95 NU APE (%p) |', '|---|---|---|---|---|']
    for name, x in {'Baseline': base, 'Proposed': c}.items():
        lines.append(f"| {name} | {np.abs(x['e_mu']).max():.4g} | {np.abs(x['e_sigma']).max():.4g} | {x['nu_bound']:.4g} | {x['d_m']:.4g} |")
    fewer = {k: int(np.sum(np.abs(c[k]) < np.abs(base[k]))) for k in ('e_mu', 'e_sigma')}
    lines += ['', f"Wafers with a smaller bound in the Proposed: mu {fewer['e_mu']}, sigma {fewer['e_sigma']} of {nu.size}"]
    lines += ['', 'Proposed wafers with the largest A_i', '', '| Wafer | NU (%) | e_mu | e_sigma | A_i (%p) | E_i (%p) |', '|---|---|---|---|---|---|']
    for i in np.argsort(-c['limits'])[:5]:
        lines.append(f"| {data['wafer'][i]} | " + ' | '.join(f'{x[i]:.4g}' for x in (nu, c['e_mu'], c['e_sigma'], c['limits'], c['errors'])) + ' |')
    lines += over_prediction_table(data)
    lines += dispersion_table(data, q)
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
