# NU Prediction Model Improvement
Version 108 | Created: 2026-12-17 | Updated: 2026-12-19 23:30 CST

- [1. Purpose](#1-purpose)
- [2. Summary](#2-summary)
- [3. Notation](#3-notation)
    - [3.1 Symbols](#31-symbols)
    - [3.2 Assumptions](#32-assumptions)
- [4. Taxonomy and its Hierarchy](#4-taxonomy-and-its-hierarchy)
    - [4.1 Comparison](#41-comparison)
- [5. Principle](#5-principle)
    - [5.1 Thickness Decomposition](#51-thickness-decomposition)
    - [5.2 Wafer-Level NU Prediction Error](#52-wafer-level-nu-prediction-error)
    - [5.3 Representative NU Prediction Error and Model Improvement](#53-representative-nu-prediction-error-and-model-improvement)
    - [5.4 Improvement Factor Decomposition](#54-improvement-factor-decomposition)
    - [5.5 Sensitivity](#55-sensitivity)
- [6. Worked Example](#6-worked-example)
- [7. Application](#7-application)
- [References](#references)
- [Appendix A. Terminology](#appendix-a-terminology)
- [Appendix B. Derivation](#appendix-b-derivation)
    - [B.1 NU Prediction Error in the Relative Errors](#b1-nu-prediction-error-in-the-relative-errors)
    - [B.2 Combined Effect and Model Improvement](#b2-combined-effect-and-model-improvement)
    - [B.3 Sensitivity](#b3-sensitivity)
- [Appendix C. Model Improvement Optimization](#appendix-c-model-improvement-optimization)
    - [C.1 Objective Function](#c1-objective-function)
    - [C.2 Constraints](#c2-constraints)
    - [C.3 Constrained Optimization](#c3-constrained-optimization)
- [Appendix D. Within-Wafer Improvement and NU Improvement](#appendix-d-within-wafer-improvement-and-nu-improvement)
    - [D.1 Notation and Assumptions](#d1-notation-and-assumptions)
    - [D.2 Standard Deviation Prediction Error Reduction](#d2-standard-deviation-prediction-error-reduction)
    - [D.3 Wafer-Level and Representative NU Prediction Error](#d3-wafer-level-and-representative-nu-prediction-error)
    - [D.4 Common Error Ratio](#d4-common-error-ratio)
    - [D.5 Wafer-Dependent Error Ratio](#d5-wafer-dependent-error-ratio)
- [Appendix E. Representative NU of Multiple Wafers](#appendix-e-representative-nu-of-multiple-wafers)
    - [E.1 Definition](#e1-definition)
    - [E.2 Relationship with the NU Arithmetic Mean](#e2-relationship-with-the-nu-arithmetic-mean)
    - [E.3 Application to Model Evaluation](#e3-application-to-model-evaluation)
- [Appendix F. Relative and Absolute Error Improvement Rates](#appendix-f-relative-and-absolute-error-improvement-rates)
    - [F.1 Definition](#f1-definition)
    - [F.2 Wafer Weighting](#f2-wafer-weighting)
    - [F.3 Relationship between the Two Rates](#f3-relationship-between-the-two-rates)

## 1. Purpose

**Problem Statement**:

- Wafer 위치별 증착두께를 예측하는 model 을 Non-Uniformity (NU) 관점에서 비교하고 개선하는 가이드가 없다.

**Goal**:

1. Baseline Model 대비 Proposed Model 의 NU 예측 개선을, 같은 wafer 끼리 짝지은 대표 NU 예측오차 하나로 판정한다.
2. 그 개선을 Between-Wafer 요인의 효과, Within-Wafer 요인의 효과, 두 요인의 상호작용 효과로 나누어, 어느 요인을 개선할지 정한다.
3. Between-Wafer 와 Within-Wafer 예측 손실이 Baseline Model 보다 커지지 않는 개선 조건을 정한다.

**Non-Goal**:

- 실제 증착 공정의 NU 개선과 공정 제어 (APC).
- NU 예측 성능과 무관한 일반 model 성능 지표 개발.
- 특정 AI/ML model 이나 algorithm 의 선정과 구현.
- NU 예측 성능과 직접 관련이 없는 위치별 증착두께 예측오차 분석.

## 2. Summary

1. Model 의 NU 예측 개선은 wafer 마다 NU 절대예측오차를 구한 뒤 그 $q$ 분위수로 요약한 대표 NU 예측오차의 변화량과 감소율로 판정한다.
    - 같은 wafer 끼리 짝짓지 않고 요약한 두 지표는 wafer 사이의 과대예측과 과소예측이 상쇄되므로 개선 판정에 쓰지 않는다.
2. NU 예측오차는 평균 두께 상대예측오차와 표준편차 상대예측오차의 차이에 비례하므로, 개선은 Between-Wafer 효과, Within-Wafer 효과, 상호작용 효과의 합으로 빠짐없이 나뉜다.
    - 두 상대예측오차가 같은 wafer 에서는 NU 예측오차가 0 이 되어, 두 오차가 서로 상쇄된다.
    - 표준편차 상대예측오차에 대한 민감도의 크기를 평균 두께 상대예측오차에 대한 민감도의 크기로 나눈 값은 실측 NU 를 예측 NU 로 나눈 값과 같다.
    - Within-Wafer 요인만 개선할 때, 표준편차 상대예측오차를 더 줄여도 대표 NU 예측오차가 늘 줄지는 않는다.
3. Proposed Model 은 Between-Wafer 와 Within-Wafer 예측 손실이 모두 Baseline Model 이하인 후보 가운데 대표 NU 예측오차가 가장 작은 것으로 고른다.

## 3. Notation

### 3.1 Symbols

Table 1. Symbols

| Symbol                       | Meaning                          | Unit   | Symbol                       | Meaning                              | Unit |
| :--------------------------: | :------------------------------: | :----: | :--------------------------: | :----------------------------------: | :--: |
| $M$                          | sample wafer 수                  | -      | $NU_{i,\mathrm{pred}}^{(m)}$ | 예측 NU                              | %    |
| $N$                          | wafer 당 측정 위치 수            | -      | $E_{\mathrm{NU},i}^{(m)}$    | NU 절대예측오차                      | %p   |
| $i$                          | wafer index, $1 \le i \le M$     | -      | $q$                          | 분위수의 확률, $0 \le q \le 1$       | -    |
| $j$                          | 측정 위치 index, $1 \le j \le N$ | -      | $Q_q$                        | $q$ 분위수                           | -    |
| $m \in \lbrace b, p \rbrace$ | Baseline 또는 Proposed Model     | -      | $D_{\mathrm{NU}}^{(m)}$      | 대표 NU 예측오차                     | %p   |
| $y_{ij}$                     | 실측 증착두께                    | length | $\Delta D_{\mathrm{NU}}$     | 대표 NU 예측오차 변화량              | %p   |
| $\hat{y}_{ij}^{(m)}$         | 예측 증착두께                    | length | $R_{\mathrm{NU}}$            | 대표 NU 예측오차 감소율              | -    |
| $\mu_i$                      | 실측 평균 두께                   | length | $e_{\mu,i}^{(m)}$            | 평균 두께 상대예측오차               | -    |
| $\hat{\mu}_i^{(m)}$          | 예측 평균 두께                   | length | $e_{\sigma,i}^{(m)}$         | 표준편차 상대예측오차                | -    |
| $s_{ij}$                     | 실측 공간 변동 성분              | length | $I_\mu$                      | Between-Wafer 개선 효과              | %p   |
| $\hat{s}_{ij}^{(m)}$         | 예측 공간 변동 성분              | length | $I_\sigma$                   | Within-Wafer 개선 효과               | %p   |
| $\sigma_i$                   | 실측 두께 표준편차               | length | $S_{\mu,i}$                  | 평균 두께 상대예측오차에 대한 민감도 | %p   |
| $\hat{\sigma}_i^{(m)}$       | 예측 두께 표준편차               | length | $S_{\sigma,i}$               | 표준편차 상대예측오차에 대한 민감도  | %p   |
| $NU_{i,\mathrm{true}}$       | 실측 NU                          | %      |                              |                                      |      |

모든 기호는 scalar 이다. Hat 을 붙인 기호와 위첨자 $(m)$ 을 붙인 기호는 model $m$ 의 예측값에서 구한 값이다. 특수 기호를 읽는 법은 [Appendix A](#appendix-a-terminology) 에 있다.

### 3.2 Assumptions

- Baseline Model 과 Proposed Model 은 같은 sample wafer 의 같은 측정 위치에서 비교한다.
- 실측과 예측 평균 두께는 양수이다. 그러므로 $`1 + e_{\mu,i}^{(m)} = \hat{\mu}_i^{(m)} / \mu_i \gt 0`$ 이다.
- 실측 두께 표준편차는 양수이다. 표준편차 상대예측오차는 이 값으로 나누어 정의한다.
- 대표 NU 예측오차는 $q$ 분위수 $Q_q$ 로 정의한다. 식은 $q$ 와 무관하게 같고, 이 문서의 계산 예는 $q = 0.95$ (P95) 를 쓴다.
- 대표 NU 예측오차 감소율은 $D_{\mathrm{NU}}^{(b)} \gt 0$ 일 때 정의한다.
- 요인 조합별 개선 효과는 두 model 의 상대예측오차를 섞어 만든 가상 조합으로 구한 이 문서의 자체 제안이며, model 을 요인 하나씩 실제로 개선했을 때의 효과를 보장하지 않는다.

## 4. Taxonomy and its Hierarchy

NU 예측오차는 오차 성분과 wafer 요약 방식의 두 축으로 나뉘고, 이 문서는 두 성분을 모두 쓰면서 wafer 를 짝지어 요약하는 대표 NU 예측오차를 쓴다. 첫 축의 범주는 둘이다. 증착두께가 wafer 평균과 그 평균에서 벗어난 공간 변동 성분의 합으로 빠짐없이 나뉘고, NU 는 평균 두께와 공간 변동 성분에서 구한 표준편차 두 양만으로 정해지므로, NU 예측오차의 원인은 평균 두께의 오차 (Between-Wafer) 와 표준편차의 오차 (Within-Wafer) 로 겹침 없이 나뉜다. 둘째 축의 범주도 둘이다. 두 model 을 견주기 전에 같은 wafer 끼리 짝짓거나 짝짓지 않으므로, 모든 요약 방식이 둘 가운데 하나에 든다.

두 축은 아래 Fig 1 이다.

```text
Axis 1. Error component
  ├─ Between-Wafer : e_mu,i     relative prediction error of the wafer mean thickness
  └─ Within-Wafer  : e_sigma,i  relative prediction error of the wafer thickness std. dev.

Axis 2. Wafer aggregation
  ├─ Paired   : compare the two NU values of each wafer, then summarize the M errors
  └─ Unpaired : summarize the M values of each model, then compare the two summaries
```

<a id="fig-1"></a>
Fig 1. Two axes of the NU prediction error

- 첫 축은 오차가 어느 두께 성분에서 생기는지를, 둘째 축은 $M$ 개 wafer 를 하나의 수로 요약하는 순서를 가른다.

NU 예측오차에서 개선 판정까지의 계층은 아래 Fig 2 이다.

```text
Wafer-level NU absolute prediction error   E_NU,i                       one value per wafer
  └─ Representative NU prediction error    D_NU = Q_q                   drops which wafer gave the value
       └─ Model improvement                Delta D_NU, R_NU             drops the scale of D_NU in R_NU
            └─ Factor decomposition        I_mu, I_sigma, I_interaction drops the causal effect of each factor
```

<a id="fig-2"></a>
Fig 2. Hierarchy from the wafer-level error to the factor decomposition

- 한 단계 내려갈 때마다 값의 수가 줄고, 오른쪽 열의 정보를 잃는다.
- 마지막 단계의 효과는 가상 조합으로 구하므로, model 을 요인 하나씩 바꾸었을 때의 효과가 아니다 ([3.2](#32-assumptions)).

### 4.1 Comparison

세 대표 지표를 견주면 아래 Table 2 이다.

Table 2. Representative metrics over multiple wafers

| Metric                                                    | Wafer pairing | Over/under cancellation | Error                                                                                             | Required data                 |
| :-------------------------------------------------------: | :-----------: | :---------------------: | :-----------------------------------------------------------------------------------------------: | :---------------------------: |
| $`D_{\mathrm{NU}} = Q_q\lbrace E_{\mathrm{NU},i}\rbrace`$ | 있음          | 없음                    | $`Q_q\lbrace \lvert NU_{i,\mathrm{pred}} - NU_{i,\mathrm{true}} \rvert\rbrace`$                   | wafer 별 실측 NU 와 예측 NU   |
| $`Q_q\lbrace NU_i\rbrace`$                                | 없음          | 발생                    | $`\lvert Q_q\lbrace NU_{i,\mathrm{pred}}\rbrace - Q_q\lbrace NU_{i,\mathrm{true}}\rbrace \rvert`$ | wafer 별 실측 NU 와 예측 NU   |
| $NU_{\mathrm{rep}} = \bar\sigma / \bar\mu$                | 없음          | 발생                    | $\lvert NU_{\mathrm{rep,pred}} - NU_{\mathrm{rep,true}} \rvert$                                   | wafer 별 평균 두께와 표준편차 |

- $D_{\mathrm{NU}}$ 만 같은 wafer 의 실측 NU 와 예측 NU 를 견준 뒤 요약하므로, 한 wafer 의 과대예측과 다른 wafer 의 과소예측이 서로 상쇄되지 않는다.
- $Q_q\lbrace NU_i\rbrace$ 는 두 분위수가 서로 다른 wafer 에서 나올 수 있어, 모든 wafer 의 NU 를 틀리게 예측해도 오차가 0 이 될 수 있다.
- $NU_{\mathrm{rep}}$ 는 평균 두께로 가중한 NU 평균이며, wafer 별 NU 만으로는 구할 수 없고 평균 두께가 함께 필요하다. 정의는 [Appendix E](#appendix-e-representative-nu-of-multiple-wafers) 에 있다.
- 그러므로 이 문서는 $D_{\mathrm{NU}}$ 로 model 개선을 판정한다.

## 5. Principle

### 5.1 Thickness Decomposition

실측과 예측 증착두께를 wafer 평균과 공간 변동 성분으로 나눈다.

```math
y_{ij} = \mu_i + s_{ij} \hspace{19em} (1)
```

```math
\hat{y}_{ij}^{(m)} = \hat{\mu}_i^{(m)} + \hat{s}_{ij}^{(m)} \hspace{19em} (2)
```

Between-Wafer 성분은 wafer 평균 두께이다.

```math
\mu_i := \frac{1}{N} \sum_{j=1}^{N} y_{ij} \hspace{19em} (3)
```

```math
\hat{\mu}_i^{(m)} := \frac{1}{N} \sum_{j=1}^{N} \hat{y}_{ij}^{(m)} \hspace{19em} (4)
```

Within-Wafer 성분은 wafer 평균에서 벗어난 값과 그 표준편차이다.

```math
s_{ij} := y_{ij} - \mu_i \hspace{19em} (5)
```

```math
\hat{s}_{ij}^{(m)} := \hat{y}_{ij}^{(m)} - \hat{\mu}_i^{(m)} \hspace{19em} (6)
```

```math
\sigma_i := \sqrt{\frac{1}{N} \sum_{j=1}^{N} s_{ij}^2} \hspace{19em} (7)
```

```math
\hat{\sigma}_i^{(m)} := \sqrt{\frac{1}{N} \sum_{j=1}^{N} \left( \hat{s}_{ij}^{(m)} \right)^2} \hspace{19em} (8)
```

표준편차는 $N$ 으로 나눈 모표준편차이다. 실측과 예측에 같은 식을 쓰므로, $N - 1$ 로 나누어도 두 값의 비는 바뀌지 않고 NU 의 비교 결과도 같다.

### 5.2 Wafer-Level NU Prediction Error

> **Definition: NU**<br>
> 실측 NU 와 model $m$ 의 예측 NU 는 wafer $i$ 의 두께 표준편차를 평균 두께로 나눈 값이다.
> ```math
> NU_{i,\mathrm{true}} := \frac{\sigma_i}{\mu_i} \hspace{19em} (9)
> ```
> ```math
> NU_{i,\mathrm{pred}}^{(m)} := \frac{\hat{\sigma}_i^{(m)}}{\hat{\mu}_i^{(m)}} \hspace{19em} (10)
> ```

> **Definition: NU absolute prediction error**<br>
> Model $m$ 의 wafer $i$ 에서 NU 절대예측오차는 예측 NU 와 실측 NU 의 차이의 절대값이다.
> ```math
> E_{\mathrm{NU},i}^{(m)} := \left| NU_{i,\mathrm{pred}}^{(m)} - NU_{i,\mathrm{true}} \right| \hspace{19em} (11)
> ```

Wafer 별 NU 절대예측오차의 변화량은 아래이다.

```math
\Delta E_{\mathrm{NU},i} := E_{\mathrm{NU},i}^{(p)} - E_{\mathrm{NU},i}^{(b)} \hspace{19em} (12)
```

NU 를 백분율 (%) 로 적으면 $E_{\mathrm{NU},i}^{(m)}$ 의 단위는 %p 이다.

### 5.3 Representative NU Prediction Error and Model Improvement

#### What

$M$ 개 wafer 의 NU 절대예측오차를 하나의 수로 요약하고, 그 수가 Baseline Model 에서 Proposed Model 로 얼마나 줄었는지를 확인한다. 같은 wafer 의 두 NU 를 먼저 견주므로 wafer 사이의 상쇄가 없다 ([4.1](#41-comparison)).

#### How

> **Definition: Representative NU prediction error**<br>
> Model $m$ 의 대표 NU 예측오차는 $M$ 개 wafer 의 NU 절대예측오차의 $q$ 분위수이다. $Q_q$ 는 Hyndman–Fan type 7 선형 보간 분위수 [[1](#ref-1)] 이다.
> ```math
> D_{\mathrm{NU}}^{(m)} := Q_q \left( {\lbrace E_{\mathrm{NU},i}^{(m)} \rbrace}_{i=1}^{M} \right) \hspace{19em} (13)
> ```

변화량과 감소율은 아래이다.

```math
\Delta D_{\mathrm{NU}} := D_{\mathrm{NU}}^{(p)} - D_{\mathrm{NU}}^{(b)} \hspace{19em} (14)
```

```math
R_{\mathrm{NU}} := 1 - \frac{D_{\mathrm{NU}}^{(p)}}{D_{\mathrm{NU}}^{(b)}} \hspace{19em} (15)
```

1. 두 model 로 wafer 마다 식 (11) 의 $E_{\mathrm{NU},i}^{(m)}$ 를 구한다.
2. 식 (13) 으로 $D_{\mathrm{NU}}^{(b)}$ 와 $D_{\mathrm{NU}}^{(p)}$ 를 구한다. Python 에서는 `numpy.quantile(errors, q)` 의 기본값 `method="linear"` 가 type 7 이다.
3. 식 (14) 와 식 (15) 로 $\Delta D_{\mathrm{NU}}$ 와 $R_{\mathrm{NU}}$ 를 구한다.

#### Interpretation

Table 3. Model performance

| Model performance | $\Delta D_{\mathrm{NU}}$ | $R_{\mathrm{NU}}$ |
| :---------------: | :----------------------: | :---------------: |
| 개선              | $\lt 0$                  | $\gt 0$           |
| 동일              | $= 0$                    | $= 0$             |
| 악화              | $\gt 0$                  | $\lt 0$           |

- $R_{\mathrm{NU}}$ 는 $q$ 에 따라 달라진다. Proposed Model 의 wafer 별 오차가 Baseline Model 의 오차에 모든 wafer 에서 같은 수를 곱한 값이면 $q$ 와 무관하다 ([Appendix D.4](#d4-common-error-ratio)).
- $D_{\mathrm{NU}}^{(b)} = 0$ 이면 $R_{\mathrm{NU}}$ 를 구할 수 없으므로 $\Delta D_{\mathrm{NU}}$ 만 쓴다.

### 5.4 Improvement Factor Decomposition

#### What

대표 NU 예측오차의 개선을 Between-Wafer 요인과 Within-Wafer 요인의 효과로 나눈다. 두 요인은 wafer 평균 두께와 두께 표준편차의 상대예측오차이다.

```math
e_{\mu,i}^{(m)} := \frac{\hat{\mu}_i^{(m)} - \mu_i}{\mu_i} \hspace{19em} (16)
```

```math
e_{\sigma,i}^{(m)} := \frac{\hat{\sigma}_i^{(m)} - \sigma_i}{\sigma_i} \hspace{19em} (17)
```

NU 절대예측오차는 두 상대예측오차로 아래처럼 적힌다. 유도는 [Appendix B.1](#b1-nu-prediction-error-in-the-relative-errors) 에 있다.

```math
E_{\mathrm{NU},i}^{(m)} = NU_{i,\mathrm{true}} \left| \frac{e_{\sigma,i}^{(m)} - e_{\mu,i}^{(m)}}{1 + e_{\mu,i}^{(m)}} \right| \hspace{19em} (18)
```

#### How

식 (18) 의 우변을 두 상대예측오차의 함수로 둔다. 여기서 $a$ 는 평균 두께 상대예측오차, $c$ 는 표준편차 상대예측오차에 넣는 값이다.

```math
F_i(a, c) := NU_{i,\mathrm{true}} \left| \frac{c - a}{1 + a} \right| \hspace{19em} (19)
```

두 model 의 상대예측오차를 섞어 네 조합의 NU 절대예측오차를 구한다.

Table 4. Improvement factor combinations

| Case | Between-Wafer factor | Within-Wafer factor | NU prediction error                                   |
| :--: | :------------------: | :-----------------: | :---------------------------------------------------: |
| 00   | Baseline             | Baseline            | $E_{00,i} = F_i(e_{\mu,i}^{(b)}, e_{\sigma,i}^{(b)})$ |
| 10   | Proposed             | Baseline            | $E_{10,i} = F_i(e_{\mu,i}^{(p)}, e_{\sigma,i}^{(b)})$ |
| 01   | Baseline             | Proposed            | $E_{01,i} = F_i(e_{\mu,i}^{(b)}, e_{\sigma,i}^{(p)})$ |
| 11   | Proposed             | Proposed            | $E_{11,i} = F_i(e_{\mu,i}^{(p)}, e_{\sigma,i}^{(p)})$ |

조합마다 대표 NU 예측오차를 구한다. $u$ 와 $v$ 는 Table 4 의 Case 두 자리이며 각각 0 또는 1 이다.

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

```math
I_{\mathrm{combined}} = I_\mu + I_\sigma + I_{\mathrm{interaction}} \hspace{19em} (21)
```

Case 00 과 Case 11 은 각각 Baseline Model 과 Proposed Model 그 자체이므로, 전체 개선 효과는 대표 NU 예측오차 변화량의 부호를 바꾼 값이다. 근거는 [Appendix B.2](#b2-combined-effect-and-model-improvement) 에 있다.

```math
I_{\mathrm{combined}} = -\Delta D_{\mathrm{NU}} \hspace{19em} (22)
```

#### Interpretation

Table 6. Interaction effect

| Condition                        | Meaning                             |
| :------------------------------: | :---------------------------------: |
| $I_{\mathrm{interaction}} \gt 0$ | 결합 효과가 개별 효과의 합보다 큼   |
| $I_{\mathrm{interaction}} = 0$   | 결합 효과가 개별 효과의 합과 같음   |
| $I_{\mathrm{interaction}} \lt 0$ | 결합 효과가 개별 효과의 합보다 작음 |

- $I_\mu$ 와 $I_\sigma$ 를 견주어, 값이 큰 쪽의 요인을 먼저 개선한다.
- 식 (18) 의 분자가 두 상대예측오차의 차이이므로, 두 값이 같은 wafer 에서는 NU 절대예측오차가 0 이다.

```math
e_{\sigma,i}^{(m)} = e_{\mu,i}^{(m)} \quad \Rightarrow \quad E_{\mathrm{NU},i}^{(m)} = 0 \hspace{19em} (23)
```

- 식 (23) 의 상쇄는 평균 두께와 표준편차를 모두 틀리게 예측해도 일어나므로, $D_{\mathrm{NU}}$ 가 작다고 두 성분의 예측이 정확한 것은 아니다. 두 성분의 예측 손실은 [Appendix C](#appendix-c-model-improvement-optimization) 의 제약으로 따로 확인한다.

### 5.5 Sensitivity

#### What

Wafer $i$ 의 NU 절대예측오차가 두 상대예측오차의 변화에 얼마나 반응하는지를 확인한다.

```math
S_{\mu,i} := \frac{\partial E_{\mathrm{NU},i}}{\partial e_{\mu,i}} \hspace{19em} (24)
```

```math
S_{\sigma,i} := \frac{\partial E_{\mathrm{NU},i}}{\partial e_{\sigma,i}} \hspace{19em} (25)
```

#### How

$e_{\sigma,i} \ne e_{\mu,i}$ 이면 식 (18) 을 미분하여 아래를 얻는다. 유도는 [Appendix B.3](#b3-sensitivity) 에 있다.

```math
S_{\mu,i} = -NU_{i,\mathrm{true}}\, \mathrm{sgn}(e_{\sigma,i} - e_{\mu,i})\, \frac{1 + e_{\sigma,i}}{(1 + e_{\mu,i})^2} \hspace{19em} (26)
```

```math
S_{\sigma,i} = NU_{i,\mathrm{true}}\, \mathrm{sgn}(e_{\sigma,i} - e_{\mu,i})\, \frac{1}{1 + e_{\mu,i}} \hspace{19em} (27)
```

$e_{\sigma,i} = e_{\mu,i}$ 에서는 절대값 때문에 미분할 수 없다. 그 점에서 $E_{\mathrm{NU},i} = 0$ 이 최솟값이므로, 민감도는 subgradient 로 적는다. 식 (26) 과 식 (27) 에서 $\mathrm{sgn}$ 대신 $[-1, 1]$ 의 모든 값을 넣은 구간이 각 민감도의 subgradient 이다.

#### Interpretation

두 민감도의 크기의 비는 실측 NU 를 예측 NU 로 나눈 값이다. 식 (26) 과 식 (27) 의 크기를 나누고, $`1 + e_{\mu,i} = \hat{\mu}_i / \mu_i`$ 와 $`1 + e_{\sigma,i} = \hat{\sigma}_i / \sigma_i`$ 를 넣으면 얻는다.

```math
\frac{\lvert S_{\sigma,i} \rvert}{\lvert S_{\mu,i} \rvert} = \frac{1 + e_{\mu,i}}{1 + e_{\sigma,i}} = \frac{NU_{i,\mathrm{true}}}{NU_{i,\mathrm{pred}}} \hspace{19em} (28)
```

- NU 를 과대예측한 wafer ($NU_{i,\mathrm{pred}} \gt NU_{i,\mathrm{true}}$) 에서는 평균 두께 상대예측오차에 더 민감하다.
- NU 를 과소예측한 wafer 에서는 표준편차 상대예측오차에 더 민감하다.

## 6. Worked Example

Wafer 다섯 개 ($M = 5$) 와 $q = 0.95$ 로 꼭지 5 의 계산을 따라간다. 상대예측오차는 계산을 보이려고 정한 값이다.

Table 7. Example wafers

| $i$ | $NU_{i,\mathrm{true}}$ (%) | $e_{\mu,i}^{(b)}$ | $e_{\sigma,i}^{(b)}$ | $e_{\mu,i}^{(p)}$ | $e_{\sigma,i}^{(p)}$ |
| :-: | :------------------------: | :---------------: | :------------------: | :---------------: | :------------------: |
| 1   | 3.0                        | 0.02              | 0.20                 | 0.01              | 0.05                 |
| 2   | 2.5                        | -0.01             | -0.15                | 0.00              | -0.04                |
| 3   | 4.0                        | 0.03              | 0.10                 | 0.02              | 0.06                 |
| 4   | 3.5                        | 0.00              | 0.25                 | 0.01              | 0.08                 |
| 5   | 2.0                        | -0.02             | -0.10                | -0.01             | 0.02                 |

식 (19) 로 네 조합의 NU 절대예측오차를 구하면 아래 Table 8 이다. 마지막 행은 식 (20) 의 $D_{uv}$ 이다.

Table 8. NU absolute prediction errors of the four cases (%p)

| $i$      | $E_{00,i}$ | $E_{10,i}$ | $E_{01,i}$ | $E_{11,i}$ |
| :------: | :--------: | :--------: | :--------: | :--------: |
| 1        | 0.5294     | 0.5644     | 0.0882     | 0.1188     |
| 2        | 0.3535     | 0.3750     | 0.0758     | 0.1000     |
| 3        | 0.2718     | 0.3137     | 0.1165     | 0.1569     |
| 4        | 0.8750     | 0.8317     | 0.2800     | 0.2426     |
| 5        | 0.1633     | 0.1818     | 0.0816     | 0.0606     |
| $D_{uv}$ | 0.8059     | 0.7782     | 0.2473     | 0.2254     |

- $Q_{0.95}$ 는 [Appendix A](#appendix-a-terminology) 의 식에서 $h = (5 - 1) \times 0.95 + 1 = 4.8$ 이므로, 정렬한 넷째 값과 다섯째 값 사이를 0.8 로 보간한다. $D_{00} = 0.5294 + 0.8 \times (0.8750 - 0.5294) = 0.8059$ %p 이다.
- $E_{00,1}$ 은 $3.0 \times \lvert 0.20 - 0.02 \rvert / 1.02 = 0.5294$ %p 이다.

Table 8 의 마지막 행으로 꼭지 5.3 과 5.4 의 값을 구하면 아래 Table 9 이다.

Table 9. Model improvement of the example (%p except $R_{\mathrm{NU}}$)

| Quantity                 | Value   | Quantity                   | Value   |
| :----------------------: | :-----: | :------------------------: | :-----: |
| $D_{\mathrm{NU}}^{(b)}$  | 0.8059  | $I_\mu$                    | 0.0277  |
| $D_{\mathrm{NU}}^{(p)}$  | 0.2254  | $I_\sigma$                 | 0.5586  |
| $\Delta D_{\mathrm{NU}}$ | -0.5805 | $I_{\mathrm{combined}}$    | 0.5805  |
| $R_{\mathrm{NU}}$ (%)    | 72.0    | $I_{\mathrm{interaction}}$ | -0.0058 |

- $\Delta D_{\mathrm{NU}} \lt 0$ 이므로 Table 3 에서 Proposed Model 은 개선이다.
- $I_{\mathrm{combined}} = -\Delta D_{\mathrm{NU}}$ 로 식 (22) 가 성립한다.
- $I_\sigma$ 가 $I_\mu$ 의 약 20 배이므로, 이 데이터에서 개선의 대부분은 Within-Wafer 요인의 효과이다.
- Wafer 4 는 Between-Wafer 요인만 바꾼 Case 10 에서 오차가 0.8750 에서 0.8317 %p 로 줄지만, wafer 1, 2, 3, 5 는 늘어난다. Wafer 1 은 Baseline 에서 $e_{\sigma,1} - e_{\mu,1} = 0.18$ 이고, $e_{\mu,1}$ 을 0.02 에서 0.01 로 줄인 Case 10 에서는 그 차이가 0.19 로 커진다.

Wafer 1 의 Baseline Model 에서 민감도는 식 (26), (27), (28) 로 아래이다. 예측 NU 는 식 (B3) 으로 $3.0 \times 1.20 / 1.02 = 3.529$ % 이다.

Table 10. Sensitivity of wafer 1 for the Baseline Model (%p per unit relative error)

| $S_{\mu,1}$ | $S_{\sigma,1}$ | $\lvert S_{\sigma,1} \rvert / \lvert S_{\mu,1} \rvert$ | $NU_{1,\mathrm{true}} / NU_{1,\mathrm{pred}}^{(b)}$ |
| :---------: | :------------: | :----------------------------------------------------: | :-------------------------------------------------: |
| -3.460      | 2.941          | 0.850                                                  | 0.850                                               |

- Wafer 1 은 NU 를 과대예측하므로 평균 두께 상대예측오차에 더 민감하다.

## 7. Application

- 두 model 의 예측을 같은 sample wafer 의 같은 측정 위치에서 얻을 수 있을 때 쓴다 ([3.2](#32-assumptions)).
- Proposed Model 후보가 여럿이면, Between-Wafer 와 Within-Wafer 예측 손실이 모두 Baseline Model 이하인 후보 가운데 $D_{\mathrm{NU}}^{(p)}$ 가 가장 작은 것을 고른다. 두 손실의 정의와 최적화 식은 [Appendix C](#appendix-c-model-improvement-optimization) 에 있다.
- Within-Wafer 요인만 개선하는 경우, 표준편차 상대예측오차를 줄이는 비율에는 $D_{\mathrm{NU}}^{(p)}$ 를 가장 작게 하는 값이 있고, 그 값은 $q$ 에 따라 다르다. 계산은 [Appendix D](#appendix-d-within-wafer-improvement-and-nu-improvement) 에 있다.
- 요인 조합의 효과는 가상 조합으로 구하므로, 실제 개선 방향을 정하기 전에 그 요인을 바꾼 model 을 다시 학습하여 $D_{\mathrm{NU}}$ 를 확인한다.
- $R_{\mathrm{NU}}$ 를 상대오차 개선율과 비교한 결과는 [Appendix F](#appendix-f-relative-and-absolute-error-improvement-rates) 에 있다.

## References

<a id="ref-1"></a>
[1] Hyndman, R. J., & Fan, Y. (1996). [Sample Quantiles in Statistical Packages](https://doi.org/10.1080/00031305.1996.10473566). *The American Statistician*, 50(4), 361–365.

---

## Appendix A. Terminology

- **$Q_q$**: $q$ 분위수 ($0 \le q \le 1$). $M$ 개 값을 오름차순 $x_{(1)} \le \cdots \le x_{(M)}$ 으로 놓고 $h = (M - 1)\, q + 1$ 일 때 $Q_q = x_{(\lfloor h \rfloor)} + (h - \lfloor h \rfloor) \left( x_{(\lfloor h \rfloor + 1)} - x_{(\lfloor h \rfloor)} \right)$ 로 선형 보간한 값 (Hyndman–Fan type 7). 단 $h = M$ 이면 $Q_q = x_{(M)}$ 이다. $q = 0$ 은 최솟값, $q = 1$ 은 최댓값이다.
- **%p**: percentage point. 두 백분율 (%) 의 값을 그대로 뺀 차이.
- **APC**: advanced process control. 측정값으로 다음 공정의 조건을 조정하는 공정 제어.
- **Baseline Model**: 비교의 기준으로 고정한 예측 model. $m = b$.
- **Between-Wafer**: wafer 사이의 변동. Wafer 마다 구한 평균 두께 $\mu_i$ 가 $i$ 에 따라 달라지는 성분.
- **NU**: Non-Uniformity. 한 wafer 의 두께 표준편차를 평균 두께로 나눈 값. 백분율로 적을 때는 100 을 곱한다.
- **P95**: $q = 0.95$ 인 $Q_q$.
- **Proposed Model**: Baseline Model 과 비교하는 예측 model. $m = p$.
- **sgn**: sign function. 양수에 1, 0 에 0, 음수에 -1 을 주는 함수.
- **subgradient**: 볼록 함수 $f$ 의 점 $x_0$ 에서 모든 $x$ 에 대해 $f(x) \ge f(x_0) + g\,(x - x_0)$ 를 만족하는 기울기 $g$. 미분 가능한 점에서는 미분값 하나이다.
- **Within-Wafer**: 한 wafer 안의 변동. 측정 위치 $j$ 에 따라 달라지는 공간 변동 성분 $s_{ij}$.

특수 기호를 읽는 법은 아래이다.

- $\hat{y}$: 영어로 "y hat", 한국어로 "와이 햇" 이라 읽는다.
- $\sum$: 영어로 "sum", 한국어로 "시그마" 라 읽는다.
- $\partial$: 영어로 "partial", 한국어로 "편미분" 이라 읽는다.
- $\lvert x \rvert$: 영어로 "absolute value of x", 한국어로 "x 의 절대값" 이라 읽는다.
- $\in$: 영어로 "element of", 한국어로 "속한다" 라 읽는다.
- $\Rightarrow$: 영어로 "implies", 한국어로 "이면" 이라 읽는다.
- $\iff$: 영어로 "if and only if", 한국어로 "동치" 라 읽는다.
- $:=$: 영어로 "is defined as", 한국어로 "로 정의한다" 라 읽는다.

## Appendix B. Derivation

### B.1 NU Prediction Error in the Relative Errors

식 (16) 과 식 (17) 을 예측값에 대해 풀면 아래이다.

```math
\hat{\mu}_i^{(m)} = \mu_i \left( 1 + e_{\mu,i}^{(m)} \right) \hspace{19em} (B1)
```

```math
\hat{\sigma}_i^{(m)} = \sigma_i \left( 1 + e_{\sigma,i}^{(m)} \right) \hspace{19em} (B2)
```

두 식을 식 (10) 에 넣고 식 (9) 를 쓰면 예측 NU 는 실측 NU 에 두 비를 곱한 값이다.

```math
NU_{i,\mathrm{pred}}^{(m)} = NU_{i,\mathrm{true}}\, \frac{1 + e_{\sigma,i}^{(m)}}{1 + e_{\mu,i}^{(m)}} \hspace{19em} (B3)
```

식 (B3) 에서 $NU_{i,\mathrm{true}}$ 를 빼면 괄호 안이 $(1 + e_{\sigma,i}^{(m)} - 1 - e_{\mu,i}^{(m)}) / (1 + e_{\mu,i}^{(m)})$ 이 되고, $NU_{i,\mathrm{true}} \gt 0$ 이므로 절대값을 씌우면 식 (18) 이다.

### B.2 Combined Effect and Model Improvement

Table 4 의 Case 00 에서 $E_{00,i} = F_i(e_{\mu,i}^{(b)}, e_{\sigma,i}^{(b)})$ 이고, 식 (18) 에 따라 이 값은 $E_{\mathrm{NU},i}^{(b)}$ 이다. 그러므로 식 (13) 과 식 (20) 에서 $D_{00} = D_{\mathrm{NU}}^{(b)}$ 이다. 같은 이유로 $D_{11} = D_{\mathrm{NU}}^{(p)}$ 이다. Table 5 의 $I_{\mathrm{combined}} = D_{00} - D_{11} = D_{\mathrm{NU}}^{(b)} - D_{\mathrm{NU}}^{(p)}$ 이고, 식 (14) 에 의해 이 값은 $-\Delta D_{\mathrm{NU}}$ 이므로 식 (22) 가 성립한다.

### B.3 Sensitivity

$e_{\sigma,i} \ne e_{\mu,i}$ 이면 $\lvert x \rvert$ 의 미분이 $\mathrm{sgn}(x)$ 이므로, 식 (18) 의 절대값 안을 미분하고 $\mathrm{sgn}(e_{\sigma,i} - e_{\mu,i})$ 를 곱한다. [3.2](#32-assumptions) 의 가정에서 $1 + e_{\mu,i} \gt 0$ 이므로 분모의 부호는 바뀌지 않는다. 절대값 안을 두 상대예측오차로 미분하면 아래이다.

```math
\frac{\partial}{\partial e_{\mu,i}} \frac{e_{\sigma,i} - e_{\mu,i}}{1 + e_{\mu,i}} = \frac{-(1 + e_{\mu,i}) - (e_{\sigma,i} - e_{\mu,i})}{(1 + e_{\mu,i})^2} = -\frac{1 + e_{\sigma,i}}{(1 + e_{\mu,i})^2} \hspace{19em} (B4)
```

```math
\frac{\partial}{\partial e_{\sigma,i}} \frac{e_{\sigma,i} - e_{\mu,i}}{1 + e_{\mu,i}} = \frac{1}{1 + e_{\mu,i}} \hspace{19em} (B5)
```

식 (B4) 와 식 (B5) 에 $NU_{i,\mathrm{true}}\, \mathrm{sgn}(e_{\sigma,i} - e_{\mu,i})$ 를 곱하면 식 (26) 과 식 (27) 이다.

## Appendix C. Model Improvement Optimization

### C.1 Objective Function

Baseline Model 이 고정되어 있으므로 $D_{\mathrm{NU}}^{(b)}$ 는 상수이고, 식 (14) 의 $\Delta D_{\mathrm{NU}}$ 를 최소화하는 것과 $D_{\mathrm{NU}}^{(p)}$ 를 최소화하는 것은 같다.

```math
\min \Delta D_{\mathrm{NU}} \iff \min D_{\mathrm{NU}}^{(p)} \hspace{19em} (C1)
```

### C.2 Constraints

식 (23) 의 상쇄 때문에, 두 두께 성분을 더 틀리게 예측하는 model 도 $D_{\mathrm{NU}}^{(p)}$ 가 작을 수 있다. 그런 model 을 고르지 않도록 두 성분의 예측 손실을 따로 정의한다.

```math
L_{\mathrm{between}}^{(m)} := \frac{1}{M} \sum_{i=1}^{M} \left( \hat{\mu}_i^{(m)} - \mu_i \right)^2 \hspace{19em} (C2)
```

```math
L_{\mathrm{within}}^{(m)} := \frac{1}{MN} \sum_{i=1}^{M} \sum_{j=1}^{N} \left( \hat{s}_{ij}^{(m)} - s_{ij} \right)^2 \hspace{19em} (C3)
```

### C.3 Constrained Optimization

```math
\begin{array}{ll}
\min & D_{\mathrm{NU}}^{(p)} \\
\mathrm{subject\ to} & L_{\mathrm{between}}^{(p)} \le L_{\mathrm{between}}^{(b)} \\
& L_{\mathrm{within}}^{(p)} \le L_{\mathrm{within}}^{(b)}
\end{array}
\hspace{19em} (C4)
```

최소화 대상은 Proposed Model 후보의 집합이다. 후보마다 아래를 차례로 한다.

1. 식 (C2) 와 식 (C3) 으로 $L_{\mathrm{between}}^{(p)}$ 와 $L_{\mathrm{within}}^{(p)}$ 를 구한다.
2. 두 값 가운데 하나라도 Baseline Model 의 값보다 크면 후보에서 뺀다.
3. 남은 후보마다 식 (13) 으로 $D_{\mathrm{NU}}^{(p)}$ 를 구하고, 가장 작은 후보를 고른다.

남은 후보가 없으면 두 성분을 모두 악화시키지 않고 $D_{\mathrm{NU}}$ 를 줄인 후보가 없다는 뜻이므로, Baseline Model 을 유지한다.

## Appendix D. Within-Wafer Improvement and NU Improvement

Within-Wafer 예측 성능만 개선될 때, 표준편차 상대예측오차의 감소율과 대표 NU 예측오차 $D_{\mathrm{NU}} = Q_q$ 의 개선 사이의 관계를 정한다.

### D.1 Notation and Assumptions

Table D1. Symbols of Appendix D

| Symbol                | Meaning                                                 |
| :-------------------: | :-----------------------------------------------------: |
| $e_{\mu,i}$           | wafer $i$ 의 평균 두께 상대예측오차 (두 model 공통)     |
| $e_{\sigma,i}^{(b)}$  | wafer $i$ 의 Baseline 표준편차 상대예측오차             |
| $e_{\sigma,i}^{(p)}$  | wafer $i$ 의 Proposed 표준편차 상대예측오차             |
| $R_\sigma$            | 표준편차 상대예측오차 감소율 (모든 wafer 공통)          |
| $k_i$                 | wafer $i$ 의 오차 비율 $e_{\mu,i} / e_{\sigma,i}^{(b)}$ |
| $R_{\sigma,q}^{\ast}$ | $D_{\mathrm{NU}}^{(p)}$ 를 최소화하는 $R_\sigma$        |
| $m_\mu$               | Baseline model 의 $e_{\mu,i}$ 분포의 평균               |
| $s_\mu$               | Baseline model 의 $e_{\mu,i}$ 분포의 표준편차           |
| $m_\sigma$            | Baseline model 의 $e_{\sigma,i}^{(b)}$ 분포의 평균      |
| $s_\sigma$            | Baseline model 의 $e_{\sigma,i}^{(b)}$ 분포의 표준편차  |

- Within-Wafer 예측 성능만 개선되므로 평균 두께 상대예측오차는 두 model 에서 같다.

```math
e_{\mu,i}^{(p)} = e_{\mu,i}^{(b)} = e_{\mu,i} \hspace{19em} (D1)
```

- 모든 wafer 에 같은 $R_\sigma$ 를 쓴다. Wafer 마다 감소율이 다르면 식 (D5) 에 wafer 별 감소율을 넣어 $Q_q$ 를 구한다.
- 표준편차 상대예측오차의 부호는 바뀌지 않는다 ($0 \le R_\sigma \le 1$).
- $e_{\sigma,i}^{(b)} \ne 0$ 이고 $D_{\mathrm{NU}}^{(b)} \gt 0$ 이다.
- 표준편차의 예측 개선이 Within-Wafer 공간 변동 성분 전체의 예측 개선을 보장하지는 않는다.

### D.2 Standard Deviation Prediction Error Reduction

```math
R_\sigma := 1 - \frac{\left| e_{\sigma,i}^{(p)} \right|}{\left| e_{\sigma,i}^{(b)} \right|} \hspace{19em} (D2)
```

부호가 바뀌지 않으므로 식 (D2) 를 Proposed 상대예측오차에 대해 풀면 아래이다.

```math
e_{\sigma,i}^{(p)} = (1 - R_\sigma)\, e_{\sigma,i}^{(b)} \hspace{19em} (D3)
```

$R_\sigma = 0$ 이면 $e_{\sigma,i}^{(p)} = e_{\sigma,i}^{(b)}$ 이고, 식 (D1) 에 의해 평균 두께 상대예측오차도 같으므로 Proposed Model 은 Baseline Model 과 같아진다.

### D.3 Wafer-Level and Representative NU Prediction Error

식 (18) 에 식 (D1) 과 식 (D3) 을 넣으면 wafer $i$ 의 NU 절대예측오차는 아래이다.

```math
E_{\mathrm{NU},i}^{(b)} = NU_{i,\mathrm{true}} \left| \frac{e_{\sigma,i}^{(b)} - e_{\mu,i}}{1 + e_{\mu,i}} \right| \hspace{19em} (D4)
```

```math
E_{\mathrm{NU},i}^{(p)} = NU_{i,\mathrm{true}} \left| \frac{(1 - R_\sigma)\, e_{\sigma,i}^{(b)} - e_{\mu,i}}{1 + e_{\mu,i}} \right| \hspace{19em} (D5)
```

식 (D5) 에 $R_\sigma = 0$ 을 넣으면 식 (D4) 와 같다. 식 (13) 으로 요약하면 아래이다.

```math
D_{\mathrm{NU}}^{(b)} = Q_q \left( {\lbrace E_{\mathrm{NU},i}^{(b)} \rbrace}_{i=1}^{M} \right) \hspace{19em} (D6)
```

```math
D_{\mathrm{NU}}^{(p)} = Q_q \left( {\lbrace E_{\mathrm{NU},i}^{(p)} \rbrace}_{i=1}^{M} \right) \hspace{19em} (D7)
```

$\Delta D_{\mathrm{NU}}$ 와 $R_{\mathrm{NU}}$ 는 식 (14) 와 식 (15) 이며, $D_{\mathrm{NU}}^{(p)}$ 가 식 (D5) 를 통해 $R_\sigma$ 에 따라 변한다.

### D.4 Common Error Ratio

모든 wafer 에서 $k_i = k$ ($k \ne 1$) 이면 $e_{\mu,i} = k\, e_{\sigma,i}^{(b)}$ 이다. 이것을 식 (D4) 와 식 (D5) 에 넣고 두 식을 나누면, 공통인 $NU_{i,\mathrm{true}}\, \lvert e_{\sigma,i}^{(b)} \rvert / (1 + e_{\mu,i})$ 가 약분된다.

```math
E_{\mathrm{NU},i}^{(p)} = \frac{\left| 1 - R_\sigma - k \right|}{\left| 1 - k \right|}\, E_{\mathrm{NU},i}^{(b)} \hspace{19em} (D8)
```

모든 wafer 의 오차에 같은 수를 곱하므로, $Q_q$ 의 양의 동차성 $Q_q(cX) = c\, Q_q(X)$ ($c \ge 0$) 에 의해 아래이다.

```math
D_{\mathrm{NU}}^{(p)} = \frac{\left| 1 - R_\sigma - k \right|}{\left| 1 - k \right|}\, D_{\mathrm{NU}}^{(b)} \hspace{19em} (D9)
```

```math
R_{\mathrm{NU}} = 1 - \frac{\left| 1 - R_\sigma - k \right|}{\left| 1 - k \right|} \hspace{19em} (D10)
```

식 (D10) 에 $q$ 가 없으므로 $R_{\mathrm{NU}}$ 는 $q$ 와 무관하다. 식 (D9) 의 분자는 $R_\sigma = 1 - k$ 에서 0 이 되므로, $D_{\mathrm{NU}}^{(p)}$ 를 최소화하는 감소율은 아래이다.

```math
R_{\sigma,q}^{\ast} = 1 - k \hspace{19em} (D11)
```

식 (D11) 의 값이 $[0, 1]$ 밖이면, $D_{\mathrm{NU}}^{(p)}$ 가 $R_\sigma$ 의 1 차 함수의 절대값이므로 가까운 경계 0 또는 1 이 최소점이다. 특히 모든 wafer 에서 $e_{\mu,i} = 0$ ($k = 0$) 이면 아래이다.

```math
\Delta D_{\mathrm{NU}} = -R_\sigma\, D_{\mathrm{NU}}^{(b)} \hspace{19em} (D12)
```

```math
R_{\mathrm{NU}} = R_\sigma \hspace{19em} (D13)
```

이때 표준편차 상대예측오차 감소율과 대표 NU 예측오차 감소율이 같다.

### D.5 Wafer-Dependent Error Ratio

$k_i$ 가 wafer 마다 다르면, 식 (D5) 에서 wafer $i$ 의 오차는 $R_\sigma = 1 - k_i$ 에서 0 이 되므로 wafer 마다 최소점이 다르다. 그러므로 $D_{\mathrm{NU}}^{(p)}$ 는 0 에 이르지 않고, $R_{\mathrm{NU}} \ne R_\sigma$ 이며, $R_{\mathrm{NU}}$ 와 최소점이 $q$ 에 따라 달라진다. 최소점은 닫힌 식이 없으므로 $R_\sigma$ 의 격자 위에서 $D_{\mathrm{NU}}^{(p)}$ 가 가장 작은 값을 찾는다.

```math
R_{\sigma,q}^{\ast} = \underset{0 \le R_\sigma \le 1}{\mathrm{arg\,min}}\; D_{\mathrm{NU}}^{(p)} \hspace{19em} (D14)
```

그러므로 표준편차 상대예측오차를 더 줄인다고 대표 NU 예측오차가 늘 줄지는 않는다. Test dataset 으로 두 model 을 견주는 예는 아래 Fig D1 이다.

<img src="nu-prediction-model-improvement_fig/test-dataset-validation-flow.svg" width="680" style="max-width: 100%;" alt="Fig D1">

Fig D1. Validation example of the Baseline and Proposed models on a test dataset

- Test dataset 은 wafer $i = 1, \dots, M$ ($M = 100$) 이며, 실측 NU 는 $NU_{i,\mathrm{true}} \sim U[2, 4]$ % (seed 1) 에서 뽑는다.
- Baseline model 의 상대예측오차는 $e_{\mu,i} \sim N(m_\mu, s_\mu^2)$, $e_{\sigma,i}^{(b)} \sim N(m_\sigma, s_\sigma^2)$ 에서 뽑는다. $X_i \sim$ 분포 는 wafer 마다 다른 값을 같은 분포에서 뽑는다는 표기이다.
- Proposed model 의 상대예측오차는 식 (D1) 과 식 (D3) 으로 구한다.

Fig D1 의 wafer 에 대해 $D_{\mathrm{NU}}^{(p)}$ 를 $R_\sigma$ 에 대해 그리면 아래 Fig D2 이다.

<img src="nu-prediction-model-improvement_fig/within-wafer-improvement.svg" width="700" style="max-width: 100%;" alt="Fig D2">

Fig D2. Representative NU prediction error of the Proposed model over the reduction rate $R_\sigma$

- 점선은 $D_{\mathrm{NU}}^{(b)}$ 이고, 화살표 끝이 닿는 점은 식 (D14) 의 $R_{\sigma,q}^{\ast}$ 에서 Proposed 의 최소점이다.
- $R_{\sigma,q}^{\ast}$ 는 $q$ 에 따라 바뀐다. $k_i$ 가 wafer 마다 달라, $q$ 가 바뀌면 $Q_q$ 를 정하는 wafer 가 바뀐다.
- Fig D1 의 값과 Fig D2 는 같은 folder 의 [src/within_wafer_improvement_figure.py](src/within_wafer_improvement_figure.py) 로 계산한다. `python3 src/within_wafer_improvement_figure.py --output-folder nu-prediction-model-improvement_fig` 로 실행하며, numpy 와 matplotlib 이 필요하다. $R_{\sigma,q}^{\ast}$ 는 $R_\sigma$ 를 0.1 % 간격으로 탐색한 값이다.
- $q$, $M$, 오차 분포, $R_\sigma$ 를 slider 로 바꾸며 $D_{\mathrm{NU}}$ 를 보는 interactive chart 는 같은 folder 의 [within-wafer-improvement.html](within-wafer-improvement.html) 이다. 이 chart 는 자체 난수 표본을 쓰므로 같은 설정에서도 값이 Fig D1, Fig D2 와 다르다.

## Appendix E. Representative NU of Multiple Wafers

[4.1](#41-comparison) 의 $NU_{\mathrm{rep}}$ 는 평균 두께의 평균과 두께 표준편차의 평균을 먼저 구한 뒤 NU 를 구한 값이다.

### E.1 Definition

$M$ 개 wafer 의 평균 두께 $\mu_i$ 와 두께 표준편차 $\sigma_i$ 의 평균은 아래이다.

```math
\bar{\mu} = \frac{1}{M} \sum_{i=1}^{M} \mu_i \hspace{19em} (E1)
```

```math
\bar{\sigma} = \frac{1}{M} \sum_{i=1}^{M} \sigma_i \hspace{19em} (E2)
```

> **Definition: Representative NU**<br>
> $M$ 개 wafer 의 대표 NU 는 두께 표준편차의 평균을 평균 두께의 평균으로 나눈 값이다.
> ```math
> NU_{\mathrm{rep}} := \frac{\bar{\sigma}}{\bar{\mu}} = \frac{\sum_{i=1}^{M} \sigma_i}{\sum_{i=1}^{M} \mu_i} \hspace{19em} (E3)
> ```

### E.2 Relationship with the NU Arithmetic Mean

Wafer 별 NU $NU_i = \sigma_i / \mu_i$ 의 산술평균은 아래이다.

```math
NU_{\mathrm{avg}} = \frac{1}{M} \sum_{i=1}^{M} \frac{\sigma_i}{\mu_i} \hspace{19em} (E4)
```

$\sigma_i = \mu_i\, NU_i$ 를 식 (E3) 에 넣으면, 대표 NU 는 평균 두께를 weight 로 한 NU 가중평균이다.

```math
NU_{\mathrm{rep}} = \sum_{i=1}^{M} w_i\, NU_i \hspace{19em} (E5)
```

```math
w_i = \frac{\mu_i}{\sum_{k=1}^{M} \mu_k} \hspace{19em} (E6)
```

모든 wafer 의 평균 두께가 같으면 $w_i = 1/M$ 이므로 $NU_{\mathrm{rep}} = NU_{\mathrm{avg}}$ 이다.

### E.3 Application to Model Evaluation

Baseline Model 과 Proposed Model 에 같은 식을 쓰면 아래이다. $\overline{\hat{\sigma}}^{(m)}$ 와 $\overline{\hat{\mu}}^{(m)}$ 는 예측값으로 구한 식 (E2) 와 식 (E1) 이다.

```math
NU_{\mathrm{rep,true}} = \frac{\bar{\sigma}}{\bar{\mu}} \hspace{19em} (E7)
```

```math
NU_{\mathrm{rep,pred}}^{(m)} = \frac{\overline{\hat{\sigma}}^{(m)}}{\overline{\hat{\mu}}^{(m)}} \hspace{19em} (E8)
```

```math
E_{\mathrm{NU,rep}}^{(m)} = \left| NU_{\mathrm{rep,pred}}^{(m)} - NU_{\mathrm{rep,true}} \right| \hspace{19em} (E9)
```

- 대표 NU 는 wafer 전체의 평균 두께와 표준편차 두 값만으로 NU 예측오차를 적는다.
- 합산한 뒤 견주므로 wafer 사이의 과대예측과 과소예측이 상쇄되어, 식 (13) 의 $D_{\mathrm{NU}}$ 와 다른 지표이다 (Table 2).

## Appendix F. Relative and Absolute Error Improvement Rates

이 문서의 목적인 $D_{\mathrm{NU}}$ 는 NU 절대예측오차의 $q$ 분위수이다. 따라서 식 (15) 의 $R_{\mathrm{NU}}$ 는 절대오차 개선율이다. 이 Appendix 는 $R_{\mathrm{NU}}$ 를 상대오차 개선율과 비교한다.

### F.1 Definition

> **Definition: NU relative prediction error**<br>
> Model $m$ 의 wafer $i$ 에서 NU 상대예측오차는 NU 절대예측오차를 실측 NU 로 나눈 값이다.
> ```math
> E_{\mathrm{rel},i}^{(m)} := \frac{E_{\mathrm{NU},i}^{(m)}}{NU_{i,\mathrm{true}}} \hspace{19em} (F1)
> ```

> **Definition: Relative error improvement rate**<br>
> 상대오차 개선율은 $M$ 개 wafer 의 NU 상대예측오차의 $q$ 분위수가 Baseline Model 에서 Proposed Model 로 줄어든 비율이다.
> ```math
> R_{\mathrm{rel}} := 1 - \frac{Q_q \left( {\lbrace E_{\mathrm{rel},i}^{(p)} \rbrace}_{i=1}^{M} \right)}{Q_q \left( {\lbrace E_{\mathrm{rel},i}^{(b)} \rbrace}_{i=1}^{M} \right)} \hspace{19em} (F2)
> ```

식 (18) 을 식 (F1) 에 넣으면 NU 상대예측오차는 두 상대예측오차만으로 적힌다.

```math
E_{\mathrm{rel},i}^{(m)} = \left| \frac{e_{\sigma,i}^{(m)} - e_{\mu,i}^{(m)}}{1 + e_{\mu,i}^{(m)}} \right| \hspace{19em} (F3)
```

비교하는 절대오차 개선율은 식 (15) 의 $R_{\mathrm{NU}}$ 이다.

### F.2 Wafer Weighting

식 (F1) 을 풀면 NU 절대예측오차는 NU 상대예측오차에 실측 NU 를 곱한 값이다.

```math
E_{\mathrm{NU},i}^{(m)} = NU_{i,\mathrm{true}}\, E_{\mathrm{rel},i}^{(m)} \hspace{19em} (F4)
```

두 개선율을 견주면 아래 Table F1 이다.

Table F1. Relative and absolute error improvement rates

| Aspect                                       | $R_{\mathrm{rel}}$                     | $R_{\mathrm{NU}}$                  |
| :------------------------------------------: | :------------------------------------: | :--------------------------------: |
| Wafer 오차                                   | $E_{\mathrm{rel},i}$                   | $E_{\mathrm{NU},i}$                |
| 단위                                         | -                                      | %p                                 |
| $E_{\mathrm{rel},i}$ 에 곱하는 가중          | 1                                      | $NU_{i,\mathrm{true}}$             |
| 부호 있는 오차 ($\hat{\sigma}_i = 5$)        | -0.5                                   | -1                                 |
| 부호 있는 오차 ($\hat{\sigma}_i = 15$)       | 0.5                                    | 1                                  |
| 부호 있는 오차 ($\hat{\sigma}_i = 20$)       | 1.0                                    | 2                                  |
| 부호 있는 오차의 하한 ($\hat{\sigma}_i = 0$) | -1                                     | $-NU_{i,\mathrm{true}}$            |
| 용도                                         | NU 규모가 다른 제품과 공정 사이의 비교 | NU 관리 기준과 같은 %p 단위의 판정 |

- 부호 있는 오차의 행은 $\mu_i = 500$, $\sigma_i = 10$, $`e_{\mu,i} = 0`$ 인 wafer 의 값이며, 이 wafer 의 $NU_{i,\mathrm{true}}$ 는 2 % 이다.
- 부호 있는 오차는 $R_{\mathrm{rel}}$ 열에서 $`NU_{i,\mathrm{pred}} / NU_{i,\mathrm{true}} - 1`$ 이고, $R_{\mathrm{NU}}$ 열에서 $`NU_{i,\mathrm{pred}} - NU_{i,\mathrm{true}}`$ 이다.
- $\hat{\sigma}_i = 5$ 와 15 에서는 두 오차의 크기가 두 열에서 모두 같다. 두 값은 $\sigma_i$ 와의 차이가 5 로 같다.
- $\hat{\sigma}_i = 5$ 와 20 에서는 두 오차의 크기가 두 열에서 모두 다르다. 두 값은 $\sigma_i$ 의 1/2 배와 2 배이다.
- 과소예측의 오차에는 하한이 있고, 과대예측의 오차에는 상한이 없다.

### F.3 Relationship between the Two Rates

모든 wafer 의 $NU_{i,\mathrm{true}}$ 가 같으면 두 개선율은 같다. 식 (F4) 의 $NU_{i,\mathrm{true}}$ 가 모든 wafer 에서 같은 양수이면, $Q_q$ 의 양의 동차성 ([D.4](#d4-common-error-ratio)) 으로 두 model 의 $D_{\mathrm{NU}}$ 가 같은 배율로 바뀐다.

```math
R_{\mathrm{NU}} = R_{\mathrm{rel}} \hspace{19em} (F5)
```

- $NU_{i,\mathrm{true}}$ 가 wafer 마다 다르면 두 개선율은 다르다. $R_{\mathrm{NU}}$ 에서는 $NU_{i,\mathrm{true}}$ 가 큰 wafer 의 오차가 $Q_q$ 를 정하기 쉽다.
- 평균 두께를 정확히 예측한 wafer ($`e_{\mu,i} = 0`$) 에서는 식 (F3) 과 식 (F4) 가 $`E_{\mathrm{rel},i} = \lvert e_{\sigma,i} \rvert`$ 와 $`E_{\mathrm{NU},i} = \lvert \hat{\sigma}_i - \sigma_i \rvert / \mu_i`$ 가 된다.

Table 7 의 wafer 로 NU 상대예측오차를 구하면 아래 Table F2 이다.

Table F2. NU relative prediction errors of the example

| $i$        | $E_{\mathrm{rel},i}^{(b)}$ | $E_{\mathrm{rel},i}^{(p)}$ |
| :--------: | :------------------------: | :------------------------: |
| 1          | 0.1765                     | 0.0396                     |
| 2          | 0.1414                     | 0.0400                     |
| 3          | 0.0680                     | 0.0392                     |
| 4          | 0.2500                     | 0.0693                     |
| 5          | 0.0816                     | 0.0303                     |
| $Q_{0.95}$ | 0.2353                     | 0.0634                     |

- $R_{\mathrm{rel}} = 1 - 0.0634 / 0.2353 = 73.0$ % 이고, Table 9 의 $R_{\mathrm{NU}}$ 는 72.0 % 이다.
- Table 7 의 $NU_{i,\mathrm{true}}$ 는 2.0 % 에서 4.0 % 사이에 있고, 두 개선율의 차이는 1.0 %p 이다.
- 두 model 의 두 오차에서 모두 wafer 4 의 값이 가장 크다.
