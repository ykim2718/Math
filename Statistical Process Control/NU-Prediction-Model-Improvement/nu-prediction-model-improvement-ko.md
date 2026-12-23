# NU Prediction Model Improvement
Version 175 | Created: 2026-12-17 | Updated: 2026-12-23 07:13 UTC<br>
총 1218 줄 | 읽기 약 80 분 | 이해 약 4.5 시간 (이공계 학부 4학년 기준)<br>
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
    - [6.5 Sensitivity](#65-sensitivity)
    - [6.6 Allowed Ranges for the Target Maximum of the NU APE Quantile](#66-allowed-ranges-for-the-target-maximum-of-the-nu-ape-quantile)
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
    - [B.3 Sensitivity](#b3-sensitivity)
    - [B.4 Error Bound](#b4-error-bound)
    - [B.5 Upper Bound on the Change](#b5-upper-bound-on-the-change)
- [Appendix C. Shapley Contributions of the Improvement Factors](#appendix-c-shapley-contributions-of-the-improvement-factors)
- [Appendix D. Model Improvement Optimization](#appendix-d-model-improvement-optimization)
    - [D.1 Objective Function](#d1-objective-function)
    - [D.2 Constraints](#d2-constraints)
    - [D.3 Constrained Optimization](#d3-constrained-optimization)
- [Appendix E. Within-Wafer Improvement and NU Improvement](#appendix-e-within-wafer-improvement-and-nu-improvement)
    - [E.1 Notation and Assumptions](#e1-notation-and-assumptions)
    - [E.2 Standard Deviation Prediction Error Reduction](#e2-standard-deviation-prediction-error-reduction)
    - [E.3 Wafer-Level NU APE and Its Quantile](#e3-wafer-level-nu-ape-and-its-quantile)
    - [E.4 Common Error Ratio](#e4-common-error-ratio)
    - [E.5 Wafer-Dependent Error Ratio](#e5-wafer-dependent-error-ratio)
- [Appendix F. Representative NU of Multiple Wafers](#appendix-f-representative-nu-of-multiple-wafers)
    - [F.1 Definition](#f1-definition)
    - [F.2 Relationship with the NU Arithmetic Mean](#f2-relationship-with-the-nu-arithmetic-mean)
    - [F.3 Application to Model Evaluation](#f3-application-to-model-evaluation)
- [Appendix G. Theoretical Limitations](#appendix-g-theoretical-limitations)
    - [G.1 Improvement Factor Decomposition](#g1-improvement-factor-decomposition)
    - [G.2 Sensitivity](#g2-sensitivity)

## 1. Purpose

**Problem Statement**:

- Wafer 위치별 증착두께를 예측하는 model 을 NU 관점에서 정량적으로 비교하고 개선하는 체계적 방법이 필요하다.

**Goal**:

1. Baseline Model 대비 Proposed Model 의 NU 예측 개선을, 같은 wafer 끼리 짝지은 NU APE $q$ 분위수 하나로 판정한다.
2. 그 개선을 Between-Wafer 요인의 효과, Within-Wafer 요인의 효과, 두 요인의 상호작용 효과로 나누어, 요인별로 관측된 개선 효과를 견준다.
3. Between-Wafer 와 Within-Wafer 예측 손실이 Baseline Model 보다 커지지 않고 NU APE $q$ 분위수가 줄어드는 개선 조건을 정한다.
4. NU APE 의 $q$ 분위수가 목표 최대값을 넘지 않게 하는 평균 두께와 표준편차 RPE 의 허용 범위를 실측 NU 로부터 정한다.
    - 평균 두께와 분산 RPE 의 상한으로부터 NU APE $q$ 분위수 변화량의 상한을 구한다.

**Non-Goal**:

- 실제 증착 공정의 NU 개선과 공정 제어 (APC).
- NU 예측 성능과 무관한 일반 model 성능 지표 개발.
- 특정 AI/ML model 이나 algorithm 의 선정과 구현.
- NU 예측 성능과 직접 관련이 없는 위치별 증착두께 예측오차 분석.

## 2. Summary

1. Model 의 NU 예측 개선은 NU APE $q$ 분위수의 변화량과 감소율로 판정한다 ([6.3](#63-nu-ape-quantile-and-model-improvement)).
    - 같은 wafer 끼리 짝짓지 않고 요약한 두 지표는 wafer 사이의 과대예측과 과소예측이 상쇄되므로 개선 판정에 쓰지 않는다 ([5.1](#51-comparison)).
2. NU 예측오차는 평균 두께 RPE 와 표준편차 RPE 의 결합 함수이며, 상호작용 효과를 잔여항으로 정의하므로 개선은 Between-Wafer 효과, Within-Wafer 효과, 상호작용 효과의 합으로 빠짐없이 나뉜다 ([6.4](#64-improvement-factor-decomposition), [Appendix B.1](#b1-nu-prediction-error-in-the-relative-errors)).
    - 두 RPE 가 같은 wafer 에서는 NU 예측오차가 0 이 되어, 두 오차가 서로 상쇄된다 ([6.4](#64-improvement-factor-decomposition), [식 (23)](#eq-23)).
    - 표준편차 RPE 에 대한 민감도의 크기를 평균 두께 RPE 에 대한 민감도의 크기로 나눈 값은 실측 NU 를 예측 NU 로 나눈 값과 같다 ([6.5](#65-sensitivity), [식 (28)](#eq-28)).
    - Within-Wafer 요인만 개선할 때, 표준편차 RPE 를 더 줄여도 NU APE $q$ 분위수가 늘 줄지는 않는다 ([Appendix E.4](#e4-common-error-ratio), [E.5](#e5-wafer-dependent-error-ratio)).
3. Proposed Model 은 Between-Wafer 와 Within-Wafer 예측 손실이 모두 Baseline Model 이하이고 NU APE $q$ 분위수가 Baseline Model 보다 작은 후보 가운데 NU APE $q$ 분위수가 가장 작은 것으로 고른다 ([Appendix D.3](#d3-constrained-optimization)).
4. 모든 wafer 의 평균 두께와 표준편차 RPE 를 각각 $U_\mu$, $U_\sigma$ 이내로 맞추면, NU APE $q$ 분위수는 $(U_\sigma + U_\mu) / (1 - U_\mu)$ 에 실측 NU 의 $q$ 분위수를 곱한 값을 넘지 않는다 ([6.6](#66-allowed-ranges-for-the-target-maximum-of-the-nu-ape-quantile), [식 (29)](#eq-29)).
    - 그 결과 NU APE $q$ 분위수의 목표 최대값 $T$ 를 보장하는 표준편차 RPE 의 허용 범위는 실측 NU 의 $q$ 분위수 하나로 정해진다 ([6.6](#66-allowed-ranges-for-the-target-maximum-of-the-nu-ape-quantile), [식 (30)](#eq-30)).
    - Proposed Model 의 평균 두께와 분산 RPE 를 모든 wafer 에서 각각 $U_\mu$, $U_{\sigma^2}$ ($U_{\sigma^2} \le 1$) 이내로 맞추면, NU APE $q$ 분위수 변화량은 $\left( 1 - \sqrt{1 - U_{\sigma^2}} + U_\mu \right) / (1 - U_\mu)$ 에 실측 NU 의 $q$ 분위수를 곱하고 Baseline Model 의 NU APE $q$ 분위수를 뺀 값을 넘지 않는다 ([6.6](#66-allowed-ranges-for-the-target-maximum-of-the-nu-ape-quantile), [식 (34)](#eq-34)).

## 3. Notation

Table 1. Symbols

| Symbol                       | Meaning                                                          | Unit   | Symbol                       | Meaning                                                    | Unit |
| :--------------------------: | :--------------------------------------------------------------: | :----: | :--------------------------: | :--------------------------------------------------------: | :--: |
| $M$                          | sample wafer 수, $M \ge 1$                                       | -      | $NU_{i,\mathrm{pred}}^{(m)}$ | 예측 NU, $NU_{i,\mathrm{pred}}^{(m)} \ge 0$                | %    |
| $N$                          | wafer 당 측정 위치 수, $N \ge 2$                                 | -      | $E_i^{(m)}$                  | NU APE, $E_i^{(m)} \ge 0$                                  | %p   |
| $i$                          | wafer index, $1 \le i \le M$                                     | -      | $q$                          | 분위수의 확률, $0 \le q \le 1$                             | -    |
| $j$                          | 측정 위치 index, $1 \le j \le N$                                 | -      | $Q_q$                        | $q$ 분위수 연산자                                          | -    |
| $m \in \lbrace b, p \rbrace$ | Baseline 또는 Proposed Model                                     | -      | $D^{(m)}$                    | NU APE $q$ 분위수, $D^{(m)} \ge 0$                         | %p   |
| $y_{ij}$                     | 실측 증착두께                                                    | length | $\Delta D$                   | NU APE $q$ 분위수 변화량, $\Delta D \ge -D^{(b)}$          | %p   |
| $\hat{y}_{ij}^{(m)}$         | 예측 증착두께                                                    | length | $R$                          | NU APE $q$ 분위수 감소율, $R \le 1$                        | -    |
| $\mu_i$                      | 실측 평균 두께, $\mu_i \gt 0$                                    | length | $e_{\mu,i}^{(m)}$            | 평균 두께 RPE, $e_{\mu,i}^{(m)} \gt -1$                    | -    |
| $\hat{\mu}_i^{(m)}$          | 예측 평균 두께, $\hat{\mu}_i^{(m)} \gt 0$                        | length | $e_{\sigma,i}^{(m)}$         | 표준편차 RPE, $e_{\sigma,i}^{(m)} \ge -1$                  | -    |
| $s_{ij}$                     | 실측 공간 변동 성분                                              | length | $I_\mu$                      | Between-Wafer 개선 효과, $I_\mu \le D^{(b)}$               | %p   |
| $\hat{s}_{ij}^{(m)}$         | 예측 공간 변동 성분                                              | length | $I_\sigma$                   | Within-Wafer 개선 효과, $I_\sigma \le D^{(b)}$             | %p   |
| $\sigma_i$                   | 실측 두께 표준편차, $\sigma_i \gt 0$                             | length | $S_{\mu,i}$                  | 평균 두께 RPE 에 대한 민감도                               | %p   |
| $\hat{\sigma}_i^{(m)}$       | 예측 두께 표준편차, $\hat{\sigma}_i^{(m)} \ge 0$                 | length | $S_{\sigma,i}$               | 표준편차 RPE 에 대한 민감도                                | %p   |
| $NU_{i,\mathrm{true}}$       | 실측 NU, $NU_{i,\mathrm{true}} \gt 0$                            | %      | $I_{\mathrm{combined}}$      | 전체 개선 효과, $I_{\mathrm{combined}} \le D^{(b)}$        | %p   |
| $e_{\sigma^2,i}^{(m)}$       | 분산 RPE, $e_{\sigma^2,i}^{(m)} \ge -1$                          | -      | $I_{\mathrm{interaction}}$   | 상호작용 효과                                              | %p   |
| $U_\mu$                      | 모든 wafer 에서 평균 두께 RPE 크기의 상한, $0 \le U_\mu \lt 1$   | -      | $U_\sigma$                   | 모든 wafer 에서 표준편차 RPE 크기의 상한, $U_\sigma \ge 0$ | -    |
| $U_{\sigma^2}$               | 모든 wafer 에서 분산 RPE 크기의 상한, $0 \le U_{\sigma^2} \le 1$ | -      | $T$                          | NU APE $q$ 분위수의 목표 최대값, $T \ge 0$                 | %p   |

$Q_q$ 는 $M$ 개 값을 하나의 값으로 보내는 분위수 연산자이고, 나머지 기호는 scalar 이다. 수식의 NU 와 오차는 비율로 계산하고, 표와 수치는 100 을 곱해 % 와 %p 로 적는다. Hat 을 붙인 기호와 위첨자 $(m)$ 을 붙인 기호는 model $m$ 의 예측값에서 구한 값이다. 특수 기호를 읽는 법은 [Appendix A.3](#a3-symbol-pronunciation) 에 있다.

- **$Q_q$**: $q$ 분위수 ($0 \le q \le 1$). $M$ 개 값을 오름차순 $x_{(1)} \le \cdots \le x_{(M)}$ 으로 놓고 $h = (M - 1)\, q + 1$ 일 때 $Q_q = x_{(\lfloor h \rfloor)} + (h - \lfloor h \rfloor) \left( x_{(\lfloor h \rfloor + 1)} - x_{(\lfloor h \rfloor)} \right)$ 로 선형 보간한 값 (Hyndman–Fan type 7). 단 $h = M$ 이면 $Q_q = x_{(M)}$ 이다. $q = 0$ 은 최솟값, $q = 1$ 은 최댓값이다.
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

NU 예측오차는 오차 성분과 wafer 요약 방식의 두 축으로 나뉘고, 이 문서는 두 성분을 모두 쓰면서 wafer 를 짝지어 요약하는 NU APE $q$ 분위수를 쓴다. 첫 축의 범주는 둘이다. 증착두께는 wafer 평균과 그 평균에서 벗어난 공간 변동 성분의 합이고, NU 는 평균 두께와 공간 변동 성분의 표준편차 두 양으로 정해지므로, NU 예측오차를 결정하는 두 변수를 평균 두께의 오차 (Between-Wafer) 와 표준편차의 오차 (Within-Wafer) 로 구분한다. 둘째 축의 범주도 둘이다. 이 문서에서 비교하는 요약 방식은 두 model 을 견주기 전에 같은 wafer 끼리 짝짓는지에 따라 둘로 나뉜다.

두 축은 아래 Fig 1 이다.

<img src="nu-prediction-model-improvement_fig/fig1.svg" width="606" style="max-width: 100%;" alt="Fig 1">

<a id="fig-1"></a>
Fig 1. Two axes of the NU prediction error

- 첫 축은 오차가 어느 두께 성분에서 생기는지를, 둘째 축은 $M$ 개 wafer 를 하나의 수로 요약하는 순서를 가른다.

NU 예측오차에서 개선 판정까지의 계층은 아래 Fig 2 이다.

<img src="nu-prediction-model-improvement_fig/fig2.svg" width="606" style="max-width: 100%;" alt="Fig 2">

<a id="fig-2"></a>
Fig 2. Hierarchy from the wafer-level error to the factor decomposition

- 앞 세 단계는 한 단계 내려갈 때마다 값의 수가 줄고 각 카드 맨 아래 줄의 정보를 잃는 요약 단계이다.
- Factor decomposition 은 $D^{(m)}$ 와 $R$ 에서 구할 수 없고, wafer 별 RPE 로 만든 가상 조합 (Table 4) 의 $D_{uv}$ 에서 구한다. 그 효과는 가상 조합의 수학적 효과이며 인과적 효과가 아니다 ([꼭지 4](#4-assumptions)).

### 5.1 Comparison

세 대표 지표를 견주면 아래 Table 2 이다.

Table 2. Representative metrics over multiple wafers

| Metric                                                    | Wafer pairing | Over/under cancellation | Error                                                                                             | Required data                 |
| :-------------------------------------------------------: | :-----------: | :---------------------: | :-----------------------------------------------------------------------------------------------: | :---------------------------: |
| $`D^{(m)} = Q_q\lbrace E_i^{(m)}\rbrace`$ | 있음          | 없음                    | $`Q_q\lbrace \lvert NU_{i,\mathrm{pred}} - NU_{i,\mathrm{true}} \rvert\rbrace`$                   | wafer 별 실측 NU 와 예측 NU   |
| $`Q_q\lbrace NU_i\rbrace`$                                | 없음          | 발생                    | $`\lvert Q_q\lbrace NU_{i,\mathrm{pred}}\rbrace - Q_q\lbrace NU_{i,\mathrm{true}}\rbrace \rvert`$ | wafer 별 실측 NU 와 예측 NU   |
| $NU_{\mathrm{rep}} = \bar\sigma / \bar\mu$                | 없음          | 발생                    | $\lvert NU_{\mathrm{rep,pred}} - NU_{\mathrm{rep,true}} \rvert$                                   | wafer 별 평균 두께와 표준편차 |

- $D^{(m)}$ 만 같은 wafer 의 실측 NU 와 예측 NU 를 견준 뒤 요약하므로, 한 wafer 의 과대예측과 다른 wafer 의 과소예측이 서로 상쇄되지 않는다.
- $Q_q\lbrace NU_i\rbrace$ 는 두 분위수가 서로 다른 wafer 에서 나올 수 있어, 모든 wafer 의 NU 를 틀리게 예측해도 오차가 0 이 될 수 있다.
- $NU_{\mathrm{rep}}$ 는 평균 두께로 가중한 NU 평균이며, wafer 별 NU 만으로는 구할 수 없고 평균 두께가 함께 필요하다. 정의는 [Appendix F](#appendix-f-representative-nu-of-multiple-wafers) 에 있다.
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

Wafer 별 NU APE 의 변화량은 아래이다.

<a id="eq-12"></a>

```math
\Delta E_i := E_i^{(p)} - E_i^{(b)} \hspace{19em} (12)
```

NU 를 백분율 (%) 로 적으면 $E_i^{(m)}$ 의 단위는 %p 이다.

### 6.3 NU APE Quantile and Model Improvement

#### What

$M$ 개 wafer 의 NU APE 를 하나의 수로 요약하고, 그 수가 Baseline Model 에서 Proposed Model 로 얼마나 줄었는지를 확인한다. 같은 wafer 의 두 NU 를 먼저 견주므로 wafer 사이의 상쇄가 없다 ([5.1](#51-comparison)).

#### How

> **Definition: NU APE quantile**<br>
> Model $m$ 의 $D^{(m)}$ 는 $M$ 개 wafer 의 NU APE $E_i^{(m)}$ 에서 구한 $q$ 분위수이다. $Q_q$ 는 Hyndman–Fan type 7 선형 보간 분위수 [[1](#ref-1)] 이다.
> <a id="eq-13"></a>
>
> ```math
> D^{(m)} := Q_q \left( {\lbrace E_i^{(m)} \rbrace}_{i=1}^{M} \right) \hspace{19em} (13)
> ```

변화량과 감소율은 아래이다.

<a id="eq-14"></a>

```math
\Delta D := D^{(p)} - D^{(b)} \hspace{19em} (14)\ \text{🌳}
```

<a id="eq-15"></a>

```math
R := 1 - \frac{D^{(p)}}{D^{(b)}} \hspace{19em} (15)
```

식 (11) → (13) → (14), (15) 순으로 구한다. $Q_q$ 는 `numpy.quantile(errors, q)` (기본 `method="linear"`, type 7) 이다.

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

<a id="eq-16"></a>

```math
e_{\mu,i}^{(m)} := \frac{\hat{\mu}_i^{(m)} - \mu_i}{\mu_i} \hspace{19em} (16)
```

<a id="eq-17"></a>

```math
e_{\sigma,i}^{(m)} := \frac{\hat{\sigma}_i^{(m)} - \sigma_i}{\sigma_i} \hspace{19em} (17)
```

NU APE 는 두 RPE 로 아래처럼 적힌다.

<a id="eq-18"></a>

```math
E_i^{(m)} = NU_{i,\mathrm{true}} \left| \frac{e_{\sigma,i}^{(m)} - e_{\mu,i}^{(m)}}{1 + e_{\mu,i}^{(m)}} \right| \hspace{19em} (18)\ \text{📌}
```

우변의 분수는 정리하면 분모가 실측 NU 인 NU RPE 이므로, 여기에 실측 NU 를 곱한 값이 식 (18) 의 좌변인 NU APE $E_i^{(m)} = \lvert NU_{i,\mathrm{pred}}^{(m)} - NU_{i,\mathrm{true}} \rvert$ 이다. 유도는 [Appendix B.1](#b1-nu-prediction-error-in-the-relative-errors) 에 있다. 📌

#### How

식 (18) 의 우변을 임의의 두 RPE 에 대한 함수 $F_i$ 로 정의한다. 여기서 $a$ 는 평균 두께 RPE, $c$ 는 표준편차 RPE 에 넣는 값이다.

<a id="eq-19"></a>

```math
F_i(a, c) := NU_{i,\mathrm{true}} \left| \frac{c - a}{1 + a} \right| \hspace{19em} (19)
```

두 model 의 RPE 를 섞어 네 조합의 NU APE 를 구한다.

Table 4. Improvement factor combinations

| Case | Between-Wafer factor | Within-Wafer factor | NU prediction error                                   |
| :--: | :------------------: | :-----------------: | :---------------------------------------------------: |
| 00   | Baseline             | Baseline            | $E_{00,i} = F_i(e_{\mu,i}^{(b)}, e_{\sigma,i}^{(b)})$ |
| 10   | Proposed             | Baseline            | $E_{10,i} = F_i(e_{\mu,i}^{(p)}, e_{\sigma,i}^{(b)})$ |
| 01   | Baseline             | Proposed            | $E_{01,i} = F_i(e_{\mu,i}^{(b)}, e_{\sigma,i}^{(p)})$ |
| 11   | Proposed             | Proposed            | $E_{11,i} = F_i(e_{\mu,i}^{(p)}, e_{\sigma,i}^{(p)})$ |

조합마다 NU APE $q$ 분위수를 구한다. $u$ 와 $v$ 는 Table 4 의 Case 두 자리이며 각각 0 또는 1 이다.

<a id="eq-20"></a>

```math
D_{uv} := Q_q \left( {\lbrace E_{uv,i} \rbrace}_{i=1}^{M} \right) \hspace{19em} (20)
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

<a id="eq-21"></a>

```math
I_{\mathrm{combined}} = I_\mu + I_\sigma + I_{\mathrm{interaction}} \hspace{19em} (21)
```

Case 00 과 Case 11 은 각각 Baseline Model 과 Proposed Model 의 NU 예측오차를 재현하므로, 전체 개선 효과는 NU APE $q$ 분위수 변화량의 부호를 바꾼 값이다. 근거는 [Appendix B.2](#b2-combined-effect-and-model-improvement) 에 있다.

<a id="eq-22"></a>

```math
I_{\mathrm{combined}} = -\Delta D \hspace{19em} (22)
```

NU APE $q$ 분위수를 model 마다 두 요인의 기여로 나누고 이로 $R$ 를 나누는 식은 [Appendix C](#appendix-c-shapley-contributions-of-the-improvement-factors) 에 있다.

#### Interpretation

Table 6. Interaction effect

| Condition                        | Meaning                             |
| :------------------------------: | :---------------------------------: |
| $I_{\mathrm{interaction}} \gt 0$ | 결합 효과가 개별 효과의 합보다 큼   |
| $I_{\mathrm{interaction}} = 0$   | 결합 효과가 개별 효과의 합과 같음   |
| $I_{\mathrm{interaction}} \lt 0$ | 결합 효과가 개별 효과의 합보다 작음 |

- $I_\mu$ 와 $I_\sigma$ 는 이 data 에서 관측된 요인별 개선 효과이며, 향후 개선 가능량과 난이도는 반영하지 않으므로 그 자체로 개선 우선순위가 아니다.
- 식 (18) 의 분자가 두 RPE 의 차이이므로, 두 값이 같은 wafer 에서는 NU APE 가 0 이다.

<a id="eq-23"></a>

```math
e_{\sigma,i}^{(m)} = e_{\mu,i}^{(m)} \quad \Rightarrow \quad E_i^{(m)} = 0 \hspace{19em} (23)
```

- 식 (23) 의 상쇄는 평균 두께와 표준편차를 모두 틀리게 예측해도 일어나므로, $D^{(m)}$ 가 작다고 두 성분의 예측이 정확한 것은 아니다. 두 성분의 예측 손실은 [Appendix D](#appendix-d-model-improvement-optimization) 의 제약으로 따로 확인한다.
- 요인 분해의 이론적 한계는 [Appendix G.1](#g1-improvement-factor-decomposition) 에 있다.

### 6.5 Sensitivity

#### What

Wafer $i$ 의 NU APE 가 두 RPE 의 변화에 얼마나 반응하는지를 확인한다. 이 절의 값은 특정 model $m$ 에서 계산하며 위첨자 $(m)$ 을 생략한다.

<a id="eq-24"></a>

```math
S_{\mu,i} := \frac{\partial E_i}{\partial e_{\mu,i}} \hspace{19em} (24)
```

<a id="eq-25"></a>

```math
S_{\sigma,i} := \frac{\partial E_i}{\partial e_{\sigma,i}} \hspace{19em} (25)
```

#### How

$e_{\sigma,i} \ne e_{\mu,i}$ 이면 식 (18) 을 미분하여 아래를 얻는다. 유도는 [Appendix B.3](#b3-sensitivity) 에 있다.

<a id="eq-26"></a>

```math
S_{\mu,i} = -NU_{i,\mathrm{true}}\, \mathrm{sgn}(e_{\sigma,i} - e_{\mu,i})\, \frac{1 + e_{\sigma,i}}{(1 + e_{\mu,i})^2} \hspace{19em} (26)
```

<a id="eq-27"></a>

```math
S_{\sigma,i} = NU_{i,\mathrm{true}}\, \mathrm{sgn}(e_{\sigma,i} - e_{\mu,i})\, \frac{1}{1 + e_{\mu,i}} \hspace{19em} (27)
```

$e_{\sigma,i} = e_{\mu,i}$ 에서는 절대값 함수의 특성상 미분할 수 없으며, $E_i$ 는 최솟값 0 이다.

#### Interpretation

두 민감도의 크기의 비는 실측 NU 를 예측 NU 로 나눈 값이다. 식 (26) 과 식 (27) 의 크기를 나누고, $`1 + e_{\mu,i} = \hat{\mu}_i / \mu_i`$ 와 $`1 + e_{\sigma,i} = \hat{\sigma}_i / \sigma_i`$ 를 넣으면 얻는다.

<a id="eq-28"></a>

```math
\frac{\lvert S_{\sigma,i} \rvert}{\lvert S_{\mu,i} \rvert} = \frac{1 + e_{\mu,i}}{1 + e_{\sigma,i}} = \frac{NU_{i,\mathrm{true}}}{NU_{i,\mathrm{pred}}} \hspace{19em} (28)\ \text{📌}
```

- NU 를 과대예측한 wafer ($NU_{i,\mathrm{pred}} \gt NU_{i,\mathrm{true}}$) 에서는 평균 두께 RPE 에 더 민감하다.
- NU 를 과소예측한 wafer 에서는 표준편차 RPE 에 더 민감하다.
- 민감도는 현재 오차 점에서의 국소 기울기이며, 실제로 줄일 수 있는 오차의 크기는 아니다.
- 민감도의 이론적 한계는 [Appendix G.2](#g2-sensitivity) 에 있다.

### 6.6 Allowed Ranges for the Target Maximum of the NU APE Quantile

#### What

**목표는 NU APE 의 $q$ 분위수 $D^{(m)}$ 가 목표 최대값 $T$ 를 넘지 않게 하는 것이다.** 모든 wafer 에서 두 RPE 의 크기에 상한을 두면, $D^{(m)}$ 의 상한은 실측 NU 의 $q$ 분위수 하나로 정해진다. 이 상한을 $T$ 에 대해 풀어, $D^{(m)} \le T$ 를 보장하는 표준편차 RPE 의 허용 범위를 실측 NU 로부터 정한다.

#### How

$`\max_i \lvert e_{\mu,i}^{(m)} \rvert \le U_\mu`$ 이고 $`\max_i \lvert e_{\sigma,i}^{(m)} \rvert \le U_\sigma`$ 이면, $D^{(m)}$ 는 아래 상한을 넘지 않는다. 여기서 $\max_i$ 는 모든 wafer 에서 구한 최대값이며, $`0 \le U_\mu \lt 1`$ 이고 $`U_\sigma \ge 0`$ 이다. 유도는 [Appendix B.4](#b4-error-bound) 에 있다.

<a id="eq-29"></a>

```math
D^{(m)} \le \frac{U_\sigma + U_\mu}{1 - U_\mu}\, Q_q \left( {\lbrace NU_{i,\mathrm{true}} \rbrace}_{i=1}^{M} \right) \hspace{19em} (29)
```

식 (29) 의 우변을 $T$ 와 같게 두고 풀면, 주어진 $U_\mu$ 에서 $D^{(m)} \le T$ 를 보장하는 가장 큰 $U_\sigma$ 이다.

<a id="eq-30"></a>

```math
U_\sigma = \frac{T\, (1 - U_\mu)}{Q_q \left( {\lbrace NU_{i,\mathrm{true}} \rbrace}_{i=1}^{M} \right)} - U_\mu \hspace{19em} (30)\ \text{📌}
```

같은 조건을 분산으로 적으려면 분산 RPE 를 쓴다.

<a id="eq-31"></a>

```math
e_{\sigma^2,i}^{(m)} := \left( 1 + e_{\sigma,i}^{(m)} \right)^2 - 1 \hspace{19em} (31)
```

$`\lvert e_{\sigma^2,i}^{(m)} \rvert \le U_{\sigma^2}`$ 이면 $`\lvert e_{\sigma,i}^{(m)} \rvert \le U_\sigma`$ 이 되는 가장 큰 $U_{\sigma^2}$ 는 아래이다.

<a id="eq-32"></a>

```math
U_{\sigma^2} = 2 U_\sigma - U_\sigma^2 \hspace{19em} (32)\ \text{📌}
```

목표 조건 $D^{(p)} \le T$ 의 양변에서 $D^{(b)}$ 를 빼고 식 (14) 를 넣으면, $T$ 와 $\Delta D$ 의 관계는 아래이다.

<a id="eq-33"></a>

```math
D^{(p)} \le T \iff \Delta D \le T - D^{(b)} \hspace{19em} (33)
```

$0 \le U_\sigma \le 1$ 일 때 식 (32) 를 $U_\sigma$ 에 대해 풀면 $U_\sigma = 1 - \sqrt{1 - U_{\sigma^2}}$ 이다. 이를 식 (30) 에 넣고 $T$ 에 대해 푼 다음 식 (33) 에 넣으면, $\Delta D$ 의 상한은 분산의 상한 $U_{\sigma^2}$ 로 적힌다 ([Appendix B.5](#b5-upper-bound-on-the-change)).

<a id="eq-34"></a>

```math
\Delta D \le \frac{1 - \sqrt{1 - U_{\sigma^2}} + U_\mu}{1 - U_\mu}\, Q_q \left( {\lbrace NU_{i,\mathrm{true}} \rbrace}_{i=1}^{M} \right) - D^{(b)} \hspace{19em} (34)\ \text{🌳}
```

식 (32) 와 식 (34) 의 조건 $0 \le U_\sigma \le 1$ 은 표준편차 RPE 크기의 상한이 0 % 이상 100 % 이하라는 뜻이다.

- $U_\sigma = 0$ 이면 모든 wafer 에서 예측 표준편차가 실측 표준편차와 같아야 한다. $U_\sigma = 1$ 이면 예측 표준편차가 0 에서 실측 표준편차의 2 배까지 허용된다.
- $U_\sigma \lt 1$ 이면 예측 표준편차는 실측 표준편차의 $(1 - U_\sigma)$ 배와 $(1 + U_\sigma)$ 배 사이로 제한된다. $U_\sigma$ 가 작을수록 이 범위가 좁아진다. $U_\sigma = 0.5$ 이면 0.5 배에서 1.5 배 사이이고, 식 (32) 로 $U_{\sigma^2} = 0.75$ 이다.
- $U_\sigma \gt 1$ 이면 식 (32) 를 쓸 수 없다. $U_\sigma = 1.5$ 를 넣어도 $U_\sigma = 0.5$ 와 같은 0.75 가 나와, $U_{\sigma^2}$ 에서 $U_\sigma$ 를 하나로 정할 수 없다.

#### Interpretation

- 식 (29) 는 모든 wafer 에 대한 충분조건이다. 실제 $D^{(m)}$ 는 상한보다 작을 수 있다.
- 식 (30) 의 $U_\sigma$ 가 음수이면, 그 $U_\mu$ 로는 목표 최대값 $T$ 를 식 (29) 로 보장할 수 없다.
- $U_\mu$ 가 0.01 커지면 식 (30) 의 $U_\sigma$ 는 $`0.01 \left( 1 + T / Q_q(\lbrace NU_{i,\mathrm{true}} \rbrace) \right)`$ 만큼 줄어든다.
- 식 (30) 에 필요한 데이터는 실측 NU 의 $q$ 분위수 하나이다. 따라서 model 을 만들기 전에 정확도 사양을 정할 수 있다.
- 식 (32) 의 범위는 위아래 폭이 같다. $`\lvert e_{\sigma,i}^{(m)} \rvert \le U_\sigma`$ 와 동치인 분산 RPE 의 범위는 위쪽 폭이 $2 U_\sigma + U_\sigma^2$ 로 더 넓다 ([Appendix B.4](#b4-error-bound)).
- 식 (33) 의 $T - D^{(b)}$ 는 목표를 만족하는 $\Delta D$ 의 최대값이다. $T \lt D^{(b)}$ 이면, 목표를 만족하는 Proposed Model 은 반드시 $\Delta D \lt 0$ 이다.
- 식 (34) 는 Proposed Model 이 모든 wafer 에서 평균 두께 RPE 를 $U_\mu$, 분산 RPE 를 $U_{\sigma^2}$ 이내로 맞출 때 성립한다. 우변이 음수이면 $\Delta D \lt 0$ 이 보장된다.

## 7. Worked Example

Wafer 다섯 개 ($M = 5$) 와 $q = 0.95$ 로 꼭지 6 의 계산을 따라간다. RPE 는 계산을 보이려고 정한 값이며, 5 개 wafer 의 P95 는 계산 절차의 예로 통계적으로 안정된 model 평가가 아니다.

Table 7. Example wafers

| $i$ | $NU_{i,\mathrm{true}}$ (%) | $e_{\mu,i}^{(b)}$ | $e_{\sigma,i}^{(b)}$ | $e_{\mu,i}^{(p)}$ | $e_{\sigma,i}^{(p)}$ |
| :-: | :------------------------: | :---------------: | :------------------: | :---------------: | :------------------: |
| 1   | 3.0                        | 0.02              | 0.20                 | 0.01              | 0.05                 |
| 2   | 2.5                        | -0.01             | -0.15                | 0.00              | -0.04                |
| 3   | 4.0                        | 0.03              | 0.10                 | 0.02              | 0.06                 |
| 4   | 3.5                        | 0.00              | 0.25                 | 0.01              | 0.08                 |
| 5   | 2.0                        | -0.02             | -0.10                | -0.01             | 0.02                 |

식 (19) 로 네 조합의 NU APE 를 구하면 아래 Table 8 이다. 마지막 행은 식 (20) 의 $D_{uv}$ 이다.

Table 8. NU APEs of the four cases (%p)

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

Table 8 의 마지막 행으로 꼭지 6.3 과 6.4 의 값을 구하면 아래 Table 9 이다.

Table 9. Model improvement of the example (%p except $R$)

| Quantity                 | Value   | Quantity                   | Value   |
| :----------------------: | :-----: | :------------------------: | :-----: |
| $D^{(b)}$  | 0.8059  | $I_\mu$                    | 0.0277  |
| $D^{(p)}$  | 0.2254  | $I_\sigma$                 | 0.5586  |
| $\Delta D$ | -0.5805 | $I_{\mathrm{combined}}$    | 0.5805  |
| $R$ (%)    | 72.0    | $I_{\mathrm{interaction}}$ | -0.0058 |

- $\Delta D \lt 0$ 이므로 Table 3 에서 Proposed Model 은 개선이다.
- $I_\sigma$ 가 $I_\mu$ 의 약 20 배이므로, 이 데이터에서 개선의 대부분은 Within-Wafer 요인의 효과이다.
- Wafer 4 는 Between-Wafer 요인만 바꾼 Case 10 에서 오차가 0.8750 에서 0.8317 %p 로 줄지만, wafer 1, 2, 3, 5 는 늘어난다. Wafer 1 은 Baseline 에서 $e_{\sigma,1} - e_{\mu,1} = 0.18$ 이고, $e_{\mu,1}$ 을 0.02 에서 0.01 로 줄인 Case 10 에서는 그 차이가 0.19 로 커진다.

Wafer 1 의 Baseline Model 에서 민감도는 식 (26), (27), (28) 로 아래이다. 예측 NU 는 식 (B3) 으로 $3.0 \times 1.20 / 1.02 = 3.529$ % 이다.

Table 10. Sensitivity of wafer 1 for the Baseline Model (%p per unit relative error)

| $S_{\mu,1}$ | $S_{\sigma,1}$ | $\lvert S_{\sigma,1} \rvert / \lvert S_{\mu,1} \rvert$ | $NU_{1,\mathrm{true}} / NU_{1,\mathrm{pred}}^{(b)}$ |
| :---------: | :------------: | :----------------------------------------------------: | :-------------------------------------------------: |
| -3.460      | 2.941          | 0.850                                                  | 0.850                                               |

- Wafer 1 은 NU 를 과대예측하므로 평균 두께 RPE 에 더 민감하다.

Goal 4 의 계산으로, Table 7 의 실측 NU 에서 목표 $T = 0.5$ %p 를 보장하는 정확도 사양을 구한다. 실측 NU 의 $Q_{0.95}$ 는 정렬한 넷째 값 3.5 % 와 다섯째 값 4.0 % 사이를 0.8 로 보간한 3.9 % 이다. $U_\mu = 0.02$ 이면 식 (30) 으로 $U_\sigma = 0.5 \times 0.98 / 3.9 - 0.02 = 0.1056$ 이고, 식 (32) 로 $U_{\sigma^2} = 0.2001$ 이다.

Table 11. Error bound check of the example models ($U_\mu = 0.02$, $U_\sigma = 0.1056$)

| Model    | Max $\lvert e_{\mu,i} \rvert$ | Max $\lvert e_{\sigma,i} \rvert$ | Within both bounds | $D^{(m)}$ (%p) |
| :------: | :---------------------------: | :------------------------------: | :----------------: | :------------: |
| Baseline | 0.03                          | 0.25                             | No                 | 0.8059         |
| Proposed | 0.02                          | 0.08                             | Yes                | 0.2254         |

- Proposed Model 은 두 상한 안에 있다. 식 (29) 로 $D^{(p)} \le 0.5$ %p 가 보장되고, 실제 $D^{(p)}$ 는 0.2254 %p 이다.
- Baseline Model 은 표준편차 RPE 가 상한을 넘으며, $D^{(b)}$ 는 0.8059 %p 로 목표보다 크다.

## 8. Application

- 두 model 의 예측을 같은 sample wafer 의 같은 측정 위치에서 얻을 수 있을 때 쓴다 ([꼭지 4](#4-assumptions)).
- Proposed Model 후보가 여럿이면, Between-Wafer 와 Within-Wafer 예측 손실이 모두 Baseline Model 이하이고 $D^{(p)} \lt D^{(b)}$ 인 후보 가운데 $D^{(p)}$ 가 가장 작은 것을 고른다. 두 손실의 정의와 최적화 식은 [Appendix D](#appendix-d-model-improvement-optimization) 에 있다.
- Within-Wafer 요인만 개선하는 경우, 표준편차 RPE 를 줄이는 비율에는 $D^{(p)}$ 를 가장 작게 하는 값이 있고, 그 값은 $q$ 에 따라 다를 수 있다. 계산은 [Appendix E](#appendix-e-within-wafer-improvement-and-nu-improvement) 에 있다.
- 요인 조합의 효과는 가상 조합의 효과이므로 ([꼭지 4](#4-assumptions)), 실제 개선 방향을 정하기 전에 그 요인을 바꾼 model 을 다시 학습하여 $D^{(p)}$ 를 확인한다.
- 실측 NU 만 있고 model 이 아직 없을 때, NU APE $q$ 분위수의 목표 최대값을 보장하는 정확도 사양은 식 (30) 과 식 (32) 로 정한다 ([6.6](#66-allowed-ranges-for-the-target-maximum-of-the-nu-ape-quantile)).
- 반도체 웨이퍼의 증착 두께 모델 개발을 위해서 이 문서의 방법을 적용한 예는 [NU Prediction Model Improvement: Case Study](nu-prediction-model-improvement-case-study-ko.md) 에 있다.

## References

<a id="ref-1"></a>
[1] Hyndman, R. J., & Fan, Y. (1996). [Sample Quantiles in Statistical Packages](https://doi.org/10.1080/00031305.1996.10473566). *The American Statistician*, 50(4), 361–365.

<a id="ref-2"></a>
[2] Shapley Decomposition. [https://github.com/ykim2718/Math/blob/main/Shapley-Decomposition/shapley-decomposition-ko.md](https://github.com/ykim2718/Math/blob/main/Shapley-Decomposition/shapley-decomposition-ko.md)

---

## Appendix A. Terminology

### A.1 Glossary

- **APC**: 측정값으로 다음 공정의 조건을 조정하는 공정 제어.
- **APE**: 예측값과 실측값의 차이의 절대값.
- **Baseline Model**: 비교의 기준으로 고정한 예측 model.
- **Between-Wafer**: wafer 사이의 변동. Wafer 마다 구한 평균 두께 $\mu_i$ 가 $i$ 에 따라 달라지는 성분.
- **NU**: 한 wafer 의 두께 표준편차를 평균 두께로 나눈 값. 백분율로 적을 때는 100 을 곱한다.
- **Proposed Model**: Baseline Model 과 비교하는 예측 model.
- **RPE**: 예측값에서 실측값을 뺀 차이를 실측값으로 나눈 값.
- **sgn**: sign function. 양수에 1, 0 에 0, 음수에 -1 을 주는 함수.
- **Shapley decomposition**: 여러 요인이 함께 만든 변화를 모든 투입 순서에 대한 한계 기여의 평균으로 요인별로 나누는 방법 [[2](#ref-2)]. 이 문서는 model 마다 NU APE $q$ 분위수 $D^{(m)}$ 를 평균 두께 예측오차 기여 $\phi_\mu^{(m)}$ 와 표준편차 예측오차 기여 $\phi_\sigma^{(m)}$ 로 나눈다 ([Appendix C](#appendix-c-shapley-contributions-of-the-improvement-factors)).
- **Within-Wafer**: 한 wafer 안의 변동. 측정 위치 $j$ 에 따라 달라지는 공간 변동 성분 $s_{ij}$.

### A.2 Abbreviations

- **APC**: advanced process control
- **APE**: absolute prediction error (절대예측오차)
- **NU**: Non-Uniformity
- **RPE**: relative prediction error (상대예측오차)

### A.3 Symbol Pronunciation

- $\hat{y}$: 영어로 "y hat", 한국어로 "와이 햇" 이라 읽는다.
- $U_\mu$: 영어로 "U mu", 한국어로 "유 뮤" 라 읽는다.
- $U_\sigma$: 영어로 "U sigma", 한국어로 "유 시그마" 라 읽는다.
- $U_{\sigma^2}$: 영어로 "U sigma squared", 한국어로 "유 시그마 제곱" 이라 읽는다.
- $\sum$: 영어로 "sum", 한국어로 "시그마" 라 읽는다.
- $\partial$: 영어로 "partial", 한국어로 "편미분" 이라 읽는다.
- $\phi$: 영어로 "phi", 한국어로 "파이" 라 읽는다.
- $\lvert x \rvert$: 영어로 "absolute value of x", 한국어로 "x 의 절대값" 이라 읽는다.
- $\in$: 영어로 "element of", 한국어로 "속한다" 라 읽는다.
- $\Rightarrow$: 영어로 "implies", 한국어로 "이면" 이라 읽는다.
- $\iff$: 영어로 "if and only if", 한국어로 "동치" 라 읽는다.
- $:=$: 영어로 "is defined as", 한국어로 "로 정의한다" 라 읽는다.

## Appendix B. Derivation

### B.1 NU Prediction Error in the Relative Errors

식 (16) 과 식 (17) 을 예측값에 대해 풀면 아래이다.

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

이 식에 $NU_{i,\mathrm{true}} \gt 0$ 을 곱하고 절대값을 씌우면 식 (18) 이다.

### B.2 Combined Effect and Model Improvement

Table 4 와 식 (18) 에서 $E_{00,i} = E_i^{(b)}$, $E_{11,i} = E_i^{(p)}$ 이므로, 식 (13), (14), (20) 에서 아래이다.

```math
I_{\mathrm{combined}} = D_{00} - D_{11} = D^{(b)} - D^{(p)} = -\Delta D
```

### B.3 Sensitivity

$e_{\sigma,i} \ne e_{\mu,i}$ 이면 $\lvert x \rvert$ 의 미분이 $\mathrm{sgn}(x)$ 이므로, 식 (18) 의 절대값 안을 미분하고 $\mathrm{sgn}(e_{\sigma,i} - e_{\mu,i})$ 를 곱한다. [꼭지 4](#4-assumptions) 의 가정에서 $1 + e_{\mu,i} \gt 0$ 이므로 분모의 부호는 바뀌지 않는다. 절대값 안을 두 RPE 로 미분하면 아래이다.

<a id="eq-b4"></a>

```math
\frac{\partial}{\partial e_{\mu,i}} \frac{e_{\sigma,i} - e_{\mu,i}}{1 + e_{\mu,i}} = \frac{-(1 + e_{\mu,i}) - (e_{\sigma,i} - e_{\mu,i})}{(1 + e_{\mu,i})^2} = -\frac{1 + e_{\sigma,i}}{(1 + e_{\mu,i})^2} \hspace{19em} (B4)
```

<a id="eq-b5"></a>

```math
\frac{\partial}{\partial e_{\sigma,i}} \frac{e_{\sigma,i} - e_{\mu,i}}{1 + e_{\mu,i}} = \frac{1}{1 + e_{\mu,i}} \hspace{19em} (B5)
```

식 (B4) 와 식 (B5) 에 $NU_{i,\mathrm{true}}\, \mathrm{sgn}(e_{\sigma,i} - e_{\mu,i})$ 를 곱하면 식 (26) 과 식 (27) 이다.

### B.4 Error Bound

$`\max_i \lvert e_{\mu,i}^{(m)} \rvert \le U_\mu`$ 이고 $`\max_i \lvert e_{\sigma,i}^{(m)} \rvert \le U_\sigma`$ 이면, 식 (18) 의 분자의 크기는 아래를 넘지 않는다.

<a id="eq-b6"></a>

```math
\left| e_{\sigma,i}^{(m)} - e_{\mu,i}^{(m)} \right| \le \left| e_{\sigma,i}^{(m)} \right| + \left| e_{\mu,i}^{(m)} \right| \le U_\sigma + U_\mu \hspace{19em} (B6)
```

- 식 (B6): 삼각부등식이다.

<a id="eq-b7"></a>

```math
1 + e_{\mu,i}^{(m)} \ge 1 - U_\mu \gt 0 \hspace{19em} (B7)
```

- 식 (B7): $`e_{\mu,i}^{(m)} \ge -U_\mu`$ 이고 $U_\mu \lt 1$ 이다.

<a id="eq-b8"></a>

```math
E_i^{(m)} \le NU_{i,\mathrm{true}}\, \frac{U_\sigma + U_\mu}{1 - U_\mu} \hspace{19em} (B8)
```

- 식 (B8): 식 (18) 의 분자에 식 (B6) 을, 분모에 식 (B7) 을 넣었다.

모든 wafer 에서 값이 커지지 않으면 $Q_q$ 도 커지지 않는다. 식 (B8) 의 양변에 $Q_q$ 를 쓰고, 우변의 공통 배수를 양의 동차성 ([Appendix E.4](#e4-common-error-ratio)) 으로 $Q_q$ 밖으로 꺼낸다. 따라서 식 (29) 가 성립한다.

```math
D^{(m)} \le \frac{U_\sigma + U_\mu}{1 - U_\mu}\, Q_q \left( {\lbrace NU_{i,\mathrm{true}} \rbrace}_{i=1}^{M} \right) \hspace{19em} (29)
```

식 (29) 의 우변을 $T$ 와 같게 두고 $U_\sigma$ 에 대해 풀면 식 (30) 이다. 식 (31) 에 $`e_{\sigma,i}^{(m)} = \pm U_\sigma`$ 를 넣으면 $`\lvert e_{\sigma,i}^{(m)} \rvert \le U_\sigma`$ 와 동치인 범위는 아래이다.

<a id="eq-b9"></a>

```math
-\left( 2 U_\sigma - U_\sigma^2 \right) \le e_{\sigma^2,i}^{(m)} \le 2 U_\sigma + U_\sigma^2 \hspace{19em} (B9)\ \text{📌}
```

- 식 (B9): 왼쪽 끝은 $(1 - U_\sigma)^2 - 1$, 오른쪽 끝은 $(1 + U_\sigma)^2 - 1$ 이다. 절대값은 왼쪽 끝이 더 작고, 그 값 $2 U_\sigma - U_\sigma^2$ 가 식 (32) 의 $`U_{\sigma^2}`$ 이다.
- 식 (B9) 의 두 끝은 표준편차 $\sigma_i$ 가 아니라 $U_\sigma$ 의 함수이다. $U_\sigma$ 는 모든 wafer 에서 표준편차 RPE 크기의 상한이므로, $U_\sigma$ 를 정하면 두 끝은 $\sigma_i$ 의 값과 무관하게 모든 wafer 에서 같다. $U_\sigma = 0.5$ 이면 두 끝은 $-0.75$ 와 $1.25$ 이다.

### B.5 Upper Bound on the Change

식 (33) 의 $T$ 를 $U_\mu$ 와 $`U_{\sigma^2}`$ 로 적으면 식 (34) 가 된다. Proposed Model 이 모든 wafer 에서 $`\lvert e_{\mu,i}^{(p)} \rvert \le U_\mu`$, $`\lvert e_{\sigma^2,i}^{(p)} \rvert \le U_{\sigma^2}`$ 를 지키고 $0 \le U_\mu \lt 1$, $0 \le U_\sigma \le 1$ 이라고 둔다.

<a id="eq-b10"></a>

```math
1 - U_{\sigma^2} = \left( 1 - U_\sigma \right)^2 \quad \Rightarrow \quad U_\sigma = 1 - \sqrt{1 - U_{\sigma^2}} \hspace{19em} (B10)
```

- 식 (B10): 식 (32) 의 양변을 1 에서 뺀 뒤 제곱근을 구했다. $U_\sigma \le 1$ 이므로 $1 - U_\sigma \ge 0$ 이다.

<a id="eq-b11"></a>

```math
-U_\sigma = \sqrt{1 - U_{\sigma^2}} - 1 \le e_{\sigma,i}^{(p)} \le \sqrt{1 + U_{\sigma^2}} - 1 \le U_\sigma \hspace{19em} (B11)
```

- 식 (B11): 식 (31) 을 $`e_{\sigma,i}^{(p)} = \sqrt{1 + e_{\sigma^2,i}^{(p)}} - 1`$ 로 풀고 $`\lvert e_{\sigma^2,i}^{(p)} \rvert \le U_{\sigma^2}`$ 를 넣었다. 왼쪽 등호는 식 (B10) 이고, 오른쪽 부등호는 $`\sqrt{1 + U_{\sigma^2}} + \sqrt{1 - U_{\sigma^2}} \le 2`$ 에서 나온다. 따라서 분산 RPE 의 상한 $`U_{\sigma^2}`$ 를 지키면 표준편차 RPE 의 상한 $U_\sigma$ 도 지켜져, 식 (29) 를 쓸 수 있다.

<a id="eq-b12"></a>

```math
T = \frac{U_\sigma + U_\mu}{1 - U_\mu}\, Q_q \left( {\lbrace NU_{i,\mathrm{true}} \rbrace}_{i=1}^{M} \right) = \frac{1 - \sqrt{1 - U_{\sigma^2}} + U_\mu}{1 - U_\mu}\, Q_q \left( {\lbrace NU_{i,\mathrm{true}} \rbrace}_{i=1}^{M} \right) \hspace{19em} (B12)
```

- 식 (B12): 식 (30) 을 $T$ 에 대해 풀고 식 (B10) 을 넣었다. 이 $T$ 는 식 (29) 의 우변과 같으므로 $D^{(p)} \le T$ 이다.

$D^{(p)} \le T$ 이면 식 (33) 으로 $\Delta D \le T - D^{(b)}$ 이다. 여기에 식 (B12) 를 넣으면 식 (34) 가 성립한다.

```math
\Delta D \le T - D^{(b)} = \frac{1 - \sqrt{1 - U_{\sigma^2}} + U_\mu}{1 - U_\mu}\, Q_q \left( {\lbrace NU_{i,\mathrm{true}} \rbrace}_{i=1}^{M} \right) - D^{(b)} \hspace{19em} (34)
```

## Appendix C. Shapley Contributions of the Improvement Factors

Table 4 의 Case 10 과 Case 01 은 두 model 의 RPE 를 섞은 가상 조합이다. 여기서는 섞지 않고, model 마다 NU APE $q$ 분위수를 평균 두께 예측오차와 표준편차 예측오차의 기여로 나눈 뒤 두 model 을 견준다. 기준은 두 RPE 가 0 인 참값이며, 식 (19) 에서 $F_i(0, 0) = 0$ 이다.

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

- 두 기여의 합은 $D^{(m)}$ 이며, 두 요인의 교호 효과 $D^{(m)} - D_\mu^{(m)} - D_\sigma^{(m)}$ 은 반씩 나뉜다 [[2](#ref-2)].

<a id="eq-c5"></a>

```math
\phi_\mu^{(m)} + \phi_\sigma^{(m)} = D^{(m)} \hspace{19em} (C5)
```

식 (15) 와 식 (C5) 에서 $R = (D^{(b)} - D^{(p)}) / D^{(b)}$ 이므로, $D^{(b)} \gt 0$ 일 때 $R$ 는 $\sigma$ 개선의 기여와 $\mu$ 개선의 기여로 나뉜다.

<a id="eq-c6"></a>

```math
R = \underbrace{\frac{\phi_\sigma^{(b)} - \phi_\sigma^{(p)}}{D^{(b)}}}_{\sigma\ \text{contribution}} + \underbrace{\frac{\phi_\mu^{(b)} - \phi_\mu^{(p)}}{D^{(b)}}}_{\mu\ \text{contribution}} \hspace{19em} (C6)
```

- 각 항은 그 요인의 Shapley 기여의 감소량 $\phi^{(b)} - \phi^{(p)}$ 를 Baseline Model 의 NU APE $q$ 분위수 $D^{(b)}$ 로 나눈 값이다.
- Table 4 의 조합으로 $\Delta D$ 를 직접 나누면 두 model 을 섞은 Case 10, 01 을 거치므로, 그 기여는 식 (C6) 의 두 항과 다르다.
- 오차 상쇄 때문에 $\phi_\mu^{(m)} \ge 0$, $\phi_\sigma^{(m)} \ge 0$ 이 보장되지 않으므로, 식 (C6) 의 각 항은 음수이거나 100 % 를 넘을 수 있다.

표준편차 요인에 대한 아래 세 값은 일반적으로 서로 다르다. 식 (C6) 의 $\sigma$ 기여가 크다는 것만으로 표준편차 예측 개선이 성능 향상의 원인이라고 판단하지 않는다.

Table C1. Three quantities for the standard deviation factor

| Quantity                | Expression                                   | Meaning                                                                                 |
| :---------------------: | :------------------------------------------: | :-------------------------------------------------------------------------------------: |
| Model 별 오차 기여      | $\phi_\sigma^{(m)}$                          | $D^{(m)}$ 가운데 표준편차 예측오차의 Shapley 기여                                       |
| Model 간 오차 감소 기여 | $\phi_\sigma^{(b)} - \phi_\sigma^{(p)}$      | 식 (C6) 의 $\sigma$ 항의 분자                                                           |
| 표준편차 오차 제거 효과 | $D^{(m)} - D_\mu^{(m)}$                      | 표준편차 오차만 0 으로 둔 가상 효과이며, 달성 가능하거나 최대인 개선량이 아니다         |

## Appendix D. Model Improvement Optimization

### D.1 Objective Function

Baseline Model 이 고정되어 있으므로 $D^{(b)}$ 는 상수이고, 식 (14) 의 $\Delta D$ 를 최소화하는 것과 $D^{(p)}$ 를 최소화하는 것은 같다.

<a id="eq-d1"></a>

```math
\min \Delta D \iff \min D^{(p)} \hspace{19em} (D1)
```

### D.2 Constraints

식 (23) 의 상쇄 때문에, 두 두께 성분을 더 틀리게 예측하는 model 도 $D^{(p)}$ 가 작을 수 있다. 그런 model 을 고르지 않도록 두 성분의 예측 손실을 따로 정의한다.

<a id="eq-d2"></a>

```math
L_{\mathrm{between}}^{(m)} := \frac{1}{M} \sum_{i=1}^{M} \left( \hat{\mu}_i^{(m)} - \mu_i \right)^2 \hspace{19em} (D2)
```

<a id="eq-d3"></a>

```math
L_{\mathrm{within}}^{(m)} := \frac{1}{MN} \sum_{i=1}^{M} \sum_{j=1}^{N} \left( \hat{s}_{ij}^{(m)} - s_{ij} \right)^2 \hspace{19em} (D3)
```

$\hat{y}_{ij}^{(m)} - y_{ij} = (\hat{\mu}_i^{(m)} - \mu_i) + (\hat{s}_{ij}^{(m)} - s_{ij})$ 이고 식 (5), (6) 에서 $\sum_j s_{ij} = \sum_j \hat{s}_{ij}^{(m)} = 0$ 이므로 교차항이 사라져, 위치별 전체 예측 손실은 두 손실의 합이다.

<a id="eq-d4"></a>

```math
L_{\mathrm{all}}^{(m)} := \frac{1}{MN} \sum_{i=1}^{M} \sum_{j=1}^{N} \left( \hat{y}_{ij}^{(m)} - y_{ij} \right)^2 = L_{\mathrm{between}}^{(m)} + L_{\mathrm{within}}^{(m)} \hspace{19em} (D4)
```

식 (7), (8) 의 $\sigma_i$ 와 $\hat{\sigma}_i^{(m)}$ 는 공간 변동 성분의 RMS 이므로, 역삼각부등식에서 $(\hat{\sigma}_i^{(m)} - \sigma_i)^2 \le \frac{1}{N} \sum_j (\hat{s}_{ij}^{(m)} - s_{ij})^2$ 이다. 식 (17) 에서 $\hat{\sigma}_i^{(m)} - \sigma_i = \sigma_i\, e_{\sigma,i}^{(m)}$ 이고, wafer 에 대해 평균하면 아래이다.

<a id="eq-d5"></a>

```math
\frac{1}{M} \sum_{i=1}^{M} \sigma_i^2 \left( e_{\sigma,i}^{(m)} \right)^2 \le L_{\mathrm{within}}^{(m)} \hspace{19em} (D5)
```

- $L_{\mathrm{within}}^{(m)}$ 는 표준편차 예측오차 제곱평균의 상한이다. 상한이 줄어도 표준편차 예측오차가 반드시 줄지는 않는다.
- 두 제약은 $M$ 개 wafer 의 평균 손실 수준에서만 악화를 막으며, 개별 wafer 의 손실은 커질 수 있다.

### D.3 Constrained Optimization

<a id="eq-d6"></a>

```math
\begin{array}{ll}
\min & D^{(p)} \\
\mathrm{subject\ to} & D^{(p)} \lt D^{(b)} \\
& L_{\mathrm{between}}^{(p)} \le L_{\mathrm{between}}^{(b)} \\
& L_{\mathrm{within}}^{(p)} \le L_{\mathrm{within}}^{(b)}
\end{array}
\hspace{19em} (D6)
```

최소화 대상은 Proposed Model 후보의 집합이다. 후보마다 아래를 차례로 한다.

1. 식 (D2) 와 식 (D3) 으로 $L_{\mathrm{between}}^{(p)}$ 와 $L_{\mathrm{within}}^{(p)}$ 를 구한다.
2. 두 값 가운데 하나라도 Baseline Model 의 값보다 크면 후보에서 뺀다.
3. 남은 후보마다 식 (13) 으로 $D^{(p)}$ 를 구하고, $D^{(p)} \ge D^{(b)}$ 인 후보를 뺀 뒤 가장 작은 후보를 고른다.

남은 후보가 없으면 두 성분을 모두 악화시키지 않고 $D^{(p)}$ 를 $D^{(b)}$ 보다 줄인 후보가 없다는 뜻이므로, Baseline Model 을 유지한다.

## Appendix E. Within-Wafer Improvement and NU Improvement

Within-Wafer 예측 성능만 개선되는 가상 시나리오에서, 표준편차 RPE 의 감소율과 NU APE $q$ 분위수 $D^{(p)} = Q_q(\lbrace E_i^{(p)} \rbrace)$ 의 개선 사이의 관계를 정한다.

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
| $R_{\sigma,q}^{\ast}$ | wafer 별 $k_i$ 에서 $D^{(p)}$ 를 최소화하는 $R_\sigma$  |
| $m_\mu$               | Baseline model 의 $e_{\mu,i}$ 분포의 평균               |
| $s_\mu$               | Baseline model 의 $e_{\mu,i}$ 분포의 표준편차           |
| $m_\sigma$            | Baseline model 의 $e_{\sigma,i}^{(b)}$ 분포의 평균      |
| $s_\sigma$            | Baseline model 의 $e_{\sigma,i}^{(b)}$ 분포의 표준편차  |

- 평균 두께 RPE 가 고정된 개선 시나리오를 가정한다.

<a id="eq-e1"></a>

```math
e_{\mu,i}^{(p)} = e_{\mu,i}^{(b)} = e_{\mu,i} \hspace{19em} (E1)
```

- 모든 wafer 에 같은 $R_\sigma$ 를 쓰는 가상 시나리오이며, 실제 model 에서 성립한다는 보장은 없다. Wafer 마다 감소율이 다르면 식 (E4) 에 wafer 별 감소율을 넣어 $Q_q$ 를 구한다.
- 표준편차 RPE 는 반대 부호로 전환되지 않는다 ($0 \le R_\sigma \le 1$).
- $D^{(b)} \gt 0$ 이다. $k_i$ 를 쓰는 E.4 와 E.5 에서는 $e_{\sigma,i}^{(b)} \ne 0$ 이다.
- 표준편차의 예측 개선이 Within-Wafer 공간 변동 성분 전체의 예측 개선을 보장하지는 않는다. 반대 방향의 관계는 식 (D5) 이다.

### E.2 Standard Deviation Prediction Error Reduction

$R_\sigma$ 는 아래 감소율이다. $e_{\sigma,i}^{(b)} = 0$ 인 wafer 에서는 정의되지 않으므로, 개선 시나리오는 식 (E3) 으로 정의하고 식 (E2) 는 $e_{\sigma,i}^{(b)} \ne 0$ 인 wafer 에서의 해석으로 둔다.

<a id="eq-e2"></a>

```math
R_\sigma := 1 - \frac{\left| e_{\sigma,i}^{(p)} \right|}{\left| e_{\sigma,i}^{(b)} \right|} \hspace{19em} (E2)
```

개선 시나리오는 아래이며, $e_{\sigma,i}^{(b)} \ne 0$ 이면 식 (E2) 와 같다.

<a id="eq-e3"></a>

```math
e_{\sigma,i}^{(p)} = (1 - R_\sigma)\, e_{\sigma,i}^{(b)}, \quad R_\sigma \in [0, 1] \hspace{19em} (E3)
```

$R_\sigma = 0$ 이면 $e_{\sigma,i}^{(p)} = e_{\sigma,i}^{(b)}$ 이고 식 (E1) 에 의해 평균 두께 RPE 도 같으므로, Proposed Model 과 Baseline Model 의 wafer 별 평균 두께, 표준편차, NU 예측값이 같다. 위치별 두께 profile $\hat{y}_{ij}^{(m)}$ 까지 같지는 않다.

### E.3 Wafer-Level NU APE and Its Quantile

식 (18) 에 식 (E1) 과 식 (E3) 을 넣으면 wafer $i$ 의 NU APE 와 그 $q$ 분위수는 $R_\sigma$ 의 함수이다.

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

| Condition     | $D^{(p)}$                           | $R_\sigma^{\ast}$ |
| :-----------: | :---------------------------------: | :---------------: |
| $k \le 0$     | 단조 감소                           | 1                 |
| $0 \lt k \lt 1$ | $R_\sigma = 1 - k$ 까지 감소 후 증가 | $1 - k$           |
| $k \gt 1$     | 단조 증가                           | 0                 |
| $k = 1$       | $D^{(b)} = 0$ 이므로 $R$ 정의 불가  | -                 |

$R_\sigma \gt R_\sigma^{\ast}$ 에서 $D^{(p)}$ 가 다시 커지는 것은 식 (E1) 로 $e_{\mu,i}$ 를 고정하여, 식 (23) 의 상쇄가 $R_\sigma^{\ast}$ 에서 가장 크고 그 뒤로 줄기 때문이다.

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

$k_i$ 가 wafer 마다 다르면, 식 (E4) 에서 wafer $i$ 의 오차는 $R_\sigma = 1 - k_i$ 에서 0 이 되므로 wafer 마다 최소점이 다를 수 있다. 그러므로 $D^{(p)}$ 는 0 에 이르지 않을 수 있고, $R$ 는 일반적으로 $R_\sigma$ 와 일치하지 않으며, $R$ 와 최소점이 $q$ 에 따라 달라질 수 있다. 일반적인 단일 닫힌 식을 쓰기 어려우므로, 최소점은 아래로 정의하고 $R_\sigma$ 의 격자 탐색으로 근사한다.

<a id="eq-e14"></a>

```math
R_{\sigma,q}^{\ast} = \underset{0 \le R_\sigma \le 1}{\mathrm{arg\,min}}\; D^{(p)} \hspace{19em} (E14)
```

그러므로 표준편차 RPE 를 더 줄인다고 NU APE $q$ 분위수가 늘 줄지는 않는다. 가정한 분포로 만든 test dataset 의 수치 예는 아래 Fig E1 이다.

<img src="nu-prediction-model-improvement_fig/test-dataset-validation-flow.svg" width="680" style="max-width: 100%;" alt="Fig E1">

Fig E1. Numerical illustration of the Baseline and Proposed models on a simulated test dataset

- Test dataset 은 wafer $i = 1, \dots, M$ ($M = 100$) 이며, 실측 NU 는 $NU_{i,\mathrm{true}} \sim U[2, 4]$ % (seed 1) 에서 뽑는다.
- Baseline model 의 RPE 는 $e_{\mu,i} \sim N(m_\mu, s_\mu^2)$, $e_{\sigma,i}^{(b)} \sim N(m_\sigma, s_\sigma^2)$ 에서 뽑는다. $X_i \sim$ 분포 는 wafer 마다 다른 값을 같은 분포에서 뽑는다는 표기이다.
- 정규분포는 예시를 위한 가정이며 실측 근거는 없다.
- Proposed model 의 RPE 는 식 (E1) 과 식 (E3) 으로 구하므로, Fig E1 과 Fig E2 는 실제 model 의 검증이 아니라 가정한 개선 시나리오의 수치 결과이다.

Fig E1 의 wafer 에 대해 $D^{(p)}$ 를 $R_\sigma$ 에 대해 그리면 아래 Fig E2 이다.

<img src="nu-prediction-model-improvement_fig/within-wafer-improvement.svg" width="700" style="max-width: 100%;" alt="Fig E2">

Fig E2. $q$ quantile of the NU APEs of the Proposed model over the reduction rate $R_\sigma$

- 점선은 $D^{(b)}$ 이고, 화살표 끝이 닿는 점은 식 (E14) 의 $R_{\sigma,q}^{\ast}$ 근사값에서 Proposed 의 최소점이다.
- $R_{\sigma,q}^{\ast}$ 는 $q$ 에 따라 바뀔 수 있다. $k_i$ 가 wafer 마다 달라, $q$ 가 바뀌면 $Q_q$ 를 정하는 wafer 가 바뀐다.
- Fig E1 의 값과 Fig E2 는 같은 folder 의 [src/within_wafer_improvement_figure.py](src/within_wafer_improvement_figure.py) 로 계산한다. `python3 src/within_wafer_improvement_figure.py --output-folder nu-prediction-model-improvement_fig` 로 실행하며, numpy 와 matplotlib 이 필요하다. $R_{\sigma,q}^{\ast}$ 는 $R_\sigma$ 를 0.1 % 간격으로 탐색한 근사값이다.
- $q$, $M$, 오차 분포, $R_\sigma$ 를 slider 로 바꾸며 $D^{(p)}$ 를 보는 interactive chart 는 [within-wafer-improvement](https://ykim2718.github.io/Math/Statistical%20Process%20Control/NU-Prediction-Model-Improvement/within-wafer-improvement.html) 이다. 이 chart 는 자체 난수 표본을 쓰므로 같은 설정에서도 값이 Fig E1, Fig E2 와 다르다.

## Appendix F. Representative NU of Multiple Wafers

[5.1](#51-comparison) 의 $NU_{\mathrm{rep}}$ 는 평균 두께의 평균과 두께 표준편차의 평균을 먼저 구한 뒤 NU 를 구한 값이다.

### F.1 Definition

$M$ 개 wafer 의 평균 두께 $\mu_i$ 와 두께 표준편차 $\sigma_i$ 의 평균은 아래이다.

<a id="eq-f1"></a>

```math
\bar{\mu} = \frac{1}{M} \sum_{i=1}^{M} \mu_i \hspace{19em} (F1)
```

<a id="eq-f2"></a>

```math
\bar{\sigma} = \frac{1}{M} \sum_{i=1}^{M} \sigma_i \hspace{19em} (F2)
```

> **Definition: Representative NU**<br>
> $M$ 개 wafer 의 대표 NU 는 두께 표준편차의 평균을 평균 두께의 평균으로 나눈 값이다.
> <a id="eq-f3"></a>
>
> ```math
> NU_{\mathrm{rep}} := \frac{\bar{\sigma}}{\bar{\mu}} = \frac{\sum_{i=1}^{M} \sigma_i}{\sum_{i=1}^{M} \mu_i} \hspace{19em} (F3)
> ```

### F.2 Relationship with the NU Arithmetic Mean

Wafer 별 NU $NU_i = \sigma_i / \mu_i$ 의 산술평균은 아래이다.

<a id="eq-f4"></a>

```math
NU_{\mathrm{avg}} = \frac{1}{M} \sum_{i=1}^{M} \frac{\sigma_i}{\mu_i} \hspace{19em} (F4)
```

$\sigma_i = \mu_i\, NU_i$ 를 식 (F3) 에 넣으면, 대표 NU 는 평균 두께를 weight 로 한 NU 가중평균이다. 그러므로 $NU_{\mathrm{rep}}$ 는 두께 가중 평균 NU 로 해석한다.

<a id="eq-f5"></a>

```math
NU_{\mathrm{rep}} = \sum_{i=1}^{M} w_i\, NU_i \hspace{19em} (F5)
```

<a id="eq-f6"></a>

```math
w_i = \frac{\mu_i}{\sum_{k=1}^{M} \mu_k} \hspace{19em} (F6)
```

공분산을 분모 $M$ 으로 정의하면 식 (F4) 와 식 (F5) 에서 아래이다.

<a id="eq-f7"></a>

```math
NU_{\mathrm{rep}} = NU_{\mathrm{avg}} + \frac{\mathrm{Cov}(\mu, NU)}{\bar{\mu}} \hspace{19em} (F7)
```

그러므로 $NU_{\mathrm{rep}} = NU_{\mathrm{avg}} \iff \mathrm{Cov}(\mu, NU) = 0$ 이며, 모든 wafer 의 평균 두께가 같은 경우는 그 한 예이다.

### F.3 Application to Model Evaluation

Baseline Model 과 Proposed Model 에 같은 식을 쓰면 아래이다. 실측 대표 NU $NU_{\mathrm{rep,true}}$ 는 식 (F3) 이고, $\overline{\hat{\sigma}}^{(m)}$ 와 $\overline{\hat{\mu}}^{(m)}$ 는 예측값으로 구한 식 (F2) 와 식 (F1) 이다.

<a id="eq-f8"></a>

```math
NU_{\mathrm{rep,pred}}^{(m)} = \frac{\overline{\hat{\sigma}}^{(m)}}{\overline{\hat{\mu}}^{(m)}} \hspace{19em} (F8)
```

<a id="eq-f9"></a>

```math
E_{\mathrm{NU,rep}}^{(m)} = \left| NU_{\mathrm{rep,pred}}^{(m)} - NU_{\mathrm{rep,true}} \right| \hspace{19em} (F9)
```

- 대표 NU 는 wafer 별 평균 두께의 평균과 표준편차의 평균 두 값만으로 NU 예측오차를 적는다.
- 합산한 뒤 견주므로 식 (13) 의 $D^{(m)}$ 와 다른 지표이다 ([5.1](#51-comparison)).

## Appendix G. Theoretical Limitations

### G.1 Improvement Factor Decomposition

[6.4](#64-improvement-factor-decomposition) 의 요인 분해가 갖는 이론적·수학적 한계는 아래이다.

Table G1. Theoretical limitations of the improvement factor decomposition

| No. | Limitation | Mathematical content |
| :-: | :-- | :-- |
| 1 | 경로 의존성 | $`I_\mu = D_{00} - D_{10}`$ 은 단계적 분해의 한 경로이며, 다른 경로의 $`D_{01} - D_{11}`$ 과 일반적으로 다르다. 두 값은 $`Q_q \circ F`$ 가 두 인수에 대해 가법 분리 가능할 때만 같다. |
| 2 | 상호작용의 비식별성 | $`I_{\mathrm{interaction}}`$ 은 잔여항으로 정의되므로 식 (21) 은 정의상 항등식이며 반증할 수 없다. 상호작용을 두 요인에 나누는 규칙 (Shapley 는 반씩) 은 공리의 선택이며 유일하지 않다. |
| 3 | $`F`$ 의 비가법성 | $`F_i(a, c) = NU_{i,\mathrm{true}} \lvert c - a \rvert / (1 + a)`$ 는 절대값 때문에 $`a`$ 와 $`c`$ 에 대해 가법 분리되지 않고, $`a`$ 는 분모에도 있다. 그러므로 wafer 수준에서도 상호작용이 0 이 아니다. |
| 4 | 비평활성 | $`c = a`$ 에서 $`F_i`$ 는 미분할 수 없고, 부호가 바뀌는 wafer 에서는 한 요인을 개선해도 오차가 커질 수 있다. 그러므로 $`I_\mu \lt 0`$ 또는 $`I_\sigma \lt 0`$ 일 수 있다 ([꼭지 7](#7-worked-example) 의 Case 10). |
| 5 | $`Q_q`$ 의 비선형성 | 분위수는 합에 대해 가법적이지 않다: $`Q_q(X + Y) \ne Q_q(X) + Q_q(Y)`$. 조합마다 순서통계량을 정하는 wafer 가 바뀌므로, wafer 수준의 분해가 대표값 수준으로 옮겨지지 않는다. |
| 6 | $`Q_q`$ 의 불연속적 민감도 | 순위가 바뀌는 점에서 $`D_{uv}`$ 는 입력에 대해 미분할 수 없으므로, 작은 오차 변화에도 $`I_\mu`$ 와 $`I_\sigma`$ 가 계단처럼 바뀔 수 있다. |
| 7 | 반사실 조합의 정의역 | Case 10 과 01 의 $`(e_{\mu,i}^{(p)}, e_{\sigma,i}^{(b)})`$ 는 어떤 model 이 실제로 만든 점이 아니다. 두 RPE 가 서로 상관되면 이 점은 실현 가능한 집합 밖에 있을 수 있다. |
| 8 | 매개화 의존성 | 상대오차 $`(e_\mu, e_\sigma)`$, 절대오차 $`(\hat{\mu} - \mu, \hat{\sigma} - \sigma)`$, 로그비 $`(\ln \hat{\mu}/\mu, \ln \hat{\sigma}/\sigma)`$ 처럼 같은 예측을 다르게 매개화하면 $`I_\mu`$ 와 $`I_\sigma`$ 가 달라질 수 있다. 상대오차를 고르는 이론적 근거는 없다. |
| 9 | 2 요인 투영 | NU 는 $`\sigma`$ 와 $`\mu`$ 만의 함수이므로 공간 profile 의 정보는 $`\sigma`$ 하나로 줄어든다. 같은 $`\sigma`$ 를 갖는 서로 다른 profile 오차는 구별되지 않는다. |

- 로그비로 매개화하면 $`\ln (NU_{i,\mathrm{pred}} / NU_{i,\mathrm{true}}) = \ln (1 + e_{\sigma,i}) - \ln (1 + e_{\mu,i})`$ 로 가법 분리되므로, 절대값을 씌우기 전 단계에서는 1–3 의 상호작용이 사라진다.

### G.2 Sensitivity

[6.5](#65-sensitivity) 의 민감도가 갖는 이론적·수학적 한계는 아래이다.

Table G2. Theoretical limitations of the sensitivity

| No. | Limitation | Mathematical content |
| :-: | :-- | :-- |
| 1 | 국소성 | 민감도는 1 차 편미분이므로 작은 변화에서만 $`\Delta E_i \approx S_{\mu,i}\, \Delta e_{\mu,i} + S_{\sigma,i}\, \Delta e_{\sigma,i}`$ 가 성립한다. $`E_i`$ 는 $`e_{\mu,i}`$ 에 대해 비선형이므로 ($`\partial^2 E_i / \partial e_{\mu,i}^2 \ne 0`$), 유한한 변화에서는 1 차 근사가 어긋난다. |
| 2 | 꺾인 점 | $`e_{\sigma,i} = e_{\mu,i}`$ 에서 미분할 수 없고, 그 점을 지나면 $`\mathrm{sgn}`$ 이 바뀌어 두 민감도의 부호가 뒤집힌다. 꺾인 점을 넘는 변화에는 1 차 근사를 쓸 수 없다. |
| 3 | 독립 변화 가정 | 편미분은 다른 RPE 를 고정한다. 실제 model 에서 두 RPE 가 함께 변하면 한 민감도만으로 $`E_i`$ 의 변화를 예측할 수 없다. |
| 4 | 매개화 의존성 | 민감도는 RPE 한 단위당 변화이다. 예를 들어 $`\partial E_i / \partial \hat{\mu}_i = S_{\mu,i} / \mu_i`$ 이므로, 변수의 척도를 바꾸면 크기와 식 (28) 의 비가 달라진다. 식 (28) 의 비는 두 요인의 개선 난이도를 비교하지 않는다. |
| 5 | Wafer 수준 한정 | 민감도는 $`E_i`$ 에 대한 값이다. $`D^{(m)} = Q_q`$ 의 민감도는 순위가 고정된 구간에서 분위수를 정하는 wafer (보간 시 두 wafer) 의 민감도의 가중합이고, 순위가 바뀌는 점에서는 정의되지 않는다. |
| 6 | 평가점 의존성 | 민감도는 model $`m`$ 의 현재 오차 점에서 계산하므로, 다른 model 이나 개선 후의 점에서는 값과 부호가 달라질 수 있다. |
