# Turing Patterns in a Reaction-Diffusion Model
Version 1 | Created: 2027-01-01 | Updated: 2027-01-02 02:53 UTC<br>
총 436 줄 | 읽기 약 30 분 | 이해 약 2 시간 (이공계 학부 4학년 기준)

- [1. Purpose](#1-purpose)
- [2. Summary](#2-summary)
- [3. Notation](#3-notation)
- [4. Model](#4-model)
    - [4.1 Reaction-Diffusion Equations](#41-reaction-diffusion-equations)
    - [4.2 Reaction Terms](#42-reaction-terms)
    - [4.3 Relation to the Gray-Scott Model](#43-relation-to-the-gray-scott-model)
- [5. Turing Instability](#5-turing-instability)
    - [5.1 Uniform States](#51-uniform-states)
    - [5.2 Stability without Diffusion](#52-stability-without-diffusion)
    - [5.3 Instability by Diffusion](#53-instability-by-diffusion)
    - [5.4 Condition for This Model](#54-condition-for-this-model)
    - [5.5 Wavelength and Size](#55-wavelength-and-size)
- [6. Numerical Method](#6-numerical-method)
    - [6.1 Discretization](#61-discretization)
    - [6.2 Starting Layouts](#62-starting-layouts)
    - [6.3 Reference Implementation](#63-reference-implementation)
- [7. Patterns](#7-patterns)
    - [7.1 Pattern from Small Noise](#71-pattern-from-small-noise)
    - [7.2 Eight Patterns](#72-eight-patterns)
    - [7.3 Patterns and the Turing Condition](#73-patterns-and-the-turing-condition)
    - [7.4 Role of the Diffusion Ratio](#74-role-of-the-diffusion-ratio)
- [8. Verification](#8-verification)
- [Appendix A. Terminology](#appendix-a-terminology)
- [Appendix B. Interactive Chart](#appendix-b-interactive-chart)
- [References](#references)

## 1. Purpose

**Problem Statement**:

- 두 물질이 반응하며 퍼질 때 어떤 조건에서 무늬가 생기고 무늬의 크기가 얼마인지를 상수에서 바로 판정하는 방법이 필요하다.
- 점, 줄, 구멍, 나선 같은 무늬를 같은 식에서 재현할 수 있는 상수와 시작 상태가 필요하다.

**Goal**:

1. 확산이 균일한 상태를 무너뜨리는 조건을 유도하고, 이 문서의 모형에 맞는 닫힌 식으로 쓴다.
2. 무늬의 파장과 확산계수의 관계를 구한다.
3. 여덟 가지 무늬를 계산하고, 각 무늬가 위 조건에서 나온 것인지 가린다.

**Non-Goal**:

- 점과 줄 가운데 어느 무늬가 선택되는지를 정하는 비선형 이론.
- 특정 생물이나 화학 반응의 상수 추정.

## 2. Summary

1. 무늬를 만드는 식은 두 물질의 반응과 확산을 더한 연립 편미분방정식이다 ([4.1](#41-reaction-diffusion-equations), [식 (2)](#eq-2)).
2. 확산이 없을 때 안정한 균일 상태가 확산 때문에 불안정해질 수 있으며, 그러려면 억제 물질 $v$ 가 $u$ 보다 빨리 퍼져야 한다 ([5.3](#53-instability-by-diffusion), [식 (10)](#eq-10)).
3. 이 모형의 조건은 $F$, $k$, $`D_v / D_u`$ 만으로 판정된다 ([5.4](#54-condition-for-this-model), [식 (12)](#eq-12)).
    - $F = 0.070$, $k = 0.062$ 에서는 $`D_v / D_u`$ 가 1.887 보다 커야 한다 ([5.4](#54-condition-for-this-model)).
    - 1 % 의 noise 에서 시작하면 $`D_v = 2 D_u`$ 일 때만 무늬가 생긴다 ([7.1](#71-pattern-from-small-noise), [Fig 2](#fig-2)).
4. 두 확산계수를 함께 $s$ 배로 키우면 무늬의 크기는 $\sqrt{s}$ 배가 된다 ([5.5](#55-wavelength-and-size), [식 (14)](#eq-14)).
5. 여덟 가지 무늬의 상수는 모두 식 (12) 를 만족하지 않으며, 작은 noise 가 아니라 충분히 큰 시작 자극에서 자란다 ([7.3](#73-patterns-and-the-turing-condition), [Table 3](#table-3)).
6. 두 확산계수를 같게 하면 점, 줄, 미로, 구멍은 사라지고 고리와 나선은 남는다 ([7.4](#74-role-of-the-diffusion-ratio), [Table 4](#table-4)).

## 3. Notation

Table 1. Symbols

| Symbol | Meaning | Range |
| :-: | :-: | :-: |
| $u$ | 무늬를 만드는 물질의 농도 | $u \ge 0$ |
| $v$ | $u$ 를 억제하는 물질의 농도 | $0 \le v \le 1$ |
| $t$ | 시간 | $t \ge 0$ |
| $`D_u, D_v`$ | $u$ 와 $v$ 의 확산계수 | 양수 |
| $d$ | 확산계수의 비 $`D_v / D_u`$ | 양수 |
| $f, g$ | $u$ 와 $v$ 의 반응항 | - |
| $F$ | $v$ 가 줄어드는 속도 상수 | 양수 |
| $k$ | $u$ 가 $v$ 보다 더 줄어드는 속도 상수 | 양수 |
| $c$ | $u$ 가 줄어드는 속도 상수 $F + k$ | 양수 |
| $`u_{\ast}, v_{\ast}`$ | 0 이 아닌 균일 상태의 농도 | - |
| $\mathbf{J}$ | 균일 상태에서 반응항의 Jacobian 행렬 | - |
| $`f_u, f_v, g_u, g_v`$ | $\mathbf{J}$ 의 원소, 아래 첨자는 편미분 | - |
| $q$ | 작은 흔들림의 파수 | $q \ge 0$ |
| $\sigma$ | 작은 흔들림의 성장률 | 복소수 |
| $\lambda$ | 파장 $2 \pi / q$ | 양수 |
| $s$ | 두 확산계수에 함께 곱하는 배수 | 양수 |
| $\Delta t$ | 시간 간격 | 양수 |

격자의 간격을 길이의 단위로 쓰며, 모든 값은 단위가 없다.

## 4. Model

### 4.1 Reaction-Diffusion Equations

Turing 은 두 물질이 반응하며 퍼지는 것만으로 균일한 상태에서 무늬가 생길 수 있음을 보였다 [[1](#ref-1)]. 그 식의 일반형은 아래이다.

<a id="eq-1"></a>

```math
\frac{\partial u}{\partial t} = D_u \nabla^2 u + f(u, v), \qquad \frac{\partial v}{\partial t} = D_v \nabla^2 v + g(u, v) \hspace{10em} (1)
```

- $\nabla^2$ 항은 물질이 많은 곳에서 적은 곳으로 퍼지는 양이다.
- $f$ 와 $g$ 는 한 자리에서 두 물질이 반응해 늘거나 줄어드는 양이다.

### 4.2 Reaction Terms

이 문서는 아래의 반응항을 쓴다.

<a id="eq-2"></a>

```math
\begin{aligned}
\frac{\partial u}{\partial t} &= D_u \nabla^2 u + u^2 (1 - v) - (F + k) u, \\
\frac{\partial v}{\partial t} &= D_v \nabla^2 v + u^2 (1 - v) - F v
\end{aligned}
\hspace{10em} (2)
```

- $u^2 (1 - v)$: $u$ 가 있는 곳에서 $u$ 와 $v$ 가 함께 늘어난다. $v$ 가 1 에 가까울수록 이 반응은 느려지므로 $v$ 는 $u$ 를 억제한다.
- $(F + k) u$, $F v$: 두 물질이 줄어드는 양이다.

### 4.3 Relation to the Gray-Scott Model

식 (2) 는 Gray-Scott 모형 [[2](#ref-2), [3](#ref-3)] 의 변수를 바꿔 쓴 것이다. 원료의 농도를 $w = 1 - v$ 로 두면 식 (2) 는 아래가 된다.

<a id="eq-3"></a>

```math
\frac{\partial u}{\partial t} = D_u \nabla^2 u + u^2 w - (F + k) u, \qquad \frac{\partial w}{\partial t} = D_v \nabla^2 w - u^2 w + F (1 - w) \hspace{5em} (3)
```

$v$ 는 원료가 소모된 정도이며, $v$ 가 빨리 퍼지는 것은 원료가 빨리 채워지는 것과 같다. 문헌은 원료를 $u$, 생성물을 $v$ 로 쓰는 경우가 많으므로, 상수를 견줄 때 두 기호의 순서를 확인한다.

## 5. Turing Instability

### 5.1 Uniform States

공간에 대해 균일하고 시간에 따라 변하지 않는 상태는 $f = g = 0$ 에서 구한다. $(u, v) = (0, 0)$ 은 항상 해이다. 0 이 아닌 해에서는 $F v = c u$ 이므로 아래의 이차식이 나온다.

<a id="eq-4"></a>

```math
\frac{c}{F} u^2 - u + c = 0, \qquad c = F + k \hspace{10em} (4)
```

이 식이 실근을 가질 조건과 큰 쪽의 근은 아래이다.

<a id="eq-5"></a>

```math
F \ge 4 (F + k)^2, \qquad u_{\ast} = \frac{F}{2c} \left( 1 + \sqrt{1 - \frac{4 c^2}{F}} \right), \qquad v_{\ast} = \frac{c\, u_{\ast}}{F} \hspace{5em} (5)
```

작은 쪽의 근은 $u^2 \lt F$ 이어서 [5.2](#52-stability-without-diffusion) 의 행렬식이 음수가 되므로 항상 불안정하다. 아래에서는 큰 쪽의 근만 다룬다.

### 5.2 Stability without Diffusion

균일 상태에서 $`u_{\ast} (1 - v_{\ast}) = c`$ 이므로 Jacobian 은 아래이다.

<a id="eq-6"></a>

```math
\mathbf{J} =
\begin{pmatrix} f_u & f_v \\ g_u & g_v \end{pmatrix} =
\begin{pmatrix} c & -u_{\ast}^2 \\ 2c & -u_{\ast}^2 - F \end{pmatrix}
\hspace{10em} (6)
```

부호는 $u$ 가 자신과 $v$ 를 늘리고 ($`f_u, g_u \gt 0`$), $v$ 가 $u$ 와 자신을 줄이는 ($`f_v, g_v \lt 0`$) 구조를 보인다. 확산이 없을 때 안정할 조건은 대각합이 음수이고 행렬식이 양수인 것이다.

<a id="eq-7"></a>

```math
\mathrm{tr}\, \mathbf{J} = k - u_{\ast}^2 \lt 0, \qquad \det \mathbf{J} = c\, (u_{\ast}^2 - F) \gt 0 \hspace{10em} (7)
```

$(0, 0)$ 에서는 Jacobian 이 $\mathrm{diag}(-c, -F)$ 이고 확산은 흔들림을 더 줄일 뿐이므로, 이 상태는 모든 $F$, $k$ 에서 작은 흔들림에 안정하다. 그러므로 $u$ 가 없는 상태에 작은 noise 만 더하면 무늬가 생기지 않는다.

### 5.3 Instability by Diffusion

균일 상태에 파수 $q$ 의 작은 흔들림 $e^{\sigma t} \cos(q x)$ 를 더하면 성장률 $\sigma$ 는 아래의 고윳값이다.

<a id="eq-8"></a>

```math
\det \left[ \mathbf{J} - q^2 \begin{pmatrix} D_u & 0 \\ 0 & D_v \end{pmatrix} - \sigma \mathbf{I} \right] = 0 \hspace{10em} (8)
```

대각합은 $q$ 가 커질수록 작아지므로 음수로 남는다. 불안정해지려면 아래의 행렬식이 어떤 $q$ 에서 음수가 되어야 한다.

<a id="eq-9"></a>

```math
h(q^2) = D_u D_v q^4 - (D_v f_u + D_u g_v) q^2 + \det \mathbf{J} \hspace{10em} (9)
```

$h$ 는 $q^2$ 의 이차식이므로, 양수인 $q^2$ 에서 최솟값이 음수일 조건은 아래이다 [[4](#ref-4)].

<a id="eq-10"></a>

```math
d f_u + g_v \gt 2 \sqrt{d \det \mathbf{J}}, \qquad d = \frac{D_v}{D_u} \hspace{10em} (10)
```

식 (7) 에서 $`f_u + g_v \lt 0`$ 이고 식 (10) 에서 $`d f_u + g_v \gt 0`$ 이므로 두 식의 차는 아래이다.

<a id="eq-11"></a>

```math
(d - 1) f_u \gt 0 \quad \Rightarrow \quad d \gt 1 \hspace{10em} (11)
```

$`f_u \gt 0`$ 이므로 억제 물질이 더 빨리 퍼져야 한다. $d \gt 1$ 은 필요조건이며, 충분조건은 식 (7) 과 식 (10) 을 함께 만족하는 것이다.

### 5.4 Condition for This Model

식 (6) 을 식 (7) 과 식 (10) 에 넣으면 조건은 아래이다.

<a id="eq-12"></a>

```math
u_{\ast}^2 \gt \max(k, F), \qquad d\, c - u_{\ast}^2 - F \gt 2 \sqrt{d\, c\, (u_{\ast}^2 - F)} \hspace{10em} (12)
```

$F = 0.070$, $k = 0.062$ 에서 계산하면 아래와 같다.

- $c = 0.132$, $`u_{\ast} = 0.2826`$, $`u_{\ast}^2 = 0.0799`$ 이므로 첫 조건을 만족한다.
- $d = 2$ 이면 둘째 조건의 왼쪽은 0.114, 오른쪽은 0.102 이므로 만족한다.
- 둘째 조건이 등식이 되는 $d$ 는 1.887 이다. $d$ 가 이보다 작으면 균일 상태가 유지된다.

### 5.5 Wavelength and Size

$h$ 가 가장 작은 파수와 그 파장은 아래이다.

<a id="eq-13"></a>

```math
q_c^2 = \frac{D_v f_u + D_u g_v}{2 D_u D_v}, \qquad \lambda_c = \frac{2 \pi}{q_c} \hspace{10em} (13)
```

- 위 상수와 $`D_u = 0.08`$, $`D_v = 0.16`$ 에서 $`\lambda_c = 10.5`$ 이다.
- 가장 빨리 자라는 파장은 식 (8) 의 $\mathrm{Re}\, \sigma$ 가 가장 큰 곳이며 11.0 이다. 두 값은 불안정이 시작되는 경계에서만 같다.

두 확산계수를 함께 $s$ 배로 키우고 길이를 $\sqrt{s}$ 배로 늘리면 식 (1) 이 바뀌지 않는다.

<a id="eq-14"></a>

```math
(D_u, D_v) \to (s D_u, s D_v) \quad \Rightarrow \quad \lambda \to \sqrt{s}\, \lambda \hspace{10em} (14)
```

이 관계는 작은 흔들림뿐 아니라 다 자란 무늬에도 성립한다. 무늬의 모양은 그대로이고 크기만 바뀐다.

## 6. Numerical Method

### 6.1 Discretization

Laplacian 은 이웃한 8 칸을 쓰는 9 점 식으로 계산한다. 아래에서 $`\Sigma_{\mathrm{side}}`$ 는 상하좌우 4 칸의 합, $`\Sigma_{\mathrm{corner}}`$ 는 대각선 4 칸의 합이다.

<a id="eq-15"></a>

```math
\nabla^2 a \approx \frac{1}{6} \left( 4\, \Sigma_{\mathrm{side}} + \Sigma_{\mathrm{corner}} - 20\, a \right) \hspace{10em} (15)
```

5 점 식보다 방향에 따른 오차가 작아 고리와 나선이 둥글게 유지된다. 시간은 explicit Euler 로 진행한다. 식 (15) 의 고윳값은 $-16/3$ 이상이므로, 확산항만 볼 때 안정할 조건은 아래이다.

<a id="eq-16"></a>

```math
\Delta t \le \frac{3}{8 \max(D_u, D_v)} \hspace{10em} (16)
```

이 문서는 $`\Delta t = \min(1,\; 0.3 / D_v)`$ 를 쓴다. $`D_v = 0.16`$ 이면 1, $`D_v = 0.64`$ 이면 0.47 이다.

### 6.2 Starting Layouts

[7.2](#72-eight-patterns) 의 무늬는 $220 \times 220$ 격자에서 $u = v = 0$ 에 아래의 자극을 더해 시작하며, 가장자리로는 물질이 드나들지 않는다.

Table 2. Starting layouts

| Layout | Start |
| :-- | :-- |
| random | 무작위 위치에 $u$ 와 $v$ 를 조금씩 놓는다 |
| one | 가운데 한 곳에만 놓는다 |
| lines | 간격 11 의 나란한 줄로 놓는다 |
| pulse | 가운데에 놓고, 시간 450 마다 같은 자리에 다시 더한다 |
| broken | 위쪽 절반에만 세로줄을 놓고, 그 오른쪽에 $v$ 를 채워 왼쪽으로만 퍼지게 한다 |

한 번 놓는 자극은 완전한 원이 아니라 조금 길쭉한 모양이다. 완전한 원에서 시작한 점은 대칭이 유지되어 갈라지지 않을 수 있다.

### 6.3 Reference Implementation

전체 코드는 [`src/turing_pattern.py`](src/turing_pattern.py) 에 있으며 NumPy 를 쓴다. 사용 예는 아래이다.

```python
from turing_pattern import turing_unstable, uniform_state

print(uniform_state(0.070, 0.062))                        # (0.2826..., 0.5329...)
print(turing_unstable(0.070, 0.062, Du=0.08, Dv=0.16))    # True
print(turing_unstable(0.070, 0.062, Du=0.08, Dv=0.08))    # False
```

Script 를 그대로 실행하면 Table 3 의 값을 출력하고 [8 꼭지](#8-verification) 의 검사를 한다. `--figure` 를 붙이면 Matplotlib 으로 Fig 1–3 도 그린다.

## 7. Patterns

### 7.1 Pattern from Small Noise

$F = 0.070$, $k = 0.062$ 의 성장률을 식 (8) 로 계산하면 아래 [Fig 1](#fig-1) 이다.

<a id="fig-1"></a>

<img src="turing-pattern-ko_fig/fig1.svg" width="606" style="max-width: 100%;" alt="Fig 1">

Fig 1. Growth rate of a small wave at F = 0.070 and k = 0.062

- $q = 0$ 에서는 두 경우 모두 음수이다. 확산이 없으면 균일 상태가 안정하다.
- $`D_v = 2 D_u`$ 이면 일정한 범위의 $q$ 에서만 양수이다. 너무 긴 파장과 너무 짧은 파장은 사라지고 중간 파장만 자란다.
- $`D_v = D_u`$ 이면 모든 $q$ 에서 음수이다.

같은 상수에서 균일 상태의 $u$ 에 1 % 의 noise 를 더해 시작하면 아래 [Fig 2](#fig-2) 이다. 가장자리는 반대쪽과 이어 놓았다.

<a id="fig-2"></a>

<img src="turing-pattern-ko_fig/fig2.png" width="606" style="max-width: 100%;" alt="Fig 2">

Fig 2. Growth from 1 % noise at F = 0.070 and k = 0.062

- $`D_v = 2 D_u`$ 이면 $u$ 의 표준편차가 0.003 에서 0.136 으로 커지며 무늬가 된다.
- $`D_v = D_u`$ 이면 noise 가 사라지고 균일 상태로 돌아간다.
- 흔들림이 작을 때 잰 파장은 10.8 로 식 (8) 의 11.0 과 가깝다. 다 자란 뒤에는 12.6 으로 늘어난다. 식 (8) 은 작은 흔들림에만 맞는다.

### 7.2 Eight Patterns

$`D_u = 0.08`$, $`D_v = 0.16`$ 을 기준으로 $F$, $k$, $s$ 와 시작 상태를 바꾸면 아래 [Fig 3](#fig-3) 의 무늬가 나온다. 상수는 [Table 3](#table-3) 에 있다.

<a id="fig-3"></a>

<img src="turing-pattern-ko_fig/fig3.png" width="606" style="max-width: 100%;" alt="Fig 3">

Fig 3. Eight patterns of the same equations

- **Spots**: $u$ 가 많은 곳이 서로 떨어진 점으로 남는다.
- **Large spots**: Spots 에서 $s = 4$ 로만 바꾼 것이다. 간격은 11.9 에서 24.2 로 2.04 배가 되며, 식 (14) 의 2 배와 가깝다.
- **Stripes, Maze**: $u$ 가 많은 곳이 줄로 이어진다. 나란한 줄은 시작 상태에서 방향을 정해 준 결과이며, 무작위로 시작하면 미로가 된다.
- **Holes**: 바탕에 $u$ 가 많고 적은 곳이 점으로 남는다.
- **Rings, Spiral**: 물결이 퍼져 나가는 무늬로, 멈추지 않는다. 상수는 같고 시작 상태만 다르다.
- **Splitting spots**: 점이 자라 둘로 나뉘기를 되풀이하며 빈 곳을 채운다 [[5](#ref-5)].

### 7.3 Patterns and the Turing Condition

각 상수를 식 (5) 와 식 (12) 로 판정하면 아래 Table 3 이다.

<a id="table-3"></a>

Table 3. Constants and uniform states

| Pattern | $F$ | $k$ | $s$ | Layout | $4 (F + k)^2$ | $`u_{\ast}^2`$ | Eq. (12) |
| :-- | :-: | :-: | :-: | :-: | :-: | :-: | :-: |
| Spots | 0.030 | 0.063 | 1 | random | 0.0346 | - | No |
| Large spots | 0.030 | 0.063 | 4 | random | 0.0346 | - | No |
| Stripes | 0.037 | 0.060 | 1 | lines | 0.0376 | - | No |
| Maze | 0.029 | 0.057 | 1 | random | 0.0296 | - | No |
| Holes | 0.039 | 0.058 | 1 | random | 0.0376 | 0.0569 | No |
| Rings | 0.010 | 0.037 | 1 | pulse | 0.0088 | 0.0204 | No |
| Spiral | 0.010 | 0.037 | 1 | broken | 0.0088 | 0.0204 | No |
| Splitting spots | 0.028 | 0.062 | 1 | one | 0.0324 | - | No |
| Fig 2 | 0.070 | 0.062 | 1 | noise | 0.0697 | 0.0799 | Yes |

- **Spots, Large spots, Stripes, Maze, Splitting spots**: $F \lt 4 (F + k)^2$ 이므로 0 이 아닌 균일 상태가 없다. 안정한 균일 상태는 $(0, 0)$ 뿐이며, 무늬는 이 상태에 충분히 큰 자극을 주어야 생긴다.
- **Holes, Rings, Spiral**: 균일 상태는 있으나 $`u_{\ast}^2 \lt k`$ 이므로 확산이 없어도 불안정하다.

그러므로 여덟 가지 무늬는 모두 Turing 의 조건, 곧 안정한 균일 상태가 확산 때문에 무너지는 조건에서 나온 것이 아니다. 같은 반응-확산 식의 무늬이지만 큰 자극에서 자란 것이며, 좁은 뜻의 Turing 무늬는 Fig 2 이다.

### 7.4 Role of the Diffusion Ratio

Table 3 의 상수와 시작 상태를 그대로 두고 $`D_u`$ 를 $`D_v`$ 와 같은 0.16 으로 바꾸면 아래 Table 4 이다.

<a id="table-4"></a>

Table 4. Patterns with equal diffusion

| Pattern | $`D_v = 2 D_u`$ | $`D_v = D_u`$ |
| :-- | :-: | :-: |
| Spots | 남음 | 사라짐 |
| Stripes | 남음 | 사라짐 |
| Maze | 남음 | 사라짐 |
| Holes | 남음 | 사라짐 |
| Rings | 남음 | 남음 |
| Spiral | 남음 | 남음 |

- 점, 줄, 미로, 구멍은 식 (12) 를 만족하지 않지만, 이 상수에서는 억제 물질이 더 빨리 퍼질 때만 유지된다. 억제 물질이 주변으로 먼저 퍼져 $u$ 가 번지는 것을 막기 때문이다.
- 고리와 나선은 물결이 지나간 자리에 $v$ 가 남아 한동안 $u$ 가 다시 늘지 못하는 것만으로 생기므로, 확산계수의 차이가 필요하지 않다.

## 8. Verification

[`src/turing_pattern.py`](src/turing_pattern.py) 로 아래를 확인했다.

- **식 (5), 식 (6)**: $0.005 \le F \le 0.1$, $0.030 \le k \le 0.070$ 의 격자에서 균일 상태가 있는 1068 개 상수에 대해, 수치 미분으로 구한 Jacobian 과의 차가 $10^{-10}$ 보다 작다.
- **식 (12)**: 같은 1068 개 상수에서 식 (8) 의 고윳값을 직접 계산한 판정과 모두 같다. $`D_v = D_u`$ 이면 조건을 만족하는 상수가 하나도 없다.
- **식 (8)**: 길이 64 의 격자에 작은 파동 하나를 놓고 계산한 성장률과의 차가 $3 \times 10^{-5}$ 이하이다.
- **식 (14)**: 확산계수를 4 배로 하면 점의 간격이 2.04 배가 된다.
- **$(0, 0)$ 의 안정성**: 여덟 가지 상수 모두 $u$ 가 0.01 인 균일한 상태에 1 % 의 noise 를 더해 시작하면, 시간 2000 에서 $u$ 가 $10^{-40}$ 보다 작다.
- **Table 4**: [7.2](#72-eight-patterns) 와 같은 시간까지 계산해, 사라진 무늬는 $u$ 의 최댓값이 $10^{-300}$ 보다 작고 남은 무늬는 0.5 보다 크다.

## Appendix A. Terminology

- **반응-확산 (reaction-diffusion)**: 한 자리에서 일어나는 반응과 주변으로 퍼지는 확산을 더해 농도의 변화를 나타내는 모형.
- **Jacobian**: 여러 함수를 여러 변수로 편미분한 값을 모은 행렬. 균일 상태 근처에서 작은 흔들림의 변화를 나타낸다.
- **파수 (wavenumber)**: 길이 $2 \pi$ 안에 들어가는 파동의 수. 파장이 짧을수록 크다.
- **explicit Euler**: 현재 값의 변화율에 시간 간격을 곱해 다음 값을 구하는 방법.

## Appendix B. Interactive Chart

Interactive chart: [https://ykim2718.github.io/Math/Turing-Pattern/turing-pattern-interactive-ko.html](https://ykim2718.github.io/Math/Turing-Pattern/turing-pattern-interactive-ko.html)

<a id="fig-b1"></a>

<a href="https://ykim2718.github.io/Math/Turing-Pattern/turing-pattern-interactive-ko.html"><img src="turing-pattern-ko_fig/interactive-chart.png" width="606" style="max-width: 100%;" alt="Fig B1"></a>

Fig B1. 상수를 바꾸며 무늬가 생기는 과정을 보는 chart. 그림을 클릭하면 열린다.

- **무늬 버튼**: Table 3 의 여덟 가지 상수와 시작 상태로 계산을 시작한다 ([7.2](#72-eight-patterns)).
- **Slider**: $F$, $k$, $s$ 를 바꾸면 지금의 무늬에서 이어서 변한다 ([4.2](#42-reaction-terms), [5.5](#55-wavelength-and-size)).
- **화면 누르기**: 누른 자리에 $u$ 와 $v$ 를 더한다 ([6.2](#62-starting-layouts)).

## References

<a id="ref-1"></a>
[1] Turing, A. M. (1952). [The chemical basis of morphogenesis](https://doi.org/10.1098/rstb.1952.0012). *Philosophical Transactions of the Royal Society of London. Series B*, 237(641), 37–72.<br>
<a id="ref-2"></a>
[2] Gray, P., & Scott, S. K. (1984). [Autocatalytic reactions in the isothermal, continuous stirred tank reactor](https://doi.org/10.1016/0009-2509(84)87017-7). *Chemical Engineering Science*, 39(6), 1087–1097.<br>
<a id="ref-3"></a>
[3] Pearson, J. E. (1993). [Complex Patterns in a Simple System](https://doi.org/10.1126/science.261.5118.189). *Science*, 261(5118), 189–192.<br>
<a id="ref-4"></a>
[4] Murray, J. D. (2003). [Mathematical Biology II: Spatial Models and Biomedical Applications](https://doi.org/10.1007/b98869) (3rd ed.). Springer.<br>
<a id="ref-5"></a>
[5] Reynolds, W. N., Pearson, J. E., & Ponce-Dawson, S. (1994). [Dynamics of self-replicating patterns in reaction diffusion systems](https://doi.org/10.1103/PhysRevLett.72.2797). *Physical Review Letters*, 72(17), 2797–2800.
