"""Draw Fig 1 to Fig 9 of standard-deviation-of-standard-deviations-ko.md as SVG, and print the numbers it quotes.

Only the standard library is used. Run: python sd_of_sd_figures.py

Changelog:
    0.4.0  Fig 1 has dots at 70 % of the size in a denser blue; Fig 8 has larger, bold axis labels.
    0.3.0  Fig 1 has dots twice as large; Fig 1 and Fig 5 use the seaborn pastel palette, Fig 5 in the colors of Fig 4.
    0.2.0  Fig 1 has larger dots and a pale lower box; Fig 4 and Fig 8 use the seaborn pastel palette.
    0.1.0  First version.
"""
__version__ = "0.4.0+20261224"  # Semantic Versioning: Major.Minor.Patch+YYYYMMDD

import math
import pathlib

OUT = pathlib.Path(__file__).resolve().parents[1] / 'standard-deviation-of-standard-deviations-ko_fig'
W, M = 606, 16
INK, SUB, LINE, CARD, GRAY = '#0f172a', '#64748b', '#e2e8f0', '#f8fafc', '#94a3b8'
MAIN = '#4f46e5'
# seaborn.color_palette('pastel')
PASTEL = {'blue': '#a1c9f4', 'orange': '#ffb482', 'green': '#8de5a1', 'purple': '#d0bbff', 'gray': '#cfcfcf'}
PASTEL_SUB = '#334155'
DOT = '#4878d0'  # blue of seaborn.color_palette('muted')
SYSTEM_A = [2.0] * 5
SYSTEM_B = [0.5, 1.0, 2.0, 3.0, 3.5]


def mean(v):
    return sum(v) / len(v)


def sd(v):
    return math.sqrt(mean([(x - mean(v)) ** 2 for x in v]))


def c4(n):
    return math.sqrt(2 / (n - 1)) * math.exp(math.lgamma(n / 2) - math.lgamma((n - 1) / 2))


def exact(n):
    return math.sqrt(1 - c4(n) ** 2)


def approx(n):
    return 1 / math.sqrt(2 * (n - 1))


def sym(sub, sup=''):
    """sigma with an optional superscript and a subscript."""
    s = '<tspan font-style="italic">σ</tspan>'
    if sup:
        s += f'<tspan dy="-6" font-size="70%">{sup}</tspan><tspan dy="6">​</tspan>'
    if sub:
        s += f'<tspan dy="4" font-size="70%">{sub}</tspan><tspan dy="-4">​</tspan>'
    return s


BAR = '<tspan font-style="italic" text-decoration="overline">σ</tspan>'
BAR2 = BAR + '<tspan dy="-6" font-size="70%">2</tspan><tspan dy="6">​</tspan>'


def text(x, y, s, size=13, fill=INK, anchor='start', bold=False, extra=''):
    return (f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{fill}" font-weight="{600 if bold else 400}" '
            f'text-anchor="{anchor}"{extra}>{s}</text>')


def rect(x, y, w, h, fill=CARD, r=14.0, extra=''):
    return f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{r}" fill="{fill}"{extra}/>'


def line(x1, y1, x2, y2, color=LINE, width=1.0, dash=''):
    d = f' stroke-dasharray="{dash}"' if dash else ''
    return f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{color}" stroke-width="{width}"{d}/>'


def arrow(x, y):
    return (f'<path d="M{x:.1f} {y:.1f}v20m-5 -5l5 5l5 -5" fill="none" stroke="{GRAY}" stroke-width="1.5" '
            f'stroke-linecap="round" stroke-linejoin="round"/>')


def save(number, height, title, desc, body):
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{height}" viewBox="0 0 {W} {height}" role="img" '
           f'''font-family="Inter, 'Segoe UI', 'Malgun Gothic', Arial, sans-serif">\n<title>{title}</title>\n'''
           f'<desc>{desc}</desc>\n' + rect(0, 0, W, height, '#ffffff', 0) + '\n'
           + text(M, 34, title, 18, bold=True) + '\n' + '\n'.join(body) + '\n</svg>\n')
    OUT.mkdir(exist_ok=True)
    (OUT / f'fig{number}.svg').write_text(svg, encoding='utf-8', newline='\n')


def frame(box, xr, yr, xt, yt, xl='', yl='', xf=str, yf=str):
    x0, y0, x1, y1 = box

    def X(v):
        return x0 + (v - xr[0]) / (xr[1] - xr[0]) * (x1 - x0)

    def Y(v):
        return y1 - (v - yr[0]) / (yr[1] - yr[0]) * (y1 - y0)

    b = [line(x0, Y(v), x1, Y(v)) + text(x0 - 8, Y(v) + 4, yf(v), 13, SUB, 'end') for v in yt]
    b += [text(X(v), y1 + 20, xf(v), 13, SUB, 'middle') for v in xt]
    b.append(line(x0, y1, x1, y1, GRAY))
    if xl:
        b.append(text((x0 + x1) / 2, y1 + 44, xl, 13, INK, 'middle'))
    if yl:
        cy = (y0 + y1) / 2
        b.append(text(26, cy, yl, 13, INK, 'middle', extra=f' transform="rotate(-90 26 {cy:.1f})"'))
    return X, Y, b


def curve(fn, lo, hi, X, Y, color=MAIN, dash=''):
    pts = ' '.join(f'{X(lo + (hi - lo) * i / 160):.1f},{Y(fn(lo + (hi - lo) * i / 160)):.1f}' for i in range(161))
    d = f' stroke-dasharray="{dash}"' if dash else ''
    return f'<polyline points="{pts}" fill="none" stroke="{color}" stroke-width="2.5" stroke-linejoin="round"{d}/>'


def dot(x, y, color=MAIN):
    return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="5" fill="{color}" stroke="#ffffff" stroke-width="2"/>'


def fig1():
    b, w = [], (W - 2 * M - 3 * 14) / 4
    dots = ((-.5, 0), (.5, 0), (-1, 1), (0, 1), (1, 1), (-.5, 2), (.5, 2))  # (offset, row); touching at a spacing of 19.6
    for i, spacing in enumerate((20, 30, 40, 50)):
        x = M + i * (w + 14)
        cx = x + w / 2
        b += [rect(x, 54, w, 145), text(cx, 82, f'Group {i + 1}', 16, bold=True, anchor='middle'),
              line(x + 10, 153, x + w - 10, 153, GRAY)]
        b += [f'<circle cx="{cx + v * spacing:.1f}" cy="{142 - row * 17.2:.1f}" r="9.8" fill="{DOT}"/>'
              for v, row in dots]
        b.append(text(cx, 183, sym(i + 1), 16, anchor='middle'))
    b.append(arrow(W / 2, 205))
    b.append(rect(M, 231, W - 2 * M, 92, PASTEL['blue']))
    b.append(line(W / 2, 249, W / 2, 305, '#ffffff'))
    for cx, s, t in ((M + 143.5, BAR, '평균 산포 수준'), (W - M - 143.5, sym('σ'), '산포의 집단 간 변동성')):
        b += [text(cx, 271, s, 20, INK, 'middle', True), text(cx, 299, t, 14, PASTEL_SUB, 'middle')]
    save(1, 339, '계층적 통계량', '집단마다 표준편차를 구하고, 그 표준편차들의 평균과 표준편차를 구한다.', b)


def fig2():
    X, Y, b = frame((70, 88, 590, 290), (.5, 5.5), (0, 4), range(1, 6), range(5), 'Group', '집단별 표준편차')
    b += [rect(70, 54, 12, 12, GRAY, 2), text(88, 65, 'System A'), rect(170, 54, 12, 12, MAIN, 2), text(188, 65, 'System B')]
    for i in range(5):
        for v, dx, c in ((SYSTEM_A[i], -32, GRAY), (SYSTEM_B[i], 2, MAIN)):
            b += [rect(X(i + 1) + dx, Y(v), 30, 290 - Y(v), c, 2),
                  text(X(i + 1) + dx + 15, Y(v) - 6, f'{v:.1f}', 13, INK, 'middle')]
    save(2, 350, '평균은 같고 일관성은 다른 두 시스템',
         'System A 는 다섯 집단의 표준편차가 모두 2.0 이고, System B 는 0.5 에서 3.5 까지 다르다.', b)


def fig3():
    b, z = [], [-math.sqrt(2), -1 / math.sqrt(2), 0, 1 / math.sqrt(2), math.sqrt(2)]
    b += [line(M, 62, M + 22, 62, INK, 1.5, '5 4'), text(M + 30, 66, f'평균 {BAR}'),
          rect(130, 55, 22, 14, '#e0e7ff', 2), text(160, 66, f'{BAR} ± {sym("σ")}')]
    for k, s in enumerate((0, .5, 1)):
        x0 = 44 + k * 188
        X, Y, f = frame((x0, 120, x0 + 170, 290), (.5, 5.5), (0, 4), range(1, 6), range(5) if k == 0 else [])
        v = [2 + s * q for q in z]
        assert abs(mean(v) - 2) < 1e-9 and abs(sd(v) - s) < 1e-9
        b.append(text(x0 + 85, 102, f'{sym("σ")} = {s:.1f},  CV = {50 * s:.0f}%', 14, INK, 'middle', True))
        b.append(rect(x0, Y(2 + s), 170, Y(2 - s) - Y(2 + s), '#e0e7ff', 0))
        b += f
        b += [rect(X(i + 1) - 11, Y(q), 22, 290 - Y(q), MAIN, 2) for i, q in enumerate(v)]
        b.append(line(x0, Y(2), x0 + 170, Y(2), INK, 1.5, '5 4'))
    b.append(text(W / 2, 334, 'Group', 13, INK, 'middle'))
    save(3, 350, '평균이 2.0 으로 같을 때 표준편차의 표준편차',
         '다섯 집단의 표준편차 평균을 2.0 으로 두고 표준편차의 표준편차를 0, 0.5, 1.0 으로 바꾼 막대그래프.', b)


def fig4():
    w = (W - 2 * M - 28) / 3
    x = [M + i * (w + 14) for i in range(3)]
    cx = [v + w / 2 for v in x]
    wide = 2 * w + 14

    def card(x0, y, wd, s, t, color):
        return [rect(x0, y, wd, 78, PASTEL[color]), text(x0 + wd / 2, y + 34, s, 18, INK, 'middle', True),
                text(x0 + wd / 2, y + 60, t, 14, PASTEL_SUB, 'middle')]

    b = card(M, 54, W - 2 * M, sym('total', '2'), '전체 분산', 'gray')
    b += [arrow(M + wide / 2, 138), arrow(cx[2], 138)]
    b += card(M, 164, wide, f'{sym("i", "2")} 의 평균', '집단 내 분산', 'purple')
    b += card(x[2], 164, w, sym('μ', '2'), '집단 간 분산', 'green')
    b += [arrow(c, 248) for c in cx]
    b += card(x[0], 274, w, BAR2, '평균 산포의 제곱', 'blue')
    b += card(x[1], 274, w, sym('σ', '2'), '산포의 변동성', 'orange')
    b += card(x[2], 274, w, sym('μ', '2'), '평균의 변동성', 'green')
    save(4, 368, '전체 분산의 두 성분과 세 성분',
         '전체 분산은 집단 내 분산과 집단 간 분산으로 나뉘고, 집단 내 분산은 다시 평균 산포의 제곱과 산포의 변동성으로 나뉜다.', b)


CASES = (('System A', 2.0, 0.0, 0.0), ('System B', 2.0, sd(SYSTEM_B), 0.0), ('System C', 2.64, 1.14, 1.0))


def fig5():
    b, x = [], M
    for c, s, wd in ((PASTEL['blue'], BAR2, 60), (PASTEL['orange'], sym('σ', '2'), 60), (PASTEL['green'], sym('μ', '2'), 60)):
        b += [rect(x, 56, 12, 12, c, 2), text(x + 18, 67, s, 14)]
        x += wd
    for k, (name, m, s, u) in enumerate(CASES):
        y, x, total = 88 + k * 62, 100.0, m * m + s * s + u * u
        b.append(text(M, y + 24, name, 14, bold=True))
        for v, c in ((m * m, PASTEL['blue']), (s * s, PASTEL['orange']), (u * u, PASTEL['green'])):
            wd = 380 * v / total
            if v:
                b += [rect(x, y, wd - (2 if x + wd < 479 else 0), 38, c, 2),
                      text(x + wd / 2, y + 24, f'{100 * v / total:.1f}%', 13, INK, 'middle', True)]
            x += wd
        b.append(text(W - M, y + 24, f'{sym("total", "2")} = {total:.2f}', 14, anchor='end'))
    save(5, 276, '전체 분산에 대한 세 성분의 기여도', '세 시스템의 전체 분산을 세 성분의 비율로 나눈 가로 막대.', b)


def fig6():
    X, Y, b = frame((76, 56, 580, 270), (0, 200), (1, 2.25), (0, 50, 100, 150, 200), (1, 1.25, 1.5, 1.75, 2, 2.25),
                    '표준편차의 변동계수 CV (%)', 'RMS / 평균', yf=lambda v: f'{v:.2f}')

    def fn(v):
        return math.sqrt(1 + (v / 100) ** 2)
    b.append(curve(fn, 0, 200, X, Y))
    for v in (50, 100):
        b += [dot(X(v), Y(fn(v))), text(X(v) - 6, Y(fn(v)) - 12, f'{fn(v):.3f}', 13, anchor='end', bold=True)]
    save(6, 330, 'RMS 표준편차와 평균 표준편차의 비', '변동계수가 커지면 RMS 표준편차가 평균 표준편차보다 커지는 곡선.', b)


def fig7():
    X, Y, b = frame((76, 56, 580, 270), (0, 200), (0, 40), (5, 50, 100, 150, 200), (0, 10, 20, 30, 40),
                    '표본 크기 N', 'SD(S) / σ (%)')
    b += [curve(lambda n: 100 * exact(n), 5, 200, X, Y), curve(lambda n: 100 * approx(n), 5, 200, X, Y, INK, '5 4'),
          line(360, 74, 386, 74, MAIN, 2.5), text(394, 78, '정확식'), line(460, 74, 486, 74, INK, 2.5, '5 4'),
          text(494, 78, '근사식'), dot(X(50), Y(100 * exact(50))),
          text(X(50) + 8, Y(100 * exact(50)) - 10, f'N = 50, {100 * exact(50):.2f}%', 13, bold=True)]
    save(7, 330, '표본 크기와 표준편차 추정량의 변동성', '표본 크기가 커질수록 표본 표준편차의 상대적 변동성이 줄어드는 곡선.', b)


def fig8():
    b, w, x0 = [], 252, 74
    for i, (a, c) in enumerate((('작은 산포', '낮은 일관성'), ('큰 산포', '낮은 일관성'),
                                ('작은 산포', '높은 일관성'), ('큰 산포', '높은 일관성'))):
        x, y = x0 + (i % 2) * (w + 14), 54 + (i // 2) * 104
        b += [rect(x, y, w, 90, PASTEL[('blue', 'orange', 'green', 'purple')[i]]), text(x + w / 2, y + 40, a, 16, INK, 'middle', True),
              text(x + w / 2, y + 66, c, 14, PASTEL_SUB, 'middle')]
    b += [text(M, 94, sym('σ'), 24, bold=True), text(M, 122, '큼', 20, bold=True),
          text(M, 198, sym('σ'), 24, bold=True), text(M, 226, '작음', 20, bold=True)]
    for k, s in enumerate(('작음', '큼')):
        b.append(text(x0 + w / 2 + k * (w + 14), 284, f'<tspan font-size="24">{BAR}</tspan> {s}', 20, INK, 'middle', True))
    save(8, 304, '산포 수준과 일관성에 따른 분류', '평균 표준편차와 표준편차의 표준편차의 크고 작음으로 나눈 네 칸.', b)


def fig9():
    X, Y, b = frame((76, 56, 580, 290), (0, 100), (0, 100), (0, 20, 40, 60, 80, 100), (0, 25, 50, 75, 100),
                    '표준편차들의 분산 감소율 (%)', '표준편차의 표준편차 감소율 (%)')

    def fn(v):
        return 100 * (1 - math.sqrt(1 - v / 100))
    b += [line(X(0), Y(0), X(100), Y(100), GRAY, 1.5, '5 4'), text(X(58), Y(64), '두 감소율이 같은 선', 13, SUB, 'end'),
          line(X(50), Y(0), X(50), Y(fn(50)), MAIN, 1, '4 4'), line(X(0), Y(fn(50)), X(50), Y(fn(50)), MAIN, 1, '4 4'),
          curve(fn, 0, 100, X, Y), dot(X(50), Y(fn(50))), text(X(50) + 10, Y(fn(50)) + 18, f'{fn(50):.2f}%', 13, bold=True)]
    save(9, 350, '분산 감소율과 표준편차 감소율', '분산이 50% 줄면 표준편차는 29.29% 준다.', b)


def main():
    for f in (fig1, fig2, fig3, fig4, fig5, fig6, fig7, fig8, fig9):
        f()
    for name, v in (('A', SYSTEM_A), ('B', SYSTEM_B)):
        print(f'System {name}: mean {mean(v):.3f}, SD of SD {sd(v):.3f}, mean of squares {mean([x * x for x in v]):.3f}')
    for name, m, s, u in CASES:
        t = m * m + s * s + u * u
        print(f'{name}: total {t:.4f}, share {100 * m * m / t:.1f} {100 * s * s / t:.1f} {100 * u * u / t:.1f}')
    for n in (10, 25, 50, 100, 200, 500, 1000):
        print(f'N={n}: exact {100 * exact(n):.2f}%, approx {100 * approx(n):.2f}%')


if __name__ == '__main__':
    main()
