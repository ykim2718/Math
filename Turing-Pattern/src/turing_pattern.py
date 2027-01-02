# Math/Turing-Pattern/src/turing_pattern.py
"""Solve the two-substance reaction-diffusion model of the Turing pattern note, check its formulas and draw its figures.

u makes the pattern and v suppresses it: u_t = Du lap(u) + u^2 (1 - v) - (F + k) u, v_t = Dv lap(v) + u^2 (1 - v) - F v.
Without an option the script prints Table 3 and runs the checks of section 8; with --figure it also writes Fig 1 to 3.
"""

import argparse
import math
import pathlib
from concurrent.futures import ProcessPoolExecutor

import numpy as np

__author__ = 'yRocket'
__version__ = "0.1.0+20270101"  # Semantic Versioning: Major.Minor.Patch+YYYYMMDD
__all__ = ["PRESETS", "uniform_state", "growth_rate", "turing_unstable", "laplacian", "step", "simulate"]

DU, DV = 0.08, 0.16
PULSE = 450  # time between two drops at the center of the rings
TURING = (0.070, 0.062)  # F and k that meet the Turing condition
# name: F, k, diffusion multiplier, starting layout, time drawn in Fig 3
PRESETS: dict[str, tuple[float, float, float, str, int]] = {
    'Spots': (0.030, 0.063, 1, 'random', 8000),
    'Large spots': (0.030, 0.063, 4, 'random', 8000),
    'Stripes': (0.037, 0.060, 1, 'lines', 8000),
    'Maze': (0.029, 0.057, 1, 'random', 8000),
    'Holes': (0.039, 0.058, 1, 'random', 8000),
    'Rings': (0.010, 0.037, 1, 'pulse', 3000),
    'Spiral': (0.010, 0.037, 1, 'broken', 3000),
    'Splitting spots': (0.028, 0.062, 1, 'one', 4000),
}


def uniform_state(F: float, k: float) -> tuple[float, float] | None:
    """Return the nonzero uniform state (larger u), or None if F < 4 (F + k)^2."""
    c = F + k
    disc = 1 - 4 * c * c / F
    if disc < 0:
        return None
    u = F / (2 * c) * (1 + math.sqrt(disc))
    return u, c * u / F


def jacobian(F: float, k: float) -> np.ndarray:
    """Return the reaction Jacobian at the nonzero uniform state."""
    u, _ = uniform_state(F, k)
    c = F + k
    return np.array([[c, -u * u], [2 * c, -u * u - F]])


def growth_rate(F: float, k: float, q2: float, Du: float = DU, Dv: float = DV) -> float:
    """Return the largest real part of the growth rate for the squared wavenumber q2."""
    return float(np.linalg.eigvals(jacobian(F, k) - q2 * np.diag([Du, Dv])).real.max())


def turing_unstable(F: float, k: float, Du: float = DU, Dv: float = DV) -> bool:
    """Tell whether the uniform state is stable without diffusion and unstable with it."""
    if uniform_state(F, k) is None:
        return False
    c, u2, d = F + k, uniform_state(F, k)[0] ** 2, Dv / Du
    if not (u2 > k and u2 > F):
        return False
    h = d * c - u2 - F
    return h > 0 and h * h > 4 * d * c * (u2 - F)


def laplacian(a: np.ndarray, wall: bool = True) -> np.ndarray:
    """Return the nine-point Laplacian, with closed walls or with periodic edges."""
    p = np.pad(a, 1, mode='edge' if wall else 'wrap')
    side = p[:-2, 1:-1] + p[2:, 1:-1] + p[1:-1, :-2] + p[1:-1, 2:]
    corner = p[:-2, :-2] + p[:-2, 2:] + p[2:, :-2] + p[2:, 2:]
    return (4 * side + corner - 20 * a) / 6


def step(u, v, F, k, Du=DU, Dv=DV, dt=1.0, wall=True):
    """Advance u and v by one explicit Euler step."""
    r = u * u * (1 - v)
    return (u + dt * (Du * laplacian(u, wall) + r - (F + k) * u),
            v + dt * (Dv * laplacian(v, wall) + r - F * v))


def drop(u, v, cx, cy, size, angle):
    """Add an oval drop of both substances in place."""
    y, x = np.mgrid[:u.shape[0], :u.shape[1]]
    a = (x - cx) * math.cos(angle) + (y - cy) * math.sin(angle)
    b = (y - cy) * math.cos(angle) - (x - cx) * math.sin(angle)
    d = (a * a / 1.5 + b * b * 1.5) / size
    np.maximum(u, 0.4 * np.exp(-d / 8), out=u)
    np.maximum(v, 0.5 * np.exp(-d / 32), out=v)


def simulate(name: str, n: int = 220, Du: float = DU) -> np.ndarray:
    """Return u of a preset at the time drawn in Fig 3."""
    F, k, size, layout, end = PRESETS[name]
    rng = np.random.default_rng(1)
    u, v = np.zeros((n, n)), np.zeros((n, n))
    mid, x = (n - 1) / 2, np.arange(n)
    if layout == 'random':
        for _ in range(round(50 / size) + 4):
            drop(u, v, *rng.random(2) * n, size, rng.random() * math.pi)
    elif layout == 'lines':
        w = 0.5 + 0.5 * np.cos(2 * np.pi * (x + 0.5) / (n / round(n / 11)))
        u[:], v[:] = 0.35 * w, 0.5 + 0.1 * w
        u += 0.01 * rng.random((n, n))
    elif layout == 'broken':
        top = np.arange(n)[:, None] < mid
        front, spent = top & (abs(x - mid) < 4), top & (x - mid >= 4) & (x - mid < 20)
        u[front], v[front], v[spent] = 0.4, 0.4, 0.8
    else:
        drop(u, v, mid, mid, size, 0.5)
    dt = min(1.0, 0.3 / (DV * size))
    time, pulse = 0.0, PULSE
    while time < end:
        u, v = step(u, v, F, k, Du * size, DV * size, dt)
        time += dt
        if layout == 'pulse' and time >= pulse:
            drop(u, v, mid, mid, size, 0.5)
            pulse += PULSE
    return u


def from_noise(F, k, Du, times, n=220, start='uniform', noise=0.01) -> list[np.ndarray]:
    """Return u at the given times, starting from a uniform state with relative noise and periodic edges."""
    rng = np.random.default_rng(0)
    u0, v0 = uniform_state(F, k) if start == 'uniform' else (0.01, 0.0)
    u, v = u0 * (1 + noise * rng.standard_normal((n, n))), np.full((n, n), v0)
    out = [u.copy()] if times[0] == 0 else []
    for t in range(1, times[-1] + 1):
        u, v = step(u, v, F, k, Du, wall=False)
        if t in times:
            out.append(u.copy())
    return out


def wavelength(a: np.ndarray) -> float:
    """Return the mean wavelength from the power-weighted mean wavenumber around the spectral peak."""
    n = a.shape[0]
    p = abs(np.fft.fft2(a - a.mean())) ** 2
    f = np.hypot(*np.meshgrid(np.fft.fftfreq(n), np.fft.fftfreq(n)))
    bins = np.round(f * n).astype(int)
    power = np.bincount(bins.ravel(), p.ravel())[:n // 2]
    peak = int(power[1:].argmax()) + 1
    m = np.arange(len(power))
    near = (m > 0.6 * peak) & (m < 1.5 * peak)
    return n / float((power[near] * m[near]).sum() / power[near].sum())


def fastest(F, k) -> tuple[float, float]:
    """Return the growth rate and the wavelength of the fastest-growing wave."""
    q = np.linspace(0.05, 1.5, 2901)
    s = [growth_rate(F, k, x * x) for x in q]
    return max(s), 2 * math.pi / q[int(np.argmax(s))]


def table() -> None:
    print("Table 3")
    for name, (F, k, *_) in list(PRESETS.items()) + [('Turing', (*TURING,))]:
        s = uniform_state(F, k)
        print(f"{name:16s} F={F:.3f} k={k:.3f} 4(F+k)^2={4 * (F + k) ** 2:.5f}", end=' ')
        print("no uniform state" if s is None else
              f"u*={s[0]:.4f} v*={s[1]:.4f} u*^2={s[0] ** 2:.5f} stable={s[0] ** 2 > k} turing={turing_unstable(F, k)}")


def check(shots, patterns, equal) -> None:
    F, k = TURING
    # 1. the closed-form Jacobian against central differences, over a grid of F and k
    worst, count, agree = 0.0, 0, 0
    for F_ in np.arange(0.005, 0.1001, 0.0025):
        for k_ in np.arange(0.030, 0.0701, 0.001):
            s = uniform_state(F_, k_)
            if s is None or 1 - 4 * (F_ + k_) ** 2 / F_ < 1e-9:
                continue
            f = lambda w: np.array([w[0] ** 2 * (1 - w[1]) - (F_ + k_) * w[0], w[0] ** 2 * (1 - w[1]) - F_ * w[1]])
            h = 1e-6
            J = np.column_stack([(f(np.array(s) + h * e) - f(np.array(s) - h * e)) / (2 * h) for e in np.eye(2)])
            worst = max(worst, abs(J - jacobian(F_, k_)).max(), abs(f(np.array(s))).max())
            count += 1
            s0 = growth_rate(F_, k_, 0)
            top = max(growth_rate(F_, k_, q * q) for q in np.linspace(0, 2, 401))
            agree += turing_unstable(F_, k_) == (s0 < 0 < top)
            assert not turing_unstable(F_, k_, DU, DU)
    print(f"1. Jacobian: {count} states, largest difference {worst:.1e}; condition (12) agrees in {agree}")
    a, b = jacobian(F, k), np.linalg.det(jacobian(F, k))
    root = (math.sqrt(b) + math.sqrt(b - a[0, 0] * a[1, 1])) / a[0, 0]
    print(f"   smallest Dv/Du at the Turing point: {root ** 2:.3f}")
    # 2. the growth rate against the simulation of one small wave
    n, dt, error = 64, 0.05, 0.0
    for m in range(1, 13):
        q2 = 2 - 2 * math.cos(2 * math.pi * m / n)
        w, V = np.linalg.eig(jacobian(F, k) - q2 * np.diag([DU, DV]))
        i = int(w.real.argmax())
        if abs(w[i].imag) > 0:
            continue
        wave = np.tile(np.cos(2 * np.pi * m * np.arange(n) / n), (4, 1))
        u0, v0 = uniform_state(F, k)
        u, v = u0 + 1e-7 * V[0, i].real * wave, v0 + 1e-7 * V[1, i].real * wave
        a = np.ptp(u)
        for _ in range(2000):
            u, v = step(u, v, F, k, dt=dt, wall=False)
        error = max(error, abs(math.log(np.ptp(u) / a) / (2000 * dt) - w[i].real))
        last = m
    print(f"2. growth rate: waves up to {last}, largest difference {error:.1e}")
    # 3. wavelength
    s, lam = fastest(F, k)
    print(f"3. fastest wave: growth {s:.5f}, wavelength {lam:.2f}; while still small {wavelength(shots['small'][0]):.2f}, later",
          ', '.join(f"{wavelength(a):.2f}" for a in shots['two'][1:]))
    print("   spread of u:", *(f"{k_}: " + ' '.join(f"{a.std():.5f}" for a in v) for k_, v in shots.items() if k_ != 'small'))
    # 4. size
    a, b = wavelength(patterns['Spots']), wavelength(patterns['Large spots'])
    print(f"   spread while small {shots['small'][0].std():.1e}")
    print(f"4. spacing: {a:.2f} and {b:.2f}, ratio {b / a:.3f}")
    # 5. low noise near zero dies for every preset
    top = max(from_noise(F_, k_, DU, [2000], 64, 'zero')[0].max() for F_, k_, *_ in PRESETS.values())
    print(f"5. 1 % drop-free start: largest u after 2000 is {top:.1e}")
    print("6. equal diffusion, largest u:", ', '.join(f"{name} {a.max():.1e}" for name, a in equal.items()))
    for name, a in patterns.items():
        assert a.max() > 0.1, name


def figures(shots, patterns) -> None:
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from matplotlib.colors import LinearSegmentedColormap
    plt.rcParams.update({'font.family': ['Segoe UI', 'DejaVu Sans'], 'font.size': 10, 'svg.fonttype': 'path',
                         'svg.hashsalt': 'turing', 'text.color': '#191919'})
    out = pathlib.Path(__file__).resolve().parents[1] / 'turing-pattern-ko_fig'
    out.mkdir(exist_ok=True)
    cmap = LinearSegmentedColormap.from_list('teal', ['#0a141c', '#0f4c52', '#14a090', '#f4f0d6'])
    show = dict(cmap=cmap, vmin=0, vmax=0.4, interpolation='bilinear')

    fig, axes = plt.subplots(2, 4, figsize=(8.08, 4.2), layout='constrained')
    for ax, (name, a) in zip(axes.flat, patterns.items()):
        im = ax.imshow(a, **show)
        ax.set_title(name, fontsize=10)
        ax.axis('off')
    fig.colorbar(im, ax=axes, shrink=0.7, label='u', ticks=[0, 0.1, 0.2, 0.3, 0.4]).outline.set_visible(False)
    fig.savefig(out / 'fig3.png', dpi=160)

    F, k = TURING
    q = np.linspace(0, 1.1, 441)
    fig, ax = plt.subplots(figsize=(6.06, 3.3), layout='constrained')
    for Dv, color, label, at in ((DV, '#257de0', 'Dᵥ = 2Dᵤ', 0.86), (DU, '#f47230', 'Dᵥ = Dᵤ', 0.50)):
        y = np.array([growth_rate(F, k, x * x, DU, Dv) for x in q])
        ax.plot(q, y, color=color, lw=2, label=label)
        ax.annotate(label, (at, np.interp(at, q, y)), xytext=(8, 6), textcoords='offset points', color='#666666')
    s, lam = fastest(F, k)
    ax.plot(2 * np.pi / lam, s, 'o', ms=8, color='#257de0', mec='white', mew=2)
    ax.annotate(f'q = {2 * np.pi / lam:.3f}, λ = {lam:.1f}', (2 * np.pi / lam, s), xytext=(0, 9),
                textcoords='offset points', ha='center', color='#666666')
    ax.axhline(0, color='#8a8984', lw=1)
    ax.set(xlabel='Wavenumber q', ylabel='Growth rate Re σ', xlim=(0, 1.1), ylim=(-0.04, 0.015))
    ax.grid(color='#e7e7e7', lw=0.8)
    ax.tick_params(length=0, colors='#666666')
    ax.spines[:].set_visible(False)
    fig.savefig(out / 'fig1.svg', metadata={'Date': None})

    fig, axes = plt.subplots(2, 4, figsize=(8.08, 4.2), layout='constrained')
    for row, key, label in ((0, 'two', 'Dᵥ = 2Dᵤ'), (1, 'one', 'Dᵥ = Dᵤ')):
        for ax, a, t in zip(axes[row], shots[key], TIMES):
            im = ax.imshow(a, **show)
            ax.set(xticks=[], yticks=[])
            ax.spines[:].set_visible(False)
            if row == 0:
                ax.set_title(f't = {t}', fontsize=10)
        axes[row, 0].set_ylabel(label)
    fig.colorbar(im, ax=axes, shrink=0.7, label='u', ticks=[0, 0.1, 0.2, 0.3, 0.4]).outline.set_visible(False)
    fig.savefig(out / 'fig2.png', dpi=160)


TIMES = [0, 1000, 2000, 10000]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--figure', action='store_true', help='write Fig 1 to 3')
    args = parser.parse_args()
    table()
    with ProcessPoolExecutor(6) as pool:
        runs = {name: pool.submit(simulate, name) for name in PRESETS}
        noise = {key: pool.submit(from_noise, *TURING, Du, TIMES) for key, Du in (('two', DU), ('one', DV))}
        noise['small'] = pool.submit(from_noise, *TURING, DU, [2000], noise=1e-6)
        same = {name: pool.submit(simulate, name, 220, DV) for name in ('Spots', 'Stripes', 'Maze', 'Holes', 'Rings', 'Spiral')}
        patterns = {name: r.result() for name, r in runs.items()}
        shots = {key: r.result() for key, r in noise.items()}
        equal = {name: r.result() for name, r in same.items()}
    check(shots, patterns, equal)
    if args.figure:
        figures(shots, patterns)


if __name__ == '__main__':
    main()
