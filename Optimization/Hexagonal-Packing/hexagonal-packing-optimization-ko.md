# Width-Constrained Compact Hexagonal Packing
Version 3 | Created: 2027-01-01 | Updated: 2027-01-02 00:42 UTC<br>
총 416 줄 | 읽기 약 30 분 | 이해 약 1.5 시간 (이공계 학부 4학년 기준)

- [1. Purpose](#1-purpose)
- [2. Summary](#2-summary)
- [3. Notation](#3-notation)
- [4. Assumptions](#4-assumptions)
- [5. Constraints and Coordinates](#5-constraints-and-coordinates)
    - [5.1 Hard Constraints](#51-hard-constraints)
    - [5.2 Coordinates](#52-coordinates)
    - [5.3 Centering](#53-centering)
- [6. Penalty Function](#6-penalty-function)
    - [6.1 Mean Squared Distance](#61-mean-squared-distance)
    - [6.2 Closed Form by Row Counts](#62-closed-form-by-row-counts)
    - [6.3 Optimization Problem](#63-optimization-problem)
- [7. Exact Algorithm](#7-exact-algorithm)
    - [7.1 Integer Objective](#71-integer-objective)
    - [7.2 Depth-First Search with Branch and Bound](#72-depth-first-search-with-branch-and-bound)
    - [7.3 Reference Implementation](#73-reference-implementation)
- [8. Verification](#8-verification)
    - [8.1 Optimal Layouts](#81-optimal-layouts)
    - [8.2 Layout Shapes](#82-layout-shapes)
    - [8.3 Nine and Eleven Circles](#83-nine-and-eleven-circles)
    - [8.4 Checks](#84-checks)
- [9. Extensions](#9-extensions)
    - [9.1 Outline Continuity](#91-outline-continuity)
    - [9.2 Maximum Distance Penalty](#92-maximum-distance-penalty)
    - [9.3 Incremental Layout](#93-incremental-layout)
- [10. Reproduction Checklist](#10-reproduction-checklist)
- [Appendix A. Terminology](#appendix-a-terminology)
- [Appendix B. Interactive Chart](#appendix-b-interactive-chart)

## 1. Purpose

**Problem Statement**:

- 크기가 같은 원 $N$ 개를 한 행에 $M$ 개까지 놓을 때, 마지막 행만 불균형하게 남거나 길게 늘어지지 않는 배치를 정하는 재현 가능한 방법이 필요하다. 위에서부터 차례로 채우면 9 개나 11 개 같은 개수에서 그런 배치가 생길 수 있다.

**Goal**:

1. 원의 중심을 같은 육각 격자 위에 놓고, 모든 행을 수평으로 중앙 정렬한다.
2. 어느 행도 $M$ 개를 넘지 않게 하고, 모자란 자리는 행을 늘려 채운다.
3. 전체 배치의 무게중심에서 멀어지는 원에 penalty 를 주어 가장 밀집한 배치를 구한다.

**Non-Goal**:

- 행 안에 빈자리가 있거나 행이 중앙에서 벗어난 배치까지 포함한 최적화.
- 이미 놓은 원을 고정한 채 원을 추가하는 배치 ([9.3](#93-incremental-layout)).

## 2. Summary

1. 행별 원 개수만 정하면 배치가 정해지며, 인접한 두 행의 개수는 홀수와 짝수가 번갈아야 한다 ([5.1](#51-hard-constraints), [식 (1)](#eq-1)).
2. Penalty 는 무게중심까지 거리 제곱의 평균이며, 행별 원 개수만으로 계산된다 ([6.1](#61-mean-squared-distance), [식 (9)](#eq-9)).
3. 정수만으로 비교하는 branch and bound 로 최적해를 정확히 구한다 ([7.1](#71-integer-objective), [7.2](#72-depth-first-search-with-branch-and-bound)).
    - $2 \le M \le 6$, $2 \le N \le 12$ 의 55 개 경우에서 전수 탐색의 최솟값과 같다 ([8.4](#84-checks)).
4. $M = 4$ 일 때 9 개는 4–3–2, 11 개는 1–4–3–2–1 이 최적이다 ([Table 2](#table-2)).
    - 11 개의 결과처럼 penalty 가 가장 작은 배치와 눈으로 보기에 고른 배치는 다를 수 있다 ([8.3](#83-nine-and-eleven-circles)).

## 3. Notation

Table 1. Symbols

| Symbol | Meaning | Range |
| :-: | :-: | :-: |
| $N$ | 전체 원의 개수 | 양의 정수 |
| $M$ | 한 행에 놓을 수 있는 원의 최대 개수 | 양의 정수 |
| $H$ | 실제로 쓰는 행의 수 | 양의 정수 |
| $W$ | 최적 배치에서 가장 긴 행의 원 개수 | $W \le M$ |
| $j$ | 행 index, 위에서부터 | $0 \le j \le H - 1$ |
| $i$ | 행 안의 원 index, 왼쪽에서부터 | $0 \le i \le n_j - 1$ |
| $n_j$ | 행 $j$ 의 원 개수 | $1 \le n_j \le M$ |
| $\mathbf{n}$ | 행별 원 개수의 vector $(n_0, \ldots, n_{H-1})$ | - |
| $d$ | 격자에서 이웃한 두 원의 중심 거리 | $d \gt 0$, 원의 지름 이상 |
| $`(x_{ij}, y_{ij})`$ | 원의 중심 좌표 | - |
| $(\bar{x}, \bar{y})$ | 모든 원 중심의 평균 좌표, 무게중심 | - |
| $\bar{j}$ | 원 개수로 가중한 행 index 의 평균 | - |
| $J(\mathbf{n})$ | penalty, 무게중심까지 거리 제곱의 평균을 $d^2$ 로 나눈 값 | $J \ge 0$ |
| $A, B, C, Q$ | 정수 목적함수의 누적값과 점수 | 정수 |
| $K$ | 탐색 중인 부분 배치의 원 개수 | $1 \le K \le N$ |

## 4. Assumptions

- **같은 원**: 모든 원의 반지름과 질량이 같다.
- **연속한 행**: 한 행의 원은 빈자리 없이 이어진다.
- **중앙 정렬**: 모든 행의 수평 중심이 같은 축 위에 있다.
- **재배치 허용**: 원 개수가 바뀌면 전체 배치를 다시 구한다. 그러므로 원이 하나 늘 때 행의 수가 줄어들 수도 있다.

최적해는 위 조건을 만족하는 배치 안에서의 최적이며, 가능한 모든 2 차원 원 배치에서의 최적을 뜻하지 않는다. WCCHP (Width-Constrained Compact Hexagonal Packing) 는 이 문제를 가리키려고 붙인 이름이며, 학계의 표준 이름이 아니다.

## 5. Constraints and Coordinates

### 5.1 Hard Constraints

배치가 지켜야 할 조건은 아래이다.

<a id="eq-1"></a>

```math
\begin{aligned}
&\sum_{j=0}^{H-1} n_j = N, \\
&1 \le n_j \le M, \quad n_j \in \mathbb{Z}, \\
&(n_j + n_{j+1}) \bmod 2 = 1, \quad j = 0, \ldots, H-2
\end{aligned}
\hspace{10em} (1)
```

마지막 조건은 인접한 두 행의 원 개수가 홀수와 짝수로 번갈게 한다. 행마다 중앙 정렬하므로 이 조건이 있어야 두 행이 육각 격자의 반 칸만큼 어긋난다. 행을 중앙 정렬하지 않는 일반 육각 격자에서는 이 조건이 필요하지 않다.

### 5.2 Coordinates

행별 원 개수에서 중심 좌표를 구하는 식은 아래이다.

<a id="eq-2"></a>

```math
x_{ij} = d \left( i - \frac{n_j - 1}{2} \right), \qquad y_{ij} = \frac{\sqrt{3}}{2} d j \hspace{10em} (2)
```

원이 홀수 개인 행의 중심은 $d$ 의 정수배에, 짝수 개인 행의 중심은 $d$ 의 반정수배에 놓인다. 인접한 두 행은 수평으로 $d/2$, 수직으로 $\sqrt{3} d / 2$ 떨어지므로, 두 행에서 가장 가까운 두 중심의 거리는 아래이다.

<a id="eq-3"></a>

```math
\sqrt{\left( \frac{d}{2} \right)^2 + \left( \frac{\sqrt{3} d}{2} \right)^2} = d \hspace{10em} (3)
```

같은 행에서 이웃한 중심의 거리는 $d$ 이고, 두 행 이상 떨어지면 수직 거리만으로 $d$ 보다 크다. 그러므로 원의 지름이 $d$ 이하이면 원이 겹치지 않는다.

### 5.3 Centering

행마다 중앙 정렬하므로 $\bar{x} = 0$ 이고, 수직 방향의 무게중심은 아래이다.

<a id="eq-4"></a>

```math
\bar{j} = \frac{1}{N} \sum_{j=0}^{H-1} j n_j, \qquad \bar{y} = \frac{\sqrt{3}}{2} d \bar{j} \hspace{10em} (4)
```

무게중심을 원점으로 옮긴 좌표는 아래이다.

<a id="eq-5"></a>

```math
x'_{ij} = d \left( i - \frac{n_j - 1}{2} \right), \qquad y'_{ij} = \frac{\sqrt{3}}{2} d (j - \bar{j}) \hspace{10em} (5)
```

- 이 이동은 원의 상대 위치와 penalty 를 바꾸지 않는다.
- $y$ 축이 아래로 향하는 화면 좌표계에서도 식 (5) 를 그대로 쓴다.
- 화면에서는 맨 위 행을 기준으로 그리거나 무게중심을 화면 중앙에 둘 수 있다. 배치를 둘러싼 사각형의 중심을 화면 중앙에 두는 것은 이와 다른 정렬 방법이다.

## 6. Penalty Function

### 6.1 Mean Squared Distance

Penalty 는 무게중심에서 각 원까지 거리 제곱의 평균을 $d^2$ 로 나눈 값이다.

<a id="eq-6"></a>

```math
J(\mathbf{n}) = \frac{1}{N d^2} \sum_{j=0}^{H-1} \sum_{i=0}^{n_j - 1} \left[ (x_{ij} - \bar{x})^2 + (y_{ij} - \bar{y})^2 \right] \hspace{10em} (6)
```

$J$ 는 단위가 없고, 멀리 있는 원일수록 거리의 제곱으로 커진다. 회전반경 (radius of gyration) 의 제곱을 $d^2$ 로 나눈 값과 같으므로, 원의 중심을 질량이 같은 점으로 보면 $J$ 를 줄이는 것은 무게중심에 대한 관성모멘트를 줄이는 것과 같다.

### 6.2 Closed Form by Row Counts

한 행에 놓인 $n$ 개 원의 수평 거리 제곱합은 아래이다.

<a id="eq-7"></a>

```math
\sum_{i=0}^{n-1} \left( i - \frac{n-1}{2} \right)^2 = \frac{n (n^2 - 1)}{12} \hspace{10em} (7)
```

행 $j$ 의 원은 모두 높이가 같으므로 수직 거리 제곱합은 아래이다.

<a id="eq-8"></a>

```math
n_j \left[ \frac{\sqrt{3}}{2} (j - \bar{j}) \right]^2 = \frac{3}{4} n_j (j - \bar{j})^2 \hspace{10em} (8)
```

식 (7) 과 식 (8) 을 더해 모든 행에 대해 합하고 $N$ 으로 나누면 penalty 는 행별 원 개수만의 식이 된다.

<a id="eq-9"></a>

```math
J(\mathbf{n}) = \frac{1}{12 N} \sum_{j=0}^{H-1} n_j \left[ n_j^2 - 1 + 9 (j - \bar{j})^2 \right] \hspace{10em} (9)
```

수평과 수직의 비중은 육각 격자의 간격에서 정해지므로 따로 가중치를 두지 않는다.

### 6.3 Optimization Problem

구하려는 배치는 아래이다.

<a id="eq-10"></a>

```math
\mathbf{n}^{\ast}(N, M) = \arg\min_{H,\, \mathbf{n}} J(\mathbf{n}) \quad \text{subject to (1)} \hspace{10em} (10)
```

가장 긴 행의 원 개수는 미리 정하지 않고 결과에서 구한다.

<a id="eq-11"></a>

```math
W(N, M) = \max_j n_j^{\ast}(N, M) \le M \hspace{10em} (11)
```

$M$ 은 상한이므로 최적 배치가 $M$ 개짜리 행을 꼭 쓰는 것은 아니다.

## 7. Exact Algorithm

### 7.1 Integer Objective

소수 계산의 오차로 비교가 틀리지 않도록 세 정수를 누적한다.

<a id="eq-12"></a>

```math
A = \sum_j n_j (n_j^2 - 1), \qquad B = \sum_j j n_j, \qquad C = \sum_j j^2 n_j \hspace{10em} (12)
```

$\bar{j} = B / N$ 을 식 (9) 에 넣으면 아래이다.

<a id="eq-13"></a>

```math
J = \frac{Q}{12 N^2}, \qquad Q = N A + 9 (N C - B^2) \hspace{10em} (13)
```

$N$ 이 고정되어 있으므로 정수 $Q$ 를 최소화하면 된다.

### 7.2 Depth-First Search with Branch and Bound

1. 행의 원 개수를 1 부터 $M$ 까지에서 고르되, 바로 위 행과 홀짝이 다른 후보만 붙인다.
2. 누적 원 개수 $K$ 가 $N$ 이 되면 $Q$ 를 계산하고, 지금까지의 최솟값 $`Q_{\mathrm{best}}`$ 와 견주어 갱신한다.
3. 부분 배치의 하한이 $`Q_{\mathrm{best}}`$ 를 넘으면 그 가지를 더 탐색하지 않는다.
4. $Q$ 가 같으면 행의 수가 적은 배치를 고르고, 그래도 같으면 위쪽 행부터 견주어 원이 많은 배치를 고른다. 이 규칙은 결과를 재현하려고 둔 것이며 penalty 의 일부가 아니다.

원 $K$ 개로 된 부분 배치에서 $A$, $B$, $C$ 를 구하면 전체 배치의 penalty 는 아래 하한보다 작을 수 없다.

<a id="eq-14"></a>

```math
J_{\mathrm{LB}} = \frac{1}{12 N} \left[ A + 9 \left( C - \frac{B^2}{K} \right) \right] \hspace{10em} (14)
```

거리 제곱합은 자기 무게중심에서 잴 때 가장 작다. 그러므로 이미 놓은 원의 거리 제곱합은 전체 무게중심에서 재면 식 (14) 의 값 이상이고, 앞으로 놓을 원의 거리 제곱은 음수가 아니다. 식 (14) 를 정수로 바꾼 가지치기 조건은 아래이다.

<a id="eq-15"></a>

```math
N \left[ K A + 9 (K C - B^2) \right] \gt K Q_{\mathrm{best}} \hspace{10em} (15)
```

등호일 때는 가지치기하지 않는다. 점수가 같은 배치를 남겨 4 번 규칙으로 골라야 하기 때문이다.

탐색할 배치의 수는 최악의 경우 조합적으로 늘고, 재귀의 깊이는 $N$ 을 넘지 않는다. 이 방법은 작은 문제의 정답을 구하는 데 알맞다. 큰 문제에는 더 강한 하한, dynamic programming 또는 정수 최적화를 검토한다.

### 7.3 Reference Implementation

전체 코드는 [`src/hexagonal_packing.py`](src/hexagonal_packing.py) 에 있다. Python 3.10 이상에서 외부 package 없이 실행되며, penalty 는 `Fraction` 으로 반환해 값을 정확히 비교할 수 있다. 사용 예는 아래이다.

```python
from hexagonal_packing import coordinates, optimize

rows, penalty = optimize(N=9, M=4)
print(rows)            # (4, 3, 2)
print(penalty)         # 35/27
print(float(penalty))  # 1.2962962962962963
print(coordinates(rows, d=1.0))
```

Script 를 그대로 실행하면 [8.4](#84-checks) 의 검사를 하고 Table 2 을 출력한다. `--figure` 를 붙이면 Fig 1 도 그린다.

## 8. Verification

### 8.1 Optimal Layouts

$M = 4$ 일 때의 최적 배치는 아래 Table 2 이다. 행별 원 개수는 위에서 아래로 적는다.

<a id="table-2"></a>

Table 2. Optimal layouts for M = 4

| $N$ | Circles per row | $H$ | $W$ | $J$ |
| :-: | :-: | :-: | :-: | :-: |
| 2 | 2 | 1 | 2 | 0.250000 |
| 3 | 2–1 | 2 | 2 | 0.333333 |
| 4 | 1–2–1 | 3 | 2 | 0.500000 |
| 5 | 3–2 | 2 | 3 | 0.680000 |
| 6 | 3–2–1 | 3 | 3 | 0.833333 |
| 7 | 2–3–2 | 3 | 3 | 0.857143 |
| 8 | 2–3–2–1 | 4 | 3 | 1.078125 |
| 9 | 4–3–2 | 3 | 4 | 1.296296 |
| 10 | 3–4–3 | 3 | 4 | 1.350000 |
| 11 | 1–4–3–2–1 | 5 | 4 | 1.611570 |
| 12 | 3–4–3–2 | 4 | 4 | 1.583333 |
| 13 | 3–4–3–2–1 | 5 | 4 | 1.840237 |
| 14 | 2–3–4–3–2 | 5 | 4 | 1.892857 |
| 15 | 3–4–3–4–1 | 5 | 4 | 2.080000 |
| 16 | 4–3–4–3–2 | 5 | 4 | 2.265625 |
| 17 | 3–4–3–4–3 | 5 | 4 | 2.352941 |
| 18 | 4–3–4–3–4 | 5 | 4 | 2.638889 |
| 19 | 3–4–3–4–3–2 | 6 | 4 | 2.767313 |
| 20 | 1–4–3–4–3–4–1 | 7 | 4 | 3.050000 |
| 21 | 4–3–4–3–4–3 | 6 | 4 | 3.183673 |
| 22 | 3–4–3–4–3–4–1 | 7 | 4 | 3.421488 |
| 23 | 4–3–4–3–4–3–2 | 7 | 4 | 3.688091 |
| 24 | 3–4–3–4–3–4–3 | 7 | 4 | 3.833333 |
| 25 | 4–3–4–3–4–3–4 | 7 | 4 | 4.160000 |

### 8.2 Layout Shapes

Table 2 의 배치 가운데 10 개를 식 (5) 의 좌표로 그리면 아래 [Fig 1](#fig-1) 이다.

<a id="fig-1"></a>

<img src="hexagonal-packing-optimization-ko_fig/fig1.svg" width="606" style="max-width: 100%;" alt="Fig 1">

Fig 1. Optimal layouts for M = 4

- 각 배치는 맨 위 행을 기준으로 놓았고, 인접한 두 행은 반 칸 어긋난다.

$N$ 과 $M$ 을 바꾸며 최적 배치를 보는 interactive chart 는 [Appendix B](#appendix-b-interactive-chart) 에 있다.

### 8.3 Nine and Eleven Circles

- $N = 9$: 최적 배치는 4–3–2 이고 $J = 1.296296$ 이다. 위아래를 뒤집은 2–3–4 도 값이 같으며, [7.2](#72-depth-first-search-with-branch-and-bound) 의 4 번 규칙으로 4–3–2 를 고른다.
- $N = 11$: 최적 배치는 1–4–3–2–1 이고 $J = 1.611570$ 이다. 3 행 배치 4–3–4 의 $J = 18/11 = 1.636364$ 보다 작다.

거리 제곱의 평균만 줄이면 행이 늘거나 외곽이 고르지 않게 될 수 있다. $N = 11$ 이 그 예로, penalty 가 가장 작은 배치와 눈으로 보기에 고른 배치가 다르다.

### 8.4 Checks

[`src/hexagonal_packing.py`](src/hexagonal_packing.py) 로 아래를 확인했다.

- **최적성**: $2 \le M \le 6$, $2 \le N \le 12$ 의 55 개 경우에서, 가지치기 없이 모든 배치를 계산한 최솟값과 같다.
- **제약조건**: 위 55 개와 $M = 4$, $2 \le N \le 25$ 의 24 개 배치에서 원의 개수, 행의 최대 길이, 홀짝 교대, 좌표 중복, 원의 겹침, 무게중심을 검사했다.
- **식 (9)**: 같은 배치에서 좌표로 직접 계산한 식 (6) 의 값과 허용 오차 $10^{-10}$ 안에서 같다.
- **경계 조건**: $N = M = 1$ 의 penalty 는 0 이다. $M = 1$, $N \gt 1$ 은 모든 행이 1 개라서 홀짝이 번갈 수 없으므로 가능한 배치가 없다.

## 9. Extensions

이 꼭지의 변형은 기본 문제와 다른 문제이며, Table 2 의 값은 기본 문제에만 해당한다.

### 9.1 Outline Continuity

인접한 두 행의 원 개수가 3 개 이상 차이 나는 모양을 피하려면 아래 조건을 더한다.

<a id="eq-16"></a>

```math
\lvert n_{j+1} - n_j \rvert = 1 \hspace{10em} (16)
```

- 이 조건은 $N = 11$ 의 기본 최적해 1–4–3–2–1 을 제외하며, $M = 4$ 에서 새 최적해는 4–3–4 이다.
- 코드에서는 후보를 고르는 자리에 `if rows and abs(rows[-1] - v) != 1: continue` 를 더한다.

### 9.2 Maximum Distance Penalty

$J$ 는 평균을 줄일 뿐 가장 먼 원의 거리를 직접 줄이지 않는다. 가장 먼 원의 거리는 아래이다.

<a id="eq-17"></a>

```math
R_{\max}^2(\mathbf{n}) = \max_{i,j} \frac{(x_{ij} - \bar{x})^2 + (y_{ij} - \bar{y})^2}{d^2} = \max_j \left[ \frac{(n_j - 1)^2}{4} + \frac{3}{4} (j - \bar{j})^2 \right] \hspace{5em} (17)
```

이를 반영하는 방법은 둘이다.

1. 가중치 $\alpha \ge 0$ 을 두어 $`J + \alpha R_{\max}^2`$ 를 최소화한다.
2. $`R_{\max}^2`$ 를 먼저 최소화하고, 값이 같은 배치를 $J$ 로 가른다.

두 방법 모두 [7 꼭지](#7-exact-algorithm) 의 정수 점수와 가지치기 조건을 새 목적함수에 맞게 고쳐야 한다.

### 9.3 Incremental Layout

이미 놓은 원을 고정하고 새 원만 아래에 붙이는 문제는 전체를 다시 배치하는 이 문서의 문제와 다르다. 그 문제를 풀려면 기존 좌표의 고정, 새 원을 놓을 수 있는 자리, 화면 기준점의 유지를 제약조건으로 따로 정해야 한다.

## 10. Reproduction Checklist

다른 언어나 환경에서 다시 구현할 때 아래를 확인한다.

- $N$ 은 전체 원의 개수, $M$ 은 한 행의 최대 개수로 쓴다.
- 원을 정확히 $N$ 개 놓고, 각 행은 $M$ 개 이하이다.
- 모든 행의 수평 중심이 같은 축 위에 있고, 인접한 두 행은 반 칸 어긋난다.
- 이웃한 중심의 거리가 $d$ 로 같고 원이 겹치지 않는다.
- 목적함수는 식 (6) 이며 제약조건과 분리되어 있다.
- 작은 문제에서는 전수 탐색으로 최적값을 따로 확인한다.
- [7.2](#72-depth-first-search-with-branch-and-bound) 의 4 번 규칙을 적용해 Table 2 의 행별 개수와 $J$ 를 재현한다.
- [9 꼭지](#9-extensions) 의 조건이나 목적함수를 쓰면 기본 문제와 구분해 적는다.

## Appendix A. Terminology

- **branch and bound**: 부분 해에서 얻을 수 있는 값의 하한을 구하고, 이미 찾은 해보다 나을 수 없는 가지를 버리는 탐색 방법.
- **depth-first search**: 한 가지를 끝까지 따라간 뒤 되돌아와 다음 가지를 보는 탐색 방법.
- **육각 격자 (hexagonal lattice)**: 이웃한 점의 거리가 모두 같고 안쪽 점마다 이웃이 여섯 개인 격자. 이웃한 세 점이 정삼각형을 이루므로 삼각 격자라고도 한다.
- **회전반경 (radius of gyration)**: 무게중심까지 거리 제곱의 평균에 제곱근을 취한 값.

## Appendix B. Interactive Chart

Interactive chart: [https://ykim2718.github.io/Math/Optimization/Hexagonal-Packing/hexagonal-packing-optimization-interactive-ko.html](https://ykim2718.github.io/Math/Optimization/Hexagonal-Packing/hexagonal-packing-optimization-interactive-ko.html)

<a id="fig-b1"></a>

<a href="https://ykim2718.github.io/Math/Optimization/Hexagonal-Packing/hexagonal-packing-optimization-interactive-ko.html"><img src="hexagonal-packing-optimization-ko_fig/interactive-chart.png" width="606" style="max-width: 100%;" alt="Fig B1"></a>

Fig B1. $N$ 과 $M$ 을 바꾸며 최적 배치를 보는 chart. 그림을 클릭하면 열린다.

- **재생**: 원을 하나씩 늘리며 최적 배치가 바뀌는 과정을 본다 ([8.1](#81-optimal-layouts)).
- **행 차이 제한**: 식 (16) 의 조건을 더한 최적 배치를 본다 ([9.1](#91-outline-continuity)).
- **Penalty 그래프**: $N$ 에 따른 최소 penalty 를 보고, 그래프를 눌러 그 $N$ 의 배치로 옮긴다 ([6.3](#63-optimization-problem)).
