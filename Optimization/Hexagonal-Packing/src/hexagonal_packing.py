# Math/Optimization/Hexagonal-Packing/src/hexagonal_packing.py
"""Solve the width-constrained compact hexagonal packing (WCCHP) exactly, verify it and draw Fig 1 of the note.

N equal circles are placed in horizontally centered rows of a hexagonal lattice, at most M per row, so that the mean
squared distance of the circle centers from their centroid is smallest. Without an option the script runs the
checks of section 8.4 and prints Table 2; with --figure it also writes Fig 1.
"""

import argparse
import pathlib
import sys
from collections.abc import Iterator
from fractions import Fraction
from itertools import combinations
from math import isclose, sqrt

__author__ = 'yRocket'
__version__ = "0.1.0+20270101"  # Semantic Versioning: Major.Minor.Patch+YYYYMMDD
__all__ = ["optimize", "coordinates", "direct_penalty", "all_rows", "verify", "draw"]

FIGURE_COUNTS: tuple[int, ...] = (2, 3, 4, 5, 6, 7, 9, 10, 11, 14)  # N of each panel of Fig 1


def optimize(N: int, M: int) -> tuple[tuple[int, ...], Fraction]:
    """Return the optimal circle count of each row and the exact penalty J, by branch and bound."""
    if not isinstance(N, int) or not isinstance(M, int) or N < 1 or M < 1:
        raise ValueError(f"N and M must be positive integers: {N=}, {M=}")
    if M == 1 and N > 1:
        raise ValueError(f"No feasible layout for M = 1 and N > 1: {N=}")
    best_rows = None
    best_q = None

    def dfs(rows, K, A, B, C):
        nonlocal best_rows, best_q
        if K == N:
            q = N * A + 9 * (N * C - B * B)
            key = (len(rows), tuple(-v for v in rows))
            if best_q is None or q < best_q or (
                    q == best_q and key < (len(best_rows), tuple(-v for v in best_rows))):
                best_q, best_rows = q, rows
            return
        j = len(rows)
        for v in range(min(M, N - K), 0, -1):
            if rows and (rows[-1] + v) % 2 == 0:
                continue
            k = K + v
            a = A + v * (v * v - 1)
            b = B + j * v
            c = C + j * j * v
            # Lower bound from the central moment of the partial layout
            if best_q is not None and N * (k * a + 9 * (k * c - b * b)) > k * best_q:
                continue
            dfs(rows + (v,), k, a, b, c)

    dfs((), 0, 0, 0, 0)
    return best_rows, Fraction(best_q, 12 * N * N)


def coordinates(rows: tuple[int, ...], d: float = 1.0) -> list[tuple[float, float]]:
    """Return the circle centers with the centroid at the origin and y pointing down."""
    if d <= 0:
        raise ValueError(f"d must be positive: {d=}")
    j_bar = sum(j * v for j, v in enumerate(rows)) / sum(rows)
    return [(d * (i - (v - 1) / 2), d * sqrt(3) / 2 * (j - j_bar)) for j, v in enumerate(rows) for i in range(v)]


def direct_penalty(rows: tuple[int, ...]) -> float:
    """Return J computed from the coordinates instead of the closed form."""
    points = coordinates(rows)
    x_bar = sum(x for x, _ in points) / len(points)
    y_bar = sum(y for _, y in points) / len(points)
    return sum((x - x_bar) ** 2 + (y - y_bar) ** 2 for x, y in points) / len(points)


def all_rows(N: int, M: int, previous: int | None = None) -> Iterator[tuple[int, ...]]:
    """Yield every feasible layout without pruning."""
    if N == 0:
        yield ()
        return
    for v in range(1, min(N, M) + 1):
        if previous is None or (previous + v) % 2 == 1:
            for tail in all_rows(N - v, M, v):
                yield (v,) + tail


def check(condition: bool, message: str) -> None:
    """Raise when a verification fails; unlike assert, it also runs under python -O."""
    if not condition:
        raise RuntimeError(message)


def verify(N: int, M: int) -> tuple[tuple[int, ...], Fraction]:
    """Solve one case and check its constraints, its coordinates and its penalty."""
    rows, J = optimize(N, M)
    points = coordinates(rows)
    check(sum(rows) == N and all(1 <= v <= M for v in rows), f"count or width: {N=}, {M=}, {rows=}")
    check(all((a + b) % 2 == 1 for a, b in zip(rows, rows[1:])), f"parity: {N=}, {M=}, {rows=}")
    check(len(points) == N and len(set(points)) == N, f"duplicate centers: {N=}, {M=}, {rows=}")
    check(abs(sum(x for x, _ in points)) < 1e-9 and abs(sum(y for _, y in points)) < 1e-9, f"centroid: {N=}, {M=}")
    check(all((x - u) ** 2 + (y - v) ** 2 >= 1 - 1e-9 for (x, y), (u, v) in combinations(points, 2)),
          f"overlap: {N=}, {M=}, {rows=}")
    check(isclose(float(J), direct_penalty(rows), abs_tol=1e-10), f"closed form: {N=}, {M=}, {rows=}")
    return rows, J


def report() -> str:
    """Run the checks of section 8.4 and return Table 2 as markdown."""
    cases = [(N, M) for M in range(2, 7) for N in range(2, 13)]
    for N, M in cases:
        brute = min(direct_penalty(rows) for rows in all_rows(N, M))
        check(isclose(float(verify(N, M)[1]), brute, rel_tol=1e-10, abs_tol=1e-10), f"not optimal: {N=}, {M=}")
    check(optimize(1, 1) == ((1,), Fraction(0)), "N = M = 1")
    try:
        optimize(2, 1)
    except ValueError:
        pass
    else:
        raise RuntimeError("N = 2, M = 1 must be infeasible")
    lines = [f"{len(cases)} exhaustive comparisons and the edge cases passed.", "",
             "| N | Rows | H | W | J |", "| :-: | :-: | :-: | :-: | :-: |"]
    for N in range(2, 26):
        rows, J = verify(N, 4)
        lines.append(f"| {N} | {'–'.join(map(str, rows))} | {len(rows)} | {max(rows)} | {float(J):.6f} |")
    return "\n".join(lines)


def draw(path: pathlib.Path, M: int = 4) -> None:
    """Write the optimal layouts of FIGURE_COUNTS as one SVG, five panels per line, each aligned to its top row."""
    width, margin, columns, d, radius = 606, 16, 5, 25.0, 11.5
    panel = (width - 2 * margin) / columns
    parts, top = [], 58.0
    for start in range(0, len(FIGURE_COUNTS), columns):
        group = [(N, optimize(N, M)[0]) for N in FIGURE_COUNTS[start:start + columns]]
        for k, (N, rows) in enumerate(group):
            cx = margin + panel * (k + 0.5)
            parts.append(f'<text x="{cx:.1f}" y="{top + 14:.1f}" font-size="14" font-weight="600" fill="#0f172a">'
                         f'<tspan font-style="italic">N</tspan> = {N}</text>')
            parts.append(f'<text x="{cx:.1f}" y="{top + 34:.1f}" font-size="13" fill="#64748b">'
                         f'{"–".join(map(str, rows))}</text>')
            points = coordinates(rows, d)
            shift = top + 48 + radius - points[0][1]
            parts += [f'<circle cx="{cx + x:.2f}" cy="{y + shift:.2f}" r="{radius}" fill="#4f46e5"/>' for x, y in points]
        top += 48 + 2 * radius + d * sqrt(3) / 2 * (max(len(rows) for _, rows in group) - 1) + 26
    height = round(top - 26 + margin)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join([
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" '
        'role="img" font-family="Inter, \'Segoe UI\', Arial, sans-serif">',
        f'<title>Optimal layouts for M = {M}</title>',
        f'<desc>Circle layouts for N = {", ".join(map(str, FIGURE_COUNTS))}, labeled with the circles per row.</desc>',
        f'<rect width="{width}" height="{height}" fill="#ffffff"/>',
        f'<text x="{margin}" y="34" font-size="18" font-weight="600" fill="#0f172a">Optimal layouts for '
        f'<tspan font-style="italic">M</tspan> = {M}</text>',
        '<g text-anchor="middle">', *parts, '</g>', '</svg>', '']), encoding="utf-8", newline="\n")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("-v", "--version", action="version", version=__version__)
    parser.add_argument("--figure", action="store_true", help="also write Fig 1 of the note")
    return parser.parse_args()


if __name__ == "__main__":
    arguments = parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    print(report())
    if arguments.figure:
        target = pathlib.Path(__file__).resolve().parents[1] / "hexagonal-packing-optimization-ko_fig" / "fig1.svg"
        draw(target)
        print(f"saved {target.name}")
