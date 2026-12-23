# NU Prediction Model Improvement
Version 220 | Created: 2026-12-17 | Updated: 2026-12-23 18:31 UTC<br>
총 1334 줄 | 읽기 약 80 분 | 이해 약 4.5 시간 (이공계 학부 4학년 기준)<br>
Slides: [NU Prediction Model Improvement](https://ykim2718.github.io/Math/Statistical%20Process%20Control/NU-Prediction-Model-Improvement/nu-prediction-model-improvement-slides-ko.html)

- [1. Purpose](#1-purpose)
- [2. Summary](#2-summary)
- [3. Notation](#3-notation)
- [4. Assumptions](#4-assumptions)
- [5. Taxonomy and its Hierarchy](#5-taxonomy-and-its-hierarchy)
    - [5.1 Comparison](#51-comparison)
- [6. Principle](#6-principle)
    - [6.1 Thickness Decomposition](#61-thickness-decomposition)
    - [6.2 Wafer-Level NU Prediction Error](#62-wafer-level-nu-prediction-error)
    - [6.3 NU APE Quantile and Model Improvement](#63-nu-ape-quantile-and-model-improvement)
    - [6.4 Improvement Factor Decomposition](#64-improvement-factor-decomposition)
    - [6.5 NU Upper Bound](#65-nu-upper-bound)
    - [6.6 Guaranteed Minimum Improvement](#66-guaranteed-minimum-improvement)
- [7. Worked Example](#7-worked-example)
- [8. Application](#8-application)
- [References](#references)
- [Appendix A. Terminology](#appendix-a-terminology)
    - [A.1 Glossary](#a1-glossary)
    - [A.2 Abbreviations](#a2-abbreviations)
    - [A.3 Symbol Pronunciation](#a3-symbol-pronunciation)
- [Appendix B. Derivation](#appendix-b-derivation)
    - [B.1 NU Prediction Error in the Relative Errors](#b1-nu-prediction-error-in-the-relative-errors)
    - [B.2 Combined Effect and Model Improvement](#b2-combined-effect-and-model-improvement)
    - [B.3 Error Bound](#b3-error-bound)
    - [B.4 Sharp Upper Bound](#b4-sharp-upper-bound)
- [Appendix C. Shapley Contributions of the Improvement Factors](#appendix-c-shapley-contributions-of-the-improvement-factors)
- [Appendix D. Representative NU of Multiple Wafers](#appendix-d-representative-nu-of-multiple-wafers)
    - [D.1 Definition](#d1-definition)
    - [D.2 Relationship with the NU Arithmetic Mean](#d2-relationship-with-the-nu-arithmetic-mean)
    - [D.3 Application to Model Evaluation](#d3-application-to-model-evaluation)
- [Appendix E. Within-Wafer Improvement: NU APE Quantile and Guaranteed Minimum Improvement](#appendix-e-within-wafer-improvement-nu-ape-quantile-and-guaranteed-minimum-improvement)
    - [E.1 Notation and Assumptions](#e1-notation-and-assumptions)
    - [E.2 Standard Deviation Prediction Error Reduction](#e2-standard-deviation-prediction-error-reduction)
    - [E.3 Wafer-Level NU APE and Its Quantile](#e3-wafer-level-nu-ape-and-its-quantile)
    - [E.4 Common Error Ratio](#e4-common-error-ratio)
    - [E.5 Wafer-Dependent Error Ratio](#e5-wafer-dependent-error-ratio)
    - [E.6 Numerical Check of the Guaranteed Minimum Improvement](#e6-numerical-check-of-the-guaranteed-minimum-improvement)
- [Appendix F. Theoretical Limitations](#appendix-f-theoretical-limitations)
    - [F.1 Improvement Factor Decomposition](#f1-improvement-factor-decomposition)

## 1. Purpose

**Problem Statement**:

- Wafer 위치별 증착두께를 예측하는 model 을 NU 관점에서 정량적으로 비교하고 개선하는 체계적 방법이 필요하다.

**Goal**:

1. Baseline Model 대비 Proposed Model 의 NU 예측 개선을, 같은 wafer 끼리 짝지은 NU APE $q$ 분위수 하나로 판정한다.
2. 그 개선을 Between-Wafer 요인의 효과, Within-Wafer 요인의 효과, 두 요인의 상호작용 효과로 나누어, 요인별 개선 효과를 견준다.
3. 평균 두께 RPE 의 상한과, 표준편차 또는 분산 RPE 의 상한으로부터 NU APE $q$ 분위수의 상한인 NU Upper Bound 와, Proposed Model 이 보장하는 최소 개선량인 Guaranteed Minimum Improvement 를 구한다.
    - NU Upper Bound 로 NU APE $q$ 분위수를 목표 최대값 이내로 보장하는 RPE 의 허용 범위를 정한다.
    - Guaranteed Minimum Improvement 가 양수이면, 정한 RPE 상한을 만족하는 Proposed Model 의 개선이 보장된다고 판정한다.

**Non-Goal**:

- 실제 증착 공정의 NU 개선과 공정 제어 (APC).
- NU 예측 성능과 무관한 일반 model 성능 지표 개발.
- 특정 AI/ML model 이나 algorithm 의 선정과 구현.
- NU 예측 성능과 직접 관련이 없는 위치별 증착두께 예측오차 분석.

## 2. Summary

1. Model 의 NU 예측 개선은 NU APE $q$ 분위수의 변화량과 감소율로 판정한다 ([6.3](#63-nu-ape-quantile-and-model-improvement)).
    - 같은 wafer 끼리 짝짓지 않고 요약한 두 지표는 wafer 사이의 과대예측 (Over-Prediction) 과 과소예측 (Under-Prediction) 이 상쇄될 수 있으므로 개선 판정에 쓰지 않는다 ([5.1](#51-comparison)).
2. NU APE 는 평균 두께 RPE 와 표준편차 RPE 의 결합 함수이며, 상호작용 효과를 잔여항으로 정의하므로 개선은 Between-Wafer 효과, Within-Wafer 효과, 상호작용 효과의 합으로 빠짐없이 나뉜다 ([6.4](#64-improvement-factor-decomposition), [Appendix B.1](#b1-nu-prediction-error-in-the-relative-errors)).
    - 두 RPE 가 같은 wafer 에서는 NU APE 가 0 이 되어, 두 오차가 서로 상쇄된다 ([6.4](#64-improvement-factor-decomposition), [식 (22)](#eq-22)).
    - Within-Wafer 요인만 개선할 때, 표준편차 RPE 를 더 줄여도 NU APE $q$ 분위수가 늘 줄지는 않는다 ([Appendix E.4](#e4-common-error-ratio), [E.5](#e5-wafer-dependent-error-ratio)).
3. 평균 두께와 표준편차 RPE 의 크기가 모든 wafer 에서 각각 $B_\mu$, $B_\sigma$ 이내이면, NU APE $q$ 분위수는 $(B_\sigma + B_\mu) / (1 - B_\mu)$ 에 실측 NU 의 $q$ 분위수를 곱한 NU Upper Bound 를 넘지 않는다 ([6.5](#65-nu-upper-bound), [식 (23)](#eq-23)).
    - 목표 최대값을 보장하는 $B_\sigma$ 의 허용 범위는 그 목표 최대값, $B_\mu$ 와 실측 NU 의 $q$ 분위수로 정해진다 ([6.5](#65-nu-upper-bound), [식 (27)](#eq-27)).
    - 분산 RPE 의 상한 $B_{\sigma^2}$ 가 주어지면 $B_\sigma$ 는 $B_{\sigma^2}$ 로 정해진다 ([6.5](#65-nu-upper-bound), [식 (26)](#eq-26)). $B_\sigma$ 를 거치지 않고 $B_{\sigma^2}$ 에서 직접 구한 상한은 이보다 작거나 같으며, 목표 최대값을 보장하는 최대 $B_{\sigma^2}$ 도 직접 구할 수 있다 ([6.6](#66-guaranteed-minimum-improvement), [식 (35)](#eq-35), [식 (37)](#eq-37)).
    - Baseline Model 의 NU APE $q$ 분위수에서 Proposed Model 의 NU Upper Bound 를 뺀 Guaranteed Minimum Improvement 가 양수이면, 정한 RPE 상한을 만족하는 Proposed Model 의 개선이 보장된다 ([6.6](#66-guaranteed-minimum-improvement), [식 (31)](#eq-31)).

## 3. Notation

Table 1. Symbols

| Symbol                       | Meaning                                                            | Unit   | Symbol                       | Meaning                                                                         | Unit |
| :--------------------------: | :----------------------------------------------------------------: | :----: | :--------------------------: | :-----------------------------------------------------------------------------: | :--: |
| $M$                          | sample wafer 수, $M \ge 1$                                         | -      | $NU_{i,\mathrm{pred}}^{(m)}$ | 예측 NU, $NU_{i,\mathrm{pred}}^{(m)} \ge 0$                                     | %    |
| $N$                          | wafer 당 측정 위치 수, $N \ge 2$                                   | -      | $E_i^{(m)}$                  | NU APE, $E_i^{(m)} \ge 0$                                                       | %p   |
| $i$                          | wafer index, $1 \le i \le M$                                       | -      | $q$                          | 분위수의 확률, $0 \le q \le 1$                                                  | -    |
| $j$                          | 측정 위치 index, $1 \le j \le N$                                   | -      | $Q_q$                        | $q$ 분위수 연산자                                                               | -    |
| $m \in \lbrace b, p \rbrace$ | Baseline 또는 Proposed Model                                       | -      | $D^{(m)}$                    | NU APE $q$ 분위수, $D^{(m)} \ge 0$                                              | %p   |
| $y_{ij}$                     | 실측 증착두께                                                      | length | $\Delta D$                   | NU APE $q$ 분위수 변화량, $\Delta D \ge -D^{(b)}$                               | %p   |
| $\hat{y}_{ij}^{(m)}$         | 예측 증착두께                                                      | length | $R$                          | NU APE $q$ 분위수 감소율, $R \le 1$                                             | -    |
| $\mu_i$                      | 실측 평균 두께, $\mu_i \gt 0$                                      | length | $e_{\mu,i}^{(m)}$            | 평균 두께 RPE, $e_{\mu,i}^{(m)} \gt -1$                                         | -    |
| $\hat{\mu}_i^{(m)}$          | 예측 평균 두께, $\hat{\mu}_i^{(m)} \gt 0$                          | length | $e_{\sigma,i}^{(m)}$         | 표준편차 RPE, $e_{\sigma,i}^{(m)} \ge -1$                                       | -    |
| $s_{ij}$                     | 실측 공간 변동 성분                                                | length | $I_\mu$                      | Between-Wafer 개선 효과, $I_\mu \le D^{(b)}$                                    | %p   |
| $\hat{s}_{ij}^{(m)}$         | 예측 공간 변동 성분                                                | length | $I_\sigma$                   | Within-Wafer 개선 효과, $I_\sigma \le D^{(b)}$                                  | %p   |
| $\sigma_i$                   | 실측 두께 표준편차, $\sigma_i \gt 0$                               | length | $I_{\mathrm{combined}}$      | 전체 개선 효과, $I_{\mathrm{combined}} \le D^{(b)}$                             | %p   |
| $\hat{\sigma}_i^{(m)}$       | 예측 두께 표준편차, $\hat{\sigma}_i^{(m)} \ge 0$                   | length | $I_{\mathrm{interaction}}$   | 상호작용 효과                                                                   | %p   |
| $NU_{i,\mathrm{true}}$       | 실측 NU, $NU_{i,\mathrm{true}} \gt 0$                              | %      | $B_\sigma$                   | 모든 wafer 에서 표준편차 RPE 크기의 상한, $B_\sigma \ge 0$                      | -    |
| $e_{\sigma^2,i}^{(m)}$       | 분산 RPE, $e_{\sigma^2,i}^{(m)} \ge -1$                            | -      | $B_{\sigma^2}$               | 모든 wafer 에서 분산 RPE 크기의 상한, $B_{\sigma^2} \ge 0$                      | -    |
| $B_\mu$                      | 모든 wafer 에서 평균 두께 RPE 크기의 상한, $0 \le B_\mu \lt 1$     | -      | $T$                          | NU APE $q$ 분위수의 목표 최대값, $T \ge 0$                                      | %p   |
| $A_q$                        | 실측 NU 의 $q$ 분위수, $A_q \gt 0$                                 | %      | $B_{\sigma^2,\mathrm{max}}$  | 정해진 상한 또는 목표 최대값을 지키는 최대 $B_{\sigma^2}$, 식 (28) 또는 식 (37) | -    |
| $A$                          | Proposed Model 의 NU Upper Bound, $A \ge 0$                        | %p     | $I_{\mathrm{min}}$           | Guaranteed Minimum Improvement, $I_{\mathrm{min}} \le D^{(b)}$                  | %p   |
| $t$                          | 목표 최대값을 실측 NU 의 $q$ 분위수로 나눈 값 $T / A_q$, $t \ge 0$ | -      |                              |                                                                                 |      |

$Q_q$ 는 $M$ 개 값을 하나의 값으로 보내는 분위수 연산자이고, 나머지 기호는 scalar 이다. 수식의 NU 와 오차는 비율로 계산하고, 표와 수치는 100 을 곱해 % 와 %p 로 적는다. Hat 을 붙인 기호와 위첨자 $(m)$ 을 붙인 기호는 model $m$ 의 예측값에서 구한 값이다. 특수 기호를 읽는 법은 [Appendix A.3](#a3-symbol-pronunciation) 에 있다.

- **$Q_q$**: $q$ 분위수 ($0 \le q \le 1$). $M$ 개 값을 오름차순 $x_{(1)} \le \cdots \le x_{(M)}$ 으로 놓고 $h = (M - 1)\, q + 1$ 일 때 $Q_q = x_{(\lfloor h \rfloor)} + (h - \lfloor h \rfloor) \left( x_{(\lfloor h \rfloor + 1)} - x_{(\lfloor h \rfloor)} \right)$ 로 선형 보간한 값 (Hyndman–Fan type 7 [[1](#ref-1)]). 단 $h = M$ 이면 $Q_q = x_{(M)}$ 이다. $q = 0$ 은 최솟값, $q = 1$ 은 최댓값이다.
- **$A_q$**: 실측 NU 의 $q$ 분위수, $`A_q := Q_q \left( {\lbrace NU_{i,\mathrm{true}} \rbrace}_{i=1}^{M} \right)`$.
- **%p**: percentage point. 두 백분율 (%) 의 값을 그대로 뺀 차이.
- **P95**: $q = 0.95$ 인 $Q_q$.

## 4. Assumptions

- Baseline Model 과 Proposed Model 은 같은 sample wafer 의 같은 측정 위치에서 비교한다.
- 실측과 예측 평균 두께는 양수이다. 그러므로 $`1 + e_{\mu,i}^{(m)} = \hat{\mu}_i^{(m)} / \mu_i \gt 0`$ 이다.
- 실측 두께 표준편차는 양수이다. 표준편차 RPE 는 이 값으로 나누어 정의한다.
- NU APE $q$ 분위수 $D^{(m)}$ 는 $Q_q$ 로 구한다. 식은 $q$ 와 무관하게 같고, 이 문서의 계산 예는 $q = 0.95$ (P95) 를 쓴다.
- NU APE $q$ 분위수 감소율은 $D^{(b)} \gt 0$ 일 때 정의한다.
- 요인 조합별 개선 효과는 두 model 의 RPE 를 섞어 만든 가상 조합으로 구한 이 문서의 자체 제안이며, model 을 요인 하나씩 실제로 개선했을 때의 효과를 보장하지 않는다.

## 5. Taxonomy and its Hierarchy

NU 예측오차는 오차 성분과 wafer 요약 방식의 두 축으로 나뉘고, 이 문서는 두 성분을 모두 쓰면서 wafer 를 짝지어 요약하는 NU APE $q$ 분위수를 쓴다. NU 는 평균 두께와 표준편차 두 양으로 정해지므로 오차 성분은 Between-Wafer 와 Within-Wafer 의 둘이고, 요약 방식은 요약 전에 같은 wafer 의 두 NU 를 짝짓는지에 따라 둘이다. 두 축은 아래 Fig 1 이다.

<img src="nu-prediction-model-improvement_fig/fig1.svg" width="606" style="max-width: 100%;" alt="Fig 1">

<a id="fig-1"></a>
Fig 1. Two axes of the NU prediction error

- 첫 축은 오차가 어느 두께 성분에서 생기는지를, 둘째 축은 $M$ 개 wafer 를 하나의 수로 요약하는 순서를 가른다.

NU 예측오차에서 개선 판정까지의 계층은 아래 Fig 2 이다.

<img src="nu-prediction-model-improvement_fig/fig2.svg" width="606" style="max-width: 100%;" alt="Fig 2">

<a id="fig-2"></a>
Fig 2. Hierarchy from the wafer-level error to the factor decomposition and the upper bounds

- 앞 세 단계는 한 단계 내려갈 때마다 값의 수가 줄고 각 카드 맨 아래 줄의 정보를 잃는 요약 단계이다.
- Factor decomposition 은 $D^{(m)}$ 와 $R$ 에서 구할 수 없고, wafer 별 RPE 로 만든 가상 조합 (Table 4) 의 $D_{uv}$ 에서 구한다. 그 효과는 가상 조합의 수학적 효과이며 인과적 효과가 아니다 ([꼭지 4](#4-assumptions)).
- NU Upper Bound ([6.5](#65-nu-upper-bound)) 는 $D^{(m)}$ 의 상한이고, Guaranteed Minimum Improvement ([6.6](#66-guaranteed-minimum-improvement)) 는 $\Delta D$ 의 상한에서 부호를 바꾼 값이다. 둘은 요약 단계가 아니며, RPE 크기의 상한 $B_\mu$, $B_\sigma$ 와 실측 NU 의 $q$ 분위수로 구한다. Guaranteed Minimum Improvement 에는 $D^{(b)}$ 도 필요하다.

### 5.1 Comparison

세 대표 지표를 견주면 아래 Table 2 이다.

Table 2. Representative metrics over multiple wafers

| Metric                                     | Wafer pairing | Over/under cancellation | Error                                                                                             | Required data                 |
| :----------------------------------------: | :-----------: | :---------------------: | :-----------------------------------------------------------------------------------------------: | :---------------------------: |
| $D^{(m)}$                                  | 있음          | 없음                    | $`Q_q\lbrace \lvert NU_{i,\mathrm{pred}} - NU_{i,\mathrm{true}} \rvert\rbrace`$                   | wafer 별 실측 NU 와 예측 NU   |
| $`Q_q\lbrace NU_i\rbrace`$                 | 없음          | 발생 가능               | $`\lvert Q_q\lbrace NU_{i,\mathrm{pred}}\rbrace - Q_q\lbrace NU_{i,\mathrm{true}}\rbrace \rvert`$ | wafer 별 실측 NU 와 예측 NU   |
| $NU_{\mathrm{rep}} = \bar\sigma / \bar\mu$ | 없음          | 발생 가능               | $\lvert NU_{\mathrm{rep,pred}} - NU_{\mathrm{rep,true}} \rvert$                                   | wafer 별 평균 두께와 표준편차 |

- $D^{(m)}$ 만 같은 wafer 의 실측 NU 와 예측 NU 를 견준 뒤 요약하므로, 한 wafer 의 과대예측과 다른 wafer 의 과소예측이 서로 상쇄되지 않는다.
- $Q_q\lbrace NU_i\rbrace$ 는 두 분위수가 서로 다른 wafer 에서 나올 수 있어, 모든 wafer 의 NU 를 틀리게 예측해도 오차가 0 이 될 수 있다.
- $NU_{\mathrm{rep}}$ 는 평균 두께로 가중한 NU 평균이며, wafer 별 NU 만으로는 구할 수 없고 평균 두께가 함께 필요하다. 정의는 [Appendix D](#appendix-d-representative-nu-of-multiple-wafers) 에 있다.
- 그러므로 이 문서는 $D^{(m)}$ 로 model 개선을 판정한다.

## 6. Principle

### 6.1 Thickness Decomposition

실측과 예측 증착두께를 wafer 평균과 공간 변동 성분으로 나눈다.

<a id="eq-1"></a>

```math
y_{ij} = \mu_i + s_{ij} \hspace{19em} (1)
```

<a id="eq-2"></a>

```math
\hat{y}_{ij}^{(m)} = \hat{\mu}_i^{(m)} + \hat{s}_{ij}^{(m)} \hspace{19em} (2)
```

Between-Wafer 성분은 wafer 평균 두께이다.

<a id="eq-3"></a>

```math
\mu_i := \frac{1}{N} \sum_{j=1}^{N} y_{ij} \hspace{19em} (3)
```

<a id="eq-4"></a>

```math
\hat{\mu}_i^{(m)} := \frac{1}{N} \sum_{j=1}^{N} \hat{y}_{ij}^{(m)} \hspace{19em} (4)
```

Within-Wafer 성분은 공간 변동 성분과 그 산포를 나타내는 표준편차이다.

<a id="eq-5"></a>

```math
s_{ij} := y_{ij} - \mu_i \hspace{19em} (5)
```

<a id="eq-6"></a>

```math
\hat{s}_{ij}^{(m)} := \hat{y}_{ij}^{(m)} - \hat{\mu}_i^{(m)} \hspace{19em} (6)
```

<a id="eq-7"></a>

```math
\sigma_i := \sqrt{\frac{1}{N} \sum_{j=1}^{N} s_{ij}^2} \hspace{19em} (7)
```

<a id="eq-8"></a>

```math
\hat{\sigma}_i^{(m)} := \sqrt{\frac{1}{N} \sum_{j=1}^{N} \left( \hat{s}_{ij}^{(m)} \right)^2} \hspace{19em} (8)
```

표준편차는 $N$ 으로 나눈 모표준편차이다. $N - 1$ 로 나누면 실측과 예측 표준편차가 모두 $\sqrt{N / (N - 1)}$ 배가 되므로, $e_{\sigma,i}^{(m)}$ 와 $R$ 는 같지만 NU, $E_i^{(m)}$, $D^{(m)}$, $\Delta D$ 는 같은 배수로 커진다.

### 6.2 Wafer-Level NU Prediction Error

> **Definition: NU**<br>
> 실측 NU 와 model $m$ 의 예측 NU 는 wafer $i$ 의 두께 표준편차를 평균 두께로 나눈 값이다.
> <a id="eq-9"></a>
>
> ```math
> NU_{i,\mathrm{true}} := \frac{\sigma_i}{\mu_i} \hspace{19em} (9)
> ```
> <a id="eq-10"></a>
>
> ```math
> NU_{i,\mathrm{pred}}^{(m)} := \frac{\hat{\sigma}_i^{(m)}}{\hat{\mu}_i^{(m)}} \hspace{19em} (10)
> ```

> **Definition: NU APE**<br>
> Model $m$ 의 wafer $i$ 에서 NU APE 는 예측 NU 와 실측 NU 의 차이의 절대값이다.
> <a id="eq-11"></a>
>
> ```math
> E_i^{(m)} := \left| NU_{i,\mathrm{pred}}^{(m)} - NU_{i,\mathrm{true}} \right| \hspace{19em} (11)
> ```

NU 를 백분율 (%) 로 적으면 $E_i^{(m)}$ 의 단위는 %p 이다.

### 6.3 NU APE Quantile and Model Improvement

#### What

$M$ 개 wafer 의 NU APE 를 하나의 수로 요약하고, 그 수가 Baseline Model 에서 Proposed Model 로 얼마나 줄었는지를 확인한다. 같은 wafer 의 두 NU 를 먼저 견주므로 wafer 사이의 상쇄가 없다 ([5.1](#51-comparison)).

#### How

> **Definition: NU APE quantile**<br>
> Model $m$ 의 $D^{(m)}$ 는 $M$ 개 wafer 의 NU APE $E_i^{(m)}$ 에서 구한 $q$ 분위수이다.
> <a id="eq-12"></a>
>
> ```math
> D^{(m)} := Q_q \left( {\lbrace E_i^{(m)} \rbrace}_{i=1}^{M} \right) \hspace{19em} (12)
> ```

변화량과 감소율은 아래이다.

<a id="eq-13"></a>

```math
\Delta D := D^{(p)} - D^{(b)} \hspace{19em} (13)
```

<a id="eq-14"></a>

```math
R := 1 - \frac{D^{(p)}}{D^{(b)}} \hspace{19em} (14)
```

식 (11) → (12) → (13), (14) 순으로 구한다. $Q_q$ 는 `numpy.quantile(errors, q)` 로 구한다.

#### Interpretation

Table 3. Model performance

| Model performance | $\Delta D$ | $R$ |
| :---------------: | :----------------------: | :---------------: |
| 개선              | $\lt 0$                  | $\gt 0$           |
| 동일              | $= 0$                    | $= 0$             |
| 악화              | $\gt 0$                  | $\lt 0$           |

- $R$ 는 $q$ 에 따라 달라진다. Proposed Model 의 wafer 별 오차가 Baseline Model 의 오차에 모든 wafer 에서 같은 수를 곱한 값이면 $q$ 와 무관하다 ([Appendix E.4](#e4-common-error-ratio)).
- $D^{(b)} = 0$ 이면 $R$ 를 구할 수 없으므로 $\Delta D$ 만 쓴다.

### 6.4 Improvement Factor Decomposition

#### What

NU APE $q$ 분위수의 개선을 Between-Wafer 요인과 Within-Wafer 요인의 효과로 나눈다. 두 요인은 wafer 평균 두께와 두께 표준편차의 RPE 이다.

<a id="eq-15"></a>

```math
e_{\mu,i}^{(m)} := \frac{\hat{\mu}_i^{(m)} - \mu_i}{\mu_i} \hspace{19em} (15)
```

<a id="eq-16"></a>

```math
e_{\sigma,i}^{(m)} := \frac{\hat{\sigma}_i^{(m)} - \sigma_i}{\sigma_i} \hspace{19em} (16)
```

NU APE 는 두 RPE 로 아래처럼 적힌다.

<a id="eq-17"></a>

```math
E_i^{(m)} = NU_{i,\mathrm{true}} \left| \frac{e_{\sigma,i}^{(m)} - e_{\mu,i}^{(m)}}{1 + e_{\mu,i}^{(m)}} \right| \hspace{19em} (17)\ \text{📌}
```

우변의 분수는 NU RPE 이므로, 그 절대값에 실측 NU 를 곱한 값이 식 (17) 의 좌변인 NU APE $E_i^{(m)} = \lvert NU_{i,\mathrm{pred}}^{(m)} - NU_{i,\mathrm{true}} \rvert$ 이다. 유도는 [Appendix B.1](#b1-nu-prediction-error-in-the-relative-errors) 에 있다. 📌

#### How

식 (17) 의 우변을 임의의 두 RPE 에 대한 함수 $F_i$ 로 정의한다. 여기서 $a$ 는 평균 두께 RPE, $c$ 는 표준편차 RPE 에 넣는 값이다.

<a id="eq-18"></a>

```math
F_i(a, c) := NU_{i,\mathrm{true}} \left| \frac{c - a}{1 + a} \right| \hspace{19em} (18)
```

두 model 의 RPE 를 섞어 네 조합의 NU APE 를 구한다.

Table 4. Improvement factor combinations

| Case | Between-Wafer factor | Within-Wafer factor | NU APE                                                |
| :--: | :------------------: | :-----------------: | :---------------------------------------------------: |
| 00   | Baseline             | Baseline            | $E_{00,i} = F_i(e_{\mu,i}^{(b)}, e_{\sigma,i}^{(b)})$ |
| 10   | Proposed             | Baseline            | $E_{10,i} = F_i(e_{\mu,i}^{(p)}, e_{\sigma,i}^{(b)})$ |
| 01   | Baseline             | Proposed            | $E_{01,i} = F_i(e_{\mu,i}^{(b)}, e_{\sigma,i}^{(p)})$ |
| 11   | Proposed             | Proposed            | $E_{11,i} = F_i(e_{\mu,i}^{(p)}, e_{\sigma,i}^{(p)})$ |

조합마다 NU APE $q$ 분위수를 구한다. $u$ 와 $v$ 는 Table 4 의 Case 두 자리이며 각각 0 또는 1 이다.

<a id="eq-19"></a>

```math
D_{uv} := Q_q \left( {\lbrace E_{uv,i} \rbrace}_{i=1}^{M} \right) \hspace{19em} (19)
```

네 값의 차이로 개선 효과를 정의한다.

Table 5. Individual and combined improvement effects

| Improvement factor | Improvement effect                                                    |
| :----------------: | :-------------------------------------------------------------------: |
| Between-Wafer      | $I_\mu = D_{00} - D_{10}$                                             |
| Within-Wafer       | $I_\sigma = D_{00} - D_{01}$                                          |
| Combined           | $I_{\mathrm{combined}} = D_{00} - D_{11}$                             |
| Interaction        | $I_{\mathrm{interaction}} = I_{\mathrm{combined}} - I_\mu - I_\sigma$ |

$I_{\mathrm{interaction}}$ 을 Table 5 처럼 정의하였으므로, 전체 개선 효과는 세 효과의 합으로 빠짐없이 나뉜다.

<a id="eq-20"></a>

```math
I_{\mathrm{combined}} = I_\mu + I_\sigma + I_{\mathrm{interaction}} \hspace{19em} (20)
```

식 (20) 은 정의에 의해 성립하는 항등식이며, 별도의 수학적 발견이나 검증 결과가 아니다. Table 5 의 네 정의를 $D_{uv}$ 로 풀면 상호작용 효과는 아래이다.

```math
I_{\mathrm{interaction}} = D_{10} + D_{01} - D_{00} - D_{11}
```

이 식은 두 요인의 비가법적 결합 효과 (Non-additive Effect) 를 나타내는 이산적인 혼합 차분 (discrete mixed difference) 이다.

Case 00 과 Case 11 은 각각 Baseline Model 과 Proposed Model 의 NU APE 를 재현하므로, 전체 개선 효과는 NU APE $q$ 분위수 변화량의 부호를 바꾼 값이다. 근거는 [Appendix B.2](#b2-combined-effect-and-model-improvement) 에 있다.

<a id="eq-21"></a>

```math
I_{\mathrm{combined}} = -\Delta D \hspace{19em} (21)\ \text{📌}
```

NU APE $q$ 분위수를 model 마다 두 요인의 기여로 나누고 이로 $R$ 를 나누는 식은 [Appendix C](#appendix-c-shapley-contributions-of-the-improvement-factors) 에 있다.

#### Interpretation

Table 6. Interaction effect

| Condition                        | Meaning                                |
| :------------------------------: | :------------------------------------: |
| $I_{\mathrm{interaction}} \gt 0$ | 전체 개선 효과가 두 요인 효과의 합보다 큼   |
| $I_{\mathrm{interaction}} = 0$   | 전체 개선 효과가 두 요인 효과의 합과 같음   |
| $I_{\mathrm{interaction}} \lt 0$ | 전체 개선 효과가 두 요인 효과의 합보다 작음 |

- $I_\mu$ 와 $I_\sigma$ 는 가상 조합에서 구한 요인별 개선 효과이며, 향후 개선 가능량과 난이도는 반영하지 않으므로 그 자체로 개선 우선순위가 아니다.
- 식 (17) 의 분자가 두 RPE 의 차이이므로, 두 값이 같은 wafer 에서는 NU APE 가 0 이다.

<a id="eq-22"></a>

```math
e_{\sigma,i}^{(m)} = e_{\mu,i}^{(m)} \quad \Rightarrow \quad E_i^{(m)} = 0 \hspace{19em} (22)
```

- 식 (22) 의 상쇄는 평균 두께와 표준편차를 모두 틀리게 예측해도 일어나므로, $D^{(m)}$ 가 작다고 두 성분의 예측이 정확한 것은 아니다.
- 요인 분해의 이론적 한계는 [Appendix F.1](#f1-improvement-factor-decomposition) 에 있다.

### 6.5 NU Upper Bound

#### What

**Model $m$ 의 평균 두께와 표준편차 RPE 의 크기에 상한 $B_\mu$, $B_\sigma$ 를 두면, NU APE $q$ 분위수 $D^{(m)}$ 의 상한은 식 (23) 의 우변이다.** 이 문서는 이 상한을 NU Upper Bound 라 부른다.

<a id="eq-23"></a>

```math
D^{(m)} \le \frac{B_\sigma + B_\mu}{1 - B_\mu}\, A_q \hspace{19em} (23)\ \text{🌳}
```

- 식 (23) 은 모든 wafer 에서 $`\lvert e_{\mu,i}^{(m)} \rvert \le B_\mu`$, $`\lvert e_{\sigma,i}^{(m)} \rvert \le B_\sigma`$ 일 때 성립한다. 두 상한의 범위는 $0 \le B_\mu \lt 1$, $B_\sigma \ge 0$ 이다.
- 필요한 data 는 실측 NU 의 $q$ 분위수 $A_q$ ([꼭지 3](#3-notation)) 뿐이다. 따라서 $B_\mu$ 와 $B_\sigma$ 를 사전에 지정하면, model 을 만들기 전에 $D^{(m)}$ 의 상한을 구할 수 있다. 만든 model 이 지정한 두 상한을 만족해야 이 상한이 성립한다.
- 모든 wafer 는 $A_q$ 와 $D^{(m)}$ 를 구하는 평가 대상 $M$ 개 wafer 이며, 미래에 생산할 wafer 가 아니다. 새 wafer 에는 그 wafer 들이 두 상한을 만족하는지 다시 확인하고, $A_q$ 를 그 wafer 들의 실측 NU 로 다시 구해야 식 (23) 을 쓸 수 있다.

#### How

식 (23) 의 유도는 [Appendix B.3](#b3-error-bound) 에 있다. 표준편차 대신 분산 RPE 의 크기에 상한 $`B_{\sigma^2}`$ 를 두면, $B_\sigma$ 는 $`B_{\sigma^2}`$ 에서 구한다. 분산 RPE 는 표준편차 RPE 로 아래처럼 정의한다.

<a id="eq-24"></a>

```math
e_{\sigma^2,i}^{(m)} := \left( 1 + e_{\sigma,i}^{(m)} \right)^2 - 1 \hspace{19em} (24)
```

식 (24) 를 풀면 $`e_{\sigma,i}^{(m)} = \sqrt{1 + e_{\sigma^2,i}^{(m)}} - 1`$ 이고, $`\lvert e_{\sigma^2,i}^{(m)} \rvert \le B_{\sigma^2}`$ 이면 $`e_{\sigma,i}^{(m)}`$ 의 범위는 식 (25) 이다. 아래쪽 끝값은 과소예측 (Under-Prediction), 위쪽 끝값은 과대예측 (Over-Prediction) 의 한계이다.

<a id="eq-25"></a>

```math
\sqrt{\max(1 - B_{\sigma^2},\, 0)} - 1 \le e_{\sigma,i}^{(m)} \le \sqrt{1 + B_{\sigma^2}} - 1 \hspace{19em} (25)
```

두 끝값 가운데 크기가 큰 쪽이 $B_\sigma$ 이다.

<a id="eq-26"></a>

```math
B_\sigma =
\begin{cases}
1 - \sqrt{1 - B_{\sigma^2}} & 0 \le B_{\sigma^2} \le 1 \\
1 & 1 \lt B_{\sigma^2} \le 3 \\
\sqrt{1 + B_{\sigma^2}} - 1 & B_{\sigma^2} \gt 3
\end{cases}
\hspace{19em} (26)\ \text{📌}
```

식 (25) 와 식 (26) 의 유도는 [Appendix B.3](#b3-error-bound) 에 있다.

반대로 목표 최대값 $T$ 를 먼저 정하면, 식 (23) 의 우변인 NU Upper Bound 를 $T$ 이하로 두고 $B_\sigma$ 에 대해 푼다. 식 (27) 은 $D^{(m)} \le T$ 를 보장하는 $B_\sigma$ 의 허용 범위이며, 우변은 허용되는 최댓값이다.

<a id="eq-27"></a>

```math
0 \le B_\sigma \le \frac{T\, (1 - B_\mu)}{A_q} - B_\mu \hspace{19em} (27)\ \text{📌}
```

표준편차 RPE 의 상한을 $B_\sigma$ 로 정했을 때 허용되는 분산 RPE 상한의 최댓값 $`B_{\sigma^2,\mathrm{max}}`$ 는, 식 (26) 을 $`B_{\sigma^2}`$ 에 대해 풀어 구한다. $B_\sigma \lt 1$ 이면 식 (26) 의 첫째 경우를, $B_\sigma \ge 1$ 이면 셋째 경우를 푼다.

<a id="eq-28"></a>

```math
B_{\sigma^2,\mathrm{max}} =
\begin{cases}
2 B_\sigma - B_\sigma^2 & 0 \le B_\sigma \lt 1 \\
(1 + B_\sigma)^2 - 1 & B_\sigma \ge 1
\end{cases}
\hspace{19em} (28)
```

#### Interpretation

- $B_\mu$ 나 $B_\sigma$ 를 줄이면 NU Upper Bound 가 작아진다. 둘 다 0 이면 NU Upper Bound 는 0 이다.
- $B_\sigma \ge 1$ 이면 NU Upper Bound 는 $A_q$ 이상이다.
- 식 (27) 을 만족하는 $B_\sigma$ 는 $B_\mu \le T / (A_q + T)$ 일 때만 있다. $B_\mu$ 가 이보다 크면, 표준편차를 완벽하게 예측해도 ($B_\sigma = 0$) $D^{(m)} \le T$ 를 보장할 수 없다.
- $B_\sigma$ 는 예측 표준편차를 실측 표준편차의 $\max(0, 1 - B_\sigma)$ 배와 $(1 + B_\sigma)$ 배 사이로 제한한다. $B_\sigma = 0.5$ 이면 0.5 배에서 1.5 배까지 허용된다.
- $0 \le B_\sigma \le 1$ 은 $`0 \le B_{\sigma^2} \le 1`$ 이 아니라 $`0 \le B_{\sigma^2} \le 3`$ 과 동치이다.

식 (26) 을 그리면 아래 Fig 3 이다.

<a id="fig-3"></a>

<img src="nu-prediction-model-improvement_fig/b-sigma-vs-b-variance.svg" width="600" style="max-width: 100%;" alt="Fig 3">

Fig 3. $B_\sigma$ of Eq. (26) over $B_{\sigma^2}$

- 주황색 구간 $`1 \le B_{\sigma^2} \le 3`$ 에서는 $B_\sigma$ 가 1 로 일정하므로, 식 (28) 은 $B_\sigma = 1$ 에서 이 구간의 오른쪽 끝값 3 을 쓴다.
- 그림은 [src/b_sigma_figure.py](src/b_sigma_figure.py) 로 그린다. `python3 src/b_sigma_figure.py --output-folder nu-prediction-model-improvement_fig` 로 실행하며, numpy 와 matplotlib 이 필요하다.

### 6.6 Guaranteed Minimum Improvement

#### What

**Proposed Model 의 NU Upper Bound 를 $A$ 로 두면, 전체 개선 효과 $`I_{\mathrm{combined}}`$ 는 $`I_{\mathrm{min}} = D^{(b)} - A`$ 이상이다.** 이 문서는 $`I_{\mathrm{min}}`$ 을 Guaranteed Minimum Improvement 라 부른다.

<a id="eq-29"></a>

```math
D^{(p)} \le A \hspace{19em} (29)
```

<a id="eq-30"></a>

```math
I_{\mathrm{min}} := D^{(b)} - A \hspace{19em} (30)
```

식 (13) 과 식 (21) 에서 $`I_{\mathrm{combined}} = D^{(b)} - D^{(p)}`$ 이므로, 식 (29) 를 넣으면 식 (31) 이고, 이를 $D^{(b)}$ 로 나누면 감소율 $R$ 의 하한인 식 (32) 이다.

<a id="eq-31"></a>

```math
I_{\mathrm{combined}} \ge \underbrace{D^{(b)} - A}_{I_{\mathrm{min}}} \hspace{19em} (31)\ \text{🌳}
```

<a id="eq-32"></a>

```math
R \ge \frac{I_{\mathrm{min}}}{D^{(b)}}, \quad D^{(b)} \gt 0 \hspace{19em} (32)
```

- $A$ 는 식 (23) 의 우변, 또는 분산 RPE 의 상한 $`B_{\sigma^2}`$ 에서 직접 구한 아래 식 (35) 의 우변이다. 어느 쪽을 써도 식 (31) 과 식 (32) 는 그대로이다. $`B_{\sigma^2}`$ 를 정하고 식 (23) 을 쓸 때 $B_\sigma$ 는 식 (26) 으로 구한다.
- 식 (31) 은 Proposed Model 이 $A$ 를 구할 때 정한 두 RPE 상한을 모든 wafer 에서 만족할 때 성립한다. 두 상한을 만족하지 않는 Proposed Model 에는 아무것도 보장하지 않는다.
- 필요한 data 는 평가 대상 $M$ 개 wafer 의 $A_q$ 와 Baseline Model 의 $D^{(b)}$ 뿐이다. 따라서 두 RPE 상한을 사전에 지정하면, Proposed Model 을 만들기 전에 $`I_{\mathrm{min}}`$ 을 구할 수 있다.
- [6.5](#65-nu-upper-bound) 와 같이 모든 wafer 는 평가 대상 $M$ 개 wafer 이다. 미래에 생산할 wafer 의 개선은 보장하지 않는다.

#### How

식 (23) 의 우변을 $A$ 로 쓰고 식 (13) 에 넣으면, $\Delta D$ 의 상한은 식 (33) 이다. 식 (33) 의 우변은 $`-I_{\mathrm{min}}`$ 이다. 유도는 [Appendix B.3](#b3-error-bound) 에 있다.

<a id="eq-33"></a>

```math
\Delta D \le \frac{B_\sigma + B_\mu}{1 - B_\mu}\, A_q - D^{(b)} \hspace{19em} (33)
```

목표 최대값 $T$ 를 $\Delta D$ 의 목표로 바꾸면 식 (34) 이다. $T \lt D^{(b)}$ 이면 목표를 만족하는 Proposed Model 은 개선이다.

<a id="eq-34"></a>

```math
D^{(p)} \le T \iff \Delta D \le T - D^{(b)} \hspace{19em} (34)
```

식 (23) 에 식 (26) 의 $B_\sigma$ 를 넣은 상한은 유효하지만, 분산 RPE 의 상한 $`B_{\sigma^2}`$ 만 주어졌을 때 가장 작은 상한은 아닐 수 있다. 식 (26) 은 과대예측과 과소예측 가운데 큰 쪽의 크기를 두 방향에 모두 쓰기 때문이다. $B_\sigma$ 를 거치지 않고 $`B_{\sigma^2}`$ 에서 직접 구한 NU Upper Bound 는 아래이다.

<a id="eq-35"></a>

```math
D^{(m)} \le A_q\, \max \left\lbrace \frac{\sqrt{1 + B_{\sigma^2}}}{1 - B_\mu} - 1,\ 1 - \frac{\sqrt{\max(1 - B_{\sigma^2},\, 0)}}{1 + B_\mu} \right\rbrace \hspace{19em} (35)
```

식 (35) 는 모든 wafer 에서 $`\lvert e_{\mu,i}^{(m)} \rvert \le B_\mu`$, $`\lvert e_{\sigma^2,i}^{(m)} \rvert \le B_{\sigma^2}`$ 일 때 성립한다. 두 상한의 범위는 $0 \le B_\mu \lt 1$, $`B_{\sigma^2} \ge 0`$ 이다. Max 의 첫째 값은 NU 를 가장 크게 과대예측할 때, 둘째 값은 가장 크게 과소예측할 때의 NU RPE 크기이다. 유도는 [Appendix B.3](#b3-error-bound) 에 있다.

반대로 식 (35) 의 우변을 목표 최대값 $T$ 이하로 두고 $`B_{\sigma^2}`$ 에 대해 풀면, $D^{(m)} \le T$ 를 보장하는 최대 $`B_{\sigma^2}`$ 를 $B_\sigma$ 없이 직접 구한다. $T$ 를 $A_q$ 로 나눈 값을 $t$ 로 둔다.

<a id="eq-36"></a>

```math
t := \frac{T}{A_q} \hspace{19em} (36)
```

<a id="eq-37"></a>

```math
B_{\sigma^2,\mathrm{max}} =
\begin{cases}
\min \left\lbrace (1 - B_\mu)^2 (1 + t)^2 - 1,\ 1 - (1 + B_\mu)^2 (1 - t)^2 \right\rbrace & 0 \le t \lt 1 \\
(1 - B_\mu)^2 (1 + t)^2 - 1 & t \ge 1
\end{cases}
\hspace{19em} (37)\ \text{📌}
```

- 첫째 값은 과대예측의 제약에서, 둘째 값은 과소예측의 제약에서 나온다. $t \ge 1$ 이면 과소예측의 크기가 1 을 넘지 않아 둘째 제약은 언제나 만족된다. 유도는 [Appendix B.3](#b3-error-bound) 에 있다.
- 허용되는 $`B_{\sigma^2}`$ 는 식 (27) 과 같이 $B_\mu \le T / (A_q + T)$ 일 때만 있다.
- 식 (35) 의 상한이 식 (23) 과 식 (26) 으로 구한 상한보다 작거나 같으므로, 식 (37) 의 $`B_{\sigma^2,\mathrm{max}}`$ 는 식 (27) 과 식 (28) 을 차례로 쓴 값보다 크거나 같다.

#### Interpretation

Table 7. Guaranteed Minimum Improvement

| Condition                | Meaning                    |
| :----------------------: | :------------------------: |
| $I_{\mathrm{min}} \gt 0$ | 개선 보장                  |
| $I_{\mathrm{min}} = 0$   | 악화되지 않음 보장         |
| $I_{\mathrm{min}} \lt 0$ | 개선 여부를 보장할 수 없음 |

- 식 (33) 의 우변이 음수라는 조건 ($`I_{\mathrm{min}} \gt 0`$) 은 개선의 충분조건이다. 식 (33) 의 우변이 양수여도 실제 $\Delta D$ 는 음수일 수 있다. Simulated test dataset 으로 확인한 결과는 [Appendix E.6](#e6-numerical-check-of-the-guaranteed-minimum-improvement) 에 있다.
- $B_\mu$ 를 그대로 두고 $`B_{\sigma^2}`$ 를 줄이면 식 (33) 의 우변은 증가하지 않는다. 식 (26) 의 $B_\sigma$ 가 $`1 \le B_{\sigma^2} \le 3`$ 에서 1 로 일정하므로, 이 구간에서는 식 (33) 의 우변도 일정하다. $B_\mu$ 와 $`B_{\sigma^2}`$ 가 모두 0 이면 식 (33) 의 우변은 $-D^{(b)}$ 이다.
- 식 (33) 의 우변이 0 이하가 되는 최대 $`B_{\sigma^2}`$ 는 식 (27) 의 $T$ 에 $D^{(b)}$ 를 넣어 구한 $B_\sigma$ 의 최댓값을 식 (28) 로 바꾼 $`B_{\sigma^2,\mathrm{max}}`$ 이다. $A$ 로 식 (35) 의 우변을 쓰면 식 (37) 의 $T$ 에 $D^{(b)}$ 를 넣은 값이다. $B_\mu$ 를 그대로 두고 $`B_{\sigma^2}`$ 를 이보다 작게 하면 개선이 보장된다. 단 식 (27) 의 $B_\sigma$ 최댓값이 1 이거나 식 (37) 의 $t$ 가 1 이면, $`B_{\sigma^2} \lt 1`$ 이어야 개선이 보장된다.
- 식 (35) 는 주어진 조건이 $B_\mu$, $`B_{\sigma^2}`$, $A_q$ 뿐일 때 가장 작은 상한 (Sharp Upper Bound) 이다. 일반 정의와 예는 [Appendix B.4](#b4-sharp-upper-bound) 에 있다.
- $`B_{\sigma^2} \ge 1`$ 이면 식 (23) 과 식 (35) 가운데 어느 쪽으로 구한 $A$ 도 $A_q$ 이상이다. 그러므로 $A_q$ 가 $D^{(b)}$ 이상이면 $`I_{\mathrm{min}}`$ 이 양수가 되지 않아 개선을 보장할 수 없다.

## 7. Worked Example

이 계산 예의 목적은 [꼭지 1](#1-purpose) 의 세 Goal 을 작은 data 로 처음부터 끝까지 계산해 보이는 것이다. Proposed Model 의 개선을 NU APE $q$ 분위수로 판정하고, 그 개선을 요인별 효과로 나눈 뒤, NU Upper Bound 와 Guaranteed Minimum Improvement 로 목표 최대값과 개선이 보장되는지 확인한다.

Wafer 다섯 개 ($M = 5$) 와 $q = 0.95$ 로 꼭지 6 의 계산을 따라간다. RPE 는 계산을 보이려고 정한 값이며, 5 개 wafer 의 P95 는 계산 절차의 예로 통계적으로 안정된 model 평가가 아니다.

Table 8. Example wafers

| $i$ | $NU_{i,\mathrm{true}}$ (%) | $e_{\mu,i}^{(b)}$ | $e_{\sigma,i}^{(b)}$ | $e_{\mu,i}^{(p)}$ | $e_{\sigma,i}^{(p)}$ |
| :-: | :------------------------: | :---------------: | :------------------: | :---------------: | :------------------: |
| 1   | 3.0                        | 0.02              | 0.20                 | 0.01              | 0.05                 |
| 2   | 2.5                        | -0.01             | -0.15                | 0.00              | -0.04                |
| 3   | 4.0                        | 0.03              | 0.10                 | 0.02              | 0.06                 |
| 4   | 3.5                        | 0.00              | 0.25                 | 0.01              | 0.08                 |
| 5   | 2.0                        | -0.02             | -0.10                | -0.01             | 0.02                 |

식 (18) 로 네 조합의 NU APE 를 구하면 아래 Table 9 이다. 마지막 행은 식 (19) 의 $D_{uv}$ 이다.

Table 9. NU APEs of the four cases (%p)

| $i$      | $E_{00,i}$ | $E_{10,i}$ | $E_{01,i}$ | $E_{11,i}$ |
| :------: | :--------: | :--------: | :--------: | :--------: |
| 1        | 0.5294     | 0.5644     | 0.0882     | 0.1188     |
| 2        | 0.3535     | 0.3750     | 0.0758     | 0.1000     |
| 3        | 0.2718     | 0.3137     | 0.1165     | 0.1569     |
| 4        | 0.8750     | 0.8317     | 0.2800     | 0.2426     |
| 5        | 0.1633     | 0.1818     | 0.0816     | 0.0606     |
| $D_{uv}$ | 0.8059     | 0.7782     | 0.2473     | 0.2254     |

- $Q_{0.95}$ 는 [꼭지 3](#3-notation) 의 식에서 $h = (5 - 1) \times 0.95 + 1 = 4.8$ 이므로, 정렬한 넷째 값과 다섯째 값 사이를 0.8 로 보간한다. $D_{00} = 0.5294 + 0.8 \times (0.8750 - 0.5294) = 0.8059$ %p 이다.
- $E_{00,1}$ 은 $3.0 \times \lvert 0.20 - 0.02 \rvert / 1.02 = 0.5294$ %p 이다.

Table 9 의 마지막 행으로 꼭지 6.3 과 6.4 의 값을 구하면 아래 Table 10 이다.

Table 10. Model improvement of the example (%p except $R$)

| Quantity                 | Value   | Quantity                   | Value   |
| :----------------------: | :-----: | :------------------------: | :-----: |
| $D^{(b)}$  | 0.8059  | $I_\mu$                    | 0.0277  |
| $D^{(p)}$  | 0.2254  | $I_\sigma$                 | 0.5586  |
| $\Delta D$ | -0.5805 | $I_{\mathrm{combined}}$    | 0.5805  |
| $R$ (%)    | 72.0    | $I_{\mathrm{interaction}}$ | -0.0058 |

- $\Delta D \lt 0$ 이므로 Table 3 에서 Proposed Model 은 개선이다.
- $I_\sigma$ 가 $I_\mu$ 의 약 20 배이므로, 이 data 에서 개선의 대부분은 Within-Wafer 요인의 효과이다.
- Wafer 4 는 Between-Wafer 요인만 바꾼 Case 10 에서 오차가 0.8750 에서 0.8317 %p 로 줄지만, wafer 1, 2, 3, 5 는 늘어난다. Wafer 1 은 Baseline 에서 $e_{\sigma,1} - e_{\mu,1} = 0.18$ 이고, $e_{\mu,1}$ 을 0.02 에서 0.01 로 줄인 Case 10 에서는 그 차이가 0.19 로 커진다.

Table 8 의 실측 NU 에서 목표 $T = 0.5$ %p 를 보장하는 정확도 사양을 구한다. 실측 NU 의 $Q_{0.95}$ 는 정렬한 넷째 값 3.5 % 와 다섯째 값 4.0 % 사이를 0.8 로 보간한 3.9 % 이다. $B_\mu = 0.02$ 이면 식 (27) 로 $B_\sigma$ 의 최댓값은 $0.5 \times 0.98 / 3.9 - 0.02 = 0.1056$ 이고, 식 (28) 로 $`B_{\sigma^2,\mathrm{max}} = 0.200122\ldots`$, 반올림하여 0.2001 이다. 뒤의 계산에는 반올림 전의 값을 쓴다. $B_\sigma$ 와 $`B_{\sigma^2}`$ 를 이 최댓값으로 둔다. $B_\mu = 0.02$ 는 $T / (A_q + T) = 0.5 / 4.4 = 0.1136$ 이하이므로, 식 (27) 을 만족하는 $B_\sigma$ 가 있다.

Table 11. Error bound check of the example models ($B_\mu = 0.02$, $B_\sigma = 0.1056$)

| Model    | Max $\lvert e_{\mu,i} \rvert$ | Max $\lvert e_{\sigma,i} \rvert$ | Within both bounds | $D^{(m)}$ (%p) |
| :------: | :---------------------------: | :------------------------------: | :----------------: | :------------: |
| Baseline | 0.03                          | 0.25                             | No                 | 0.8059         |
| Proposed | 0.02                          | 0.08                             | Yes                | 0.2254         |

- Proposed Model 은 두 상한 안에 있다. 식 (23) 으로 $D^{(p)} \le 0.5$ %p 가 보장되고, 실제 $D^{(p)}$ 는 0.2254 %p 이다. 분산 RPE 의 최대 크기도 0.1664 로 $B_{\sigma^2} = 0.2001$ 이내이므로, 식 (33) 으로 $\Delta D \le 0.5 - 0.8059 = -0.3059$ %p 이고 실제 $\Delta D$ 는 -0.5805 %p 이다.
- 반올림 전의 $`B_{\sigma^2} = 0.200122\ldots`$ 를 식 (35) 에 바로 넣으면 $D^{(p)} \le 0.4804$ %p, $\Delta D \le 0.4804 - 0.8059 = -0.3255$ %p 이다. 식 (23) 의 0.5 %p 와 식 (33) 의 -0.3059 %p 보다 작은 상한이다.
- 식 (37) 로 $T = 0.5$ %p 에서 직접 구하면 $t = 0.5 / 3.9 = 0.1282$ 이고, 과대예측의 값은 $0.98^2 \times 1.1282^2 - 1 = 0.2224$, 과소예측의 값은 $1 - 1.02^2 \times 0.8718^2 = 0.2093$ 이다. 작은 쪽인 $`B_{\sigma^2,\mathrm{max}} = 0.2093`$ 은 식 (28) 의 0.2001 보다 크다.
- Baseline Model 은 두 상한을 모두 넘는다. 평균 두께 RPE 의 최대 크기 0.03 은 $B_\mu = 0.02$ 보다, 표준편차 RPE 의 최대 크기 0.25 는 $B_\sigma = 0.1056$ 보다 크다. $D^{(b)}$ 는 0.8059 %p 로 목표보다 크다.

위의 두 NU Upper Bound 를 $A$ 로 두고, 식 (30) 으로 $`I_{\mathrm{min}}`$ 을, 식 (32) 로 $R$ 의 하한을 구하면 아래 Table 12 이다.

Table 12. Guaranteed Minimum Improvement of the example ($D^{(b)} = 0.8059$ %p)

| NU Upper Bound | $A$ (%p) | $I_{\mathrm{min}}$ (%p) | Lower bound of $R$ (%) |
| :------------: | :------: | :---------------------: | :--------------------: |
| Eq. (23)       | 0.5000   | 0.3059                  | 38.0                   |
| Eq. (35)       | 0.4804   | 0.3255                  | 40.4                   |

- 두 $`I_{\mathrm{min}}`$ 이 모두 양수이므로, Table 7 에서 Proposed Model 의 개선이 보장된다.
- 실제 $`I_{\mathrm{combined}}`$ 는 0.5805 %p, 실제 $R$ 는 72.0 % 로 (Table 10) 두 하한보다 크다.
- 식 (35) 의 $A$ 가 더 작으므로 $`I_{\mathrm{min}}`$ 은 0.0196 %p 더 크다.

## 8. Application

- Model 의 개선을 판정하려면 두 model 의 예측과 실측을 같은 sample wafer 의 같은 측정 위치에서 얻어야 한다 ([꼭지 4](#4-assumptions)). 정확도 사양을 사전에 정할 때는 Proposed Model 의 예측이 필요 없다.
- Within-Wafer 요인만 개선하는 경우, 표준편차 RPE 를 줄이는 비율에는 $D^{(p)}$ 를 가장 작게 하는 값이 있고, 그 값은 $q$ 에 따라 다를 수 있다. 계산은 [Appendix E](#appendix-e-within-wafer-improvement-nu-ape-quantile-and-guaranteed-minimum-improvement) 에 있다.
- 요인 조합의 효과는 가상 조합의 효과이므로 ([꼭지 4](#4-assumptions)), 실제 개선 방향을 정하기 전에 그 요인을 바꾼 model 을 다시 학습하여 $D^{(p)}$ 를 확인한다.
- 정확도 사양에 필요한 data 는 목표에 따라 다르다. NU APE $q$ 분위수의 목표 최대값을 보장하는 사양은 실측 NU 만으로 정하며, $B_\sigma$ 는 식 (27), $`B_{\sigma^2}`$ 는 식 (28) 또는 식 (37) 로 구한다 ([6.5](#65-nu-upper-bound), [6.6](#66-guaranteed-minimum-improvement)). 개선까지 보장하는 사양에는 Baseline Model 의 $D^{(b)}$ 도 필요하다.
- 반도체 wafer 의 증착두께 예측 model 에 이 문서의 방법을 적용한 예는 [NU Prediction Model Improvement: Case Study](nu-prediction-model-improvement-case-study-ko.md) 에 있다.

## References

<a id="ref-1"></a>
[1] Hyndman, R. J., & Fan, Y. (1996). [Sample Quantiles in Statistical Packages](https://doi.org/10.1080/00031305.1996.10473566). *The American Statistician*, 50(4), 361–365.<br>
<a id="ref-2"></a>
[2] yRocket. [Shapley Decomposition](https://github.com/ykim2718/Math/blob/main/Shapley-Decomposition/shapley-decomposition-ko.md). GitHub.<br>
<a id="ref-3"></a>
[3] Wikipedia. [Upper and lower bounds](https://en.wikipedia.org/wiki/Upper_and_lower_bounds).

---

## Appendix A. Terminology

### A.1 Glossary

- **APC**: 측정값으로 다음 공정의 조건을 조정하는 공정 제어.
- **APE**: 예측값과 실측값의 차이의 절대값.
- **Baseline Model**: 비교의 기준으로 고정한 예측 model.
- **Between-Wafer**: wafer 사이의 변동. Wafer 마다 구한 평균 두께 $\mu_i$ 가 $i$ 에 따라 달라지는 성분.
- **Guaranteed Minimum Improvement**: 식 (30) 의 $`I_{\mathrm{min}} = D^{(b)} - A`$. 정한 RPE 상한을 만족하는 Proposed Model 이 보장하는 전체 개선 효과 $`I_{\mathrm{combined}}`$ 의 하한이며, 이 문서에서 붙인 이름이다.
- **NU**: 한 wafer 의 두께 표준편차를 평균 두께로 나눈 값. 백분율로 적을 때는 100 을 곱한다.
- **NU Upper Bound**: 식 (23) 의 우변. NU APE $q$ 분위수 $D^{(m)}$ 의 상한이며, 이 문서에서 붙인 이름이다. 분산 RPE 의 상한에서 직접 구하면 식 (35) 의 우변이다.
- **Proposed Model**: Baseline Model 과 비교하는 예측 model.
- **RPE**: 예측값에서 실측값을 뺀 차이를 실측값으로 나눈 값.
- **Shapley decomposition**: 여러 요인이 함께 만든 변화를 모든 투입 순서에 대한 한계 기여의 평균으로 요인별로 나누는 방법 [[2](#ref-2)]. 이 문서의 적용은 [Appendix C](#appendix-c-shapley-contributions-of-the-improvement-factors) 에 있다.
- **Sharp Upper Bound**: 주어진 조건을 만족하는 모든 경우에 성립하면서, 그 조건 안에서 등호가 성립하는 경우가 있어 더 줄일 수 없는 상한.
- **Within-Wafer**: 한 wafer 안의 변동. 측정 위치 $j$ 에 따라 달라지는 공간 변동 성분 $s_{ij}$.

### A.2 Abbreviations

- **APC**: advanced process control
- **APE**: absolute prediction error (절대예측오차)
- **NU**: Non-Uniformity
- **RPE**: relative prediction error (상대예측오차)

### A.3 Symbol Pronunciation

- $\hat{y}$: 영어로 "y hat", 한국어로 "와이 햇" 이라 읽는다.
- $B_\mu$: 영어로 "B mu", 한국어로 "비 뮤" 라 읽는다.
- $B_\sigma$: 영어로 "B sigma", 한국어로 "비 시그마" 라 읽는다.
- $B_{\sigma^2}$: 영어로 "B sigma squared", 한국어로 "비 시그마 제곱" 이라 읽는다.
- $\sum$: 영어로 "sum", 한국어로 "시그마" 라 읽는다.
- $\phi$: 영어로 "phi", 한국어로 "파이" 라 읽는다.
- $\lvert x \rvert$: 영어로 "absolute value of x", 한국어로 "x 의 절대값" 이라 읽는다.
- $\in$: 영어로 "element of", 한국어로 "속한다" 라 읽는다.
- $\Rightarrow$: 영어로 "implies", 한국어로 "이면" 이라 읽는다.
- $\iff$: 영어로 "if and only if", 한국어로 "동치" 라 읽는다.
- $:=$: 영어로 "is defined as", 한국어로 "로 정의한다" 라 읽는다.

## Appendix B. Derivation

### B.1 NU Prediction Error in the Relative Errors

식 (15) 와 식 (16) 을 예측값에 대해 풀면 아래이다.

<a id="eq-b1"></a>

```math
\hat{\mu}_i^{(m)} = \mu_i \left( 1 + e_{\mu,i}^{(m)} \right) \hspace{19em} (B1)
```

<a id="eq-b2"></a>

```math
\hat{\sigma}_i^{(m)} = \sigma_i \left( 1 + e_{\sigma,i}^{(m)} \right) \hspace{19em} (B2)
```

두 식을 식 (10) 에 넣고 식 (9) 를 쓰면 예측 NU 는 실측 NU 에 두 비를 곱한 값이다.

<a id="eq-b3"></a>

```math
NU_{i,\mathrm{pred}}^{(m)} = NU_{i,\mathrm{true}}\, \frac{1 + e_{\sigma,i}^{(m)}}{1 + e_{\mu,i}^{(m)}} \hspace{19em} (B3)
```

식 (B3) 을 실측 NU 로 나누고 1 을 빼면, 분모가 실측 NU 인 NU RPE 가 두 RPE 로 정리된다.

```math
\frac{NU_{i,\mathrm{pred}}^{(m)} - NU_{i,\mathrm{true}}}{NU_{i,\mathrm{true}}} = \frac{1 + e_{\sigma,i}^{(m)}}{1 + e_{\mu,i}^{(m)}} - 1 = \frac{e_{\sigma,i}^{(m)} - e_{\mu,i}^{(m)}}{1 + e_{\mu,i}^{(m)}}
```

이 식에 $NU_{i,\mathrm{true}} \gt 0$ 을 곱하고 절대값을 씌우면 식 (17) 이다.

### B.2 Combined Effect and Model Improvement

Table 4 와 식 (17) 에서 $E_{00,i} = E_i^{(b)}$, $E_{11,i} = E_i^{(p)}$ 이므로, 식 (12), (13), (19) 에서 아래이다.

```math
I_{\mathrm{combined}} = D_{00} - D_{11} = D^{(b)} - D^{(p)} = -\Delta D
```

### B.3 Error Bound

$`\max_i \lvert e_{\mu,i}^{(m)} \rvert \le B_\mu \lt 1`$ 이고 $`\max_i \lvert e_{\sigma,i}^{(m)} \rvert \le B_\sigma`$ 이면, 삼각부등식과 $`e_{\mu,i}^{(m)} \ge -B_\mu`$ 로 식 (17) 의 분자와 분모의 한계는 아래이다.

<a id="eq-b4"></a>

```math
\left| e_{\sigma,i}^{(m)} - e_{\mu,i}^{(m)} \right| \le \left| e_{\sigma,i}^{(m)} \right| + \left| e_{\mu,i}^{(m)} \right| \le B_\sigma + B_\mu \hspace{19em} (B4)
```

<a id="eq-b5"></a>

```math
1 + e_{\mu,i}^{(m)} \ge 1 - B_\mu \gt 0 \hspace{19em} (B5)
```

두 식을 식 (17) 에 넣으면 아래이다.

<a id="eq-b6"></a>

```math
E_i^{(m)} \le NU_{i,\mathrm{true}}\, \frac{B_\sigma + B_\mu}{1 - B_\mu} \hspace{19em} (B6)
```

모든 wafer 에서 값이 커지지 않으면 $Q_q$ 도 커지지 않는다. 식 (B6) 의 양변에 $Q_q$ 를 쓰고, 우변의 공통 배수를 양의 동차성 ([Appendix E.4](#e4-common-error-ratio)) 으로 $Q_q$ 밖으로 꺼낸다. 따라서 아래 식 (B7) 이 성립하며, 이 식이 식 (23) 이다.

<a id="eq-b7"></a>

```math
D^{(m)} \le \frac{B_\sigma + B_\mu}{1 - B_\mu}\, A_q \hspace{19em} (B7)
```

Model $m$ 이 모든 wafer 에서 $`\lvert e_{\mu,i}^{(m)} \rvert \le B_\mu`$, $`\lvert e_{\sigma^2,i}^{(m)} \rvert \le B_{\sigma^2}`$ 를 지키고 $0 \le B_\mu \lt 1$, $`B_{\sigma^2} \ge 0`$ 이라고 둔다.

<a id="eq-b8"></a>

```math
\sqrt{\max(1 - B_{\sigma^2},\, 0)} - 1 \le e_{\sigma,i}^{(m)} \le \sqrt{1 + B_{\sigma^2}} - 1 \hspace{19em} (B8)
```

- 식 (B8): 식 (24) 를 푼 $`e_{\sigma,i}^{(m)} = \sqrt{1 + e_{\sigma^2,i}^{(m)}} - 1`$ 은 $`e_{\sigma^2,i}^{(m)}`$ 가 커지면 커진다. 여기에 $`-B_{\sigma^2} \le e_{\sigma^2,i}^{(m)} \le B_{\sigma^2}`$ 와 $`e_{\sigma^2,i}^{(m)} \ge -1`$ 의 끝값을 넣었으며, 이 식이 식 (25) 이다.

<a id="eq-b9"></a>

```math
\left| e_{\sigma,i}^{(m)} \right| \le \max \left\lbrace 1 - \sqrt{\max(1 - B_{\sigma^2},\, 0)},\ \sqrt{1 + B_{\sigma^2}} - 1 \right\rbrace = B_\sigma \hspace{19em} (B9)
```

- 식 (B9): 식 (B8) 의 두 한계 가운데 크기가 큰 값이 $B_\sigma$ 이며, 아래 세 경우로 나누면 식 (26) 이다. 따라서 분산 RPE 의 상한 $`B_{\sigma^2}`$ 를 지키면 표준편차 RPE 의 상한 $B_\sigma$ 도 지켜져, 식 (B7) 을 쓸 수 있다.
    - $`B_{\sigma^2} \le 1`$: $`(\sqrt{1 + B_{\sigma^2}} + \sqrt{1 - B_{\sigma^2}})^2 = 2 + 2 \sqrt{1 - B_{\sigma^2}^2} \le 4`$ 에서 $`\sqrt{1 + B_{\sigma^2}} - 1 \le 1 - \sqrt{1 - B_{\sigma^2}}`$ 이므로 $`1 - \sqrt{1 - B_{\sigma^2}}`$ 이다.
    - $`1 \lt B_{\sigma^2} \le 3`$: 과소예측의 크기는 1 이다. 과대예측의 크기는 $`\sqrt{1 + B_{\sigma^2}} - 1 = 1`$, 곧 $`B_{\sigma^2} = 3`$ 에서 1 이 되므로 3 이 경계값이고, 그 이하에서 $B_\sigma$ 는 1 이다.
    - $`B_{\sigma^2} \gt 3`$: $`\sqrt{1 + B_{\sigma^2}} - 1 \gt 1`$ 이므로 $`\sqrt{1 + B_{\sigma^2}} - 1`$ 이다.

식 (13) 에 식 (B7) 을 넣으면 아래 식 (B10) 이며, 이 식이 식 (33) 이다.

<a id="eq-b10"></a>

```math
\Delta D = D^{(p)} - D^{(b)} \le \frac{B_\sigma + B_\mu}{1 - B_\mu}\, A_q - D^{(b)} \hspace{19em} (B10)
```

식 (35) 는 식 (B7) 을 거치지 않고 식 (B3) 에서 바로 구한다. 식 (24) 에서 $`1 + e_{\sigma,i}^{(m)} = \sqrt{1 + e_{\sigma^2,i}^{(m)}}`$ 이므로, 식 (B3) 의 두 NU 의 비는 $`\sqrt{1 + e_{\sigma^2,i}^{(m)}} / (1 + e_{\mu,i}^{(m)})`$ 이다. 이 비는 $`e_{\sigma^2,i}^{(m)}`$ 가 커지면 커지고 $`e_{\mu,i}^{(m)}`$ 가 커지면 작아지므로, 두 RPE 의 끝값을 넣으면 아래 식 (B11) 이다.

<a id="eq-b11"></a>

```math
\frac{\sqrt{\max(1 - B_{\sigma^2},\, 0)}}{1 + B_\mu} \le \frac{NU_{i,\mathrm{pred}}^{(m)}}{NU_{i,\mathrm{true}}} \le \frac{\sqrt{1 + B_{\sigma^2}}}{1 - B_\mu} \hspace{19em} (B11)
```

식 (B11) 에서 1 을 뺀 값의 크기는 두 끝값에서 구한 크기 가운데 큰 쪽을 넘지 않는다.

<a id="eq-b12"></a>

```math
E_i^{(m)} = NU_{i,\mathrm{true}} \left| \frac{NU_{i,\mathrm{pred}}^{(m)}}{NU_{i,\mathrm{true}}} - 1 \right| \le NU_{i,\mathrm{true}}\, \max \left\lbrace \frac{\sqrt{1 + B_{\sigma^2}}}{1 - B_\mu} - 1,\ 1 - \frac{\sqrt{\max(1 - B_{\sigma^2},\, 0)}}{1 + B_\mu} \right\rbrace \hspace{19em} (B12)
```

식 (B7) 과 같이 식 (B12) 의 양변에 $Q_q$ 를 쓰고 공통 배수를 $Q_q$ 밖으로 꺼내면 식 (35) 이다.

- **Comparison with Eq. (B7)**: 식 (35) 에서 max 의 두 값은 아래처럼 모두 $(B_\sigma + B_\mu) / (1 - B_\mu)$ 이하이므로, 식 (35) 의 우변은 식 (26) 의 $B_\sigma$ 를 넣은 식 (B7) 의 우변보다 작거나 같다.
    - 첫째 값: $`(\sqrt{1 + B_{\sigma^2}} - 1 + B_\mu) / (1 - B_\mu)`$ 이고, 식 (B9) 에서 $`\sqrt{1 + B_{\sigma^2}} - 1 \le B_\sigma`$ 이다.
    - 둘째 값: $`(1 - \sqrt{\max(1 - B_{\sigma^2},\, 0)} + B_\mu) / (1 + B_\mu)`$ 이고, 식 (B9) 에서 $`1 - \sqrt{\max(1 - B_{\sigma^2},\, 0)} \le B_\sigma`$ 이며 분모는 $1 - B_\mu$ 이상이다.
- **Sharp Upper Bound**: 모든 wafer 의 두 RPE 가 max 의 큰 쪽 값을 만드는 끝값이면, 식 (B12) 와 식 (35) 의 등호가 성립한다. 첫째 값이면 $`e_{\sigma^2,i}^{(m)} = B_{\sigma^2}`$, $`e_{\mu,i}^{(m)} = -B_\mu`$ 이고, 둘째 값이면 $`e_{\sigma^2,i}^{(m)} = -\min(B_{\sigma^2}, 1)`$, $`e_{\mu,i}^{(m)} = B_\mu`$ 이다. 그러므로 같은 조건에서 이보다 작은 상한은 없다.

식 (37) 은 식 (35) 의 우변을 $T$ 이하로 두고 양변을 $A_q$ 로 나누어 구한다. Max 의 두 값이 모두 식 (36) 의 $t$ 이하여야 하므로, 두 부등식을 $`B_{\sigma^2}`$ 에 대해 푼다.

<a id="eq-b13"></a>

```math
\frac{\sqrt{1 + B_{\sigma^2}}}{1 - B_\mu} - 1 \le t \iff B_{\sigma^2} \le (1 - B_\mu)^2 (1 + t)^2 - 1 \hspace{19em} (B13)
```

<a id="eq-b14"></a>

```math
1 - \frac{\sqrt{\max(1 - B_{\sigma^2},\, 0)}}{1 + B_\mu} \le t \iff B_{\sigma^2} \le 1 - (1 + B_\mu)^2 (1 - t)^2, \quad 0 \le t \lt 1 \hspace{19em} (B14)
```

- $0 \le t \lt 1$ 이면 두 조건을 모두 만족해야 하므로, 두 우변 가운데 작은 쪽이 $`B_{\sigma^2,\mathrm{max}}`$ 이다. $t \ge 1$ 이면 식 (B14) 의 좌변은 1 을 넘지 않아 언제나 $t$ 이하이므로, 식 (B13) 만 남는다.
- $`B_{\sigma^2} \ge 0`$ 이려면 식 (B13) 에서 $(1 - B_\mu)(1 + t) \ge 1$, 곧 $B_\mu \le t / (1 + t) = T / (A_q + T)$ 이어야 한다. 이때 $B_\mu \le t / (1 - t)$ 이므로 식 (B14) 의 우변도 0 이상이다.

### B.4 Sharp Upper Bound

> **Definition: Sharp Upper Bound**<br>
> 집합 $S$ 의 모든 $x$ 에서 함수 $g(x)$ 가 실수 $C$ 이하이고, 등호가 성립하는 $x^{\ast}$ 가 $S$ 안에 하나 이상 있으면, $C$ 를 $S$ 에서 $g$ 의 Sharp Upper Bound 라 한다. $S$ 는 주어진 조건을 만족하는 $x$ 의 집합이다.
>
> <a id="eq-b15"></a>
>
> ```math
> g(x) \le C \quad \mathrm{for\ all}\ x \in S \hspace{19em} (B15)
> ```
>
> <a id="eq-b16"></a>
>
> ```math
> g(x^{\ast}) = C \quad \mathrm{for\ some}\ x^{\ast} \in S \hspace{19em} (B16)
> ```

이 정의는 함수의 상한에 대한 일반 정의이다 [[3](#ref-3)]. 식 (B15) 는 $C$ 가 상한이라는 조건이고, 식 (B16) 은 그 상한을 더 줄일 수 없게 하는 조건이다. $C$ 보다 작은 값은 $`g(x^{\ast}) = C`$ 보다 작아 $`x^{\ast}`$ 에서 식 (B15) 를 어기므로 상한이 아니다.

일반 함수의 예는 아래 Table B1 이다.

Table B1. Upper bounds of two functions

| $g(x)$        | $S$             | $C$ | Eq. (B15)           | Eq. (B16)           | Sharp |
| :-----------: | :-------------: | :-: | :-----------------: | :-----------------: | :---: |
| $x^2$         | $0 \le x \le 2$ | 5   | Yes                 | No                  | No    |
| $x^2$         | $0 \le x \le 2$ | 4   | Yes                 | Yes, $x^{\ast} = 2$ | Yes   |
| $x^2$         | $0 \le x \le 2$ | 3   | No, $2^2 = 4 \gt 3$ | -                   | -     |
| $x / (1 + x)$ | $x \ge 0$       | 1   | Yes                 | No                  | No    |

- $x^2$: 5 는 상한이지만 4 로 줄일 수 있고, 4 는 $x = 2$ 에서 등호가 성립하므로 더 줄일 수 없다. 3 은 상한이 아니다.
- $x / (1 + x)$: $x$ 가 커지면 1 에 가까워지므로 1 보다 작은 상한은 없지만, 1 이 되는 $x$ 는 없다. 그러므로 1 은 가장 작은 상한 (least upper bound) 이면서 식 (B16) 을 만족하지 않는다. Sharp Upper Bound 는 언제나 가장 작은 상한이지만, 그 역은 성립하지 않는다.

이 문서에서 $x$ 는 모든 wafer 의 두 RPE, $S$ 는 두 RPE 의 상한을 지키는 경우의 집합, $g$ 는 $D^{(m)}$ 이다. [꼭지 7](#7-worked-example) 의 값 ($A_q = 3.9$ %, $q = 0.95$) 을 넣으면 아래 Table B2 이다.

Table B2. Sharpness of the two NU Upper Bounds in the example

| NU Upper Bound | Given bounds                            | Value (%p) | RPEs that reach it                                         | Sharp |
| :------------: | :-------------------------------------: | :--------: | :--------------------------------------------------------: | :---: |
| Eq. (23)       | $B_\mu = 0.02$, $B_\sigma = 0.1056$     | 0.5000     | $e_{\mu,i}^{(m)} = -0.02$, $e_{\sigma,i}^{(m)} = 0.1056$   | Yes   |
| Eq. (23)       | $B_\mu = 0.02$, $B_{\sigma^2} = 0.2001$ | 0.5000     | None                                                       | No    |
| Eq. (35)       | $B_\mu = 0.02$, $B_{\sigma^2} = 0.2001$ | 0.4804     | $e_{\mu,i}^{(m)} = 0.02$, $e_{\sigma^2,i}^{(m)} = -0.2001$ | Yes   |

- **Given conditions**: 같은 식 (23) 도 $B_\sigma$ 가 주어지면 Sharp Upper Bound 이고, $`B_{\sigma^2}`$ 가 주어지면 아니다. $`B_{\sigma^2} = 0.2001`$ 이면 식 (B8) 에서 $`e_{\sigma,i}^{(m)}`$ 의 최댓값은 0.0955 이므로, 등호에 필요한 0.1056 이 될 수 없다.
- **Equality**: 식 (35) 의 값 0.4804 %p 는 모든 wafer 가 Table B2 의 두 RPE 를 가질 때의 $D^{(m)}$ 이다. $`e_{\sigma^2,i}^{(m)} = -0.2001`$ 은 $`e_{\sigma,i}^{(m)} = -0.1056`$ 이므로 $3.9 \times \lvert -0.1056 - 0.02 \rvert / 1.02 = 0.4804$ %p 이다. 일반식의 등호 조건은 [Appendix B.3](#b3-error-bound) 에 있다.
- **Gap to the actual value**: Sharp Upper Bound 는 조건을 만족하는 경우 가운데 가장 큰 값이며, 한 model 의 실제 값이 그 근처라는 뜻은 아니다. Table 11 의 Proposed Model 은 두 상한을 지키지만 $D^{(p)}$ 는 0.2254 %p 이다.

## Appendix C. Shapley Contributions of the Improvement Factors

Table 4 의 Case 10 과 Case 01 은 두 model 의 RPE 를 섞은 가상 조합이다. 여기서는 섞지 않고, model 마다 NU APE $q$ 분위수를 평균 두께 예측오차와 표준편차 예측오차의 기여로 나눈 뒤 두 model 을 견준다. 기준은 두 RPE 가 0 인 참값이며, 식 (18) 에서 $F_i(0, 0) = 0$ 이다.

Model $m$ 의 평균 두께 예측만 틀린 경우와 표준편차 예측만 틀린 경우의 NU APE $q$ 분위수는 아래이다.

<a id="eq-c1"></a>

```math
D_\mu^{(m)} := Q_q \left( {\lbrace F_i(e_{\mu,i}^{(m)}, 0) \rbrace}_{i=1}^{M} \right) \hspace{19em} (C1)
```

<a id="eq-c2"></a>

```math
D_\sigma^{(m)} := Q_q \left( {\lbrace F_i(0, e_{\sigma,i}^{(m)}) \rbrace}_{i=1}^{M} \right) \hspace{19em} (C2)
```

Shapley decomposition [[2](#ref-2)] 으로 참값에서 model $m$ 까지의 변화 $D^{(m)}$ 를 두 요인에 나눈다. 각 기여는 두 투입 순서에서의 한계 기여의 평균이다.

<a id="eq-c3"></a>

```math
\phi_\mu^{(m)} := \frac{1}{2}\left[ D_\mu^{(m)} + \left( D^{(m)} - D_\sigma^{(m)} \right) \right] \hspace{19em} (C3)
```

<a id="eq-c4"></a>

```math
\phi_\sigma^{(m)} := \frac{1}{2}\left[ D_\sigma^{(m)} + \left( D^{(m)} - D_\mu^{(m)} \right) \right] \hspace{19em} (C4)
```

- 두 기여의 합은 $D^{(m)}$ 이며, 두 요인의 상호작용 효과 $D^{(m)} - D_\mu^{(m)} - D_\sigma^{(m)}$ 은 반씩 나뉜다 [[2](#ref-2)].

<a id="eq-c5"></a>

```math
\phi_\mu^{(m)} + \phi_\sigma^{(m)} = D^{(m)} \hspace{19em} (C5)
```

식 (14) 와 식 (C5) 에서 $R = (D^{(b)} - D^{(p)}) / D^{(b)}$ 이므로, $D^{(b)} \gt 0$ 일 때 $R$ 는 $\sigma$ 개선의 기여와 $\mu$ 개선의 기여로 나뉜다.

<a id="eq-c6"></a>

```math
R = \underbrace{\frac{\phi_\sigma^{(b)} - \phi_\sigma^{(p)}}{D^{(b)}}}_{\sigma\ \text{contribution}} + \underbrace{\frac{\phi_\mu^{(b)} - \phi_\mu^{(p)}}{D^{(b)}}}_{\mu\ \text{contribution}} \hspace{19em} (C6)
```

- 각 항은 그 요인의 Shapley 기여의 감소량 $\phi^{(b)} - \phi^{(p)}$ 를 Baseline Model 의 NU APE $q$ 분위수 $D^{(b)}$ 로 나눈 값이다.
- Table 4 의 조합으로 $\Delta D$ 를 직접 나누면 두 model 을 섞은 Case 10, 01 을 거치므로, 그 기여는 식 (C6) 의 두 항과 일반적으로 다르다.
- 오차 상쇄 때문에 $\phi_\mu^{(m)} \ge 0$, $\phi_\sigma^{(m)} \ge 0$ 이 보장되지 않으므로, 식 (C6) 의 각 항은 음수이거나 100 % 를 넘을 수 있다.

표준편차 요인에 대한 아래 세 값은 일반적으로 서로 다르다. 식 (C6) 의 $\sigma$ 기여가 크다는 것만으로 표준편차 예측 개선이 성능 향상의 원인이라고 판단하지 않는다.

Table C1. Three quantities for the standard deviation factor

| Quantity                | Expression                                   | Meaning                                                                                 |
| :---------------------: | :------------------------------------------: | :-------------------------------------------------------------------------------------: |
| Model 별 오차 기여      | $\phi_\sigma^{(m)}$                          | $D^{(m)}$ 가운데 표준편차 예측오차의 Shapley 기여                                       |
| Model 간 오차 감소 기여 | $\phi_\sigma^{(b)} - \phi_\sigma^{(p)}$      | 식 (C6) 의 $\sigma$ 항의 분자                                                           |
| 표준편차 오차 제거 효과 | $D^{(m)} - D_\mu^{(m)}$                      | 표준편차 오차만 0 으로 둔 가상 효과이며, 달성 가능하거나 최대인 개선량이 아니다         |

## Appendix D. Representative NU of Multiple Wafers

[5.1](#51-comparison) 의 $NU_{\mathrm{rep}}$ 를 정의하고, wafer 별 NU 의 산술평균과 견준다.

### D.1 Definition

$M$ 개 wafer 의 평균 두께 $\mu_i$ 와 두께 표준편차 $\sigma_i$ 의 평균은 아래이다.

<a id="eq-d1"></a>

```math
\bar{\mu} := \frac{1}{M} \sum_{i=1}^{M} \mu_i \hspace{19em} (D1)
```

<a id="eq-d2"></a>

```math
\bar{\sigma} := \frac{1}{M} \sum_{i=1}^{M} \sigma_i \hspace{19em} (D2)
```

> **Definition: Representative NU**<br>
> $M$ 개 wafer 의 대표 NU 는 두께 표준편차의 평균을 평균 두께의 평균으로 나눈 값이다.
> <a id="eq-d3"></a>
>
> ```math
> NU_{\mathrm{rep}} := \frac{\bar{\sigma}}{\bar{\mu}} = \frac{\sum_{i=1}^{M} \sigma_i}{\sum_{i=1}^{M} \mu_i} \hspace{19em} (D3)
> ```

### D.2 Relationship with the NU Arithmetic Mean

Wafer 별 NU $NU_i = \sigma_i / \mu_i$ 의 산술평균은 아래이다.

<a id="eq-d4"></a>

```math
NU_{\mathrm{avg}} := \frac{1}{M} \sum_{i=1}^{M} \frac{\sigma_i}{\mu_i} \hspace{19em} (D4)
```

$\sigma_i = \mu_i\, NU_i$ 를 식 (D3) 에 넣으면, 대표 NU 는 평균 두께를 weight 로 한 NU 가중평균이다.

<a id="eq-d5"></a>

```math
NU_{\mathrm{rep}} = \sum_{i=1}^{M} w_i\, NU_i \hspace{19em} (D5)
```

<a id="eq-d6"></a>

```math
w_i := \frac{\mu_i}{\sum_{k=1}^{M} \mu_k} \hspace{19em} (D6)
```

공분산을 분모 $M$ 으로 정의하면 식 (D4) 와 식 (D5) 에서 아래이다.

<a id="eq-d7"></a>

```math
NU_{\mathrm{rep}} = NU_{\mathrm{avg}} + \frac{\mathrm{Cov}(\mu, NU)}{\bar{\mu}} \hspace{19em} (D7)
```

그러므로 $NU_{\mathrm{rep}} = NU_{\mathrm{avg}} \iff \mathrm{Cov}(\mu, NU) = 0$ 이며, 모든 wafer 의 평균 두께가 같은 경우는 그 한 예이다.

### D.3 Application to Model Evaluation

Baseline Model 과 Proposed Model 에 같은 식을 쓰면 아래이다. 실측 대표 NU $NU_{\mathrm{rep,true}}$ 는 식 (D3) 이고, $\overline{\hat{\sigma}}^{(m)}$ 와 $\overline{\hat{\mu}}^{(m)}$ 는 예측값으로 구한 식 (D2) 와 식 (D1) 이다.

<a id="eq-d8"></a>

```math
NU_{\mathrm{rep,pred}}^{(m)} := \frac{\overline{\hat{\sigma}}^{(m)}}{\overline{\hat{\mu}}^{(m)}} \hspace{19em} (D8)
```

<a id="eq-d9"></a>

```math
E_{\mathrm{NU,rep}}^{(m)} := \left| NU_{\mathrm{rep,pred}}^{(m)} - NU_{\mathrm{rep,true}} \right| \hspace{19em} (D9)
```

- $E_{\mathrm{NU,rep}}^{(m)}$ 는 wafer 별 NU 없이, 평균 두께의 평균과 표준편차의 평균으로 구한다.
- 합산한 뒤 견주므로 식 (12) 의 $D^{(m)}$ 와 다른 지표이다 ([5.1](#51-comparison)).

## Appendix E. Within-Wafer Improvement: NU APE Quantile and Guaranteed Minimum Improvement

Within-Wafer 예측 성능만 개선되는 가상 시나리오에서, 표준편차 RPE 의 감소율과 NU APE $q$ 분위수 $D^{(p)} = Q_q(\lbrace E_i^{(p)} \rbrace)$ 의 개선 사이의 관계를 정하고, 같은 시나리오의 simulated test dataset 으로 식 (33) 을 확인한다.

### E.1 Notation and Assumptions

Table E1. Symbols of Appendix E

| Symbol                | Meaning                                                 |
| :-------------------: | :-----------------------------------------------------: |
| $e_{\mu,i}$           | wafer $i$ 의 평균 두께 RPE (두 model 공통)              |
| $e_{\sigma,i}^{(b)}$  | wafer $i$ 의 Baseline 표준편차 RPE                      |
| $e_{\sigma,i}^{(p)}$  | wafer $i$ 의 Proposed 표준편차 RPE                      |
| $R_\sigma$            | 표준편차 RPE 감소율 (모든 wafer 공통)                   |
| $k_i$                 | wafer $i$ 의 오차 비율 $e_{\mu,i} / e_{\sigma,i}^{(b)}$ |
| $R_\sigma^{\ast}$     | 공통 $k$ 에서 $D^{(p)}$ 를 최소화하는 $R_\sigma$        |
| $R_{\sigma,i}^{\ast}$ | wafer $i$ 의 NU APE 를 최소화하는 $R_\sigma$            |
| $R_{\sigma,q}^{\ast}$ | wafer 별 $k_i$ 에서 $D^{(p)}$ 를 최소화하는 $R_\sigma$  |
| $m_\mu$               | Baseline Model 의 $e_{\mu,i}$ 분포의 평균               |
| $s_\mu$               | Baseline Model 의 $e_{\mu,i}$ 분포의 표준편차           |
| $m_\sigma$            | Baseline Model 의 $e_{\sigma,i}^{(b)}$ 분포의 평균      |
| $s_\sigma$            | Baseline Model 의 $e_{\sigma,i}^{(b)}$ 분포의 표준편차  |

- 평균 두께 RPE 가 고정된 개선 시나리오를 가정한다.

<a id="eq-e1"></a>

```math
e_{\mu,i}^{(p)} = e_{\mu,i}^{(b)} = e_{\mu,i} \hspace{19em} (E1)
```

- 모든 wafer 에 같은 $R_\sigma$ 를 쓰는 가상 시나리오이며, 실제 model 에서 성립한다는 보장은 없다. Wafer 마다 감소율이 다르면 식 (E4) 에 wafer 별 감소율을 넣어 $Q_q$ 를 구한다.
- 표준편차 RPE 는 반대 부호로 전환되지 않는다 ($0 \le R_\sigma \le 1$).
- $D^{(b)} \gt 0$ 이다. $k_i$ 를 쓰는 E.4 와 E.5 에서는 $e_{\sigma,i}^{(b)} \ne 0$ 이다.
- 표준편차의 예측 개선이 Within-Wafer 공간 변동 성분 전체의 예측 개선을 보장하지는 않는다.

### E.2 Standard Deviation Prediction Error Reduction

$e_{\sigma,i}^{(b)} \ne 0$ 인 wafer 에서 $R_\sigma$ 는 아래 감소율이다.

<a id="eq-e2"></a>

```math
R_\sigma := 1 - \frac{\left| e_{\sigma,i}^{(p)} \right|}{\left| e_{\sigma,i}^{(b)} \right|} \hspace{19em} (E2)
```

표준편차 RPE 의 부호는 바뀌지 않으므로 ([E.1](#e1-notation-and-assumptions)), 식 (E2) 를 $e_{\sigma,i}^{(p)}$ 에 대해 풀면 아래이다. $e_{\sigma,i}^{(b)} = 0$ 인 wafer 에도 이 식을 써서 개선 시나리오를 정한다.

<a id="eq-e3"></a>

```math
e_{\sigma,i}^{(p)} = (1 - R_\sigma)\, e_{\sigma,i}^{(b)}, \quad R_\sigma \in [0, 1] \hspace{19em} (E3)
```

$R_\sigma = 0$ 이면 $e_{\sigma,i}^{(p)} = e_{\sigma,i}^{(b)}$ 이고 식 (E1) 에 의해 평균 두께 RPE 도 같으므로, Proposed Model 과 Baseline Model 의 wafer 별 평균 두께, 표준편차, NU 예측값이 같다. 위치별 두께 profile $\hat{y}_{ij}^{(m)}$ 까지 같지는 않다.

### E.3 Wafer-Level NU APE and Its Quantile

식 (17) 에 식 (E1) 과 식 (E3) 을 넣으면 wafer $i$ 의 NU APE 와 그 $q$ 분위수는 $R_\sigma$ 의 함수이다.

<a id="eq-e4"></a>

```math
E_i(R_\sigma) = NU_{i,\mathrm{true}} \left| \frac{(1 - R_\sigma)\, e_{\sigma,i}^{(b)} - e_{\mu,i}}{1 + e_{\mu,i}} \right| \hspace{19em} (E4)
```

<a id="eq-e5"></a>

```math
D(R_\sigma) := Q_q \left( {\lbrace E_i(R_\sigma) \rbrace}_{i=1}^{M} \right) \hspace{19em} (E5)
```

<a id="eq-e6"></a>

```math
D^{(b)} = D(0), \qquad D^{(p)} = D(R_\sigma) \hspace{19em} (E6)
```

<a id="eq-e7"></a>

```math
R = 1 - \frac{D(R_\sigma)}{D(0)} \hspace{19em} (E7)
```

$E_i^{(b)} = E_i(0)$, $E_i^{(p)} = E_i(R_\sigma)$ 이며, $e_{\sigma,i}^{(b)} = 0$ 인 wafer 도 포함한다.

### E.4 Common Error Ratio

모든 wafer 에서 $k_i = k$ ($k \ne 1$) 이면 $e_{\mu,i} = k\, e_{\sigma,i}^{(b)}$ 이다. 이것을 식 (E4) 에 넣고 $E_i(R_\sigma)$ 를 $E_i(0)$ 로 나누면, 공통인 $NU_{i,\mathrm{true}}\, \lvert e_{\sigma,i}^{(b)} \rvert / (1 + e_{\mu,i})$ 가 약분된다.

<a id="eq-e8"></a>

```math
E_i^{(p)} = \frac{\left| 1 - R_\sigma - k \right|}{\left| 1 - k \right|}\, E_i^{(b)} \hspace{19em} (E8)
```

모든 wafer 의 오차에 같은 수를 곱하므로, $Q_q$ 의 양의 동차성 $Q_q(cX) = c\, Q_q(X)$ ($c \ge 0$) 에 의해 아래이다.

<a id="eq-e9"></a>

```math
D^{(p)} = \frac{\left| 1 - R_\sigma - k \right|}{\left| 1 - k \right|}\, D^{(b)} \hspace{19em} (E9)
```

<a id="eq-e10"></a>

```math
R = 1 - \frac{\left| 1 - R_\sigma - k \right|}{\left| 1 - k \right|} \hspace{19em} (E10)
```

식 (E10) 에 $q$ 가 없으므로 $R$ 는 $q$ 와 무관하다. 식 (E9) 의 $D^{(p)}$ 는 $R_\sigma$ 의 1 차 함수의 절대값이므로, $[0, 1]$ 에서 최소화하는 감소율은 아래이다.

<a id="eq-e11"></a>

```math
R_\sigma^{\ast} = \min\left( 1, \max(0, 1 - k) \right) \hspace{19em} (E11)
```

Table E2. $D^{(p)}$ over $R_\sigma \in [0, 1]$ by $k$

| Condition       | $D^{(p)}$                                   | $R_\sigma^{\ast}$ |
| :-------------: | :-----------------------------------------: | :---------------: |
| $k \le 0$       | 단조 감소                                   | 1                 |
| $0 \lt k \lt 1$ | $R_\sigma = 1 - k$ 까지 감소 후 증가        | $1 - k$           |
| $k \gt 1$       | 단조 증가                                   | 0                 |
| $k = 1$         | $D^{(b)} = 0$ 에서 단조 증가, $R$ 정의 불가 | 0                 |

$k = 1$ 은 E.1 의 가정 $D^{(b)} \gt 0$ 밖의 예외이다. 식 (E8) 에서 식 (E10) 까지는 쓸 수 없지만, 식 (E4) 가 $`E_i(R_\sigma) = NU_{i,\mathrm{true}}\, R_\sigma \lvert e_{\sigma,i}^{(b)} \rvert / (1 + e_{\mu,i})`$ 이므로 $D^{(p)}$ 는 $R_\sigma = 0$ 에서 가장 작다.

$R_\sigma \gt R_\sigma^{\ast}$ 에서 $D^{(p)}$ 가 다시 커지는 것은 식 (E1) 로 $e_{\mu,i}$ 를 고정하여, 식 (22) 의 상쇄가 $R_\sigma^{\ast}$ 에서 가장 크고 그 뒤로 줄기 때문이다.

특히 모든 wafer 에서 $e_{\mu,i} = 0$ ($k = 0$) 이면 아래이다.

<a id="eq-e12"></a>

```math
\Delta D = -R_\sigma\, D^{(b)} \hspace{19em} (E12)
```

<a id="eq-e13"></a>

```math
R = R_\sigma \hspace{19em} (E13)
```

이때 표준편차 RPE 감소율과 NU APE $q$ 분위수 감소율이 같다.

### E.5 Wafer-Dependent Error Ratio

$k_i$ 가 wafer 마다 다르면 최소점도 wafer 마다 다를 수 있다. $R_\sigma$ 의 범위가 $[0, 1]$ 이므로, 식 (E4) 에서 wafer $i$ 의 오차를 최소화하는 $R_\sigma$ 는 아래이다.

<a id="eq-e14"></a>

```math
R_{\sigma,i}^{\ast} := \min\left( 1, \max(0, 1 - k_i) \right) \hspace{19em} (E14)
```

최소 오차가 0 인 것은 $1 - k_i \in [0, 1]$ 인 wafer 뿐이다. 그러므로 $D^{(p)}$ 는 0 에 이르지 않을 수 있고, $R$ 는 일반적으로 $R_\sigma$ 와 일치하지 않으며, $q$ 가 바뀌면 $Q_q$ 를 정하는 wafer 가 바뀌어 $R$ 와 최소점도 달라질 수 있다. 일반적인 단일 닫힌 식을 쓰기 어려우므로, 최소점은 아래로 정의하고 $R_\sigma$ 의 격자 탐색으로 근사한다.

<a id="eq-e15"></a>

```math
R_{\sigma,q}^{\ast} = \underset{0 \le R_\sigma \le 1}{\mathrm{arg\,min}}\; D^{(p)} \hspace{19em} (E15)
```

그러므로 표준편차 RPE 를 더 줄인다고 NU APE $q$ 분위수가 늘 줄지는 않는다. 가정한 분포로 만든 test dataset 의 수치 예는 아래 Fig E1 이다.

<img src="nu-prediction-model-improvement_fig/test-dataset-validation-flow.svg" width="680" style="max-width: 100%;" alt="Fig E1">

Fig E1. Numerical illustration of the Baseline Model and the Proposed Model on a simulated test dataset

- Test dataset 은 wafer $i = 1, \dots, M$ ($M = 100$) 이며, 실측 NU 는 2 % 에서 4 % 까지의 균등분포 (seed 1) 에서 뽑는다.
- Baseline Model 의 RPE 는 $e_{\mu,i} \sim N(m_\mu, s_\mu^2)$, $e_{\sigma,i}^{(b)} \sim N(m_\sigma, s_\sigma^2)$ 에서 뽑는다. $X_i \sim$ 분포 는 wafer 마다 다른 값을 같은 분포에서 뽑는다는 표기이다.
- 정규분포는 예시를 위한 가정이며 실측 근거는 없다. 정규분포에서는 -1 이하의 값도 나올 수 있으므로, -1 이하인 RPE 는 -1 보다 큰 값이 나올 때까지 다시 뽑는다. 이 조건은 예측 평균 두께와 예측 표준편차를 양수로 유지한다.
- Proposed Model 의 RPE 는 식 (E1) 과 식 (E3) 으로 구하므로, Fig E1 과 Fig E2 는 실제 model 의 검증이 아니라 가정한 개선 시나리오의 수치 결과이다.

Fig E1 의 wafer 에 대해 $D^{(p)}$ 를 $R_\sigma$ 에 대해 그리면 아래 Fig E2 이다.

<img src="nu-prediction-model-improvement_fig/within-wafer-improvement.svg" width="700" style="max-width: 100%;" alt="Fig E2">

Fig E2. $q$ quantile of the NU APEs of the Proposed Model over the reduction rate $R_\sigma$

- 점선은 $D^{(b)}$ 이고, 화살표 끝이 닿는 점은 식 (E15) 의 $R_{\sigma,q}^{\ast}$ 근사값에서 Proposed Model 의 최소점이다.
- Fig E1 의 값과 Fig E2 는 같은 folder 의 [src/within_wafer_improvement_figure.py](src/within_wafer_improvement_figure.py) 로 계산한다. `python3 src/within_wafer_improvement_figure.py --output-folder nu-prediction-model-improvement_fig` 로 실행하며, numpy 와 matplotlib 이 필요하다. $R_{\sigma,q}^{\ast}$ 는 $R_\sigma$ 를 0.1 % 간격으로 탐색한 근사값이다.
- $q$, $M$, 오차 분포, $R_\sigma$ 를 slider 로 바꾸며 $D^{(p)}$ 를 보는 interactive chart 는 [within-wafer-improvement](https://ykim2718.github.io/Math/Statistical%20Process%20Control/NU-Prediction-Model-Improvement/within-wafer-improvement.html) 이다. 이 chart 는 자체 난수 표본을 쓰므로 같은 설정에서도 값이 Fig E1, Fig E2 와 다르다.

### E.6 Numerical Check of the Guaranteed Minimum Improvement

E.5 의 test dataset 에서 실제 $\Delta D$ 는 모든 $R_\sigma$ 에서 식 (33) 의 상한보다 작다. 이 꼭지는 수치 구현의 검산이며, 식 (33) 이 일반적으로 성립하는 근거는 [Appendix B.3](#b3-error-bound) 의 유도이다.

두 상한 $B_\mu$, $B_{\sigma^2}$ 는 식 (33) 의 조건을 만족하는 가장 작은 값인, Proposed Model 의 RPE 크기의 최댓값으로 둔다. 평균 두께 RPE 는 식 (E1) 로 고정되므로 $B_\mu$ 는 $R_\sigma$ 와 무관하고, $B_{\sigma^2}$ 는 식 (24) 에 식 (E3) 을 넣은 값이다.

<a id="eq-e16"></a>

```math
B_\mu = \max_i \left| e_{\mu,i} \right| \hspace{19em} (E16)
```

<a id="eq-e17"></a>

```math
B_{\sigma^2} = \max_i \left| \left( 1 + (1 - R_\sigma)\, e_{\sigma,i}^{(b)} \right)^2 - 1 \right| \hspace{19em} (E17)
```

$B_\mu = 0.1113$ 은 1 보다 작고, $`B_{\sigma^2}`$ 는 $R_\sigma = 0$ 에서 0.5720, $R_\sigma = 100$ % 에서 0 으로 1 이하이므로, 식 (26) 에서 $`B_\sigma = 1 - \sqrt{1 - B_{\sigma^2}}`$ 이다.

Fig E1 의 wafer 에서 실측 NU 의 $Q_{0.95}$ 는 3.897 %, $D^{(b)}$ 는 0.792 %p 이다. 이 값으로 식 (33) 의 우변과 실제 $\Delta D$ 를 구하면 아래 Table E3 이다.

Table E3. Upper bound on $\Delta D$ and actual $\Delta D$ at $q = 0.95$ ($B_\mu = 0.1113$)

| $R_\sigma$ (%) | $B_{\sigma^2}$ | Upper bound (%p) | Actual $\Delta D$ (%p) |
| :------------: | :------------: | :--------------: | :--------------------: |
| 0              | 0.5720         | 1.213            | 0.000                  |
| 25             | 0.4514         | 0.834            | -0.219                 |
| 50             | 0.3159         | 0.455            | -0.393                 |
| 75             | 0.1654         | 0.076            | -0.530                 |
| 90             | 0.0680         | -0.152           | -0.556                 |
| 100            | 0.0000         | -0.304           | -0.539                 |

- $R_\sigma = 50$ % 에서 식 (33) 의 우변은 $\left( 1 - \sqrt{1 - 0.31587} + 0.11134 \right) / (1 - 0.11134) \times 3.8975 - 0.7919 = 0.455$ %p 이고, 실제 $\Delta D$ 는 -0.393 %p 이다.

두 값을 $R_\sigma$ 에 대해 그리면 아래 Fig E3 이다.

<img src="nu-prediction-model-improvement_fig/delta-d-upper-bound.svg" width="700" style="max-width: 100%;" alt="Fig E3">

Fig E3. Upper bound on $\Delta D$ and actual $\Delta D$ over the reduction rate $R_\sigma$

- 상한은 $R_\sigma$ 가 80.0 % 이상일 때 음수이며, 이 구간에서는 실제 $\Delta D$ 를 구하지 않아도 개선이 보장된다. Guaranteed Minimum Improvement 는 상한의 부호를 바꾼 값이므로, $R_\sigma = 100$ % 에서 0.304 %p 이다.
- $R_\sigma$ 가 80 % 보다 작으면 상한은 0 이상이지만, $R_\sigma \gt 0$ 에서 실제 $\Delta D$ 는 음수이다. 식 (33) 의 우변이 음수라는 조건은 개선의 충분조건이기 때문이다 ([6.6](#66-guaranteed-minimum-improvement)).
- Seed 1 에서 1000 까지의 test dataset 1000 개에서 $R_\sigma$ 를 1 % 간격으로 바꾼 101,000 개 점 모두에서 계산한 값이 식 (33) 을 만족한다. 상한과 실제 $\Delta D$ 의 차이는 가장 작을 때 0.056 %p 이다. 이 dataset 들에서 $B_\mu$ 는 최대 0.178, $`B_{\sigma^2}`$ 는 최대 0.816 이다.

상한이 실제 $\Delta D$ 보다 큰 이유는, 상한이 모든 wafer 의 RPE 가 동시에 $B_\mu$, $B_\sigma$ 만큼 크고 상쇄되지 않는 경우의 값이기 때문이다. 실제 $D^{(p)}$ 에 식 (B4), 식 (B5), 식 (B7) 의 부등식을 차례로 적용하여 커진 값은 아래 Table E4 이다.

Table E4. Gap between the upper bound on $\Delta D$ and actual $\Delta D$ by replacement step (%p)

| $R_\sigma$ (%) | Sign cancellation, Eq. (B4) | Denominator, Eq. (B5) | Maximum over wafers, Eq. (B7) | Gap   |
| :------------: | :-------------------------: | :-------------------: | :---------------------------: | :---: |
| 0              | 0.277                       | 0.107                 | 0.829                         | 1.213 |
| 25             | 0.264                       | 0.070                 | 0.719                         | 1.053 |
| 50             | 0.200                       | 0.054                 | 0.593                         | 0.847 |
| 75             | 0.128                       | 0.016                 | 0.462                         | 0.605 |
| 90             | 0.063                       | 0.015                 | 0.326                         | 0.404 |
| 100            | 0.000                       | 0.011                 | 0.224                         | 0.235 |

- **Sign cancellation**: 실제 오차에는 $`\lvert e_{\sigma,i}^{(p)} - e_{\mu,i} \rvert`$ 가 들어가지만, 식 (B4) 는 이를 $`\lvert e_{\sigma,i}^{(p)} \rvert + \lvert e_{\mu,i} \rvert`$ 로 바꾼다. Wafer 의 84 % 에서 $`e_{\sigma,i}^{(b)}`$ 와 $`e_{\mu,i}`$ 의 부호가 같아, 실제 오차에서는 두 RPE 가 서로 상쇄된다.
- **Denominator**: 식 (B5) 는 $`1 + e_{\mu,i}`$ 를 $1 - B_\mu$ 로 바꾼다.
- **Maximum over wafers**: 식 (B7) 은 모든 wafer 의 RPE 를 $B_\mu$, $B_\sigma$ 로 두고, 여기에 실측 NU 의 $Q_q$ 를 곱한다. $R_\sigma = 0$ 에서 차이의 68 % 이다.
- $R_\sigma$ 가 커지면 $B_\sigma$ 가 줄어 차이도 작아진다. 부등식을 적용하는 순서를 바꾸면 단계별 값은 달라지지만 차이의 합은 같다. 반올림 때문에 세 값의 합은 Gap 과 0.001 %p 다를 수 있다.
- Table E3, Fig E3, Table E4 와 1000 개 dataset 의 확인은 E.5 의 [src/within_wafer_improvement_figure.py](src/within_wafer_improvement_figure.py) 를 같은 명령으로 실행하여 얻는다.

## Appendix F. Theoretical Limitations

### F.1 Improvement Factor Decomposition

[6.4](#64-improvement-factor-decomposition) 의 요인 분해가 갖는 이론적·수학적 한계는 아래이다.

Table F1. Theoretical limitations of the improvement factor decomposition

| No. | Limitation | Mathematical content |
| :-: | :-- | :-- |
| 1 | 경로 의존성 | $`I_\mu = D_{00} - D_{10}`$ 은 단계적 분해의 한 경로이며, 다른 경로의 $`D_{01} - D_{11}`$ 과 일반적으로 다르다. 두 값의 차이가 $`I_{\mathrm{interaction}}`$ 이므로, 상호작용 효과가 0 일 때만 같다. |
| 2 | 상호작용의 인과적 비식별성과 요인별 배분의 비유일성 | $`I_{\mathrm{interaction}} = D_{10} + D_{01} - D_{00} - D_{11}`$ 이므로, 네 조합의 값이 주어지면 상호작용 효과는 하나로 계산된다. 그러나 가상 조합으로 구한 값이어서 두 요인의 인과적 상호작용은 식별되지 않는다. 이 효과를 두 요인에 배분하는 규칙 (Shapley 는 반씩) 은 공리의 선택이며 유일하지 않다. |
| 3 | $`F`$ 의 비가법성 | $`F_i(a, c) = NU_{i,\mathrm{true}} \lvert c - a \rvert / (1 + a)`$ 는 절대값 때문에 $`a`$ 와 $`c`$ 에 대해 가법 분리되지 않고, $`a`$ 는 분모에도 있다. 그러므로 wafer 수준에서도 상호작용이 0 이 아닐 수 있다. |
| 4 | 비평활성 | $`c = a`$ 에서 $`F_i`$ 는 미분할 수 없고, 한 요인을 개선해도 $`\lvert c - a \rvert`$ 가 커지는 wafer 에서는 오차가 커질 수 있다 ([꼭지 7](#7-worked-example) 에서 wafer 1 의 Case 10). 그러므로 $`I_\mu \lt 0`$ 또는 $`I_\sigma \lt 0`$ 일 수 있다. |
| 5 | $`Q_q`$ 의 비선형성 | 분위수는 합에 대해 가법적이지 않아, $`Q_q(X + Y)`$ 와 $`Q_q(X) + Q_q(Y)`$ 는 일반적으로 다르다. 조합마다 순서통계량을 정하는 wafer 가 바뀔 수 있으므로, wafer 수준의 분해가 대표값 수준으로 옮겨지지 않는다. |
| 6 | $`Q_q`$ 의 불연속적 민감도 | 순위가 바뀌는 점에서 $`D_{uv}`$ 는 오차에 대해 연속이지만 미분 불가능할 수 있다. 미분 불가능한 점에서는 오차 변화에 대한 $`I_\mu`$ 와 $`I_\sigma`$ 의 변화율이 갑자기 바뀔 수 있다. |
| 7 | 반사실 조합의 정의역 | Case 10 과 01 의 $`(e_{\mu,i}^{(p)}, e_{\sigma,i}^{(b)})`$ 는 어떤 model 이 실제로 만든 점이 아니다. 두 RPE 가 서로 상관되면 이 점은 실현 가능한 집합 밖에 있을 수 있다. |
| 8 | 요인 선택 의존성 | $`I_\mu`$ 와 $`I_\sigma`$ 는 평균 두께와 표준편차를 두 요인으로 골라 얻은 값이다. NU 를 정하는 다른 두 양, 예를 들어 표준편차와 NU 를 요인으로 고르면 가상 조합이 달라져 효과도 달라진다. 두 요인을 그대로 두고 오차를 RPE, 차이 $`(\hat{\mu} - \mu, \hat{\sigma} - \sigma)`$, 로그비 $`(\ln (\hat{\mu} / \mu), \ln (\hat{\sigma} / \sigma))`$ 가운데 무엇으로 적는지는 두 효과를 바꾸지 않는다. 단 로그비는 $`\hat{\sigma}_i \gt 0`$ 인 경우에만 쓸 수 있다. |
| 9 | 2 요인 투영 | NU 는 $`\sigma`$ 와 $`\mu`$ 만의 함수이므로 공간 profile 의 정보는 $`\sigma`$ 하나로 줄어든다. 같은 $`\sigma`$ 를 갖는 서로 다른 profile 오차는 구별되지 않는다. |

- $`\hat{\sigma}_i \gt 0`$ 일 때 NU 예측오차를 로그비로 정의하면 $`\ln (NU_{i,\mathrm{pred}} / NU_{i,\mathrm{true}}) = \ln (1 + e_{\sigma,i}) - \ln (1 + e_{\mu,i})`$ 로 가법 분리되므로, 절대값을 씌우기 전의 wafer 별 값에는 상호작용이 없다.
