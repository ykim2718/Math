# Sharp Upper Bound 강의노트
Version 2 | Created: 2026-12-23 | Updated: 2026-12-23 18:55 UTC<br>
총 112 줄 | 읽기 약 10 분 | 이해 약 1 시간 (이공계 학부 4학년 기준)

원문: [Sharp Upper Bound Quick Start](https://github.com/ykim2718/Math/blob/main/Sharp-Upper-Bound/sharp-upper-bound-quick-start-ko.md)

## 1. Upper Bound, Supremum, Maximum

$g$ 는 상한을 구하려는 함수, $S$ 는 조건을 만족하는 입력 $x$ 의 집합, $C$ 는 실수이다. 표준 용어는 아래 세 개이다.

- **Upper bound**: $S$ 의 모든 $x$ 에서 $g(x) \le C$ 인 $C$. 하나가 있으면 그보다 큰 수도 모두 upper bound 이다.
- **Supremum (least upper bound)**: 가장 작은 upper bound. $\sup g$ 로 쓴다.
- **Maximum**: $g$ 가 $S$ 에서 실제로 갖는 가장 큰 값. $\max g$ 로 쓴다. Maximum 이 있으면 supremum 과 같다.

**Sharp upper bound** 는 같은 조건에서 더 줄일 수 없는 upper bound, 곧 supremum 이다 [[1](#ref-1)]. 등호가 성립하는 $x$ 가 없어도 된다 [[1](#ref-1), [2](#ref-2)]. 등호까지 성립하면 그 값은 maximum 이다. 등호가 성립할 때만 sharp 라고 하는 좁은 정의도 있으며 [[3](#ref-3)], 이 강의노트는 앞의 정의를 따른다.

<img src="sharp-upper-bound-lecture-ko_fig/fig1.svg" width="606" style="max-width: 100%;" alt="Fig 1">

Fig 1. Upper bound, supremum, maximum 의 관계

## 2. 그래프로 본 세 경우

$C$ 는 가로 점선, $S$ 는 가로축의 굵은 선이다. 곡선이 점선에 닿으면 $C$ 는 maximum 이다.

<img src="sharp-upper-bound-lecture-ko_fig/fig2.svg" width="606" style="max-width: 100%;" alt="Fig 2">

Fig 2. Supremum 보다 큰 upper bound, maximum, 닿지 않는 supremum

Upper bound $C$ 가 sharp 인지는 두 단계로 확인한다.

1. **Bound**: 곡선이 점선을 넘지 않는다. $S$ 의 모든 $x$ 에서 $g(x) \le C$ 이다.
2. **Sharpness**: 곡선이 점선에 닿거나 한없이 가까워진다. $`g(x^{\ast}) = C`$ 인 $`x^{\ast}`$ 를 찾거나, $g(x)$ 가 $C$ 로 수렴하는 $x$ 의 열을 찾는다.

$x / (1 + x)$ 는 모든 $x \ge 0$ 에서 1 보다 작지만 $x \to \infty$ 이면 1 로 수렴하므로, 1 은 sharp upper bound 이다 [[1](#ref-1)].

## 3. 조건 S 의 역할

함수가 같아도 $S$ 가 줄면 maximum 이 4 에서 1 로 바뀌고, 4 는 더 이상 sharp 가 아니다. 그러므로 sharp upper bound 나 maximum 을 말할 때는 $S$ 를 함께 적는다.

<img src="sharp-upper-bound-lecture-ko_fig/fig3.svg" width="606" style="max-width: 100%;" alt="Fig 3">

Fig 3. $S$ 에 따른 maximum 의 변화, $g(x) = x^2$

## 4. 부등식의 Sharp Constant

Sharp 는 부등식의 상수에도 쓰며, best constant 또는 optimal constant 라고도 한다. $G(x) \gt 0$ 일 때 $F(x) \le C\, G(x)$ 의 sharp constant 는 부등식이 성립하는 가장 작은 $C$ 이다 [[1](#ref-1)].

```math
C = \sup_x \frac{F(x)}{G(x)}
```

정의역이 비어 있지 않고 supremum 이 유한해야 한다. 반대 방향인 $F(x) \ge C\, G(x)$ 에서는 같은 비의 infimum 이 유한하면 그 값이 sharp constant 이다. $F(x) = x$, $G(x) = 1 + x$ 로 두면 2절의 $x / (1 + x)$ 가 되어 $C = 1$ 이다.

<img src="sharp-upper-bound-lecture-ko_fig/fig4.svg" width="606" style="max-width: 100%;" alt="Fig 4">

Fig 4. $x \le C (1 + x)$ 의 sharp constant

상수가 매개변수에 의존하는지는 sharp 인지와 별개의 기준이다.

- **Universal constant (absolute constant)**: 허용된 모든 매개변수에서 통하는 상수 [[4](#ref-4)]. 가장 작을 필요는 없다.
- **Parameter-dependent constant**: 매개변수에 따라 달라질 수 있는 상수 [[4](#ref-4)]. 5절의 $(n - 1) / \sqrt{n}$ 은 $n$ 에 따라 달라진다.

예는 $d$ 개의 실수 $x_1, \ldots, x_d$ 의 평균의 제곱과 제곱의 평균을 비교하는 아래 부등식이다 [[4](#ref-4)].

```math
\left( \frac{1}{d} \sum_{j=1}^{d} x_j \right)^2 \le \frac{C}{d} \sum_{j=1}^{d} x_j^2
```

- $C = 1$ 은 모든 $d$ 와 모든 $x_j$ 에서 성립하므로 universal 이다. $x_j$ 가 모두 1 이면 등호가 성립하므로 sharp 이기도 하다.
- $C = 2$ 도 universal 이지만 1 로 줄일 수 있으므로 sharp 가 아니다.

Berry–Esseen 정리에는 sharp universal constant 가 있지만, sample 크기를 하나로 고정하면 가장 좋은 상수는 그보다 작다 [[1](#ref-1)].

## 5. 예: z-score 의 상한

크기가 $n$ 인 sample 에서 z-score 의 크기는 아래 값을 넘지 못한다. $\bar{x}$ 는 평균, $s$ 는 $n - 1$ 로 나눈 표준편차이다.

```math
\max_i \frac{\lvert x_i - \bar{x} \rvert}{s} \le \frac{n - 1}{\sqrt{n}}
```

$n = 10$ 이면 우변은 2.846 이다. 0 이 아홉 개, 1 이 한 개인 sample 이 이 값에 닿으므로 2.846 은 maximum 이고, 위 부등식의 우변은 $n = 10$ 에서 sharp upper bound 이다. 따라서 기준을 3 으로 정하면 어떤 값도 outlier 가 되지 않는다.

<img src="sharp-upper-bound-lecture-ko_fig/fig5.svg" width="606" style="max-width: 100%;" alt="Fig 5">

Fig 5. $n = 10$ 에서 z-score 의 최댓값

## 6. 등호가 성립하는 이유

편차의 합은 0 이므로, 한 값의 편차가 $d$ 이면 나머지 $n - 1$ 개 편차의 합은 $-d$ 이다. 합이 정해져 있을 때 제곱합은 나머지가 모두 같을 때 가장 작다. 이때 $s$ 가 가장 작고 z-score 가 가장 크다.

```math
(n - 1)\, s^2 \ge d^2 + \frac{d^2}{n - 1} = \frac{n}{n - 1}\, d^2
```

<img src="sharp-upper-bound-lecture-ko_fig/fig6.svg" width="606" style="max-width: 100%;" alt="Fig 6">

Fig 6. 나머지 편차가 다를 때와 같을 때의 비교, $n = 10$, $d = 0.9$

## References

<a id="ref-1"></a>
[1] Weisstein, E. W. [Sharp Constant](https://mathworld.wolfram.com/SharpConstant.html). MathWorld, A Wolfram Resource.

<a id="ref-2"></a>
[2] Yin, S. (2018). [A Sharp Hardy Type Inequality on the Sphere](https://nyjm.albany.edu/j/2018/24-53v.pdf). New York J. Math. 24, 1101–1110. [1] 에서 재인용.

<a id="ref-3"></a>
[3] Wikipedia. [Upper and lower bounds](https://en.wikipedia.org/wiki/Upper_and_lower_bounds).

<a id="ref-4"></a>
[4] Weisstein, E. W. [Universal Constant](https://mathworld.wolfram.com/UniversalConstant.html). MathWorld, A Wolfram Resource.
