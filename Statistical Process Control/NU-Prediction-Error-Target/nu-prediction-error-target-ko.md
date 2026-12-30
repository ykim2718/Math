# NU Prediction Error Target
Version 3 | Created: 2026-12-30 | Updated: 2026-12-30 13:58 UTC<br>
총 463 줄 | 읽기 약 20 분 | 이해 약 1.5 시간 (이공계 학부 4학년 기준)

- [1. Purpose](#1-purpose)
- [2. Summary](#2-summary)
- [3. Notation](#3-notation)
- [4. Assumptions](#4-assumptions)
- [5. Taxonomy and its Hierarchy](#5-taxonomy-and-its-hierarchy)
    - [5.1 Comparison](#51-comparison)
- [6. Principle](#6-principle)
    - [6.1 Tolerance](#61-tolerance)
    - [6.2 Tolerance Factor](#62-tolerance-factor)
    - [6.3 SEP Target](#63-sep-target)
    - [6.4 Acceptance with Bias](#64-acceptance-with-bias)
    - [6.5 Minimum Resolvable Improvement](#65-minimum-resolvable-improvement)
- [7. Target Values](#7-target-values)
    - [7.1 Tolerance by Improvement](#71-tolerance-by-improvement)
    - [7.2 SEP Target by Sample Count](#72-sep-target-by-sample-count)
- [8. Worked Example](#8-worked-example)
    - [8.1 Tolerance](#81-tolerance)
    - [8.2 SEP Target](#82-sep-target)
    - [8.3 Minimum Resolvable Improvement](#83-minimum-resolvable-improvement)
- [9. Application](#9-application)
    - [9.1 Acceptance Statement](#91-acceptance-statement)
    - [9.2 Limits](#92-limits)
- [References](#references)
- [Appendix A. Terminology](#appendix-a-terminology)
    - [A.1 Glossary](#a1-glossary)
    - [A.2 Abbreviations](#a2-abbreviations)
    - [A.3 Symbol Pronunciation](#a3-symbol-pronunciation)
- [Appendix B. Derivation](#appendix-b-derivation)
    - [B.1 Tolerance and Improvement](#b1-tolerance-and-improvement)
    - [B.2 Tolerance for a Constant Error](#b2-tolerance-for-a-constant-error)
    - [B.3 Relative Error of the Measured NU](#b3-relative-error-of-the-measured-nu)

## 1. Purpose

**Problem Statement**:

- NU 예측 model 의 예측 오차가 얼마 이하이면 되는지를 정하는 통계적 근거가 없다.

**Goal**:

1. 실측 NU 와 구분하려는 개선 효과로 예측 오차의 허용 범위를 정한다.
2. 허용 범위와 sample 수로 SEP 의 목표를 정한다.
3. 현재 model 의 SEP 로 구분할 수 있는 최소 개선 효과를 구한다.

**Non-Goal**:

- NU 예측 model 의 개발 방법.
- 두 예측 model 의 비교.
- 특정 공정의 NU 목표.

## 2. Summary

1. 예측 오차의 허용 범위는 실측 NU 와 구분하려는 개선 효과만으로 정해지며, sample 수와 무관하다 ([식 (2)](#eq-2)).
    - 개선 효과 0.5 를 구분하려면 허용 범위는 실측 NU 의 0.3333 배이다 ([Table 3](#table-3)).
2. SEP 의 목표는 허용 범위를 sample 수에 따른 공차계수로 나눈 값이며, sample 이 적을수록 작다 ([식 (4)](#eq-4), [Table 4](#table-4)).
3. 구분할 수 있는 최소 개선 효과는 SEP 와 공차계수를 곱해 실측 NU 로 나눈 값으로 정해진다 ([식 (7)](#eq-7)).

## 3. Notation

Table 1. Symbols

| Symbol               | Meaning                                                                                  | Unit |
| :------------------: | :--------------------------------------------------------------------------------------: | :--: |
| $NU$                 | 실측 NU, $NU \gt 0$                                                                      | %    |
| $n$                  | 독립 검증 sample 수, $n \ge 2$                                                           | -    |
| $j$                  | sample index, $1 \le j \le n$                                                            | -    |
| $e_j$                | sample $j$ 의 예측 오차, 예측 NU 에서 실측 NU 를 뺀 값                                   | %p   |
| $\bar{e}$            | $e_j$ 의 평균                                                                            | %p   |
| $s$                  | SEP, 자유도 $n - 1$ 로 구한 $e_j$ 의 표준편차, $s \ge 0$                                 | %p   |
| $i$                  | 구분하려는 개선 효과, 개선으로 NU 가 줄어든 비율, $0 \lt i \lt 1$                        | -    |
| $D$                  | 예측 오차의 허용 범위, $0 \lt D \lt NU$                                                  | %p   |
| $r$                  | 실측 NU 에 대한 허용 범위의 비율 $D / NU$, $0 \lt r \lt 1$                               | -    |
| $k(n)$               | 공차계수 (tolerance factor), $k(n) \gt 1.96$                                             | -    |
| $\chi^2_{0.05, n-1}$ | 자유도 $n - 1$ 인 chi-squared distribution 의 0.05 분위수, $\chi^2_{0.05, n-1} \gt 0$    | -    |
| $`i_{\mathrm{min}}`$ | 구분할 수 있는 최소 개선 효과, $`i_{\mathrm{min}} \ge 0`$                                | -    |
| $s_y$                | 검증 sample 사이의 실측 NU 표준편차, $s_y \ge 0$                                         | %p   |

- 단위가 `-` 인 기호와 그 밖의 비율은 % 없이 소수로 적는다. 커버리지와 신뢰도만 % 로 적는다.
- 값은 유효숫자 4 자리로 적고, 계산에는 반올림 전의 값을 쓴다. 그러므로 적힌 값으로 다시 계산하면 마지막 자리가 다를 수 있다.
- 특수 기호를 읽는 법은 [Appendix A.3](#a3-symbol-pronunciation) 에 있다.

## 4. Assumptions

- **독립 검증 sample**: sample 은 model 학습에 쓰지 않았고 서로 독립이다. Sample 마다 실측 NU 와 예측 NU 가 하나씩 있다. 같은 lot 에 몰린 sample 은 유효 sample 수가 $n$ 보다 작다.
- **정규분포**: 예측 오차는 정규분포를 따른다.
- **비례 오차**: 예측 오차의 크기는 실측 NU 에 비례한다.
- **커버리지와 신뢰도**: 모집단의 예측 오차 가운데 95 % 이상이 허용 범위 안에 든다는 것을 95 % 신뢰도로 보증한다.
- **개선 효과의 기준값**: 0.5 를 쓴다. 이 값은 통계 결과가 아니라 공학적 선택이다.
- **sample 수의 예시**: 44 를 쓴다.

## 5. Taxonomy and its Hierarchy

예측 오차의 목표는 무엇을 제한하는가에 따라 허용 범위와 SEP 목표의 둘로 나뉜다. 예측 오차는 하나씩 보거나 전체의 분포로 보므로, 제한하는 대상도 둘이다. 허용 범위는 예측 오차 하나의 크기를 제한하고, SEP 목표는 예측 오차 전체의 퍼짐을 제한한다. 두 목표의 축과 값은 아래 [Fig 1](#fig-1) 이다.

<a id="fig-1"></a>

<img src="nu-prediction-error-target-ko_fig/fig1.svg" width="606" style="max-width: 100%;" alt="Fig 1">

Fig 1. Taxonomy of the prediction error targets

- 첫째 축의 두 값은 둘째 축의 두 값과 차례로 짝을 이룬다. 허용 범위는 공학적 요구로, SEP 목표는 통계 계산으로 정한다.

허용 범위를 먼저 정하고 SEP 목표를 그다음에 정하는 차례는 아래 [Fig 2](#fig-2) 이다.

<a id="fig-2"></a>

<img src="nu-prediction-error-target-ko_fig/fig2.svg" width="606" style="max-width: 100%;" alt="Fig 2">

Fig 2. Hierarchy of the prediction error targets

- 왼쪽 흐름에서 허용 범위를, 오른쪽 흐름에서 공차계수를 정하고, 두 값으로 SEP 목표를 정한다. SEP 목표는 편향이 없다고 가정하며, 편향이 있으면 마지막 단계로 판정한다.

### 5.1 Comparison

두 목표를 견주면 아래 Table 2 이다.

Table 2. Tolerance and SEP target

| Aspect              | Tolerance D                         | SEP target                       |
| :-----------------: | :---------------------------------: | :------------------------------: |
| Meaning             | 예측 오차 하나가 넘지 말아야 할 한계 | 예측 오차가 퍼져 있는 정도의 한계 |
| Applies to          | 개별 sample                         | 검증 sample 전체의 예측 오차     |
| Set by              | 실측 NU 와 개선 효과                | 허용 범위와 sample 수            |
| Larger sample count | 변하지 않음                         | 목표가 커짐                      |
| Judged by           | 범위 안에 든 sample 수              | 예측 오차의 표준편차             |

## 6. Principle

공차계수는 문헌의 식이고, 아래 세 가지는 이 문서의 자체 제안이다.

- **허용 범위**: 개선 전과 개선 후의 예측 구간이 만나는 점을 한계로 둔 기준.
- **편향이 있을 때의 판정**: 공차구간의 두 끝을 허용 범위와 견주는 기준.
- **최소 개선 효과**: 허용 범위의 식을 개선 효과에 대해 푼 값.

### 6.1 Tolerance

#### What

개선 전의 NU 와 개선 후의 NU 를 예측값으로 구분할 수 있게 하는 예측 오차 하나의 한계이다. 예측 오차의 크기가 실측 NU 에 비례한다고 가정한다.

#### How

실측 NU 에 대한 허용 범위의 비율을 개선 효과로 구한다. 유도는 [Appendix B.1](#b1-tolerance-and-improvement) 에 있다.

<a id="eq-1"></a>

```math
r = \frac{i}{2 - i} \hspace{19em} (1)
```

이 비율에 실측 NU 를 곱하면 허용 범위이다.

<a id="eq-2"></a>

```math
D = NU \, r \hspace{19em} (2)
```

#### Interpretation

예측 오차가 모두 $\pm D$ 안에 있으면 개선 전과 개선 후의 예측 구간이 겹치지 않는다. $D$ 는 $n$ 이 바뀌어도 변하지 않는다.

### 6.2 Tolerance Factor

#### What

표본의 표준편차에 곱해, 모집단의 95 % 이상을 담는 구간의 반폭을 95 % 신뢰도로 구하는 배율이다. 예측 오차가 정규분포를 따르고 sample 이 서로 독립이라고 가정한다.

#### How

정규분포의 양측 공차구간에 대한 Howe 의 근사식 [[1](#ref-1)] 을 쓰며, 식의 형태는 NIST handbook [[2](#ref-2)] 을 따른다.

<a id="eq-3"></a>

```math
k(n) = 1.96 \sqrt{1 + \frac{1}{n}} \sqrt{\frac{n - 1}{\chi^2_{0.05,\, n-1}}} \hspace{19em} (3)
```

- 1.96 은 표준정규분포의 0.975 분위수이며, 커버리지 95 % 에서 나온다.
- 둘째 인자는 평균을 $n$ 개의 sample 로 추정해서 생기는 오차를, 셋째 인자는 표준편차를 추정해서 생기는 오차를 보정한다.

#### Interpretation

$n = 44$ 이면 $k(n) = 2.415$ 이고, $n$ 이 커질수록 1.96 에 가까워진다. 예측 오차가 정규분포를 따르지 않으면 95 % 커버리지와 95 % 신뢰도를 보증하지 않는다.

### 6.3 SEP Target

#### What

예측 오차가 퍼진 정도의 한계이다. 예측 오차의 평균이 0 이라고 가정한다.

#### How

편향이 없으면 공차구간은 0 을 중심으로 $\pm k(n) s$ 이다. 이 구간이 $\pm D$ 안에 들려면 $k(n) s \le D$ 여야 하므로, SEP 의 목표는 아래이다.

<a id="eq-4"></a>

```math
s \le \frac{D}{k(n)} \hspace{19em} (4)
```

#### Interpretation

목표를 만족하면 모집단의 예측 오차 가운데 95 % 이상이 $\pm D$ 안에 든다는 것을 95 % 신뢰도로 보증한다. SEP 는 예측 오차 하나하나가 퍼진 정도이므로, 평균의 표준오차 $s / \sqrt{n}$ 와 다르다.

### 6.4 Acceptance with Bias

#### What

예측 오차의 평균 $\bar{e}$ 가 0 이 아닐 때, 편향과 퍼짐을 함께 판정하는 기준이다.

#### How

공차구간은 $\bar{e} \pm k(n) s$ 이다. 이 구간의 두 끝이 모두 $\pm D$ 안에 드는 조건은 아래이다.

<a id="eq-5"></a>

```math
\left| \bar{e} \right| + k(n)\, s \le D \hspace{19em} (5)
```

#### Interpretation

편향이 클수록 허용되는 SEP 가 작다. $\bar{e} = 0$ 이면 식 (5) 는 식 (4) 와 같은 조건이다.

### 6.5 Minimum Resolvable Improvement

#### What

현재 model 의 SEP 로 구분할 수 있는 가장 작은 개선 효과이다. 이미 검증한 model 에 쓴다.

#### How

식 (4) 의 등호가 성립할 때 실측 NU 에 대한 허용 범위의 비율을 구한다. 편향이 있으면 식 (5) 에 따라 분자를 $|\bar{e}| + k(n) s$ 로 바꾼다.

<a id="eq-6"></a>

```math
r = \frac{k(n)\, s}{NU} \hspace{19em} (6)
```

이 비율을 식 (1) 을 $i$ 에 대해 푼 식에 넣는다. 유도는 [Appendix B.1](#b1-tolerance-and-improvement) 에 있다.

<a id="eq-7"></a>

```math
i_{\mathrm{min}} = \frac{2r}{1 + r} \hspace{19em} (7)
```

#### Interpretation

개선 효과가 $`i_{\mathrm{min}}`$ 이상이면 구분할 수 있다. $r \ge 1$ 이면 $`i_{\mathrm{min}} \ge 1`$ 이므로 어떤 개선도 구분할 수 없다.

## 7. Target Values

실측 NU 1 % 에서 5 % 까지의 목표를 계산한다. 문헌에서 조사한 두께 NU 의 요구사항과 장비 사양 [[3](#ref-3)] 에서 가장 자주 나오는 값인 1 % 가 이 범위에 든다.

### 7.1 Tolerance by Improvement

허용 범위는 실측 NU 에 비례하고, 개선 효과가 클수록 더 가파르게 넓어진다. 식 (2) 를 개선 효과에 대해 그리면 아래 Fig 3 이다.

<a id="fig-3"></a>

<img src="nu-prediction-error-target-ko_fig/tolerance.svg" width="700" style="max-width: 100%;" alt="Fig 3">

Fig 3. Tolerance $D$ over the improvement $i$ for each true NU

- 세로 점선은 개선 효과의 기준값 0.5 이다.

Fig 3 의 값은 아래 Table 3 이다.

<a id="table-3"></a>

Table 3. Tolerance $D$ (± %p) by improvement and true NU

| $i$ | $r$ | NU 1 % | NU 2 % | NU 3 % | NU 4 % | NU 5 % |
| :-: | :-: | :----: | :----: | :----: | :----: | :----: |
| 0.1     | 0.05263    | 0.05263    | 0.1053     | 0.1579 | 0.2105    | 0.2632    |
| 0.2     | 0.1111     | 0.1111     | 0.2222     | 0.3333 | 0.4444    | 0.5556    |
| 0.3     | 0.1765     | 0.1765     | 0.3529     | 0.5294 | 0.7059    | 0.8824    |
| 0.4     | 0.25       | 0.25       | 0.5        | 0.75   | 1         | 1.25      |
| **0.5** | **0.3333** | **0.3333** | **0.6667** | **1**  | **1.333** | **1.667** |
| 0.6     | 0.4286     | 0.4286     | 0.8571     | 1.286  | 1.714     | 2.143     |
| 0.7     | 0.5385     | 0.5385     | 1.077      | 1.615  | 2.154     | 2.692     |
| 0.8     | 0.6667     | 0.6667     | 1.333      | 2      | 2.667     | 3.333     |
| 0.9     | 0.8182     | 0.8182     | 1.636      | 2.455  | 3.273     | 4.091     |

굵은 행이 개선 효과의 기준값이다.

### 7.2 SEP Target by Sample Count

Sample 이 적을수록 SEP 목표가 작다. 개선 효과를 0.5 로 고정하고 식 (4) 를 sample 수에 대해 그리면 아래 Fig 4 이다.

<a id="fig-4"></a>

<img src="nu-prediction-error-target-ko_fig/sep-target.svg" width="700" style="max-width: 100%;" alt="Fig 4">

Fig 4. SEP target over the sample count $n$ for each true NU ($i$ = 0.5)

- 세로 점선은 sample 수의 예시 44 이다.
- 실측 NU 3 % 의 목표는 $n = 10$ 에서 0.2957 %p, $n = 50$ 에서 0.4204 %p, $n = 200$ 에서 0.4667 %p 이다. Sample 을 10 개에서 50 개로 늘리면 0.1247 %p 커지지만, 50 개에서 200 개로 늘리면 0.04635 %p 만 커진다.

Fig 4 의 값은 아래 Table 4 이다.

<a id="table-4"></a>

Table 4. Tolerance factor, required count and SEP target (%p or less) by sample count ($i$ = 0.5)

| $n$ | $k(n)$ | Required count | NU 1 % | NU 2 % | NU 3 % | NU 4 % | NU 5 % |
| :-: | :----: | :------------: | :----: | :----: | :----: | :----: | :----: |
| 10     | 3.382     | 10     | 0.09856   | 0.1971    | 0.2957     | 0.3943     | 0.4928     |
| 20     | 2.752     | 19     | 0.1211    | 0.2422    | 0.3633     | 0.4844     | 0.6056     |
| 30     | 2.55      | 29     | 0.1307    | 0.2615    | 0.3922     | 0.523      | 0.6537     |
| 40     | 2.445     | 38     | 0.1364    | 0.2727    | 0.4091     | 0.5454     | 0.6818     |
| **44** | **2.415** | **42** | **0.138** | **0.276** | **0.4141** | **0.5521** | **0.6901** |
| 50     | 2.379     | 48     | 0.1401    | 0.2803    | 0.4204     | 0.5605     | 0.7006     |
| 60     | 2.333     | 57     | 0.1429    | 0.2858    | 0.4287     | 0.5715     | 0.7144     |
| 80     | 2.272     | 76     | 0.1467    | 0.2934    | 0.4401     | 0.5868     | 0.7335     |
| 100    | 2.233     | 95     | 0.1493    | 0.2986    | 0.4479     | 0.5972     | 0.7464     |
| 150    | 2.175     | 143    | 0.1532    | 0.3065    | 0.4597     | 0.613      | 0.7662     |
| 200    | 2.143     | 190    | 0.1556    | 0.3112    | 0.4667     | 0.6223     | 0.7779     |

- Required count 는 예측 오차가 $\pm D$ 안에 들어야 하는 sample 수이며, $0.95 n$ 을 올림한 값이다.
- 굵은 행이 sample 수의 예시이다.

두 그림과 두 표는 [src/nu_prediction_error_target.py](src/nu_prediction_error_target.py) 로 계산한다. `python3 src/nu_prediction_error_target.py --output-folder nu-prediction-error-target-ko_fig` 로 실행하며, matplotlib, numpy, pandas, scipy, seaborn 이 필요하다.

## 8. Worked Example

이 계산 예의 목적은 [꼭지 1](#1-purpose) 의 세 Goal 을 실측 NU 4 %, 개선 효과 0.5, sample 44 개로 계산하는 것이다.

1. 예측 오차의 허용 범위를 구한다 ([8.1](#81-tolerance)).
2. SEP 의 목표를 구한다 ([8.2](#82-sep-target)).
3. SEP 0.5 %p 인 model 이 구분할 수 있는 최소 개선 효과를 구한다 ([8.3](#83-minimum-resolvable-improvement)).

### 8.1 Tolerance

허용 범위는 ±1.333 %p 이다. 식 (1) 에서 $r = 0.5 / (2 - 0.5) = 0.3333$ 이고, 식 (2) 에서 $D = 4 \times 0.3333 = 1.333$ %p 이다.

- 실측 NU 가 4 % 인 sample 의 예측 NU 는 2.667 % 에서 5.333 % 사이에 들어야 한다.
- 개선 후의 NU 는 $4 \times (1 - 0.5) = 2$ % 이고, 그 예측 구간의 상한은 $2 \times 1.333 = 2.667$ % 이다. 개선 전 예측 구간의 하한과 같으므로 두 구간은 겹치지 않는다.

### 8.2 SEP Target

SEP 의 목표는 0.5521 %p 이하이다. 식 (3) 에서 $k(44) = 2.415$ 이고, 식 (4) 에서 $1.333 / 2.415 = 0.5521$ %p 이다.

- 예측 오차가 ±1.333 %p 안에 들어야 하는 sample 은 $0.95 \times 44 = 41.8$ 을 올림한 42 개 이상이다.

같은 방법으로 구한 실측 NU 별 목표는 아래 Table 5 이다.

Table 5. Targets by true NU ($i$ = 0.5, $n$ = 44)

| NU (%) | Improved NU (%) | $D$ (± %p) | Lower limit (%) | Upper limit (%) | SEP target (%p) |
| :----: | :-------------: | :--------: | :-------------: | :-------------: | :-------------: |
| 1 | 0.5 | 0.3333 | 0.6667 | 1.333 | 0.138  |
| 2 | 1   | 0.6667 | 1.333  | 2.667 | 0.276  |
| 3 | 1.5 | 1      | 2      | 4     | 0.4141 |
| 4 | 2   | 1.333  | 2.667  | 5.333 | 0.5521 |
| 5 | 2.5 | 1.667  | 3.333  | 6.667 | 0.6901 |

### 8.3 Minimum Resolvable Improvement

SEP 가 0.5 %p 이고 편향이 없는 model 은 0.4638 이상의 개선 효과를 구분한다. 식 (6) 에서 $r = 2.415 \times 0.5 / 4 = 0.3019$ 이고, 식 (7) 에서 $`i_{\mathrm{min}} = 2 \times 0.3019 / 1.302 = 0.4638`$ 이다. SEP 0.5 %p 는 계산을 보이려고 가정한 값이다.

## 9. Application

### 9.1 Acceptance Statement

예측 오차의 합격 기준은 아래 세 조건이다.

1. 독립 검증 sample $n$ 개 가운데 95 % 이상의 예측 오차가 $\pm D$ 안에 든다.
2. SEP 가 허용 범위를 $k(n)$ 으로 나눈 값 이하이다.
3. 편향이 있으면 식 (5) 를 만족한다.

조건 1 은 검증 sample 안의 비율만 확인한다. 모집단의 95 % 에 대한 95 % 신뢰도는 조건 2 와 조건 3 의 $k(n)$ 에서 나온다.

실측 NU 4 %, 개선 효과 0.5, sample 44 개에 적용하면, 예측 오차가 ±1.333 %p 안에 드는 sample 이 42 개 이상이고 SEP 가 0.5521 %p 이하여야 한다.

### 9.2 Limits

- **작은 개선**: 기준값보다 작은 개선은 구분을 보증하지 않는다. NU 가 3 % 에서 2 % 로 줄어든 개선 효과 0.3333 을 확인하려면 $i$ 를 0.3333 으로 낮추어야 하며, 이때 $r$ 은 0.2 이다.
- **실측 오차**: NU 의 실측값에도 오차가 있어 SEP 를 그보다 작게 할 수 없다. 측정점 49 개가 서로 독립이고 정규분포를 따르면, 실측 NU 의 상대오차는 약 0.1021 이다 ([Appendix B.3](#b3-relative-error-of-the-measured-nu)).
    - SEP 가 실측 NU 의 0.1021 배이고 sample 이 44 개이면, 식 (7) 의 $`i_{\mathrm{min}}`$ 은 0.3955 이다. 이 조건에서는 개선 효과 0.3333 을 구분할 수 없으므로, 측정점을 늘려야 한다.
- **비례하지 않는 오차**: 예측 오차의 크기가 NU 와 무관하게 일정하면, 식 (2) 대신 $D = NU i / 2$ 를 쓴다 ([Appendix B.2](#b2-tolerance-for-a-constant-error)).
- **NU 수준이 섞인 sample**: 예측 오차를 실측 NU 로 나눈 상대오차로 판정한다. 개선 효과 0.5 이면 상대오차의 허용 범위는 ±0.3333 이고, 표준편차 목표는 sample 44 개에서 0.138 이다.
- **sample 사이의 산포**: 모든 sample 을 실측 NU 의 평균으로 예측해도 SEP 는 $s_y$ 이다. SEP 목표가 $s_y$ 의 절반 이하인지 확인한다. 절반은 이 문서의 자체 기준이며, 편향이 없을 때 예측이 실측 NU 분산의 0.75 이상을 설명한다는 뜻이다.
- **NU 정의**: NU 가 표준편차를 평균으로 나눈 값인지, 최대값과 최소값의 차이를 평균의 2 배로 나눈 값인지 확인한다. 실측과 예측에서 edge exclusion 과 측정점 수도 같아야 한다.

## References

<a id="ref-1"></a>
[1] Howe, W. G. (1969). [Two-Sided Tolerance Limits for Normal Populations—Some Improvements](https://doi.org/10.1080/01621459.1969.10500999). *Journal of the American Statistical Association*, 64(326), 610–620.<br>
<a id="ref-2"></a>
[2] NIST/SEMATECH. [7.2.6.3. Tolerance intervals for a normal distribution](https://www.itl.nist.gov/div898/handbook/prc/section2/prc263.htm). *e-Handbook of Statistical Methods*.<br>
<a id="ref-3"></a>
[3] yRocket. [NU Prediction Model Improvement](https://github.com/ykim2718/Math/blob/main/Statistical%20Process%20Control/NU-Prediction-Model-Improvement/nu-prediction-model-improvement-ko.md#appendix-d-nu-benchmarks). GitHub.

---

## Appendix A. Terminology

### A.1 Glossary

- **%p**: 두 백분율 (%) 의 값을 그대로 뺀 차이.
- **chi-squared distribution**: 서로 독립인 표준정규분포 값을 제곱해 더한 값이 따르는 분포. 더한 값의 개수가 자유도이다.
- **NU**: 한 wafer 의 두께 표준편차를 평균 두께로 나눈 값에 100 을 곱한 백분율.
- **공차구간 (tolerance interval)**: 모집단에서 정한 비율 이상을 정한 신뢰도로 담는 구간.
- **신뢰도 (confidence level)**: 같은 방법으로 sample 을 되풀이해 뽑아 구간을 구할 때, 구간이 정한 비율 이상을 담는 경우의 비율.
- **커버리지 (coverage)**: 모집단의 값 가운데 구간 안에 드는 비율.
- **편향 (bias)**: 예측 오차의 평균.

### A.2 Abbreviations

- **NU**: Non-Uniformity
- **SEP**: standard error of prediction (예측 표준오차)

### A.3 Symbol Pronunciation

- $\bar{e}$: 영어로 "e bar", 한국어로 "이 바" 라 읽는다.
- $\chi^2$: 영어로 "chi squared", 한국어로 "카이 제곱" 이라 읽는다.
- $\pm$: 영어로 "plus or minus", 한국어로 "플러스 마이너스" 라 읽는다.

## Appendix B. Derivation

### B.1 Tolerance and Improvement

개선 전의 NU 를 $NU$ 라 하면 개선 후의 NU 는 $NU (1 - i)$ 이다. 예측 오차의 크기가 실측 NU 에 비례하므로, 개선 전 예측 구간의 하한은 $NU (1 - r)$, 개선 후 예측 구간의 상한은 $NU (1 - i)(1 + r)$ 이다. 두 값이 만나는 점이 한계이다.

<a id="eq-b1"></a>

```math
NU (1 - r) = NU (1 - i)(1 + r) \hspace{19em} (B1)
```

양변을 $NU$ 로 나누고 전개하면 $1 - r = 1 + r - i - i r$ 이고, 정리하면 아래이다.

<a id="eq-b2"></a>

```math
2r = i (1 + r) \hspace{19em} (B2)
```

식 (B2) 를 $r$ 로 묶으면 $r (2 - i) = i$ 이고, 양변을 $2 - i$ 로 나누면 식 (1) 이다. 식 (B2) 의 양변을 $1 + r$ 로 나누면 식 (7) 이다.

### B.2 Tolerance for a Constant Error

예측 오차의 크기가 NU 와 무관하게 일정하면, 개선 전과 개선 후의 허용 범위가 모두 $D$ 이다. 개선 전 예측 구간의 하한과 개선 후 예측 구간의 상한이 만나는 조건은 아래이다.

<a id="eq-b3"></a>

```math
NU - D = NU (1 - i) + D \hspace{19em} (B3)
```

식 (B3) 을 $D$ 에 대해 풀면 $D = NU i / 2$ 이다.

### B.3 Relative Error of the Measured NU

서로 독립이고 정규분포를 따르는 측정점 $m$ 개로 구한 표준편차의 상대오차는 근사적으로 $1 / \sqrt{2 (m - 1)}$ 이다. NU 의 분모인 평균 두께의 상대오차는 이보다 훨씬 작아 무시하면, 실측 NU 의 상대오차도 이 값이다. $m = 49$ 이면 $1 / \sqrt{96} = 0.1021$ 이다.
