# Sharp Upper Bound Quick Start
Version 0 | Created: 2026-12-23 | Updated: 2026-12-23 18:35 UTC<br>
총 159 줄 | 읽기 약 10 분 | 이해 약 0.5 시간 (이공계 학부 4학년 기준)

- [1. Purpose](#1-purpose)
- [2. Taxonomy](#2-taxonomy)
- [3. Definition and Check](#3-definition-and-check)
    - [3.1 Definition](#31-definition)
    - [3.2 Check](#32-check)
- [4. Kinds of Upper Bounds](#4-kinds-of-upper-bounds)
    - [4.1 Loose Upper Bound](#41-loose-upper-bound)
    - [4.2 Sharp Upper Bound](#42-sharp-upper-bound)
    - [4.3 Unattained Least Upper Bound](#43-unattained-least-upper-bound)
    - [4.4 Comparison](#44-comparison)
- [References](#references)
- [Appendix A. Terminology](#appendix-a-terminology)
- [Appendix B. Derivation of the Z-Score Bound](#appendix-b-derivation-of-the-z-score-bound)

## 1. Purpose

**Problem Statement**:

- Sharp Upper Bound 에 대한 quick start guide 가 없다.

**Goal**:<br>
Sharp Upper Bound 의 quick start guide 를 제공한다.

**Non-Goal**:<br>
Sharp Upper Bound 의 세부를 다루지 않는다.

## 2. Taxonomy

상한의 갈래와 그 안에서 Sharp Upper Bound 의 위치는 아래 Fig 1 이다.

```text
Upper bound                          g(x) ≤ C for all x in S     no value of g exceeds C
├── Loose upper bound                some C' < C also works      C can be lowered
└── Least upper bound                no C' < C works             C cannot be lowered
      aka supremum, tight upper bound
    ├── Sharp upper bound            g(x*) = C for some x* in S  C is reached, so C is the maximum of g
    └── Unattained least upper bound g(x) < C for all x in S     g only approaches C
```

<a id="fig-1"></a>
Fig 1. Hierarchy of upper bounds

- 각 줄은 이름, 식, 한 줄 설명의 세 열이다. $g$ 는 값의 상한을 구하려는 함수, $S$ 는 주어진 조건을 만족하는 입력 $x$ 의 집합, $C$ 는 실수이다.
- 첫 갈래는 더 줄일 수 있는지로, 둘째 갈래는 등호가 성립하는 $x$ 가 $S$ 안에 있는지로 나뉜다. 두 기준 모두 예 또는 아니오이므로 모든 상한은 세 끝 갈래 가운데 하나에 든다.

## 3. Definition and Check

### 3.1 Definition

> **Definition: Sharp Upper Bound**<br>
> $S$ 를 주어진 조건을 만족하는 $x$ 의 집합이라 할 때, 집합 $S$ 의 모든 $x$ 에서 함수 $g(x)$ 가 실수 $C$ 이하이고, 등호가 성립하는 $x^{\ast}$ 가 $S$ 안에 하나 이상 있으면, $C$ 를 $S$ 에서 $g$ 의 Sharp Upper Bound 라 한다.
>
> <a id="eq-1"></a>
>
> ```math
> g(x) \le C \quad \mathrm{for\ all}\ x \in S \hspace{19em} (1)
> ```
>
> <a id="eq-2"></a>
>
> ```math
> g(x^{\ast}) = C \quad \mathrm{for\ some}\ x^{\ast} \in S \hspace{19em} (2)
> ```

함수의 상한에 쓰는 정의이다 [[1](#ref-1)]. 식 (2) 가 성립하면 $C$ 를 더 줄일 수 없다. $C$ 보다 작은 값은 $`g(x^{\ast}) = C`$ 보다 작아, $`x^{\ast}`$ 에서 식 (1) 을 어기기 때문이다.

### 3.2 Check

상한 $C$ 가 sharp 인지는 두 단계로 확인한다.

1. **Bound**: $S$ 의 모든 $x$ 에서 $g(x) \le C$ 임을 부등식으로 보인다.
2. **Equality**: $`g(x^{\ast}) = C`$ 인 $`x^{\ast}`$ 하나를 $S$ 안에서 찾는다.

예는 sample 하나의 z-score 크기의 상한이다. $n$ 은 sample 의 크기 ($n \ge 2$), $x_i$ 는 $i$ 번째 값, $\bar{x}$ 는 평균, $s$ 는 $n - 1$ 로 나눈 표준편차이다. $S$ 는 $s \gt 0$ 인 모든 sample 이다.

<a id="eq-3"></a>

```math
\max_i \frac{\lvert x_i - \bar{x} \rvert}{s} \le \frac{n - 1}{\sqrt{n}} \hspace{19em} (3)
```

1. **Bound**: 식 (3) 의 유도는 [Appendix B](#appendix-b-derivation-of-the-z-score-bound) 에 있다. $n = 10$ 이면 우변은 $9 / \sqrt{10} = 2.846$ 이다.
2. **Equality**: 0 이 아홉 개, 1 이 한 개인 sample 은 $\bar{x} = 0.1$, $s = \sqrt{0.9 / 9} = 0.3162$ 이므로, 1 의 z-score 는 $0.9 / 0.3162 = 2.846$ 이다.

두 단계가 모두 성립하므로 2.846 은 $n = 10$ 에서 Sharp Upper Bound 이다. 따라서 $n = 10$ 인 sample 에서 z-score 의 크기가 3 을 넘는 값을 outlier 로 정하면, 어떤 값도 outlier 가 되지 않는다.

## 4. Kinds of Upper Bounds

### 4.1 Loose Upper Bound

- **Definition**: 식 (1) 은 성립하지만 더 작은 상한이 있는 $C$ 이다.
- **Example**: $n = 10$ 인 z-score 크기의 상한 3. 식 (3) 의 2.846 도 상한이므로 줄일 수 있다.
- **Strength**: 부등식 하나만 보이면 되므로 구하기 쉽다.
- **Weakness**: 실제로 나올 수 있는 최댓값보다 커서, 기준으로 쓰면 필요 이상으로 보수적이다.

### 4.2 Sharp Upper Bound

- **Definition**: 식 (1) 과 식 (2) 가 모두 성립하는 $C$ 이다.
- **Example**: $n = 10$ 인 z-score 크기의 상한 2.846.
- **Strength**: 같은 조건에서 더 줄일 여지가 없으며, 등호가 성립하는 $`x^{\ast}`$ 가 최악의 경우를 알려 준다.
- **Weakness**: 등호가 성립하는 $`x^{\ast}`$ 를 찾아야 한다. 최악의 경우의 값이므로, 개별 $g(x)$ 가 $C$ 에 가깝다는 뜻은 아니다.

### 4.3 Unattained Least Upper Bound

- **Definition**: 더 작은 상한은 없지만 식 (2) 를 만족하는 $x$ 가 $S$ 안에 없는 $C$ 이다.
- **Example**: $x \ge 0$ 에서 $g(x) = x / (1 + x)$ 의 상한 1. $x$ 가 커지면 1 에 가까워지지만 1 이 되지는 않는다.
- **Strength**: Sharp Upper Bound 처럼 같은 조건에서 더 줄일 수 없다.
- **Weakness**: 최악의 경우를 보여 주는 $x$ 가 없다.

### 4.4 Comparison

같은 함수라도 $S$ 와 $C$ 에 따라 갈래가 달라지며, 그 예는 아래 Table 1 이다.

Table 1. Upper bounds of three functions

| Kind        | $g(x)$        | $S$             | $C$ | Eq. (1)             | Eq. (2)             |
| :---------: | :-----------: | :-------------: | :-: | :-----------------: | :-----------------: |
| Sharp       | $x^2$         | $0 \le x \le 2$ | 4   | Yes                 | Yes, $x^{\ast} = 2$ |
| Loose       | $x^2$         | $0 \le x \le 2$ | 5   | Yes                 | No                  |
| Loose       | $x^2$         | $0 \le x \le 1$ | 4   | Yes                 | No                  |
| Sharp       | $x^2$         | $0 \le x \le 1$ | 1   | Yes                 | Yes, $x^{\ast} = 1$ |
| Unattained  | $x / (1 + x)$ | $x \ge 0$       | 1   | Yes                 | No                  |
| Not a bound | $x^2$         | $0 \le x \le 2$ | 3   | No, $2^2 = 4 \gt 3$ | -                   |

- 4 는 $0 \le x \le 2$ 에서 sharp 이지만 $0 \le x \le 1$ 에서는 loose 이다. 그러므로 sharp 라고 할 때는 조건 $S$ 를 함께 적는다.
- Sharp Upper Bound 는 언제나 least upper bound 이지만, Unattained 행처럼 least upper bound 가 언제나 sharp 인 것은 아니다.

## References

<a id="ref-1"></a>
[1] Wikipedia. [Upper and lower bounds](https://en.wikipedia.org/wiki/Upper_and_lower_bounds).

---

## Appendix A. Terminology

- **least upper bound**: 상한 가운데 가장 작은 값. Supremum 이라고도 한다.
- **loose upper bound**: 더 작은 상한이 있는 상한.
- **maximum**: 집합 $S$ 에서 함수가 실제로 갖는 가장 큰 값. Sharp Upper Bound 가 있으면 그 값과 같다.
- **outlier**: 이 문서에서는 z-score 의 크기가 정한 기준을 넘는 값.
- **Sharp Upper Bound**: 식 (1) 과 식 (2) 를 모두 만족하는 상한.
- **upper bound**: 집합 $S$ 의 모든 $x$ 에서 $g(x)$ 이상인 실수.
- **z-score**: 값에서 평균을 뺀 차이를 표준편차로 나눈 값.

## Appendix B. Derivation of the Z-Score Bound

값 하나의 편차를 $d = x_i - \bar{x}$ 로 둔다. 편차의 합은 0 이므로 나머지 $n - 1$ 개 편차의 합은 $-d$ 이다. 합이 $-d$ 인 $n - 1$ 개 값의 제곱합은 Cauchy–Schwarz 부등식에 의해 $d^2 / (n - 1)$ 이상이다. 모든 편차의 제곱합은 $(n - 1)\, s^2$ 이므로 아래이다.

<a id="eq-4"></a>

```math
(n - 1)\, s^2 \ge d^2 + \frac{d^2}{n - 1} = \frac{n}{n - 1}\, d^2 \hspace{19em} (4)
```

식 (4) 를 $\lvert d \rvert / s$ 에 대해 풀면 $\lvert d \rvert / s \le (n - 1) / \sqrt{n}$ 이고, 모든 $i$ 에서 성립하므로 식 (3) 이다. 등호는 나머지 $n - 1$ 개 값이 모두 같을 때 성립한다.
