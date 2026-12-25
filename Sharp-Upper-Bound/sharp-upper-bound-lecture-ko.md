# Sharp Upper Bound
Version 10 | Created: 2026-12-23 | Updated: 2026-12-25 02:59 UTC<br>
총 218 줄 | 읽기 약 20 분 | 이해 약 1 시간 (이공계 학부 4학년 기준)

- [1. Upper Bound, Supremum, Maximum](#1-upper-bound-supremum-maximum)
- [2. Three Cases in Graphs](#2-three-cases-in-graphs)
- [3. Role of the Condition S](#3-role-of-the-condition-s)
- [4. Sharp Constant of an Inequality](#4-sharp-constant-of-an-inequality)
- [5. Example: Upper Bound of the Z-Score](#5-example-upper-bound-of-the-z-score)
- [6. Reason for the Equality](#6-reason-for-the-equality)
- [7. Comparison of Constants](#7-comparison-of-constants)
- [References](#references)
- [Appendix A. Terminology](#appendix-a-terminology)
    - [A.1 Glossary](#a1-glossary)
    - [A.2 Symbol Pronunciation](#a2-symbol-pronunciation)
- [Appendix B. Quiz](#appendix-b-quiz)
- [Appendix C. Answers](#appendix-c-answers)

## 1. Upper Bound, Supremum, Maximum

$g$ 는 상한을 구하려는 함수, $S$ 는 조건을 만족하는 입력 $x$ 의 집합, $C$ 는 실수이다. 표준 용어는 아래 세 개이다.

- **Upper bound**: $S$ 의 모든 $x$ 에서 $g(x) \le C$ 인 $C$. 하나가 있으면 그보다 큰 수도 모두 upper bound 이다.
- **Supremum (least upper bound)**: 가장 작은 upper bound. $\sup g$ 로 쓴다.
- **Maximum**: $g$ 가 $S$ 에서 실제로 갖는 가장 큰 값. $\max g$ 로 쓴다. Maximum 이 있으면 supremum 과 같다.

이 문서가 따르는 sharp upper bound 의 정의는 아래이다 [[1](#ref-1)].

> **Definition: Sharp upper bound**<br>
> 같은 조건 $S$ 에서 더 줄일 수 없는 upper bound, 곧 supremum 이다.

등호가 성립하는 $x$ 가 없어도 된다 [[1](#ref-1)] [[2](#ref-2)]. 등호까지 성립하면 그 값은 maximum 이다. 등호가 성립할 때만 sharp 라고 하는 좁은 정의도 있다 [[3](#ref-3)].

세 용어의 관계는 아래 Fig 1 이다.

<img src="sharp-upper-bound-lecture-ko_fig/fig1.svg" width="606" style="max-width: 100%;" alt="Fig 1">

Fig 1. Relation between upper bound, supremum and maximum

## 2. Three Cases in Graphs

세 경우의 그래프는 아래 Fig 2 이다.

<img src="sharp-upper-bound-lecture-ko_fig/fig2.svg" width="606" style="max-width: 100%;" alt="Fig 2">

Fig 2. Upper bound above the supremum, maximum, and supremum that is not reached

$C$ 는 가로 점선, $S$ 는 가로축의 굵은 선이다. 곡선이 점선에 닿으면 $C$ 는 maximum 이다.

Upper bound $C$ 가 sharp 인지는 두 단계로 확인한다.

1. **Bound**: 곡선이 점선을 넘지 않는다. $S$ 의 모든 $x$ 에서 $g(x) \le C$ 이다.
2. **Sharpness**: 곡선이 점선에 닿거나 한없이 가까워진다. $`g(x^{\ast}) = C`$ 인 $`x^{\ast}`$ 를 찾거나, $g(x)$ 가 $C$ 로 수렴하는 $x$ 의 열을 찾는다.

$x / (1 + x)$ 는 모든 $x \ge 0$ 에서 1 보다 작지만 $x \to \infty$ 이면 1 로 수렴하므로, 1 은 sharp upper bound 이다 [[1](#ref-1)].

## 3. Role of the Condition S

함수 $g(x) = x^2$ 에서 $S$ 만 바꾼 두 경우는 아래 Fig 3 이다.

<img src="sharp-upper-bound-lecture-ko_fig/fig3.svg" width="606" style="max-width: 100%;" alt="Fig 3">

Fig 3. Change of the maximum with $S$, $g(x) = x^2$

함수가 같아도 $S$ 가 줄면 maximum 이 4 에서 1 로 바뀌고, 4 는 더 이상 sharp 가 아니다. 그러므로 sharp upper bound 나 maximum 을 말할 때는 $S$ 를 함께 적는다.

## 4. Sharp Constant of an Inequality

Sharp 는 부등식의 상수에도 쓰며, best constant 또는 optimal constant 라고도 한다. 두 함수 $F$, $G$ 가 있고 $G(x) \gt 0$ 일 때 $F(x) \le C\, G(x)$ 의 sharp constant 는 부등식이 성립하는 가장 작은 $C$ 이다 [[1](#ref-1)].

```math
C = \sup_x \frac{F(x)}{G(x)}
```

정의역이 비어 있지 않고 supremum 이 유한해야 한다. 반대 방향인 $F(x) \ge C\, G(x)$ 에서는 같은 비의 infimum 이 유한하면 그 값이 sharp constant 이다. $F(x) = x$, $G(x) = 1 + x$ 로 두면 [꼭지 2](#2-three-cases-in-graphs) 의 $x / (1 + x)$ 가 되어 $C = 1$ 이며, 그래프는 아래 Fig 4 이다.

<img src="sharp-upper-bound-lecture-ko_fig/fig4.svg" width="606" style="max-width: 100%;" alt="Fig 4">

Fig 4. Sharp constant of $x \le C (1 + x)$

## 5. Example: Upper Bound of the Z-Score

크기가 $n$ 인 sample 에서 z-score 의 크기는 아래 값을 넘지 못한다. $x_i$ 는 sample 의 $i$ 번째 값, $\bar{x}$ 는 평균, $s$ 는 $n - 1$ 로 나눈 표준편차이다.

```math
\max_i \frac{\lvert x_i - \bar{x} \rvert}{s} \le \frac{n - 1}{\sqrt{n}}
```

$n = 10$ 이면 우변은 2.846 이다. 0 이 아홉 개, 1 이 한 개인 sample 이 이 값에 닿으므로 2.846 은 maximum 이고, 위 부등식의 우변은 $n = 10$ 에서 sharp upper bound 이다. 이 sample 의 z-score 는 아래 Fig 5 이다.

<img src="sharp-upper-bound-lecture-ko_fig/fig5.svg" width="606" style="max-width: 100%;" alt="Fig 5">

Fig 5. Maximum of the z-score at $n = 10$

Outlier 의 기준 3 은 2.846 보다 크다. 따라서 기준을 3 으로 정하면 어떤 값도 outlier 가 되지 않는다.

## 6. Reason for the Equality

편차의 합은 0 이므로, 한 값의 편차가 $d$ 이면 나머지 $n - 1$ 개 편차의 합은 $-d$ 이다. 합이 정해져 있을 때 제곱합은 나머지가 모두 같을 때 가장 작다. 이때 $s$ 가 가장 작고 z-score 가 가장 크다.

```math
(n - 1)\, s^2 \ge d^2 + \frac{d^2}{n - 1} = \frac{n}{n - 1}\, d^2
```

이 부등식을 $\lvert d \rvert / s$ 에 대해 풀면 $\lvert d \rvert / s \le (n - 1) / \sqrt{n}$ 이며, [꼭지 5](#5-example-upper-bound-of-the-z-score) 의 부등식이다. 나머지 편차가 다를 때와 같을 때의 비교는 아래 Fig 6 이다.

<img src="sharp-upper-bound-lecture-ko_fig/fig6.svg" width="606" style="max-width: 100%;" alt="Fig 6">

Fig 6. Unequal and equal remaining deviations, $n = 10$, $d = 0.9$

나머지 편차가 모두 같으면 $s$ 는 0.3416 에서 0.3162 로 작아지고, z-score 는 2.635 에서 2.846 으로 커진다.

## 7. Comparison of Constants

Sharp constant 와 비슷한 네 개념을, [꼭지 5](#5-example-upper-bound-of-the-z-score) 의 우변을 $C \sqrt{n}$ 으로 바꾼 아래 부등식으로 비교한다. 매개변수는 부등식을 쓰기 전에 정하는 값이며, 여기서는 $n$ 이다.

```math
\max_i \frac{\lvert x_i - \bar{x} \rvert}{s} \le C \sqrt{n}
```

꼭지 5의 우변 $(n - 1) / \sqrt{n}$ 은 $\sqrt{n}$ 에 $(n - 1) / n$ 을 곱한 값이다. 따라서 $n$ 을 하나로 고정하면 부등식이 성립하는 가장 작은 $C$ 는 $(n - 1) / n$ 이며, $n$ 에 따른 값은 아래 Fig 7 이다.

<img src="sharp-upper-bound-lecture-ko_fig/fig7.svg" width="606" style="max-width: 100%;" alt="Fig 7">

Fig 7. Smallest $C$ for each $n$, and the constants 1 and 2

부등식은 곡선과 그 위쪽의 $C$ 에서 성립한다. 곡선은 $n$ 이 커지면 1 로 수렴하지만 1 에 닿지 않는다.

- **Sharp constant**: 정한 조건에서 부등식이 성립하는 가장 작은 상수 [[1](#ref-1)]. $n = 10$ 이면 0.9 이다.
- **Asymptotically sharp constant**: 매개변수가 한없이 커질 때의 극한에서 더 줄일 수 없는 상수 [[4](#ref-4)]. $n \to \infty$ 이면 $(n - 1) / n$ 이 1 로 수렴하므로 1 이다.
- **Sharp up to a constant**: 우변이 매개변수에 따라 커지는 속도는 더 줄일 수 없지만, 곱한 상수는 줄일 수도 있는 경우. 문헌의 정의를 찾지 못해 이 문서에서 정한 뜻이다. $C = 2$ 는 1 로 줄일 수 있지만, $\sqrt{n}$ 을 더 느리게 커지는 함수로 바꾸면 큰 $n$ 에서 부등식이 깨진다.
- **Universal constant (absolute constant)**: 허용된 모든 매개변수에서 통하는 상수 [[5](#ref-5)]. 가장 작을 필요는 없으므로 1 과 2 가 모두 universal 이다. 매개변수에 따라 달라지는 $(n - 1) / n$ 은 parameter-dependent constant 이다.
- **Dimension-free constant**: 차원에 따라 달라지지 않는 상수 [[6](#ref-6)]. 다른 매개변수에는 의존할 수 있다.

위 부등식에는 차원이 없으므로, dimension-free constant 의 예는 $d$ 차원 vector 의 성분 $x_1, \ldots, x_d$ 에서 평균의 제곱과 제곱의 평균을 비교하는 아래 부등식이다 [[5](#ref-5)].

```math
\left( \frac{1}{d} \sum_{j=1}^{d} x_j \right)^2 \le \frac{C}{d} \sum_{j=1}^{d} x_j^2
```

$C = 1$ 은 모든 $d$ 에서 성립하므로 dimension-free 이다. $x_j$ 가 모두 1 이면 등호가 성립하므로 sharp 이기도 하다.

다섯 개념을 두 기준으로 비교하면 아래 Table 1 이다.

Table 1. Sharp constant and related concepts

| Concept                       | Further reduction | Parameter dependence                   | Example            |
| :---------------------------: | :---------------: | :------------------------------------: | :----------------: |
| Sharp constant                | 불가능            | 의존할 수 있음                         | 0.9 ($n = 10$)     |
| Asymptotically sharp constant | 극한에서 불가능   | 극한으로 보낸 매개변수에 의존하지 않음 | 1 ($n \to \infty$) |
| Sharp up to a constant        | 가능할 수 있음    | 의존하지 않음                          | 2 (모든 $n$)       |
| Universal constant            | 가능할 수 있음    | 의존하지 않음                          | 2 (모든 $n$)       |
| Dimension-free constant       | 가능할 수 있음    | 차원에 의존하지 않음                   | 1 (모든 $d$)       |

한 상수가 두 개념에 함께 들 수 있다. 모든 $n$ 에서 통하는 가장 작은 $C$ 는 1 이므로, 1 은 sharp universal constant 이다. $n = 10$ 으로 고정하면 가장 작은 상수 0.9 는 그보다 작다. Berry–Esseen 정리에서도 sample 크기를 하나로 고정하면 가장 좋은 상수는 sharp universal constant 보다 작다 [[1](#ref-1)].

## References

<a id="ref-1"></a>
[1] Weisstein, E. W. [Sharp Constant](https://mathworld.wolfram.com/SharpConstant.html). MathWorld, A Wolfram Resource.<br>
<a id="ref-2"></a>
[2] Yin, S. (2018). [A Sharp Hardy Type Inequality on the Sphere](https://nyjm.albany.edu/j/2018/24-53v.pdf). New York J. Math. 24, 1101–1110. [1] 에서 재인용.<br>
<a id="ref-3"></a>
[3] Wikipedia. [Upper and lower bounds](https://en.wikipedia.org/wiki/Upper_and_lower_bounds).<br>
<a id="ref-4"></a>
[4] Mattner, L., Shevtsova, I. (2017). [An optimal Berry-Esseen type theorem for integrals of smooth functions](https://doi.org/10.48550/arXiv.1710.08503). arXiv:1710.08503.<br>
<a id="ref-5"></a>
[5] Weisstein, E. W. [Universal Constant](https://mathworld.wolfram.com/UniversalConstant.html). MathWorld, A Wolfram Resource.<br>
<a id="ref-6"></a>
[6] Deleaval, L., Guédon, O., Maurey, B. (2016). [Dimension free bounds for the Hardy–Littlewood maximal operator associated to convex sets](https://doi.org/10.48550/arXiv.1602.02015). arXiv:1602.02015.

---

## Appendix A. Terminology

### A.1 Glossary

- **Berry–Esseen 정리**: 서로 독립이고 분포가 같은 확률변수 $n$ 개의 표준화한 평균에서, 누적분포함수와 표준정규분포의 누적분포함수 사이의 가장 큰 차이가 $C \rho / (\sigma^3 \sqrt{n})$ 이하라는 정리. $\sigma$ 는 표준편차, $\rho$ 는 평균과의 차이를 절댓값으로 바꾸어 세제곱한 값의 기댓값이고, $\rho$ 는 유한하다.
- **infimum**: 함수의 모든 값보다 작거나 같은 수 가운데 가장 큰 수.
- **outlier**: z-score 의 크기가 정한 기준보다 큰 값.
- **z-score**: 값에서 평균을 뺀 차이를 표준편차로 나눈 값.
- **차원**: vector 의 성분 개수.
- **편차**: 값에서 평균을 뺀 차이.

### A.2 Symbol Pronunciation

- $\bar{x}$: 영어로 "x bar", 한국어로 "엑스 바" 라 읽는다.
- $`x^{\ast}`$: 영어로 "x star", 한국어로 "엑스 스타" 라 읽는다.
- $\lvert d \rvert$: 영어로 "absolute value of d", 한국어로 "디의 절댓값" 이라 읽는다.
- $\sup g$: 영어로 "supremum of g", 한국어로 "지의 수프리멈" 이라 읽는다.
- $\max g$: 영어로 "maximum of g", 한국어로 "지의 맥시멈" 이라 읽는다.
- $\sum$: 영어로 "sum", 한국어로 "시그마" 라 읽는다.
- $x \to \infty$: 영어로 "x goes to infinity", 한국어로 "엑스가 무한대로 갈 때" 라 읽는다.

## Appendix B. Quiz

답은 [Appendix C](#appendix-c-answers) 에 있다.

1. $S$ 의 모든 $x$ 에서 $g(x) \le 7$ 이고, $S$ 안의 한 $x$ 에서 $g(x) = 7$ 이다. 7 과 8 은 각각 upper bound, supremum, maximum 가운데 무엇인가? ([꼭지 1](#1-upper-bound-supremum-maximum))
2. $x \ge 1$ 에서 $g(x) = 1 - 1 / x$ 이다. 1 이 sharp upper bound 인지 Bound 와 Sharpness 의 두 단계로 확인하라. ([꼭지 2](#2-three-cases-in-graphs))
3. $g(x) = x^2$ 의 $S$ 를 $0 \le x \le 2$ 에서 $-3 \le x \le 2$ 로 바꾸었다. Maximum 은 얼마이고, 4 는 여전히 upper bound 인가? ([꼭지 3](#3-role-of-the-condition-s))
4. $x \ge 0$ 에서 $3x \le C (1 + x)$ 의 sharp constant 를 구하라. ([꼭지 4](#4-sharp-constant-of-an-inequality))
5. 기준을 3 으로 정할 때, outlier 가 나올 수 있는 가장 작은 sample 크기 $n$ 은 얼마인가? ([꼭지 5](#5-example-upper-bound-of-the-z-score))
6. $n = 5$ 이고 한 값의 편차가 4 이다. 이 값의 z-score 가 가장 클 때 나머지 네 편차는 각각 얼마이고, 그때 z-score 는 얼마인가? ([꼭지 6](#6-reason-for-the-equality))

## Appendix C. Answers

<details>
<summary>Show answers</summary>

1. 7 은 upper bound 이고, 등호가 성립하는 $x$ 가 $S$ 안에 있으므로 supremum 이면서 maximum 이다. 8 은 7 로 줄일 수 있으므로 upper bound 일 뿐이다.
2. 1 은 sharp upper bound 이다. Bound 단계에서 $1 / x \gt 0$ 이므로 모든 $x \ge 1$ 에서 $g(x) \lt 1$ 이다. Sharpness 단계에서 $x \to \infty$ 이면 $1 / x$ 은 0 으로 수렴하므로 $g(x)$ 는 1 로 수렴한다. $g(x) = 1$ 인 $x$ 는 없으므로 1 은 maximum 이 아니다.
3. Maximum 은 $x = -3$ 에서 9 이다. $g(-3) = 9$ 는 4 보다 크므로 4 는 upper bound 가 아니다.
4. Sharp constant 는 3 이다. $3x / (1 + x)$ 는 3 에 $x / (1 + x)$ 를 곱한 값이고, $x / (1 + x)$ 의 supremum 은 1 이다.
5. 가장 작은 $n$ 은 11 이다. $(n - 1) / \sqrt{n}$ 은 $n$ 이 커지면 커지며, $n = 10$ 에서 2.846, $n = 11$ 에서 3.015 이다. 0 이 열 개, 1 이 한 개인 sample 에서 1 의 z-score 가 3.015 이므로 기준 3 보다 크다.
6. 나머지 네 편차는 모두 $-1$ 이고, z-score 는 1.789 이다. 나머지 편차의 합은 $-4$ 이고, 모두 같을 때 제곱합이 가장 작다. 이때 $s = \sqrt{(16 + 4) / 4} = 2.236$ 이므로 z-score 는 $4 / 2.236 = 1.789$ 이며, $(n - 1) / \sqrt{n} = 4 / \sqrt{5}$ 와 같다.

</details>
