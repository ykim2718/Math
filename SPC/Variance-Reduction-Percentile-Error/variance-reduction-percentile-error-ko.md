# Variance Reduction and Percentile NU Prediction Error
Version 67 | Created: 2026-12-17 | Updated: 2026-12-18 11:20 CST

- [1. Purpose](#1-purpose)
- [2. Summary](#2-summary)
- [3. Notations and Assumptions](#3-notations-and-assumptions)
    - [3.1 Notations](#31-notations)
    - [3.2 Assumptions](#32-assumptions)
- [4. Between-Wafer and Within-Wafer Decomposition](#4-between-wafer-and-within-wafer-decomposition)
    - [4.1. Thickness Decomposition](#41-thickness-decomposition)
    - [4.2. Between-Wafer Component](#42-between-wafer-component)
    - [4.3. Within-Wafer Component](#43-within-wafer-component)
- [5. NU Prediction Performance Improvement](#5-nu-prediction-performance-improvement)
    - [5.1. Non-Uniformity](#51-non-uniformity)
    - [5.2. NU Absolute Prediction Error](#52-nu-absolute-prediction-error)
    - [5.3. Wafer-Level NU Error Change](#53-wafer-level-nu-error-change)
    - [5.4. Representative NU Prediction Error](#54-representative-nu-prediction-error)
    - [5.5. Model Improvement](#55-model-improvement)
- [6. Model Improvement Factor Analysis](#6-model-improvement-factor-analysis)
    - [6.1. Improvement Factors](#61-improvement-factors)
    - [6.2. Relationship between Improvement Factors and NU Error](#62-relationship-between-improvement-factors-and-nu-error)
    - [6.3. Improvement Factor Combination](#63-improvement-factor-combination)
    - [6.4. Individual and Combined Improvement Effects](#64-individual-and-combined-improvement-effects)
    - [6.5. Interaction Effect and Error Cancellation](#65-interaction-effect-and-error-cancellation)
    - [6.6. Sensitivity Analysis](#66-sensitivity-analysis)
- [7. Model Improvement Optimization](#7-model-improvement-optimization)
    - [7.1. Objective Function](#71-objective-function)
    - [7.2. Constraints](#72-constraints)
    - [7.3. Constrained Optimization](#73-constrained-optimization)
- [Appendix A. Terminology](#appendix-a-terminology)

## 1. Purpose

**Problem Statement**:

- 반도체 웨이퍼의 위치별 증착두께 예측 모델의 성능 개선도를 Non-Uniformity (NU, $1\sigma/\mu$) 관점에서 정량적으로 표현해야 함.
- 다수의 웨이퍼에 대한 위치별 증착두께 예측에서 Between-Wafer와 Within-Wafer 특성을 구분해야 함.
- Baseline Model 대비 Proposed Model의 NU 예측 성능 개선도를 수학적으로 정의해야 함.
- NU 예측 성능을 결정하는 개선 요인을 식별하고, 개별 요인 및 요인 조합에 따른 개선 효과를 정량화해야 함.

**Goal**:

- 동일한 샘플 웨이퍼 및 측정 위치에서 Baseline Model과 Proposed Model을 비교함.
- Between-Wafer와 Within-Wafer 예측 특성을 수학적으로 구분함.
- NU 절대예측오차, 모델 개선량 및 개선율을 수학적으로 정의함.
- **Model Improvement Factor Analysis**
    - NU 예측 성능을 결정하는 개선 요인을 식별함.
    - 개선 요인과 NU 예측오차 간의 수학적 관계를 정의함.
    - 개별 요인 및 요인 조합별 개선 효과를 정량화함.
    - 개선 요인 간 상호작용 및 오차 상쇄 효과를 분석함.
    - 개선 요인별 민감도 및 상대적 개선 효과를 비교함.
- **Model Improvement Optimization**
    - 주어진 Baseline NU 예측오차에서 개선 효과를 극대화하는 요인 및 조합을 도출함.
    - Between-Wafer와 Within-Wafer 예측 성능을 악화시키지 않으면서 NU 예측 성능을 개선하는 조건을 도출함.

**Non-Goal**:

- 실제 증착 공정의 NU 개선 및 공정 제어(APC).
- NU 예측 성능 개선과 무관한 일반적인 모델 성능 지표 개발.
- 특정 AI/ML 모델 또는 알고리즘의 선정 및 구현.
- NU 예측 성능 개선과 직접적인 관련이 없는 위치별 증착두께 예측오차 분석.

## 2. Summary

Table 1. Summary of Key Equations

| 목적                    | 수학적 표현                                                                                          |
| :---------------------: | :--------------------------------------------------------------------------------------------------: |
| 두께 성분 분리          | $y_{ij} = \mu_i + s_{ij}$                                                                            |
| NU 절대예측오차         | $E_{\mathrm{NU},i}^{(m)} = \lvert NU_{i,\mathrm{pred}}^{(m)} - NU_{i,\mathrm{true}} \rvert$          |
| 대표 NU 예측오차        | $D_{\mathrm{NU}}^{(m)} = Q_{0.90}(\{ E_{\mathrm{NU},i}^{(m)} \}_{i=1}^{M})$                          |
| 모델 개선량             | $\Delta D_{\mathrm{NU}} = D_{\mathrm{NU}}^{(p)} - D_{\mathrm{NU}}^{(b)}$                             |
| 모델 개선율             | $R_{\mathrm{NU}} = 1 - \dfrac{D_{\mathrm{NU}}^{(p)}}{D_{\mathrm{NU}}^{(b)}}$                         |
| NU 예측오차 결정 관계   | $E_{\mathrm{NU}} = NU_{\mathrm{true}} \left\lvert \dfrac{e_\sigma - e_\mu}{1 + e_\mu} \right\rvert$  |
| Between-Wafer 개선 효과 | $I_\mu = D_{00} - D_{10}$                                                                            |
| Within-Wafer 개선 효과  | $I_\sigma = D_{00} - D_{01}$                                                                         |
| 전체 개선 효과          | $I_{\mathrm{combined}} = I_\mu + I_\sigma + I_{\mathrm{interaction}}$                                |
| 모델 최적화             | $\min D_{\mathrm{NU}}^{(p)}$ with Between/Within constraints                                         |

## 3. Notations and Assumptions

### 3.1 Notations

Table 2. Notation

| 기호                   | 정의                         |
| :--------------------: | :--------------------------: |
| $M$                    | 샘플 웨이퍼 수               |
| $N$                    | 웨이퍼당 측정 위치 수        |
| $i$                    | 웨이퍼 인덱스                |
| $j$                    | 측정 위치 인덱스             |
| $m \in \{b, p\}$       | Baseline 또는 Proposed Model |
| $y_{ij}$               | 실측 증착두께                |
| $\hat{y}_{ij}^{(m)}$   | 예측 증착두께                |
| $\mu_i$                | 실측 평균 두께               |
| $\sigma_i$             | 실측 두께 표준편차           |
| $s_{ij}$               | 실측 공간적 변동 성분        |
| $\hat{\mu}_i^{(m)}$    | 예측 평균 두께               |
| $\hat{\sigma}_i^{(m)}$ | 예측 두께 표준편차           |
| $\hat{s}_{ij}^{(m)}$   | 예측 공간적 변동 성분        |

Hat 을 붙인 기호는 모두 model $m$ 의 예측값이다. 특수 기호를 읽는 법은 [Appendix A](#appendix-a-terminology) 에 있다.

### 3.2 Assumptions

- 실측 및 예측 평균 두께는 양수이며, 상대 표준편차 오차를 정의하기 위해 실측 표준편차도 양수라고 가정함.
- 대표 NU 예측오차는 P90을 잠정 채택함.
- 모델 개선율은 $D_{\mathrm{NU}}^{(b)} \gt 0$ 일 때 정의함.
- 요인 조합별 개선 효과 분석은 수학적 가상 조합을 이용한 자체 제안이며, 실제 모델을 개별적으로 개선했을 때의 인과적 효과를 보장하지 않음.
- Between-Wafer 및 Within-Wafer 예측 성능 유지 조건은 NU 예측오차 상쇄에 의한 성능 왜곡을 방지하기 위한 제약조건으로 제안함.

## 4. Between-Wafer and Within-Wafer Decomposition

### 4.1. Thickness Decomposition

실측 증착두께:

```math
y_{ij} = \mu_i + s_{ij} \hspace{19em} (1)
```

예측 증착두께:

```math
\hat{y}_{ij}^{(m)} = \hat{\mu}_i^{(m)} + \hat{s}_{ij}^{(m)} \hspace{19em} (2)
```

### 4.2. Between-Wafer Component

```math
\mu_i := \frac{1}{N} \sum_{j=1}^{N} y_{ij} \hspace{19em} (3)
```

```math
\hat{\mu}_i^{(m)} := \frac{1}{N} \sum_{j=1}^{N} \hat{y}_{ij}^{(m)} \hspace{19em} (4)
```

### 4.3. Within-Wafer Component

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

## 5. NU Prediction Performance Improvement

### 5.1. Non-Uniformity

```math
NU_{i,\mathrm{true}} := \frac{\sigma_i}{\mu_i} \hspace{19em} (9)
```

```math
NU_{i,\mathrm{pred}}^{(m)} := \frac{\hat{\sigma}_i^{(m)}}{\hat{\mu}_i^{(m)}} \hspace{19em} (10)
```

### 5.2. NU Absolute Prediction Error

```math
E_{\mathrm{NU},i}^{(m)} := \left| NU_{i,\mathrm{pred}}^{(m)} - NU_{i,\mathrm{true}} \right| \hspace{19em} (11)
```

### 5.3. Wafer-Level NU Error Change

```math
\Delta E_{\mathrm{NU},i} := E_{\mathrm{NU},i}^{(p)} - E_{\mathrm{NU},i}^{(b)} \hspace{19em} (12)
```

### 5.4. Representative NU Prediction Error

전체 웨이퍼의 NU 절대예측오차에 대한 P90:

```math
D_{\mathrm{NU}}^{(m)} := Q_{0.90} \left( \{ E_{\mathrm{NU},i}^{(m)} \}_{i=1}^{M} \right) \hspace{19em} (13)
```

### 5.5. Model Improvement

#### NU Prediction Error Change

```math
\Delta D_{\mathrm{NU}} := D_{\mathrm{NU}}^{(p)} - D_{\mathrm{NU}}^{(b)} \hspace{19em} (14)
```

#### NU Prediction Error Reduction Rate

```math
R_{\mathrm{NU}} := 1 - \frac{D_{\mathrm{NU}}^{(p)}}{D_{\mathrm{NU}}^{(b)}} \hspace{19em} (15)
```

Table 3. Model Performance

| 모델 성능 | $\Delta D_{\mathrm{NU}}$ | $R_{\mathrm{NU}}$ |
| :-------: | :----------------------: | :---------------: |
| 개선      | $\lt 0$                  | $\gt 0$           |
| 동일      | $= 0$                    | $= 0$             |
| 악화      | $\gt 0$                  | $\lt 0$           |

## 6. Model Improvement Factor Analysis

### 6.1. Improvement Factors

Table 4. Improvement Factors

| 구분          | 개선 요인              | 수학적 정의                                                               |
| :-----------: | :--------------------: | :-----------------------------------------------------------------------: |
| Between-Wafer | 평균 두께 상대예측오차 | $e_{\mu,i}^{(m)} := \dfrac{\hat{\mu}_i^{(m)} - \mu_i}{\mu_i}$             |
| Within-Wafer  | 표준편차 상대예측오차  | $e_{\sigma,i}^{(m)} := \dfrac{\hat{\sigma}_i^{(m)} - \sigma_i}{\sigma_i}$ |

### 6.2. Relationship between Improvement Factors and NU Error

```math
E_{\mathrm{NU},i}^{(m)} = NU_{i,\mathrm{true}} \left| \frac{e_{\sigma,i}^{(m)} - e_{\mu,i}^{(m)}}{1 + e_{\mu,i}^{(m)}} \right| \hspace{19em} (16)
```

따라서 NU 예측오차는 평균 두께 상대예측오차와 표준편차 상대예측오차의 결합 함수로 표현된다.

### 6.3. Improvement Factor Combination

다음 함수를 정의한다.

```math
F_i(a, c) := NU_{i,\mathrm{true}} \left| \frac{c - a}{1 + a} \right| \hspace{19em} (17)
```

여기서 $a = e_{\mu,i}$, $c = e_{\sigma,i}$ 이다.

Table 5. Improvement Factor Combinations

| Case | Between-Wafer 요인 | Within-Wafer 요인 | NU 예측오차                                           |
| :--: | :----------------: | :---------------: | :---------------------------------------------------: |
| 00   | Baseline           | Baseline          | $E_{00,i} = F_i(e_{\mu,i}^{(b)}, e_{\sigma,i}^{(b)})$ |
| 10   | Proposed           | Baseline          | $E_{10,i} = F_i(e_{\mu,i}^{(p)}, e_{\sigma,i}^{(b)})$ |
| 01   | Baseline           | Proposed          | $E_{01,i} = F_i(e_{\mu,i}^{(b)}, e_{\sigma,i}^{(p)})$ |
| 11   | Proposed           | Proposed          | $E_{11,i} = F_i(e_{\mu,i}^{(p)}, e_{\sigma,i}^{(p)})$ |

각 조합의 대표 NU 예측오차:

```math
D_{uv} := Q_{0.90} \left( \{ E_{uv,i} \}_{i=1}^{M} \right) \hspace{19em} (18)
```

단, $u, v \in \{0, 1\}$ 이다.

### 6.4. Individual and Combined Improvement Effects

Table 6. Individual and Combined Improvement Effects

| 개선 요인     | 개선 효과                                                             |
| :-----------: | :-------------------------------------------------------------------: |
| Between-Wafer | $I_\mu = D_{00} - D_{10}$                                             |
| Within-Wafer  | $I_\sigma = D_{00} - D_{01}$                                          |
| Combined      | $I_{\mathrm{combined}} = D_{00} - D_{11}$                             |
| Interaction   | $I_{\mathrm{interaction}} = I_{\mathrm{combined}} - I_\mu - I_\sigma$ |

따라서 전체 개선 효과는 다음과 같이 분해된다.

```math
I_{\mathrm{combined}} = I_\mu + I_\sigma + I_{\mathrm{interaction}} \hspace{19em} (19)
```

또한,

```math
I_{\mathrm{combined}} = -\Delta D_{\mathrm{NU}} \hspace{19em} (20)
```

### 6.5. Interaction Effect and Error Cancellation

Table 7. Interaction Effect

| 조건                             | 의미                                 |
| :------------------------------: | :----------------------------------: |
| $I_{\mathrm{interaction}} \gt 0$ | 개별 개선 효과 합보다 큰 결합 효과   |
| $I_{\mathrm{interaction}} = 0$   | 가산적 개선 효과                     |
| $I_{\mathrm{interaction}} \lt 0$ | 개별 개선 효과 합보다 작은 결합 효과 |

특히 다음 조건에서는 NU 예측오차가 0 이 된다.

```math
e_{\sigma,i} = e_{\mu,i} \quad \Rightarrow \quad E_{\mathrm{NU},i} = 0 \hspace{19em} (21)
```

평균 및 표준편차 예측오차는 서로 상쇄될 수 있다.

### 6.6. Sensitivity Analysis

개선 요인별 민감도를 다음과 같이 정의한다.

```math
S_{\mu,i} := \frac{\partial E_{\mathrm{NU},i}}{\partial e_{\mu,i}} \hspace{19em} (22)
```

```math
S_{\sigma,i} := \frac{\partial E_{\mathrm{NU},i}}{\partial e_{\sigma,i}} \hspace{19em} (23)
```

식 (22) 와 식 (23) 을 이용하여 각 개선 요인의 변화에 따른 NU 예측오차의 변화 정도를 분석한다. 단, 절대값 함수의 미분 불가능 지점은 별도로 처리한다.

## 7. Model Improvement Optimization

### 7.1. Objective Function

Baseline Model 이 고정되어 있으므로,

```math
\min \Delta D_{\mathrm{NU}} \iff \min D_{\mathrm{NU}}^{(p)} \hspace{19em} (24)
```

### 7.2. Constraints

Between-Wafer Prediction Loss:

```math
L_{\mathrm{between}}^{(m)} := \frac{1}{M} \sum_{i=1}^{M} \left( \hat{\mu}_i^{(m)} - \mu_i \right)^2 \hspace{19em} (25)
```

Within-Wafer Prediction Loss:

```math
L_{\mathrm{within}}^{(m)} := \frac{1}{MN} \sum_{i=1}^{M} \sum_{j=1}^{N} \left( \hat{s}_{ij}^{(m)} - s_{ij} \right)^2 \hspace{19em} (26)
```

### 7.3. Constrained Optimization

```math
\begin{array}{ll}
\min & D_{\mathrm{NU}}^{(p)} \\
\mathrm{subject\ to} & L_{\mathrm{between}}^{(p)} \le L_{\mathrm{between}}^{(b)} \\
& L_{\mathrm{within}}^{(p)} \le L_{\mathrm{within}}^{(b)}
\end{array}
\hspace{19em} (27)
```

---

## Appendix A. Terminology

- **APC**: advanced process control. 측정값으로 다음 공정의 조건을 조정하는 공정 제어.
- **Baseline Model**: 비교의 기준으로 고정한 예측 모델. $m = b$.
- **Between-Wafer**: 웨이퍼 사이의 변동. 웨이퍼마다 구한 실측 평균 두께 $\mu_i$ 가 $i$ 에 따라 달라지는 성분.
- **NU**: Non-Uniformity. 한 웨이퍼에서 두께 표준편차를 평균 두께로 나눈 값.
- **P90**: 90 번째 percentile. $M$ 개 값을 오름차순으로 놓았을 때 값의 90 % 가 그 값 이하가 되는 값이며, 기호는 $Q_{0.90}$.
- **Proposed Model**: Baseline Model 과 비교하는 예측 모델. $m = p$.
- **Within-Wafer**: 한 웨이퍼 안의 변동. 측정 위치 $j$ 에 따라 달라지는 공간적 변동 성분 $s_{ij}$.

특수 기호를 읽는 법은 아래이다.

- $\hat{y}$: 영어로 "y hat", 한국어로 "와이 햇" 이라 읽는다.
- $\sum$: 영어로 "sum", 한국어로 "시그마" 라 읽는다.
- $\partial$: 영어로 "partial", 한국어로 "편미분" 이라 읽는다.
- $\lvert x \rvert$: 영어로 "absolute value of x", 한국어로 "x 의 절대값" 이라 읽는다.
- $\in$: 영어로 "element of", 한국어로 "속한다" 라 읽는다.
- $\Rightarrow$: 영어로 "implies", 한국어로 "이면" 이라 읽는다.
- $\iff$: 영어로 "if and only if", 한국어로 "동치" 라 읽는다.
- $:=$: 영어로 "is defined as", 한국어로 "로 정의한다" 라 읽는다.
