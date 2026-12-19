# Variance Reduction and Percentile NU Prediction Error
Version 100 | Created: 2026-12-17 | Updated: 2026-12-18 21:38 CST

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
- [Appendix B. Within-Wafer Improvement and NU Improvement](#appendix-b-within-wafer-improvement-and-nu-improvement)
    - [B.1 Notations and Assumptions](#b1-notations-and-assumptions)
    - [B.2 Standard Deviation Prediction Error Reduction](#b2-standard-deviation-prediction-error-reduction)
    - [B.3 Wafer-Level NU Prediction Error](#b3-wafer-level-nu-prediction-error)
    - [B.4 Representative NU Prediction Error](#b4-representative-nu-prediction-error)
    - [B.5 Improvement Effect Analysis](#b5-improvement-effect-analysis)
- [Appendix C. Representative NU of Multiple Wafers](#appendix-c-representative-nu-of-multiple-wafers)
    - [C.1 Definition](#c1-definition)
    - [C.2 Relationship with NU Arithmetic Mean](#c2-relationship-with-nu-arithmetic-mean)
    - [C.3 Application to Model Improvement Evaluation](#c3-application-to-model-improvement-evaluation)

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
| 대표 NU 예측오차        | $D_{\mathrm{NU}}^{(m)} = Q_q({\lbrace E_{\mathrm{NU},i}^{(m)} \rbrace}_{i=1}^{M})$                          |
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
| $m \in \lbrace b, p \rbrace$       | Baseline 또는 Proposed Model |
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
- 대표 NU 예측오차는 $Q_q$ ($q \in [0, 1]$) 로 정의하고, $q = 0.95$ (P95) 를 잠정 채택함.
- 수식은 $q$ 와 무관하게 동일하며, 수치 결과는 $q$ 에 따라 달라짐. Proposed 오차의 정렬값이 Baseline 오차 정렬값의 일정 배수일 때 (예: 식 (B8), (B10)) 에만 $R_{\mathrm{NU}}$ 가 $q$ 와 무관함.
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

전체 웨이퍼의 NU 절대예측오차에 대한 $q$ 분위수:

```math
D_{\mathrm{NU}}^{(m)} := Q_q \left( {\lbrace E_{\mathrm{NU},i}^{(m)} \rbrace}_{i=1}^{M} \right) \hspace{19em} (13)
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
D_{uv} := Q_q \left( {\lbrace E_{uv,i} \rbrace}_{i=1}^{M} \right) \hspace{19em} (18)
```

단, $u, v \in \lbrace 0, 1 \rbrace$ 이다.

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
- **P95**: $q = 0.95$ 인 $Q_q$.
- **Proposed Model**: Baseline Model 과 비교하는 예측 모델. $m = p$.
- **$Q_q$**: $q$ 분위수 ($q \in [0, 1]$). $M$ 개 값을 오름차순 $x_{(1)} \le \cdots \le x_{(M)}$ 으로 놓고 $h = (M - 1)\, q + 1$ 일 때 $Q_q = x_{(\lfloor h \rfloor)} + (h - \lfloor h \rfloor) \left( x_{(\lfloor h \rfloor + 1)} - x_{(\lfloor h \rfloor)} \right)$ 로 선형 보간한다 (Hyndman–Fan type 7, numpy 기본값). 단 $h = M$ 이면 $Q_q = x_{(M)}$ 이다. $q = 0$ 은 최솟값, $q = 1$ 은 최댓값이다.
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

## Appendix B. Within-Wafer Improvement and NU Improvement

Within-Wafer 예측 성능만 개선되는 경우, 표준편차 상대예측오차의 감소율과 대표 NU 예측오차 $D_{\mathrm{NU}} = Q_q$ 의 개선량 간의 수학적 관계를 정의한다.

### B.1 Notations and Assumptions

Table B1. Notation

| 기호                              | 정의                                                        |
| :-------------------------------: | :---------------------------------------------------------: |
| $e_{\mu,i}$                       | 웨이퍼 $i$ 의 평균 두께 상대예측오차 (두 모델 공통)         |
| $e_{\sigma,i}^{(b)}$              | 웨이퍼 $i$ 의 Baseline 표준편차 상대예측오차                |
| $e_{\sigma,i}^{(p)}$              | 웨이퍼 $i$ 의 Proposed 표준편차 상대예측오차                |
| $R_\sigma$                        | 표준편차 상대예측오차 감소율 (모든 웨이퍼 공통)             |
| $k_i$                             | 웨이퍼 $i$ 의 오차 비율 $e_{\mu,i} / e_{\sigma,i}^{(b)}$    |
| $D_{\mathrm{NU}}^{(b)}$, $D_{\mathrm{NU}}^{(p)}$ | Baseline, Proposed 대표 NU 예측오차 ($Q_q$) |
| $R_{\sigma,q}^{*}$                | $D_{\mathrm{NU}}^{(p)}$ 를 최소화하는 $R_\sigma$            |
| $m_\mu$, $s_\mu$                 | Baseline model 의 $e_{\mu,i}$ 분포의 평균, 표준편차 |
| $m_\sigma$, $s_\sigma$           | Baseline model 의 $e_{\sigma,i}^{(b)}$ 분포의 평균, 표준편차 |

- Within-Wafer 예측 성능만 개선되므로 평균 두께 상대예측오차는 Baseline Model 과 Proposed Model 에서 동일하다고 가정함.

```math
e_{\mu,i}^{(p)} = e_{\mu,i}^{(b)} = e_{\mu,i} \hspace{19em} (B1)
```

- 모든 웨이퍼에 동일한 $R_\sigma$ 가 적용된다고 가정함. 웨이퍼별 감소율이 다르면 식 (B4) 에 웨이퍼별 감소율을 넣어 $Q_q$ 를 산출해야 함.
- 표준편차 상대예측오차의 부호가 유지된다고 가정함 ($0 \le R_\sigma \le 1$).
- $e_{\sigma,i}^{(b)} \ne 0$ 이고 $D_{\mathrm{NU}}^{(b)} \gt 0$ 이라고 가정함.
- 표준편차 예측력 개선이 Within-Wafer 전체 공간 패턴의 예측력 개선을 보장하지는 않음.

### B.2 Standard Deviation Prediction Error Reduction

```math
R_\sigma := 1 - \frac{\left| e_{\sigma,i}^{(p)} \right|}{\left| e_{\sigma,i}^{(b)} \right|}, \qquad e_{\sigma,i}^{(p)} = (1 - R_\sigma)\, e_{\sigma,i}^{(b)} \hspace{19em} (B2)
```

$R_\sigma$ 는 Baseline 대비 감소율이므로, $R_\sigma = 0$ 이면 $e_{\sigma,i}^{(p)} = e_{\sigma,i}^{(b)}$ 이다. 식 (B1) 에 의해 평균 두께 상대예측오차도 같으므로 Proposed Model 은 Baseline Model 과 같아진다.

### B.3 Wafer-Level NU Prediction Error

식 (16) 과 식 (B1), (B2) 로부터 웨이퍼 $i$ 의 NU 절대예측오차는 다음과 같다.

```math
E_{\mathrm{NU},i}^{(b)} = NU_{i,\mathrm{true}} \left| \frac{e_{\sigma,i}^{(b)} - e_{\mu,i}}{1 + e_{\mu,i}} \right| \hspace{19em} (B3)
```

```math
E_{\mathrm{NU},i}^{(p)} = NU_{i,\mathrm{true}} \left| \frac{(1 - R_\sigma)\, e_{\sigma,i}^{(b)} - e_{\mu,i}}{1 + e_{\mu,i}} \right| \hspace{19em} (B4)
```

식 (B4) 에 $R_\sigma = 0$ 을 대입하면 식 (B3) 과 같아진다. 식 (B3), (B4) 는 $Q_q$ 를 산출하기 위한 웨이퍼별 구성 요소이다.

### B.4 Representative NU Prediction Error

식 (13) 의 $Q_q$ 평가 기준을 적용한다.

```math
D_{\mathrm{NU}}^{(b)} = Q_q \left( {\lbrace E_{\mathrm{NU},i}^{(b)} \rbrace}_{i=1}^{M} \right), \qquad D_{\mathrm{NU}}^{(p)} = Q_q \left( {\lbrace E_{\mathrm{NU},i}^{(p)} \rbrace}_{i=1}^{M} \right) \hspace{19em} (B5)
```

따라서 식 (14), (15) 는 다음과 같다.

```math
\Delta D_{\mathrm{NU}} = D_{\mathrm{NU}}^{(p)} - D_{\mathrm{NU}}^{(b)}, \qquad R_{\mathrm{NU}} = 1 - \frac{D_{\mathrm{NU}}^{(p)}}{D_{\mathrm{NU}}^{(b)}} \hspace{19em} (B6)
```

$D_{\mathrm{NU}}^{(p)}$ 는 식 (B4) 를 통해 $R_\sigma$ 에 따라 변한다.

식 (B5) 는 웨이퍼 기준으로 NU 오차를 계산한 후 percentile 로 $D_{\mathrm{NU}}$ 를 구한다. ⛔ 반면 예측 NU 와 실측 NU 를 각각 percentile 로 구한 후 그 차이로 $D_{\mathrm{NU}}$ 를 구하면, 웨이퍼끼리 대응시키지 않아 과대예측과 과소예측이 상쇄될 가능성이 있다.

### B.5 Improvement Effect Analysis

#### B.5.1 오차 비율이 모든 웨이퍼에서 같은 경우

모든 웨이퍼에서 $k_i = e_{\mu,i} / e_{\sigma,i}^{(b)} = k$ ($k \ne 1$) 이면, 식 (B3), (B4) 로부터

```math
E_{\mathrm{NU},i}^{(p)} = \frac{\left| 1 - R_\sigma - k \right|}{\left| 1 - k \right|}\, E_{\mathrm{NU},i}^{(b)} \hspace{19em} (B7)
```

이다. 모든 웨이퍼의 오차가 같은 배수로 변하므로, $Q_q$ 의 양의 동차성 $Q_q(cX) = c\, Q_q(X)$ ($c \ge 0$) 에 의해

```math
D_{\mathrm{NU}}^{(p)} = \frac{\left| 1 - R_\sigma - k \right|}{\left| 1 - k \right|}\, D_{\mathrm{NU}}^{(b)}, \qquad R_{\mathrm{NU}} = 1 - \frac{\left| 1 - R_\sigma - k \right|}{\left| 1 - k \right|} \hspace{19em} (B8)
```

이고, $R_{\mathrm{NU}}$ 는 $q$ 와 무관하다. $D_{\mathrm{NU}}^{(p)}$ 를 최소화하는 감소율은

```math
R_{\sigma,q}^{*} = 1 - k \hspace{19em} (B9)
```

이며, 이 값이 허용 범위 $[0, 1]$ 을 벗어나면 해당 범위의 경계에서 최적값을 구한다. 특히 모든 웨이퍼에서 $e_{\mu,i} = 0$ ($k = 0$) 이면

```math
\Delta D_{\mathrm{NU}} = -R_\sigma\, D_{\mathrm{NU}}^{(b)}, \qquad R_{\mathrm{NU}} = R_\sigma \hspace{19em} (B10)
```

이 되어 표준편차 상대예측오차 감소율과 NU 예측오차 감소율이 정확히 일치한다.

#### B.5.2 오차 비율이 웨이퍼마다 다른 경우

일반적으로 $k_i$ 는 웨이퍼마다 다르다. 이때 각 웨이퍼의 $E_{\mathrm{NU},i}^{(p)}$ 는 서로 다른 $R_\sigma = 1 - k_i$ 에서 최소가 되므로 $D_{\mathrm{NU}}^{(p)}$ 는 일반적으로 0 에 도달하지 않고, $R_{\mathrm{NU}} \ne R_\sigma$ 이며, $R_{\mathrm{NU}}$ 와 최소점은 $q$ 에 따라 달라진다. 최소점은 닫힌 해가 없으므로 수치 탐색으로 구한다.

```math
R_{\sigma,q}^{*} = \underset{0 \le R_\sigma \le 1}{\arg\min}\; D_{\mathrm{NU}}^{(p)} \hspace{19em} (B11)
```

따라서 표준편차 예측오차를 무조건 감소시키는 것이 NU 예측 성능 개선을 보장하지는 않는다.

<img src="variance-reduction-percentile-error-ko_fig/test-dataset-validation-flow.svg" width="680" style="max-width: 100%;" alt="Fig B1">

Fig B1. Test dataset 에 대한 Baseline model 과 Proposed model 의 검증 예제. Test dataset: 웨이퍼 $i = 1, \dots, M$ 의 참값 $NU_{i,\mathrm{true}} \sim U[2, 4]$ % (seed 1). Baseline model 예측오차: $e_{\mu,i} \sim N(m_\mu, s_\mu^2)$, $e_{\sigma,i}^{(b)} \sim N(m_\sigma, s_\sigma^2)$. Proposed model 예측오차: 식 (B1), (B2).

- $X_i \sim \text{분포}$ 는 웨이퍼마다 다른 값을 같은 분포에서 뽑는다는 뜻의 표준 표기이다.

<img src="variance-reduction-percentile-error-ko_fig/within-wafer-improvement.svg" width="700" style="max-width: 100%;" alt="Fig B2">

Fig B2. Fig B1 의 웨이퍼에 대해 $D_{\mathrm{NU}}^{(p)}$ 를 $R_\sigma$ 에 대해 그린 그림. 점선은 $D_{\mathrm{NU}}^{(b)}$ 이고, 화살표 끝이 닿는 점은 식 (B11) 의 $R_{\sigma,q}^{*}$ 에서의 Proposed 최소점이다.

- $R_{\sigma,q}^{*}$ 는 $q$ 에 따라 변동한다. 웨이퍼마다 $k_i$ 가 달라 $q$ 가 바뀌면 $Q_q$ 를 결정하는 웨이퍼가 바뀌기 때문이다.
- Fig B1 의 수치와 Fig B2 는 같은 folder 의 [src/within_wafer_improvement_figure.py](src/within_wafer_improvement_figure.py) 로 계산한다. `python3 src/within_wafer_improvement_figure.py --output-folder variance-reduction-percentile-error-ko_fig` 로 실행하며, numpy 와 matplotlib 이 필요하다. $R_{\sigma,q}^{*}$ 는 $R_\sigma$ 를 0.1 % 간격으로 탐색한 값이다.
- $q$, $M$, 오차 분포, $R_\sigma$ 를 slider 로 바꾸며 $D_{\mathrm{NU}}$ 를 보는 interactive chart 는 GitHub Pages 의 [https://ykim2718.github.io/Math/SPC/Variance-Reduction-Percentile-Error/within-wafer-improvement.html](https://ykim2718.github.io/Math/SPC/Variance-Reduction-Percentile-Error/within-wafer-improvement.html) 로 연다. 이 chart 는 자체 난수 표본을 쓰므로 같은 설정에서도 수치가 Fig B1, Fig B2 와 다르다.

## Appendix C. Representative NU of Multiple Wafers

NU 값이 다수 있을 때, 평균 두께의 평균과 두께 표준편차의 평균을 먼저 구한 뒤 NU 를 구하는 방법을 정의한다.

### C.1 Definition

$M$ 개의 웨이퍼에 대하여,

- $\mu_i$: 웨이퍼 $i$ 의 평균 두께
- $\sigma_i$: 웨이퍼 $i$ 의 두께 표준편차
- $NU_i = \sigma_i / \mu_i$: 웨이퍼 $i$ 의 NU

평균 두께의 평균과 표준편차의 평균은 아래이다.

```math
\bar{\mu} = \frac{1}{M} \sum_{i=1}^{M} \mu_i \hspace{19em} (C1)
```

```math
\bar{\sigma} = \frac{1}{M} \sum_{i=1}^{M} \sigma_i \hspace{19em} (C2)
```

따라서 대표 NU 를 다음과 같이 정의한다.

```math
NU_{\mathrm{rep}} = \frac{\bar{\sigma}}{\bar{\mu}} = \frac{\sum_{i=1}^{M} \sigma_i}{\sum_{i=1}^{M} \mu_i} \hspace{19em} (C3)
```

### C.2 Relationship with NU Arithmetic Mean

| 구분 | 수학적 정의 |
| :-- | :-- |
| NU 산술평균 | $NU_{\mathrm{avg}} = \dfrac{1}{M} \sum_{i=1}^{M} \dfrac{\sigma_i}{\mu_i}$ |
| 대표 NU | $NU_{\mathrm{rep}} = \dfrac{\bar{\sigma}}{\bar{\mu}}$ |

대표 NU 는 다음과 같이 평균 두께를 가중치로 하는 NU 가중평균과 정확히 동일하다.

```math
NU_{\mathrm{rep}} = \sum_{i=1}^{M} w_i\, NU_i, \qquad w_i = \frac{\mu_i}{\sum_{k=1}^{M} \mu_k} \hspace{19em} (C4)
```

모든 웨이퍼의 평균 두께가 동일하면 두 지표는 일치한다.

### C.3 Application to Model Improvement Evaluation

Baseline Model 과 Proposed Model 에 동일하게 적용하면 아래이다.

```math
NU_{\mathrm{rep,true}} = \frac{\bar{\sigma}}{\bar{\mu}} \hspace{19em} (C5)
```

```math
NU_{\mathrm{rep,pred}}^{(m)} = \frac{\overline{\hat{\sigma}}^{(m)}}{\overline{\hat{\mu}}^{(m)}} \hspace{19em} (C6)
```

```math
E_{\mathrm{NU,rep}}^{(m)} = \left| NU_{\mathrm{rep,pred}}^{(m)} - NU_{\mathrm{rep,true}} \right| \hspace{19em} (C7)
```

이 방법은 전체 웨이퍼를 대표하는 평균과 표준편차만으로 NU 예측오차의 수학적 관계를 간소화할 수 있다는 장점이 있다.

단, 주의할 점은 웨이퍼별 NU 과대예측과 과소예측이 서로 상쇄될 수 있다는 것이다. 따라서 기존 P95 NU 절대예측오차와는 다른 평가 지표이다. 또한 웨이퍼별 NU 값만으로는 계산할 수 없으며, 평균 두께 정보도 필요하다.

⛔

| 구분 | $NU_{\mathrm{rep}} = \bar\sigma / \bar\mu$ (C3) | $`Q_q\lbrace NU_i\rbrace`$ | $`D_{\mathrm{NU}} = Q_q\lbrace E_{\mathrm{NU},i}\rbrace`$ (본문) |
| :-- | :-- | :-- | :-- |
| 의미 | 평균 두께로 가중한 NU 평균 (C4) | 웨이퍼 NU 분포의 $q$ 분위수 | 웨이퍼별 NU 예측오차의 $q$ 분위수 |
| 필요 데이터 | $\mu_i$, $\sigma_i$ | $NU_i$ | $NU_{i,\mathrm{true}}$, 모델별 $\widehat{NU}_i$ |
| 오차 정의 | $\lvert NU_{\mathrm{rep,pred}} - NU_{\mathrm{rep,true}} \rvert$ | $`\lvert Q_q\lbrace \widehat{NU}_i\rbrace - Q_q\lbrace NU_{i,\mathrm{true}}\rbrace \rvert`$ | $`Q_q\lbrace \lvert \widehat{NU}_i - NU_{i,\mathrm{true}} \rvert\rbrace`$ |
| 웨이퍼 대응 | 없음, 합산 후 비교 | 없음, 두 분위수가 서로 다른 웨이퍼에서 나올 수 있음 | 같은 웨이퍼끼리 비교 |
| 과대·과소 예측 상쇄 | 발생 | 발생 | 없음 |
