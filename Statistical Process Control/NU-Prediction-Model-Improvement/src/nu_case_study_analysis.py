#!/usr/bin/env python3
"""Reproduce the tables of the NU case study (nu-prediction-model-improvement-case-study-ko.md) from the test dataset.

The test dataset holds the 13-site measured thickness p1..p13 and the Proposed predicted thickness
pred_p1..pred_p13 of 44 wafers. The wafer mean mu and standard deviation sigma are the mean and the sample
standard deviation (ddof = 1) of the 13 sites, and NU = 100 sigma / mu (%). The Baseline predicts the constants
BASELINE_MU and BASELINE_SIGMA (BASELINE_SIGMA / BASELINE_MU = 1.412 %, the median of the per-wafer train NU) for every wafer. The NU error of wafer i is E_i = |sigma_c / mu_a - NU_i| when mu is
taken from a and sigma from c (a, c in {true, Baseline, Proposed}), and D = Q_q of E_i uses the linear interpolation
of numpy ('linear', Hyndman-Fan type 7).

Printed tables:
    Table 5   relative prediction errors (RPE) e_mu, e_sigma, e_sigma^2 of both models
    Table 6   each model's D^(m) split into phi_sigma^(m), phi_mu^(m) against the true values, Eqs. (C1)-(C5) of [1]
    Table 7   P95 D^(p) and R when mu or sigma of the Proposed is replaced by the true value
    Table 8   wafers with the largest abs(e_sigma^2) of the Proposed
    Tables 9, 10, 11  over-prediction of sigma: dispersion, by sigma^ range, by split
    Table 12  P95 and P99 D^(p) of the recalibration methods (LOOCV)
    Tables 14, 15  coefficients, P95 D^(p), improvement rates, bias and dispersion of the linear recalibration sigma~ = a + b sigma^, LOOCV and in-sample (section 7.2)
    Table 16  B_sigma and B_(sigma^2) that guarantee D^(m) <= T, by T and B_mu, Eqs. (27), (37) of [1]
    Table 17  upper bound on Delta D (Eq. (35) of [1] minus D^(b)) by B_(sigma^2), its two limits of e_sigma, and B_mu,
              and the B_(sigma^2) at which it is 0
    Table 18  target specification (B_mu, break-even B_(sigma^2)) checked on the Proposed, and its observed bound
    Table 19  gap between the bound and the actual Delta D by replacement step, Eqs. (B4), (B5), (B7), (35) of [1]
    Table 20  conditions and bounds of the Proposed before and after the recalibration (section 8.5)
    Table 21  D^(b), D^(p), Delta D and R by q, with the 95 % CI of R from a paired bootstrap of the wafers
    Table 22  P90 and P95 improvement rates of the stdev and variance errors
    Table 23  sigma and mu contributions as shares of R (%), the two terms of Eq. (C6) of [1] divided by R
    Tables 24, 25, 26  four cases of Eqs. (18), (19) of [1]: wafers that determine D_00 and D_11, NU APEs, improvement effects (Table 5 of [1])
    Table 27  largest abs(e_mu), abs(e_sigma) of the models against the B_mu, B_sigma that guarantee T
    Table D1  linearity check of the recalibration: quadratic term, LOOCV of degree 1 and 2, binned residuals

Changelog:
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
__version__ = "0.21.0+20261223"  # Semantic Versioning: Major.Minor.Patch+YYYYMMDD

import argparse
import csv
import pathlib
import sys

import numpy as np

__all__ = ['load_dataset', 'representative_error', 'shapley_against_truth', 'loocv_recalibration', 'linearity_check', 'error_bound', 'target_from_bound',
           'largest_b_variance', 'variance_bound_values', 'change_bound', 'break_even_variance', 'bound_check', 'over_prediction_tables', 'four_case_tables', 'report']

SITES: int = 13
BASELINE_MU: float = 617.13
BASELINE_SIGMA: float = 8.714   # 1.412 % (median of the per-wafer train NU) x BASELINE_MU
QUANTILES: tuple = (0.50, 0.75, 0.90, 0.95, 0.99, 'mean')
SHAPLEY_QUANTILES: tuple = (0.50, 0.90, 0.95, 0.99, 'mean')
B_MU_BOUND_STEPS: tuple = (0.0, 0.01, 0.02, 0.03, 0.04, 0.05)   # B_mu of Table 17
B_MU_TARGET_STEPS: tuple = (0.01, 0.03, 0.05)   # B_mu of Table 16
TARGET_STEPS: tuple = (3.0, 2.5, 2.0, 1.5, 1.0, 0.5)   # target T (%p) of Table 16
CHECK_TARGET: float = 2.0   # target T (%p) of Table 27
CHECK_B_MU: float = 0.03   # B_mu of Tables 18 and 27
SPLITS: dict = {70: 15, 80: 22, 90: 7}   # wafers of each split, in the order of the dataset
SIGMA_EDGES: tuple = (0.0, 12.0, 20.0, np.inf)   # sigma^ ranges of Table 10
HIGH_NU_WAFERS: int = 11   # wafers of the highest measured NU (section 9.3)
TOP_WAFERS: int = 6   # rows of Table 8
B_VARIANCE_STEPS: tuple = (0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0)   # variance RPE bound B_(sigma^2) (Table 17)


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
    """Return the LOOCV recalibrated sigma~ of the Proposed and the ranges of a and b (section 9.1)."""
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
    """Return the checks of E[sigma | sigma^] = a + b sigma^ used by the linear recalibration (section 9.1)."""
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


def error_bound(nu: np.ndarray = None, q: float = None, target: float = None, b_mu: float = None) -> dict:
    """Return the largest B_sigma (Eq. (27) of [1]) and the largest B_(sigma^2) (Eq. (37) of [1]) on every wafer that guarantee D <= target."""
    return {'b_sigma': target * (1.0 - b_mu) / summarize(nu, q) - b_mu,
            'b_variance': largest_b_variance(ratio=target / summarize(nu, q), b_mu=b_mu)}


def target_from_bound(nu: np.ndarray = None, q: float = None, b_sigma: float = None, b_mu: float = None) -> float:
    """Return the target T (%p) that B_sigma and B_mu on every wafer guarantee (right side of Eq. (23) of [1])."""
    return (b_sigma + b_mu) / (1.0 - b_mu) * summarize(nu, q)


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


def sigma_limits(b_variance: float = None) -> tuple:
    """Return the under- and over-prediction limits of e_sigma for abs(e_sigma^2) <= B_(sigma^2) (Eq. (B8) of [1])."""
    if b_variance is None or not b_variance >= 0.0:
        raise ValueError(f"Eq. (B8) needs b_variance >= 0: {b_variance=}")
    return float(np.sqrt(max(1.0 - b_variance, 0.0)) - 1.0), float(np.sqrt(1.0 + b_variance) - 1.0)


def change_bound(nu: np.ndarray = None, q: float = None, b_variance: float = None, b_mu: float = None,
                 d_baseline: float = None) -> float:
    """Return the upper bound on Delta D (%p), Eq. (35) of [1] minus D^(b); its sign reversed is the Guaranteed Minimum Improvement."""
    return max(variance_bound_values(b_variance=b_variance, b_mu=b_mu)) * summarize(nu, q) - d_baseline


def break_even_variance(nu: np.ndarray = None, q: float = None, b_mu: float = None, d_baseline: float = None) -> float:
    """Return the largest B_(sigma^2) at which the upper bound on Delta D by Eq. (35) of [1] is at most 0."""
    return largest_b_variance(ratio=d_baseline / summarize(nu, q), b_mu=b_mu)


def bound_check(data: dict = None, q: float = None, sigma: np.ndarray = None) -> dict:
    """Return the conditions, bounds and gap steps of the upper bound on Delta D for the Proposed; sigma overrides sigma^p.

    B_mu, B_sigma and B_(sigma^2) are the largest abs(e_mu), abs(e_sigma) and abs(e_sigma^2) of the wafers.
    nu_bound is the NU Upper Bound by Eq. (35) of [1]; nu_bound_sigma is that by Eq. (23) with the largest abs(e_sigma).
    bound is nu_bound - D^(b), and -bound is the Guaranteed Minimum Improvement; bound_sigma uses the largest abs(e_sigma) in Eqs. (23), (33).
    """
    if data is None or q is None:
        raise ValueError('data and q are both required.')
    nu, sigma_p = data['nu'], data['p'][1] if sigma is None else sigma
    e_mu, e_sigma = data['p'][0] / data['t'][0] - 1.0, sigma_p / data['t'][1] - 1.0
    e_variance = (1.0 + e_sigma) ** 2 - 1.0
    b_mu, b_sigma, b_variance = (float(np.abs(e).max()) for e in (e_mu, e_sigma, e_variance))
    if b_mu >= 1:
        raise ValueError(f"Eqs. (23) and (35) need B_mu < 1: {b_mu=}")
    d_b, d_p = representative_error(data, 'b', 'b', q), representative_error(data, 'p', 'p', q, sigma=sigma_p)
    size = nu * (np.abs(e_sigma) + np.abs(e_mu))
    steps = [d_p, summarize(size / (1.0 + e_mu), q), summarize(size / (1.0 - b_mu), q),
             target_from_bound(nu=nu, q=q, b_sigma=b_sigma, b_mu=b_mu)]
    bound = change_bound(nu=nu, q=q, b_variance=b_variance, b_mu=b_mu, d_baseline=d_b)
    steps.append(bound + d_b)
    # Eq. (23) with B_sigma and Eq. (35) with B_(sigma^2) have no general order, so the last step may decrease.
    if np.any(np.diff(steps[:-1]) < -1e-12):
        raise ArithmeticError(f"a replacement step decreases the value: {steps=}")
    return {'e_mu': e_mu, 'e_sigma': e_sigma, 'e_variance': e_variance, 'b_mu': b_mu, 'b_sigma': b_sigma,
            'b_variance': b_variance, 'above': int(np.sum(np.abs(e_variance) > 1)), 'd_p': d_p, 'delta': d_p - d_b,
            'nu_bound': steps[4], 'nu_bound_sigma': steps[3], 'bound': bound, 'bound_sigma': steps[3] - d_b, 'parts': np.diff(steps), 'gap': steps[-1] - steps[0],
            'break_even': break_even_variance(nu=nu, q=q, b_mu=b_mu, d_baseline=d_b)}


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
    return '평균' if q == 'mean' else f'{q:.4g}'


def loocv_error(data: dict = None, fit=None, groups: np.ndarray = None) -> np.ndarray:
    """Return the NU APE of the Proposed after a LOOCV correction; fit(sigma^, sigma) returns the correcting function."""
    if data is None or fit is None or groups is None:
        raise ValueError('data, fit and groups are all required.')
    hat, sigma = data['p'][1], data['t'][1]
    corrected = np.empty_like(hat)
    for i in range(hat.size):
        keep = groups == groups[i]
        keep[i] = False
        corrected[i] = fit(hat[keep], sigma[keep])(hat[i])
    return np.abs(100.0 * corrected / data['p'][0] - data['nu'])


def over_prediction_tables(data: dict = None) -> list:
    """Return the lines of Tables 9, 10, 11, 12 and 22."""
    sigma, base, hat, nu = data['t'][1], data['b'][1], data['p'][1], data['nu']
    if sum(SPLITS.values()) != sigma.size:
        raise ValueError(f"SPLITS does not match the dataset: {SPLITS=}, {sigma.size=}")
    split = np.repeat(list(SPLITS), list(SPLITS.values()))
    e, error = 100.0 * (hat / sigma - 1.0), np.abs(100.0 * hat / data['p'][0] - nu)
    lines = ['', 'Table 22. P90 and P95 improvement rates of stdev and variance errors', '']
    kinds = {'stdev RPE': lambda x: 100.0 * np.abs(x / sigma - 1.0), 'stdev APE': lambda x: np.abs(x - sigma),
             'variance RPE': lambda x: 100.0 * np.abs(x ** 2 / sigma ** 2 - 1.0), 'variance APE': lambda x: np.abs(x ** 2 - sigma ** 2)}
    for name, kind in kinds.items():
        for q in (0.90, 0.95):
            b, p = summarize(kind(base), q), summarize(kind(hat), q)
            lines.append(f'{name} P{100 * q:.0f}: {b:.4g} -> {p:.4g}, {100 * (1 - p / b):.4g} %')
    slope, intercept = np.polyfit(hat, sigma, 1)
    lines += ['', 'Table 9. Dispersion of predicted and measured sigma', '',
              f'mean {hat.mean():.4g} / {sigma.mean():.4g} = {hat.mean() / sigma.mean():.4g}, '
              f'SD {hat.std(ddof=1):.4g} / {sigma.std(ddof=1):.4g} = {hat.std() / sigma.std():.4g}, '
              f'sigma = {intercept:.4g} + {slope:.4g} sigma^',
              f'in-sample P95 D^(p) {summarize(np.abs(100 * (intercept + slope * hat) / data["p"][0] - nu), 0.95):.4g}, '
              f'slope without the largest sigma^ {np.polyfit(np.delete(hat, hat.argmax()), np.delete(sigma, hat.argmax()), 1)[0]:.4g}',
              '', 'Table 10. Bias by sigma^ range', '']
    for low, high in zip(SIGMA_EDGES[:-1], SIGMA_EDGES[1:]):
        k = (hat >= low) & (hat < high)
        lines.append(f'{low:.0f}-{high:.0f}: n {k.sum()}, e_sigma {e[k].mean():+.4g} %, sigma^ - sigma {(hat - sigma)[k].mean():+.4g}')
    lines += ['', 'Table 11. Bias and dispersion by split', '']
    for name, k in [(s, split == s) for s in SPLITS] + [('all', split > 0)]:
        lines.append(f'{name}: over-predicted {(e[k] > 0).sum()}/{k.sum()}, e_sigma {e[k].mean():+.4g} %, SD ratio {hat[k].std() / sigma[k].std():.4g}, '
                     f'slope {np.polyfit(hat[k], sigma[k], 1)[0]:.4g}, P95 {summarize(error[k], 0.95):.4g} %p')
    order = np.argsort(-nu)
    lines.append(f'mean e_sigma of the {HIGH_NU_WAFERS} wafers of the highest NU {e[order[:HIGH_NU_WAFERS]].mean():+.4g} %, '
                 f'of the others {e[order[HIGH_NU_WAFERS:]].mean():+.4g} %')
    lines += ['', 'Table 12. Recalibration methods (LOOCV)', '']
    everything = np.zeros_like(split)
    methods = {'linear': (lambda x, y: np.poly1d(np.polyfit(x, y, 1)), everything),
               'linear by split': (lambda x, y: np.poly1d(np.polyfit(x, y, 1)), split),
               'ratio k = median(sigma / sigma^)': (lambda x, y: np.poly1d([np.median(y / x), 0.0]), everything)}
    for name, (fit, groups) in methods.items():
        corrected = loocv_error(data, fit, groups)
        lines.append(f'{name}: P95 {summarize(corrected, 0.95):.4g}, P99 {summarize(corrected, 0.99):.4g}')
    return lines


def four_case_tables(data: dict = None, q: float = None, recalibrated: np.ndarray = None) -> list:
    """Return the lines of Tables 24 to 27 at q; recalibrated is sigma~ of the Proposed."""
    if data is None or q is None or recalibrated is None:
        raise ValueError('data, q and recalibrated are all required.')
    nu, true = data['nu'], data['t']
    e = {m: (data[m][0] / true[0] - 1.0, data[m][1] / true[1] - 1.0) for m in 'bp'}
    cases = {'00': 'bb', '10': 'pb', '01': 'bp', '11': 'pp'}   # models of mu and sigma
    errors = {k: nu * np.abs((e[c][1] - e[a][0]) / (1.0 + e[a][0])) for k, (a, c) in cases.items()}   # Eq. (18) of [1]
    d = {k: summarize(x, q) for k, x in errors.items()}   # Eq. (19) of [1]
    for k, (a, c) in cases.items():
        if not np.isclose(d[k], representative_error(data, a, c, q)):
            raise ArithmeticError(f"Eq. (19) disagrees with representative_error: {k=}")
    rank = int((nu.size - 1) * q)   # 0-based rank of the lower value of the interpolation
    wafers = sorted({i for k in ('00', '11') for i in np.argsort(errors[k])[rank:rank + 2]}, key=lambda i: -nu[i])
    lines = ['', 'Table 24. Wafers that determine D_00 and D_11', '',
             '| wafer | NU | e_mu^(b) | e_sigma^(b) | e_mu^(p) | e_sigma^(p) |', '|---|---|---|---|---|---|']
    lines += [f"| {data['wafer'][i]} | {nu[i]:.4g} | " + ' | '.join(f'{100 * e[m][j][i]:+.4g}' for m in 'bp' for j in (0, 1)) + ' |' for i in wafers]
    lines += ['', 'Table 25. NU APEs of the four cases (%p)', '', '| wafer | E_00 | E_10 | E_01 | E_11 |', '|---|---|---|---|---|']
    lines += [f"| {data['wafer'][i]} | " + ' | '.join(f'{x[i]:.4g}' for x in errors.values()) + ' |' for i in wafers]
    lines.append('| D_uv | ' + ' | '.join(f'{x:.4g}' for x in d.values()) + ' |')
    i_mu, i_sigma, combined = d['00'] - d['10'], d['00'] - d['01'], d['00'] - d['11']
    lines += ['', 'Table 26. Model improvement (%p)', '',
              f'I_mu {i_mu:+.4g}, I_sigma {i_sigma:+.4g}, I_combined {combined:+.4g}, I_interaction {combined - i_mu - i_sigma:+.4g}, '
              f"R {100 * combined / d['00']:.4g} %"]
    limit = error_bound(nu=nu, q=q, target=CHECK_TARGET, b_mu=CHECK_B_MU)['b_sigma']
    lines += ['', f'Table 27. Error bound check (T {CHECK_TARGET:.4g} %p, B_mu {100 * CHECK_B_MU:.0f} %, B_sigma {100 * limit:.4g} %)', '',
              '| model | max abs(e_mu) | max abs(e_sigma) | within both | D^(m) |', '|---|---|---|---|---|']
    models = {'Baseline': (*e['b'], d['00']), 'Proposed': (*e['p'], d['11']),
              'recalibrated (LOOCV)': (e['p'][0], recalibrated / true[1] - 1.0, representative_error(data, 'p', 'p', q, sigma=recalibrated))}
    for name, (e_mu, e_sigma, value) in models.items():
        largest = np.abs(e_mu).max(), np.abs(e_sigma).max()
        inside = 'yes' if largest[0] <= CHECK_B_MU and largest[1] <= limit else 'no'
        lines.append(f'| {name} | {100 * largest[0]:.4g} % | {100 * largest[1]:.4g} % | {inside} | {value:.4g} |')
    return lines


def report(data: dict = None) -> str:
    """Return the tables as markdown text."""
    lines = []
    d_b = {q: representative_error(data, 'b', 'b', q) for q in QUANTILES}
    d_p = {q: representative_error(data, 'p', 'p', q) for q in QUANTILES}

    lines += ['Table 21. D^(m) by q (%p); R 95 % CI from a paired bootstrap of the wafers', '',
              '| q | D^(b) | D^(p) | Delta D | R | R 95 % CI |', '|---|---|---|---|---|---|']
    for q in QUANTILES:
        low, high = bootstrap_rate(data, q)
        lines.append(f'| {label(q)} | {d_b[q]:.4g} | {d_p[q]:.4g} | {d_p[q] - d_b[q]:+.4g} | '
                     f'{100 * (1 - d_p[q] / d_b[q]):.4g} % | {low:.4g} – {high:.4g} % |')

    lines += ['', 'Table 5. RPE of mu and sigma (%)', '', '| item | Baseline | Proposed |', '|---|---|---|']
    e = {m: (100 * (data[m][0] / data['t'][0] - 1), 100 * (data[m][1] / data['t'][1] - 1)) for m in 'bp'}
    lines.append(f"| e_mu mean / sd | {e['b'][0].mean():+.4g} / {e['b'][0].std(ddof=0):.4g} | "
                 f"{e['p'][0].mean():+.4g} / {e['p'][0].std(ddof=0):.4g} |")
    lines.append(f"| abs(e_mu) P95 | {np.percentile(abs(e['b'][0]), 95):.4g} | {np.percentile(abs(e['p'][0]), 95):.4g} |")
    lines.append(f"| e_sigma mean / sd | {e['b'][1].mean():+.4g} / {e['b'][1].std(ddof=0):.4g} | "
                 f"{e['p'][1].mean():+.4g} / {e['p'][1].std(ddof=0):.4g} |")
    for name, k in (('e_mu', 0), ('e_sigma', 1)):
        lines.append(f"| abs({name}) max | {abs(e['b'][k]).max():.4g} | {abs(e['p'][k]).max():.4g} |")
    variance = {m: 100 * ((1 + e[m][1] / 100) ** 2 - 1) for m in 'bp'}
    lines.append(f"| abs(e_sigma^2) max | {abs(variance['b']).max():.4g} | {abs(variance['p']).max():.4g} |")
    lines.append(f"| abs(e_sigma) mean | {abs(e['b'][1]).mean():.4g} | {abs(e['p'][1]).mean():.4g} |")

    recalibrated, a, b = loocv_recalibration(data)
    d_recal = {q: representative_error(data, 'p', 'p', q, sigma=recalibrated) for q in (0.95, 0.99)}
    lines += ['', 'Tables 14 and 15. LOOCV linear recalibration of sigma', '',
              f'a range {a.min():.4g}-{a.max():.4g}, b range {b.min():.4g}-{b.max():.4g}, '
              f'P95 D^(p) {d_recal[0.95]:.4g} %p, P99 D^(p) {d_recal[0.99]:.4g} %p']

    check = linearity_check(data)
    lines += ['', 'Table D1. Linearity check of the recalibration', '',
              f"sigma^ range {check['range'][0]:.4g}-{check['range'][1]:.4g}",
              f"quadratic term t {check['t_quadratic']:.4g}, R^2 {check['r2_linear']:.4g} -> {check['r2_quadratic']:.4g}",
              f"LOOCV P95 / P99 D^(p): degree 1 {check['loocv'][1][0.95]:.4g} / {check['loocv'][1][0.99]:.4g}, "
              f"degree 2 {check['loocv'][2][0.95]:.4g} / {check['loocv'][2][0.99]:.4g}",
              'mean residual by sigma^ quartile: ' + ', '.join(f'{lo:.4g}-{hi:.4g}: {m:+.4g}' for lo, hi, m in check['bins']),
              f"corr(abs residual, sigma^) {check['corr_abs_residual']:.4g}"]

    splits = {q: (shapley_against_truth(data, 'b', q), shapley_against_truth(data, 'p', q)) for q in SHAPLEY_QUANTILES}
    lines += ['', 'Table 6. Split of each model error into sigma and mu contributions (%p)', '',
              '| q | D^(b) | phi_sigma^(b) | phi_mu^(b) | D^(p) | phi_sigma^(p) | phi_mu^(p) |', '|---|---|---|---|---|---|---|']
    for q, (sb, sp) in splits.items():
        lines.append(f"| {label(q)} | {sb['D']:.4g} | {sb['phi_sigma']:.4g} | {sb['phi_mu']:.4g} | "
                     f"{sp['D']:.4g} | {sp['phi_sigma']:.4g} | {sp['phi_mu']:.4g} |")
    lines += ['', 'Table 23. Sigma and mu contributions as shares of R', '',
              '| q | sigma contribution | mu contribution | R |', '|---|---|---|---|']
    for q, (sb, sp) in splits.items():
        sigma_part = 100 * (sb['phi_sigma'] - sp['phi_sigma']) / (sb['D'] - sp['D'])
        mu_part = 100 * (sb['phi_mu'] - sp['phi_mu']) / (sb['D'] - sp['D'])
        lines.append(f"| {label(q)} | {sigma_part:.4g} % | {mu_part:.4g} % | {100 * (1 - sp['D'] / sb['D']):.4g} % |")

    q = 0.95
    cases = {'current': d_p[q], 'mu true': representative_error(data, 't', 'p', q),
             'sigma true': representative_error(data, 'p', 't', q)}
    lines += ['', 'Table 7. P95 R when the sigma or mu prediction changes', '', '| Proposed | P95 D^(p) | P95 R |', '|---|---|---|']
    for name, value in cases.items():
        lines.append(f'| {name} | {value:.4g} | {100 * (1 - value / d_b[q]):.4g} % |')
    sigma_hat, sigma_true = data['p'][1], data['t'][1]
    fitted = np.polyval(np.polyfit(sigma_hat, sigma_true, 1), sigma_hat)
    lines += ['', 'Table 15. P95 D^(p), bias and dispersion before and after the recalibration', '', '| Evaluation | P95 D^(p) | R | Improvement by the recalibration | Mean e_sigma | SD ratio |', '|---|---|---|---|---|---|']
    for name, sigma in {'before': sigma_hat, 'LOOCV': recalibrated, 'in-sample': fitted}.items():
        value = representative_error(data, 'p', 'p', q, sigma=sigma)
        lines.append(f'| {name} | {value:.4g} | {100 * (1 - value / d_b[q]):.4g} % | {100 * (1 - value / d_p[q]):.4g} % | '
                     f'{100 * (sigma / sigma_true - 1.0).mean():+.4g} % | {sigma.std(ddof=1) / sigma_true.std(ddof=1):.4g} |')
    nu = data['nu']
    lines += ['', f'Table 16. B_sigma and B_(sigma^2) that guarantee P95 D^(m) <= T, Eqs. (27), (37) of [1] (P95 NU {summarize(nu, q):.4g} %)', '',
              '| T (%p) | ' + ' | '.join(f'{name}, B_mu = {100 * m:.0f} %' for name in ('B_sigma', 'B_(sigma^2)') for m in B_MU_TARGET_STEPS) + ' |',
              '|---|' + '---|' * (2 * len(B_MU_TARGET_STEPS))]
    for target in TARGET_STEPS:
        limits = [error_bound(nu=nu, q=q, target=target, b_mu=m) for m in B_MU_TARGET_STEPS]
        if not all(x['b_sigma'] >= 0.0 for x in limits):
            raise ValueError(f"Eq. (27) needs B_sigma >= 0: {target=}")
        lines.append(f'| {target:.4g} | ' + ' | '.join(f'{100 * x[k]:.4g} %' for k in ('b_sigma', 'b_variance') for x in limits) + ' |')
    lines += ['', f'Table 17. Upper bound on P95 Delta D (%p), Eq. (35) of [1] minus D^(b) († : over-prediction value is the max; D^(b) {d_b[q]:.4g} %p)', '',
              '| B_(sigma^2) | Under-prediction limit of e_sigma | Over-prediction limit of e_sigma | ' + ' | '.join(f'B_mu = {100 * m:.0f} %' for m in B_MU_BOUND_STEPS) + ' |',
              '|---|---|---|' + '---|' * len(B_MU_BOUND_STEPS)]
    for u in B_VARIANCE_STEPS:
        bounds = [change_bound(nu=nu, q=q, b_variance=u, b_mu=m, d_baseline=d_b[q]) for m in B_MU_BOUND_STEPS]
        over = [np.argmax(variance_bound_values(b_variance=u, b_mu=m)) == 0 for m in B_MU_BOUND_STEPS]
        cells = ' | '.join(f'{100 * x:+.4g} %' for x in sigma_limits(u))
        lines.append(f'| {100 * u:.0f} % | {cells} | ' + ' | '.join(f"{x:+.4g}{' †' if o else ''}" for x, o in zip(bounds, over)) + ' |')
    even = [break_even_variance(nu=nu, q=q, b_mu=m, d_baseline=d_b[q]) for m in B_MU_BOUND_STEPS]
    lines.append('| B_(sigma^2) at bound 0 | | | ' + ' | '.join(f'{100 * x:.4g} %' for x in even) + ' |')
    checks = {'Proposed': bound_check(data, q), 'recalibrated (LOOCV)': bound_check(data, q, sigma=recalibrated)}
    lines += ['', 'Tables 18 and 20. Target specification check and observed bounds', '']
    limit = break_even_variance(nu=nu, q=q, b_mu=CHECK_B_MU, d_baseline=d_b[q])
    for name, c in checks.items():
        lines.append(f"{name}: max abs(e_mu) <= {100 * CHECK_B_MU:.4g} % {c['b_mu'] <= CHECK_B_MU}, "
                     f"max abs(e_sigma^2) < {100 * limit:.4g} % {c['b_variance'] < limit} "
                     f"({int(np.sum(np.abs(c['e_variance']) < limit))} wafers below)")
        lines.append(f"{name}: B_mu {100 * c['b_mu']:.4g} %, max abs(e_sigma) {100 * c['b_sigma']:.4g} %, "
                     f"max abs(e_sigma^2) {100 * c['b_variance']:.4g} % ({c['above']} wafers above 100 %), "
                     f"NU Upper Bound by Eq. (35) {c['nu_bound']:.4g} %p, by Eq. (23) {c['nu_bound_sigma']:.4g} %p, upper bound on Delta D {c['bound']:+.4g} %p, Guaranteed Minimum Improvement {-c['bound']:+.4g} %p, "
                     f"Eqs. (23), (33) {c['bound_sigma']:+.4g} %p, Delta D {c['delta']:+.4g} %p, D^(p) {c['d_p']:.4g} %p, "
                     f"break-even B_(sigma^2) {100 * c['break_even']:.4g} %")
    lines += ['', 'Table 19. Gap by replacement step (%p): (B4), (B5), (B7), (35)', '']
    for name, c in checks.items():
        lines.append(f"{name}: " + ', '.join(f'{x if abs(x) > 1e-12 else 0.0:.4g}' for x in c['parts']) + f", gap {c['gap']:.4g}")
    lines += ['', 'Table 8. Wafers with the largest abs(e_sigma^2) of the Proposed', '',
              '| wafer | e_sigma^2 | e_sigma | e_mu | NU | EPNU | e_sigma^2 recalibrated |', '|---|---|---|---|---|---|---|']
    c, after = checks['Proposed'], checks['recalibrated (LOOCV)']
    epnu = np.abs(100.0 * data['p'][1] / data['p'][0] - nu)
    for i in np.argsort(-np.abs(c['e_variance']))[:TOP_WAFERS]:
        lines.append(f"| {data['wafer'][i]} | {100 * c['e_variance'][i]:+.4g} % | {100 * c['e_sigma'][i]:+.4g} % | "
                     f"{100 * c['e_mu'][i]:+.4g} % | {nu[i]:.4g} % | {epnu[i]:.4g} | {100 * after['e_variance'][i]:+.4g} % |")
    top = np.argsort(-np.abs(after['e_variance']))[0]
    lines.append(f"recalibrated maximum: {data['wafer'][top]} e_sigma^2 {100 * after['e_variance'][top]:+.4g} %, "
                 f"e_sigma {100 * after['e_sigma'][top]:+.4g} %")
    lines += over_prediction_tables(data)
    lines += four_case_tables(data, q, recalibrated)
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
