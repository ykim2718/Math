# Variance Reduction and Percentile NU Prediction Error
Version 64 | Created: 2026-12-17 | Updated: 2026-12-18 01:39 CST

- [1. Purpose](#1-purpose)
- [2. Summary](#2-summary)
- [3. Notations and Assumptions](#3-notations-and-assumptions)
- [4. Definitions](#4-definitions)
- [5. Practical Interpretation](#5-practical-interpretation)
    - [5.1. Between-Wafer Mean Prediction Accuracy ($r_\mu \gt 0$, $r_\sigma = 0$)](#51-between-wafer-mean-prediction-accuracy-r_mu-gt-0-r_sigma--0)
    - [5.2. Within-Wafer Variance Prediction Accuracy ($r_\mu = 0$, $r_\sigma \gt 0$)](#52-within-wafer-variance-prediction-accuracy-r_mu--0-r_sigma-gt-0)
    - [5.3. Combined Improvement ($r_\mu = r_\sigma = r$)](#53-combined-improvement-r_mu--r_sigma--r)
    - [5.4. Percentile NU Prediction Error Reduction](#54-percentile-nu-prediction-error-reduction)
    - [5.5. Exact Mean Prediction](#55-exact-mean-prediction)
- [6. Worked Example](#6-worked-example)
    - [6.1. Baseline Example](#61-baseline-example)
    - [6.2. Three Improvement Cases](#62-three-improvement-cases)
    - [6.3. P95 Relation](#63-p95-relation)
- [7. Application](#7-application)
    - [7.1. Choice of Improvement Target](#71-choice-of-improvement-target)
    - [7.2. Required VRR for a Target Reduction](#72-required-vrr-for-a-target-reduction)
    - [7.3. Conditions Where the Relation Fails](#73-conditions-where-the-relation-fails)
    - [7.4. Interactive Simulation](#74-interactive-simulation)
- [Appendix A. Terminology](#appendix-a-terminology)
- [Appendix B. Derivation](#appendix-b-derivation)
    - [B.1. Equation (15)](#b1-equation-15)
    - [B.2. Equation (17)](#b2-equation-17)
    - [B.3. Equations (18), (19)](#b3-equations-18-19)
    - [B.4. Equation (20)](#b4-equation-20)
    - [B.5. Equation (21)](#b5-equation-21)
    - [B.6. Equations (22), (23), (24)](#b6-equations-22-23-24)
    - [B.7. Equation (25)](#b7-equation-25)
- [Appendix C. Dataset Template](#appendix-c-dataset-template)
    - [C.1. Between-Wafer Only ($r_\mu \gt 0$, $r_\sigma = 0$)](#c1-between-wafer-only-r_mu-gt-0-r_sigma--0)
    - [C.2. Within-Wafer Only ($r_\mu = 0$, $r_\sigma \gt 0$)](#c2-within-wafer-only-r_mu--0-r_sigma-gt-0)
    - [C.3. Between-Wafer and Within-Wafer ($r_\mu = r_\sigma = r$)](#c3-between-wafer-and-within-wafer-r_mu--r_sigma--r)

## 1. Purpose

**Problem Statement**:

- 반도체 wafer 의 증착 박막 두께를 예측할 때, wafer 의 위치별 두께를 예측한다.
- 예측 결과는 wafer 별 NU (Non-Uniformity) 로 표현된다.
- Proposed Model 이 Between-wafer 특성인 wafer 별 평균 두께와 within-wafer 특성인 위치별 두께 분산을 나누어 예측할 때, NU 예측의 절대오차 (absolute error) 에서 구한 $q$ 번째 percentile ($P_{q}$) 이 얼마나 줄어드는지를 구하는 관계식이 없다.

**Goal**:

1. Between-wafer variation 의 특성인 wafer 평균 두께의 예측과 within-wafer variation 의 특성인 위치별 두께 분산의 예측으로 나누어 관계식을 각각 구하고, wafer 평균 두께의 예측과 위치별 두께 분산의 예측을 함께 개선한 경우의 관계식을 구한다.
2. Goal 1 의 세 경우 (between-wafer 평균만 개선, within-wafer 분산만 개선, between-wafer 평균과 within-wafer 분산을 함께 개선) 마다 VRR (variance reduction ratio) 과 $P_{q}$ NU 예측의 절대오차에서 구한 감소량, 감소율 사이의 관계식을 구한다. $q$ 는 90, 95, 99 같은 임의의 percentile 수준이다.

**Non-Goal**:

- VRR 을 APC (advanced process control) 지표로 고른 근거는 다루지 않는다. 그 근거는 [APC Performance Metrics](../APC%20Performance%20Metrics/apc-performance-metrics-ko.md) 에 있다.
- Uniformity index 의 정의와 해석은 다루지 않는다. 그 내용은 [The Wafer Uniformity Index](../Uniformity/wafer-uniformity-index-ko.md) 에 있다.
- Percentile 수준 $q$ 를 고르는 근거는 다루지 않는다.

## 2. Summary

1. NU 예측오차는 1차 근사 (first-order approximation) 에서 표준편차가 만든 성분에서 평균이 만든 성분을 뺀 값이다.
    - 평균 예측과 within-wafer 분산 예측 가운데 한쪽만 개선하면 그 성분만 줄어, 두 성분이 서로 상쇄되던 wafer 에서는 NU 예측의 절대오차가 커질 수 있다.
    - Between-wafer 평균과 within-wafer 분산을 함께 개선하면 NU 예측오차의 분산은 두 성분의 분산과 공분산으로 정해지는 NU 예측의 실효 VRR $r_e$ 만큼 줄고, 두 VRR 이 같은 $r$ 이면 모든 wafer 의 NU 예측오차가 $\sqrt{1 - r}$ 배가 된다.
2. Between-wafer 평균 예측과 within-wafer 분산 예측의 VRR 이 같은 $r$ 이면 $P_q$ NU 예측의 절대오차에서 구한 감소율은 $q$ 에 관계없이 근사적으로 $r_{P_q} \approx 1 - \sqrt{1 - r}$ 이고, 감소량은 Baseline Model 의 $P_q$ NU 예측의 절대오차에 비례하여 $q$ 마다 다르다.
    - 모든 wafer 에서 평균이 만든 성분이 표준편차가 만든 성분보다 매우 작으면, within-wafer 분산 예측만 개선해도 $r_{P_q} \approx 1 - \sqrt{1 - r_\sigma}$ 이다.
    - Between-wafer 평균만 개선하면 $P_q$ NU 예측의 절대오차가 준다는 보장이 없다.

## 3. Notations and Assumptions

Table 1. Symbols

| Symbol                           | Meaning                                                                                             | Shape  | Unit              | Assumption                              |
| :------------------------------: | :-------------------------------------------------------------------------------------------------: | :----: | :---------------: | :-------------------------------------: |
| $N$                              | wafer 의 개수                                                                                       | scalar | -                 | $N \ge 2$                               |
| $\mu$                            | wafer 하나에서 두께의 평균                                                                          | scalar | nm                | $\mu \gt 0$                             |
| $\sigma$                         | wafer 하나에서 두께의 표준편차                                                                      | scalar | nm                | $\sigma \ge 0$                          |
| $\mu_{\mathrm{true}}$            | 실측 두께로 구한 $\mu$                                                                              | scalar | nm                | $\mu_{\mathrm{true}} \gt 0$             |
| $\sigma_{\mathrm{true}}$         | 실측 두께로 구한 $\sigma$                                                                           | scalar | nm                | $\sigma_{\mathrm{true}} \gt 0$          |
| $\mu_{\mathrm{pred,base}}$       | Baseline Model 의 예측 두께로 구한 $\mu$                                                            | scalar | nm                | $\mu_{\mathrm{pred,base}} \gt 0$        |
| $\sigma_{\mathrm{pred,base}}$    | Baseline Model 의 예측 두께로 구한 $\sigma$                                                         | scalar | nm                | $\sigma_{\mathrm{pred,base}} \ge 0$     |
| $NU$                             | wafer 하나에서 두께의 Non-Uniformity                                                                | scalar | %                 | 없음                                    |
| $NU_{\mathrm{true}}$             | 실측 두께로 구한 $NU$                                                                               | scalar | %                 | 없음                                    |
| $NU_{\mathrm{pred,base}}$        | Baseline Model 의 예측 두께로 구한 $NU$                                                             | scalar | %                 | 없음                                    |
| $NU_{\mathrm{pred,model}}$       | Proposed Model 의 예측 두께로 구한 $NU$                                                             | scalar | %                 | 없음                                    |
| $e_{\mathrm{base}}$              | wafer 하나에서 Baseline Model 의 NU 예측오차                                                        | scalar | %p                | 없음                                    |
| $e_{\mathrm{model}}$             | wafer 하나에서 Proposed Model 의 NU 예측오차                                                        | scalar | %p                | 없음                                    |
| $\delta_{\mu,\mathrm{base}}$     | wafer 하나에서 Baseline Model 의 $\mu$ 예측 상대오차                                                | scalar | -                 | 없음                                    |
| $\delta_{\mu,\mathrm{model}}$    | wafer 하나에서 Proposed Model 의 $\mu$ 예측 상대오차                                                | scalar | -                 | 없음                                    |
| $\delta_{\sigma,\mathrm{base}}$  | wafer 하나에서 Baseline Model 의 $\sigma$ 예측 상대오차                                             | scalar | -                 | 없음                                    |
| $\delta_{\sigma,\mathrm{model}}$ | wafer 하나에서 Proposed Model 의 $\sigma$ 예측 상대오차                                             | scalar | -                 | 없음                                    |
| $e_{\mu,\mathrm{base}}$          | Baseline Model 의 NU 예측오차 가운데 $\mu$ 의 예측 상대오차로 생긴 성분                             | scalar | %p                | 없음                                    |
| $e_{\sigma,\mathrm{base}}$       | Baseline Model 의 NU 예측오차 가운데 $\sigma$ 의 예측 상대오차로 생긴 성분                          | scalar | %p                | 없음                                    |
| $\mathrm{Var}(\cdot)$            | N 개 wafer 의 값으로 구한 분산                                                                      | scalar | 인자 단위의 제곱  | $\mathrm{Var}(e_{\mathrm{base}}) \gt 0$ |
| $\mathrm{Cov}(\cdot, \cdot)$     | N 개 wafer 의 값으로 구한 공분산                                                                    | scalar | 두 인자 단위의 곱 | 없음                                    |
| $V_\mu$                          | $\mathrm{Var}(e_{\mu,\mathrm{base}})$                                                               | scalar | %p²               | 없음                                    |
| $V_\sigma$                       | $\mathrm{Var}(e_{\sigma,\mathrm{base}})$                                                            | scalar | %p²               | 없음                                    |
| $C_{\sigma\mu}$                  | $\mathrm{Cov}(e_{\sigma,\mathrm{base}}, e_{\mu,\mathrm{base}})$                                     | scalar | %p²               | 없음                                    |
| $c_\mu$                          | 성분별 비례 축소에서 $\delta_{\mu,\mathrm{model}}$ 을 $\delta_{\mu,\mathrm{base}}$ 로 나눈 값       | scalar | -                 | $c_\mu \ge 0$                           |
| $c_\sigma$                       | 성분별 비례 축소에서 $\delta_{\sigma,\mathrm{model}}$ 을 $\delta_{\sigma,\mathrm{base}}$ 로 나눈 값 | scalar | -                 | $c_\sigma \ge 0$                        |
| $r$                              | $r_\mu = r_\sigma$ 일 때 두 VRR 의 공통값                                                           | scalar | -                 | 없음                                    |
| $q$                              | percentile 수준 (P90 이면 90)                                                                       | scalar | -                 | $0 \le q \le 100$                       |
| $P_q(\cdot)$                     | N 개 값을 오름차순으로 놓고 0 부터 센 위치 $(q/100)(N - 1)$ 에서 이웃한 두 값을 선형 보간한 값      | scalar | 인자의 단위       | 없음                                    |
| $r_{P_q}$                        | Proposed Model 의 $P_q$ NU 예측의 절대오차가 Baseline Model 보다 줄어든 비율                        | scalar | -                 | 없음                                    |

아래첨자 pred 는 예측값, true 는 실측값을 뜻하므로 hat 을 붙이지 않는다. 이 문서에 hat 을 붙인 기호는 없다. 아래첨자 base 는 Baseline Model, model 은 Proposed Model 을 뜻한다. 아래첨자 base 와 model 을 뗀 $e$, $\delta_\mu$, $\delta_\sigma$, $NU_{\mathrm{pred}}$, $\mu_{\mathrm{pred}}$, $\sigma_{\mathrm{pred}}$ 는 두 model 에 모두 성립하는 식에 쓴다. Unit 열의 - 는 단위가 없는 값이다. 특수 기호를 읽는 법은 [Appendix A](#appendix-a-terminology) 에 있다.

문서의 식은 아래 가정에서 성립한다.

- $r_\mu$ 와 $r_\sigma$ 는 0 이상 1 이하이다. 분산이 늘어 두 VRR 이 음수인 경우는 다루지 않는다. $r_e$ 는 두 VRR 과 두 성분의 분산, 공분산으로 정해지며 음수일 수 있다.
- 모든 wafer 에서 $\left| \delta_{\mu,\mathrm{base}} \right| \ll 1$ 이고 $\left| \delta_{\mu,\mathrm{model}} \right| \ll 1$ 이다. 이 문서는 이 조건에서 쓰는 근사를 1차 근사라 부른다.
- 모든 wafer 에서 $\delta_{\mu,\mathrm{model}} = c_\mu \delta_{\mu,\mathrm{base}}$ 이고 $\delta_{\sigma,\mathrm{model}} = c_\sigma \delta_{\sigma,\mathrm{base}}$ 이며, $c_\mu$ 와 $c_\sigma$ 가 wafer 마다 같다. 이 문서는 이 조건을 성분별 비례 축소라 부른다.
- $\mathrm{Var}(\delta_{\mu,\mathrm{base}}) \gt 0$ 이고 $\mathrm{Var}(\delta_{\sigma,\mathrm{base}}) \gt 0$ 이다. 이 두 값이 VRR 의 분모이다.
- Baseline Model 의 $|e_{\mathrm{base}}|$ 로 구한 $P_q$ 는 0 보다 크다. 이 값이 감소율의 분모이다.

## 4. Definitions

> **Definition: Between-wafer mean prediction VRR**<br>
> Wafer 별 두께 평균 예측의 VRR $r_\mu$ 는 N 개 wafer 에서 Proposed Model 의 $\mu$ 예측 상대오차의 분산이 Baseline Model 의 $\mu$ 예측 상대오차의 분산보다 줄어든 비율이다.
> ```math
> r_\mu := 1 - \frac{\mathrm{Var}(\delta_{\mu,\mathrm{model}})}{\mathrm{Var}(\delta_{\mu,\mathrm{base}})} \hspace{19em} (1)
> ```

> **Definition: Within-wafer variance prediction VRR**<br>
> Wafer 별 두께 분산 예측의 VRR $r_\sigma$ 는 N 개 wafer 에서 Proposed Model 의 $\sigma$ 예측 상대오차의 분산이 Baseline Model 의 $\sigma$ 예측 상대오차의 분산보다 줄어든 비율이다.
> ```math
> r_\sigma := 1 - \frac{\mathrm{Var}(\delta_{\sigma,\mathrm{model}})}{\mathrm{Var}(\delta_{\sigma,\mathrm{base}})} \hspace{19em} (2)
> ```

> **Definition: Effective NU prediction VRR**<br>
> NU 예측의 실효 VRR $r_e$ 는 N 개 wafer 에서 Proposed Model 의 NU 예측오차 분산이 Baseline Model 의 NU 예측오차 분산보다 줄어든 비율이다. NU 는 within-wafer 특성인 두께 표준편차를 between-wafer 특성인 두께 평균으로 나눈 백분율이므로, $r_e$ 에는 wafer 별 두께 평균 예측과 두께 분산 예측의 개선이 함께 들어간다.
> ```math
> r_e := 1 - \frac{\mathrm{Var}(e_{\mathrm{model}})}{\mathrm{Var}(e_{\mathrm{base}})} \hspace{19em} (3)
> ```

> **Definition: NU prediction absolute error**<br>
> NU 예측의 절대오차는 wafer 하나에서 NU 예측값에서 NU 실측값을 뺀 NU 예측오차의 절댓값 $\left| e_{\mathrm{base}} \right|$, $\left| e_{\mathrm{model}} \right|$ 이며, 단위는 %p 이다.

> **Definition: Percentile NU prediction absolute error**<br>
> $P_q$ NU 예측의 절대오차 $E^q_{\mathrm{base}}$, $E^q_{\mathrm{model}}$ 은 N 개 wafer 에서 NU 예측의 절대오차를 모아 구한 $q$ 번째 percentile 이다.
> ```math
> E^q_{\mathrm{base}} := P_q\left( \left| e_{\mathrm{base}} \right| \right) \hspace{19em} (4)
> ```
> ```math
> E^q_{\mathrm{model}} := P_q\left( \left| e_{\mathrm{model}} \right| \right) \hspace{19em} (5)
> ```

> **Definition: Percentile NU prediction error reduction**<br>
> $P_q$ NU 예측의 절대오차에서 구한 변화량 $\Delta E^q$ 는 $E^q_{\mathrm{model}}$ 에서 $E^q_{\mathrm{base}}$ 를 뺀 값이고, $\Delta E^q \lt 0$ 일 때 $-\Delta E^q$ 를 감소량이라 한다. 감소율 $r_{P_q}$ 는 $E^q_{\mathrm{model}}$ 이 $E^q_{\mathrm{base}}$ 보다 줄어든 비율이다.
> ```math
> \Delta E^q := E^q_{\mathrm{model}} - E^q_{\mathrm{base}} \hspace{19em} (6)
> ```
> ```math
> r_{P_q} := 1 - \frac{E^q_{\mathrm{model}}}{E^q_{\mathrm{base}}} \hspace{19em} (7)
> ```

> **Definition: NU, NU prediction error and relative prediction error**<br>
> 아래 식은 $NU$, $e_{\mathrm{base}}$, $e_{\mathrm{model}}$, $\delta_\mu$, $\delta_\sigma$, $e_{\mu,\mathrm{base}}$, $e_{\sigma,\mathrm{base}}$ 를 계산한다. $NU_{\mathrm{true}}$ 는 $\sigma_{\mathrm{true}}$ 와 $\mu_{\mathrm{true}}$ 로, $NU_{\mathrm{pred,base}}$ 와 $NU_{\mathrm{pred,model}}$ 은 각 model 의 $\sigma_{\mathrm{pred}}$ 와 $\mu_{\mathrm{pred}}$ 로 구한다. $\delta_\mu$ 와 $\delta_\sigma$ 에 아래첨자 base, model 을 붙인 값은 각 model 의 $\mu_{\mathrm{pred}}$ 와 $\sigma_{\mathrm{pred}}$ 로 구한다.
> ```math
> NU := \frac{\sigma}{\mu} \times 100\% \hspace{19em} (8)
> ```
> ```math
> e_{\mathrm{base}} := NU_{\mathrm{pred,base}} - NU_{\mathrm{true}} \hspace{19em} (9)
> ```
> ```math
> e_{\mathrm{model}} := NU_{\mathrm{pred,model}} - NU_{\mathrm{true}} \hspace{19em} (10)
> ```
> ```math
> \delta_\mu := \frac{\mu_{\mathrm{pred}}}{\mu_{\mathrm{true}}} - 1 \hspace{19em} (11)
> ```
> ```math
> \delta_\sigma := \frac{\sigma_{\mathrm{pred}}}{\sigma_{\mathrm{true}}} - 1 \hspace{19em} (12)
> ```
> ```math
> e_{\mu,\mathrm{base}} := NU_{\mathrm{true}}\, \delta_{\mu,\mathrm{base}} \hspace{19em} (13)
> ```
> ```math
> e_{\sigma,\mathrm{base}} := NU_{\mathrm{true}}\, \delta_{\sigma,\mathrm{base}} \hspace{19em} (14)
> ```

NU 예측오차가 양수이면 과대예측, 음수이면 과소예측이다. $\Delta E^q \lt 0$ 이면 $r_{P_q} \gt 0$ 이고, $P_q$ NU 예측의 절대오차가 줄어든 것이다.

Within-wafer 분산 $\sigma^2$ 의 예측 상대오차는 $(1 + \delta_\sigma)^2 - 1 = 2\delta_\sigma + \delta_\sigma^2$ 이므로, $|\delta_\sigma| \ll 1$ 이면 $2\delta_\sigma$ 이다. 식 (2) 는 두 분산의 비이므로 2 배가 약분되어, $r_\sigma$ 를 $\sigma^2$ 의 예측 상대오차로 정의해도 이 근사에서 값이 같다.

## 5. Practical Interpretation

Wafer 하나에서 NU 예측오차는 $\mu$ 와 $\sigma$ 의 예측 상대오차로 아래처럼 적힌다 (유도는 [B.1](#b1-equation-15)).

```math
e = NU_{\mathrm{true}}\, \frac{\delta_\sigma - \delta_\mu}{1 + \delta_\mu} \hspace{19em} (15)
```

1차 근사에서 식 (15) 의 분모 $1 + \delta_\mu$ 를 1 로 두면 아래이다. 식 (16) 의 오른쪽 변은 식 (15) 의 오른쪽 변을 $1 + \delta_\mu$ 배 한 값이므로, 이 근사의 상대오차는 $\delta_\mu$ 이다.

```math
e \approx NU_{\mathrm{true}} \left( \delta_\sigma - \delta_\mu \right) \hspace{19em} (16)
```

식 (13), (14) 에서 Baseline Model 의 식 (16) 은 $e_{\mathrm{base}} \approx e_{\sigma,\mathrm{base}} - e_{\mu,\mathrm{base}}$ 이다. $\sigma$ 를 과대예측하면 NU 예측오차가 커지고, $\mu$ 를 과대예측하면 작아진다.

성분별 비례 축소에서 Proposed Model 의 NU 예측오차는 아래이다 (유도는 [B.2](#b2-equation-17)).

```math
e_{\mathrm{model}} \approx \sqrt{1 - r_\sigma}\, e_{\sigma,\mathrm{base}} - \sqrt{1 - r_\mu}\, e_{\mu,\mathrm{base}} \hspace{19em} (17)
```

### 5.1. Between-Wafer Mean Prediction Accuracy ($r_\mu \gt 0$, $r_\sigma = 0$)

$r_\sigma = 0$ 이고 $r_\mu \gt 0$ 이면, Proposed Model 의 NU 예측오차는 아래이다 (유도는 [B.3](#b3-equations-18-19)).

```math
e_{\mathrm{model}} \approx e_{\mathrm{base}} + \left( 1 - \sqrt{1 - r_\mu} \right) e_{\mu,\mathrm{base}} \hspace{19em} (18)
```

식 (18) 은 $e_{\mathrm{base}}$ 에 $e_{\mu,\mathrm{base}}$ 와 부호가 같은 값을 더한다.

- $e_{\mu,\mathrm{base}}$ 와 $e_{\mathrm{base}}$ 의 부호가 반대인 wafer 에서는, 더하는 값의 절댓값이 $2 \left| e_{\mathrm{base}} \right|$ 보다 작으면 NU 예측의 절대오차가 준다.
- $e_{\mu,\mathrm{base}}$ 와 $e_{\mathrm{base}}$ 의 부호가 같은 wafer 에서는 NU 예측의 절대오차가 커진다. 이 wafer 에서는 $e_{\sigma,\mathrm{base}} \approx e_{\mathrm{base}} + e_{\mu,\mathrm{base}}$ 도 같은 부호여서, 두 성분이 서로 상쇄되던 wafer 이다.
- 식 (18) 에 wafer 마다의 $e_{\mu,\mathrm{base}}$ 가 들어 있으므로, $E^q_{\mathrm{base}}$ 와 $r_\mu$ 만으로는 $E^q_{\mathrm{model}}$ 을 구할 수 없다.

### 5.2. Within-Wafer Variance Prediction Accuracy ($r_\mu = 0$, $r_\sigma \gt 0$)

$r_\mu = 0$ 이고 $r_\sigma \gt 0$ 이면, Proposed Model 의 NU 예측오차는 아래이다 (유도는 [B.3](#b3-equations-18-19)).

```math
e_{\mathrm{model}} \approx e_{\mathrm{base}} - \left( 1 - \sqrt{1 - r_\sigma} \right) e_{\sigma,\mathrm{base}} \hspace{19em} (19)
```

식 (19) 는 $e_{\mathrm{base}}$ 에서 $e_{\sigma,\mathrm{base}}$ 와 부호가 같은 값을 뺀다.

- $e_{\sigma,\mathrm{base}}$ 와 $e_{\mathrm{base}}$ 의 부호가 같은 wafer 에서는, 빼는 값의 절댓값이 $2 \left| e_{\mathrm{base}} \right|$ 보다 작으면 NU 예측의 절대오차가 준다.
- $e_{\sigma,\mathrm{base}}$ 와 $e_{\mathrm{base}}$ 의 부호가 반대인 wafer 에서는 NU 예측의 절대오차가 커진다. 이 wafer 에서는 $e_{\mu,\mathrm{base}} \approx e_{\sigma,\mathrm{base}} - e_{\mathrm{base}}$ 가 $e_{\sigma,\mathrm{base}}$ 와 같은 부호여서, 두 성분이 서로 상쇄되던 wafer 이다.
- 모든 wafer 에서 $\left| e_{\mu,\mathrm{base}} \right| \ll \left| e_{\sigma,\mathrm{base}} \right|$ 이면 $e_{\mathrm{base}} \approx e_{\sigma,\mathrm{base}}$ 이므로, 식 (19) 는 $e_{\mathrm{model}} \approx \sqrt{1 - r_\sigma} e_{\mathrm{base}}$ 이다.
- 식 (13), (14) 에서 $\left| e_{\mu,\mathrm{base}} \right| / \left| e_{\sigma,\mathrm{base}} \right| = \left| \delta_{\mu,\mathrm{base}} \right| / \left| \delta_{\sigma,\mathrm{base}} \right|$ 이다. 예를 들어 $|\delta_{\mu,\mathrm{base}}|$ 가 1% 이고 $|\delta_{\sigma,\mathrm{base}}|$ 가 10% 에서 30% 이면 이 비는 1/10 에서 1/30 이다.
- 성분별 비례 축소에서 $r_\mu = 0$ 이면 식 (1) 에서 $c_\mu = 1$ 이므로, 모든 wafer 에서 $\delta_{\mu,\mathrm{model}} = \delta_{\mu,\mathrm{base}}$ 이다. 이때 식 (15) 의 분모 $1 + \delta_\mu$ 가 두 model 에서 같으므로, 식 (19) 는 1차 근사 없이 $e_{\mathrm{model}} = e_{\mathrm{base}} - \left( 1 - \sqrt{1 - r_\sigma} \right) NU_{\mathrm{true}} \delta_{\sigma,\mathrm{base}} / \left( 1 + \delta_{\mu,\mathrm{base}} \right)$ 로 성립한다. 그래도 $e_{\mathrm{model}}$ 은 $e_{\mathrm{base}}$ 에 비례하지 않으므로, $E^q_{\mathrm{model}}$ 과 $E^q_{\mathrm{base}}$ 의 관계는 $e_{\mu,\mathrm{base}}$ 에 따라 달라진다.

### 5.3. Combined Improvement ($r_\mu = r_\sigma = r$)

$r_\mu$ 와 $r_\sigma$ 가 다르면 식 (17) 의 두 성분이 다른 배율로 줄고, NU 예측의 실효 VRR 은 아래이다 (유도는 [B.4](#b4-equation-20)).

```math
r_e \approx 1 - \frac{(1 - r_\sigma) V_\sigma + (1 - r_\mu) V_\mu - 2 \sqrt{(1 - r_\sigma)(1 - r_\mu)}\, C_{\sigma\mu}}{V_\sigma + V_\mu - 2 C_{\sigma\mu}} \hspace{19em} (20)
```

$r_\mu = r_\sigma = r$ 이면 식 (17) 의 두 배율이 같아, Proposed Model 의 NU 예측오차는 아래이다 (유도는 [B.5](#b5-equation-21)). 식 (20) 에 $r_\mu = r_\sigma = r$ 을 넣으면 $r_e \approx r$ 이다.

```math
e_{\mathrm{model}} \approx \sqrt{1 - r}\, e_{\mathrm{base}} \hspace{19em} (21)
```

### 5.4. Percentile NU Prediction Error Reduction

식 (21) 의 근사에서 Proposed Model 의 $P_q$ NU 예측의 절대오차와 그 변화량, 감소율은 아래 근사식이다 (유도는 [B.6](#b6-equations-22-23-24)).

```math
E^q_{\mathrm{model}} \approx \sqrt{1 - r}\, E^q_{\mathrm{base}} \hspace{19em} (22)
```

```math
\Delta E^q \approx \left( \sqrt{1 - r} - 1 \right) E^q_{\mathrm{base}} \hspace{19em} (23)
```

```math
r_{P_q} \approx 1 - \sqrt{1 - r} \hspace{19em} (24)
```

식 (24) 의 $r_{P_q}$ 는 식 (21) 의 근사에서 구한 근사값이다.

목표 감소율 $r_{P_q}$ 에 필요한 VRR 은 식 (24) 를 $r$ 에 대해 푼 아래이다 (유도는 [B.7](#b7-equation-25)).

```math
r \approx 1 - \left( 1 - r_{P_q} \right)^2 \hspace{19em} (25)
```

- 식 (24) 에 $q$ 가 없으므로 감소율은 P90, P95, P99 에서 같다.
- 식 (23) 의 감소량은 $E^q_{\mathrm{base}}$ 에 비례하므로 $q$ 마다 다르다.
- $0 \lt r \lt 1$ 이면 $\sqrt{1 - r} \gt 1 - r$ 이므로 $r_{P_q} \lt r$ 이다.
- [5.2](#52-within-wafer-variance-prediction-accuracy-r_mu--0-r_sigma-gt-0) 의 조건 $\left| e_{\mu,\mathrm{base}} \right| \ll \left| e_{\sigma,\mathrm{base}} \right|$ 에서는 within-wafer 분산 예측만 개선해도, $r$ 대신 $r_\sigma$ 를 넣은 식 (22), (23), (24) 가 근사적으로 성립한다.

식 (24) 로 구한 $r$ 마다의 감소율은 아래 Table 2 이다.

Table 2. Percentile NU prediction error reduction for a given variance reduction

| $r$ | $r_{P_q}$ | $E^q_{\mathrm{model}} / E^q_{\mathrm{base}}$ |
| :-: | :-------: | :------------------------------------------: |
| 10% | 5.13%     | 0.9487                                       |
| 20% | 10.56%    | 0.8944                                       |
| 30% | 16.33%    | 0.8367                                       |
| 40% | 22.54%    | 0.7746                                       |
| 50% | 29.29%    | 0.7071                                       |
| 60% | 36.75%    | 0.6325                                       |
| 70% | 45.23%    | 0.5477                                       |
| 75% | 50.00%    | 0.5000                                       |
| 80% | 55.28%    | 0.4472                                       |
| 90% | 68.38%    | 0.3162                                       |

$r = 50\%$ 이면 $P_q$ NU 예측의 절대오차는 29.29% 줄고, $P_q$ NU 예측의 절대오차를 50% 줄이려면 $r = 75\%$ 가 필요하다.

### 5.5. Exact Mean Prediction

어느 model 이 모든 wafer 에서 평균을 정확히 예측하여 $\delta_\mu = 0$ 이면, 그 model 에서 식 (15) 의 분모가 1 이어서 $e = NU_{\mathrm{true}} \delta_\sigma$ 이고 1차 근사가 필요 없다. 평균을 정확히 예측하는 model 에 따라 아래 세 경우로 나뉜다.

#### Baseline Model Only ($\delta_{\mu,\mathrm{base}} = 0$, $\delta_{\mu,\mathrm{model}} \ne 0$)

$\delta_{\mu,\mathrm{base}} = 0$ 이고 $\delta_{\mu,\mathrm{model}} \ne 0$ 인 경우이다.

- 식 (13) 에서 $e_{\mu,\mathrm{base}} = 0$ 이므로 1차 근사 없이 $e_{\mathrm{base}} = e_{\sigma,\mathrm{base}}$ 이다.
- 성분별 비례 축소에서는 $\delta_{\mu,\mathrm{model}} = c_\mu \delta_{\mu,\mathrm{base}} = 0$ 이므로, 이 경우는 성분별 비례 축소를 따르지 않는다. 식 (1) 의 분모 $\mathrm{Var}(\delta_{\mu,\mathrm{base}})$ 가 0 이어서 $r_\mu$ 는 정의되지 않는다.
- $\delta_{\sigma,\mathrm{model}} = c_\sigma \delta_{\sigma,\mathrm{base}}$ 이면 식 (16) 에서 $e_{\mathrm{model}} \approx \sqrt{1 - r_\sigma} e_{\mathrm{base}} - NU_{\mathrm{true}} \delta_{\mu,\mathrm{model}}$ 이다. Proposed Model 이 Baseline Model 에 없던 평균 예측오차를 더하므로 식 (22) 부터 식 (25) 까지는 성립하지 않고, $r_{P_q}$ 는 식 (7) 로 구한다.

#### Proposed Model Only ($\delta_{\mu,\mathrm{base}} \ne 0$, $\delta_{\mu,\mathrm{model}} = 0$)

$\delta_{\mu,\mathrm{base}} \ne 0$ 이고 $\delta_{\mu,\mathrm{model}} = 0$ 인 경우이다.

- 식 (1) 의 분자가 0 이므로 $r_\mu = 1$ 이고, 성분별 비례 축소에서 $c_\mu = 0$ 이다.
- Proposed Model 은 1차 근사 없이 $e_{\mathrm{model}} = NU_{\mathrm{true}} \delta_{\sigma,\mathrm{model}} = \sqrt{1 - r_\sigma} e_{\sigma,\mathrm{base}}$ 이다. 이 값은 식 (17) 에 $r_\mu = 1$ 을 넣은 값과 같다.
- Baseline Model 은 $e_{\mathrm{base}} \approx e_{\sigma,\mathrm{base}} - e_{\mu,\mathrm{base}}$ 이므로, $E^q_{\mathrm{model}}$ 을 $E^q_{\mathrm{base}}$ 로 나눈 값은 $e_{\mu,\mathrm{base}}$ 에 따라 달라진다. $r_\sigma \lt 1$ 이면 $r_\mu \ne r_\sigma$ 이므로 식 (22) 부터 식 (25) 까지는 성립하지 않고, $r_{P_q}$ 는 식 (7) 로 구한다.

#### Both Models ($\delta_{\mu,\mathrm{base}} = \delta_{\mu,\mathrm{model}} = 0$)

$\delta_{\mu,\mathrm{base}} = \delta_{\mu,\mathrm{model}} = 0$ 인 경우이다.

- 두 model 모두 1차 근사 없이 $e = NU_{\mathrm{true}} \delta_\sigma$ 이다. 성분별 비례 축소에서 식 (2) 는 $r_\sigma = 1 - c_\sigma^2$ 이므로, 모든 wafer 에서 $e_{\mathrm{model}} = \sqrt{1 - r_\sigma} e_{\mathrm{base}}$ 이다.
- $r$ 대신 $r_\sigma$ 를 넣은 식 (22) 부터 식 (25) 까지가 등식으로 성립한다.
- 식 (1) 의 분모 $\mathrm{Var}(\delta_{\mu,\mathrm{base}})$ 가 0 이어서 $r_\mu$ 는 정의되지 않는다.

## 6. Worked Example

### 6.1. Baseline Example

Goal 1 의 세 경우를 N = 5 개 wafer 의 같은 Baseline Model 값으로 계산한다. 모든 wafer 에서 $\mu_{\mathrm{true}} = 100$ nm 이고, Baseline Model 의 예측값은 식 (11), (12) 에서 $\mu_{\mathrm{pred,base}} = 100 \left( 1 + \delta_{\mu,\mathrm{base}} \right)$ nm, $\sigma_{\mathrm{pred,base}} = \sigma_{\mathrm{true}} \left( 1 + \delta_{\sigma,\mathrm{base}} \right)$ 이다.

Table 3. Five-wafer example of the Baseline Model

| Wafer | $\mu_{\mathrm{true}}$ (nm) | $\sigma_{\mathrm{true}}$ (nm) | $NU_{\mathrm{true}}$ (%) | $\delta_{\mu,\mathrm{base}}$ | $\delta_{\sigma,\mathrm{base}}$ | $e_{\mathrm{base}}$ (%p) |
| :---: | :------------------------: | :---------------------------: | :----------------------: | :--------------------------: | :-----------------------------: | :----------------------: |
| 1     | 100.0                      | 2.0                           | 2.0                      | -0.02                        | 0.20                            | 0.4490                   |
| 2     | 100.0                      | 3.0                           | 3.0                      | 0.02                         | -0.20                           | -0.6471                  |
| 3     | 100.0                      | 2.5                           | 2.5                      | 0.04                         | 0.04                            | 0.0000                   |
| 4     | 100.0                      | 4.0                           | 4.0                      | -0.02                        | -0.10                           | -0.3265                  |
| 5     | 100.0                      | 3.5                           | 3.5                      | 0.00                         | 0.30                            | 1.0500                   |

- $e_{\mathrm{base}}$ 는 식 (15) 로 구한다.
- Wafer 3 은 $\delta_{\mu,\mathrm{base}} = \delta_{\sigma,\mathrm{base}}$ 여서 두 성분이 상쇄되어 $e_{\mathrm{base}} = 0$ 인 wafer 이다.
- $|e_{\mathrm{base}}|$ 를 오름차순으로 놓으면 0.0000, 0.3265, 0.4490, 0.6471, 1.0500 이고, P90 의 위치는 $0.9 \times (5 - 1) = 3.6$ 이므로 $E_{\mathrm{base}}^{90} = 0.6471 + 0.6 \times (1.0500 - 0.6471) = 0.8888\%p$ 이다.

### 6.2. Three Improvement Cases

세 경우 모두 개선하는 성분의 VRR 이 75% 인 경우 $c_\mu$ 또는 $c_\sigma$ 가 $\sqrt{1 - 0.75} = 0.5$ 이다. 세 경우를 계산하는 dataset 은 [Appendix C](#appendix-c-dataset-template) 에 있다. 식 (15) 로 구한 $e_{\mathrm{model}}$ 은 아래 Table 4 이다.

Table 4. Proposed Model NU prediction error $e_{\mathrm{model}}$ in the three cases (%p)

| Wafer | Between-wafer only ($r_\mu = 75\%$) | Within-wafer only ($r_\sigma = 75\%$) | Between-wafer and within-wafer ($r_\mu = r_\sigma = 75\%$) |
| :---: | :---------------------------------: | :-----------------------------------: | :--------------------------------------------------------: |
| 1     | 0.4242                              | 0.2449                                | 0.2222                                                     |
| 2     | -0.6238                             | -0.3529                               | -0.3267                                                    |
| 3     | 0.0490                              | -0.0481                               | 0.0000                                                     |
| 4     | -0.3636                             | -0.1224                               | -0.1616                                                    |
| 5     | 1.0500                              | 0.5250                                | 0.5250                                                     |

아래에서 상쇄는 두 성분 $e_{\sigma,\mathrm{base}} = NU_{\mathrm{true}} \delta_{\sigma,\mathrm{base}}$ (식 (14)) 와 $e_{\mu,\mathrm{base}} = NU_{\mathrm{true}} \delta_{\mu,\mathrm{base}}$ (식 (13)) 를 빼서 그 차이가 줄어드는 일을 가리킨다.

세 경우의 P90 을 식 (6), (7) 로, NU 예측의 실효 VRR 을 식 (3) 으로 구하면 아래 Table 5 이다.

Table 5. P90 NU prediction absolute error $E^{90}$ and effective NU prediction VRR $r_e$ in the three cases

| Case                           | $E_{\mathrm{base}}^{90}$ (%p) | $E_{\mathrm{model}}^{90}$ (%p) | $\Delta E^{90}$ (%p) | $r_{P_{90}}$ | $r_e$  |
| :----------------------------: | :---------------------------: | :----------------------------: | :------------------: | :----------: | :----: |
| Between-wafer only             | 0.8888                        | 0.8795                         | -0.0093              | 1.05%        | 1.43%  |
| Within-wafer only              | 0.8888                        | 0.4562                         | -0.4326              | 48.68%       | 73.77% |
| Between-wafer and within-wafer | 0.8888                        | 0.4457                         | -0.4431              | 49.86%       | 74.95% |

#### Between-Wafer Only

Between-wafer 평균만 개선하면 $\delta_{\mu,\mathrm{model}} = 0.5 \delta_{\mu,\mathrm{base}}$, $\delta_{\sigma,\mathrm{model}} = \delta_{\sigma,\mathrm{base}}$ 이다.

- Wafer 3 에서 상쇄가 깨져 NU 예측의 절대오차가 0 에서 0.0490%p 로 커진다.
- $V_\mu$ 가 $V_\sigma$ 의 1.2% 여서 $r_{P_{90}}$ 이 1.05% 에 그친다.

#### Within-Wafer Only

Within-wafer 분산만 개선하면 $\delta_{\sigma,\mathrm{model}} = 0.5 \delta_{\sigma,\mathrm{base}}$, $\delta_{\mu,\mathrm{model}} = \delta_{\mu,\mathrm{base}}$ 이다.

- Wafer 3 에서 상쇄가 깨져 NU 예측의 절대오차가 0 에서 0.0481%p 로 커진다.
- $r_{P_{90}}$ 48.68% 는 $1 - \sqrt{1 - 0.75} = 50\%$ 에 가깝다. 차이는 wafer 3 처럼 $e_{\mu,\mathrm{base}}$ 를 무시할 수 없는 wafer 에서 생긴다.

#### Between-Wafer and Within-Wafer

Between-wafer 평균과 within-wafer 분산을 함께 개선하면 $\delta_{\mu,\mathrm{model}} = 0.5 \delta_{\mu,\mathrm{base}}$, $\delta_{\sigma,\mathrm{model}} = 0.5 \delta_{\sigma,\mathrm{base}}$ 이다.

- Wafer 3 에서 두 예측 상대오차가 같은 배율로 줄어 상쇄가 남아, $e_{\mathrm{model}} = 0$ 이다.
- $r_{P_{90}}$ 49.86% 와 $r_e$ 74.95% 는 식 (24) 의 50% 와 $r = 75\%$ 에 가깝다. 차이는 식 (15) 의 분모 $1 + \delta_\mu$ 를 1 로 둔 1차 근사에서 생긴다.

### 6.3. P95 Relation

Between-wafer 평균과 within-wafer 분산을 함께 개선하여 두 VRR 이 $r_\mu = r_\sigma = r = 52\%$ 로 같은 경우, Goal 2 의 관계식을 $q = 95$, $E_{\mathrm{base}}^{95} = 2.620\%p$ 에서 계산하면 식 (22), (23), (24) 에서 아래 Table 6 이다.

Table 6. Worked example for P95 ($E^{95}$, $\Delta E^{95}$, $r_{P_{95}}$)

| Item                      | Value    |
| :-----------------------: | :------: |
| $E_{\mathrm{base}}^{95}$  | 2.620%p  |
| $E_{\mathrm{model}}^{95}$ | 1.815%p  |
| $\Delta E^{95}$           | -0.805%p |
| $r_{P_{95}}$              | 30.72%   |

식 (22), (24) 를 그리면 아래 Fig 1 이다.

<img src="variance-reduction-percentile-error-ko_fig/variance-reduction-percentile-error.svg" width="800" style="max-width: 100%;" alt="Fig 1">

Fig 1. Percentile NU prediction absolute error under proportional error reduction

- (a) 회색 점선은 $E^q_{\mathrm{model}} = E^q_{\mathrm{base}}$ 이고, 실선은 $r = 25\%$, $50\%$, $75\%$ 에서 식 (22) 의 기울기 $\sqrt{1 - r}$ 인 직선이다. 검은 점선과 두 점은 Table 6 의 값이며, 빨간 세로선의 길이가 감소량 $0.805\%p$ 이다.
- (b) 식 (24) 의 $r_{P_q}$ 는 회색 점선 $r_{P_q} = r$ 보다 아래에 있고, 두 검은 점은 Table 2 의 $r = 50\%$, $75\%$ 행이다.
- Fig 1 은 같은 folder 의 [src/variance_reduction_percentile_figure.py](src/variance_reduction_percentile_figure.py) 로 그린다. `python3 src/variance_reduction_percentile_figure.py --output-folder variance-reduction-percentile-error-ko_fig` 로 실행하며, numpy 와 matplotlib 이 필요하다.

## 7. Application

### 7.1. Choice of Improvement Target

Proposed Model 의 성능을 VRR 로 보고할 때 세 개선 대상을 견주면 아래 Table 7 이다.

Table 7. Comparison of the three improvement targets on $P_q$ and $r_{P_q}$

| Item                                    | Between-wafer only    | Within-wafer only                       | Between-wafer and within-wafer with the same $r$ |
| :-------------------------------------: | :-------------------: | :-------------------------------------: | :----------------------------------------------: |
| Guaranteed $P_q$ reduction              | 없음                  | 평균 성분이 매우 작으면 근사적으로 있음 | 성분별 비례 축소에서 있음                        |
| Model $P_q$ from Baseline $P_q$ and VRR | 불가능                | 평균 성분이 매우 작으면 근사적으로 가능 | 성분별 비례 축소에서 가능                        |
| $r_{P_q}$ across $q$                    | $q$ 마다 다를 수 있음 | 평균 성분이 매우 작으면 근사적으로 같음 | 성분별 비례 축소에서 같음                        |

평균 성분이 매우 작다는 것은 모든 wafer 에서 $\left| e_{\mu,\mathrm{base}} \right| \ll \left| e_{\sigma,\mathrm{base}} \right|$ 라는 뜻이다.

### 7.2. Required VRR for a Target Reduction

$P_q$ NU 예측의 절대오차를 30% 줄이려면 식 (25) 에서 $r = 1 - (1 - 0.30)^2 = 51\%$ 가 필요하다. 이 값은 $r_\mu = r_\sigma = 51\%$ 인 성분별 비례 축소에서 성립하고, 모든 wafer 에서 $\left| e_{\mu,\mathrm{base}} \right| \ll \left| e_{\sigma,\mathrm{base}} \right|$ 이면 $r_\sigma = 51\%$ 만으로도 근사적으로 성립한다.

두 model 이 평균을 정확히 예측한 경우 ([5.5](#55-exact-mean-prediction)), $E^q_{\mathrm{base}} = 2.621\%p$ 와 $E^q_{\mathrm{model}} = 1.7\%p$ 에서 식 (7) 의 $r_{P_q}$ 는 35.14% 이다. 이 경우 식 (25) 는 $r$ 대신 $r_\sigma$ 를 넣은 등식이므로 $r_\sigma = 1 - (1 - 0.3514)^2 = 57.93\%$ 이다.

### 7.3. Conditions Where the Relation Fails

성분별 비례 축소, $r_\mu = r_\sigma$, 1차 근사 가운데 하나라도 성립하지 않으면 식 (21) 부터 식 (25) 까지가 성립하지 않는다.

- $r_\mu \ne r_\sigma$ 이고 $e_{\mu,\mathrm{base}}$ 를 무시할 수 없으면 $e_{\mathrm{model}}$ 이 $e_{\mathrm{base}}$ 에 비례하지 않는다. 이때 식 (20) 으로 $r_e$ 는 구할 수 있지만, 근사 $r_{P_q} \approx 1 - \sqrt{1 - r_e}$ 는 성립하지 않는다.
- 두 성분이 상쇄되던 wafer 에서 한쪽만 개선하면 NU 예측의 절대오차가 커진다. Table 4 의 wafer 3 이 그 경우이다.
- $|\delta_\mu|$ 가 커서 1차 근사가 깨지면 식 (16) 의 상대오차 $\delta_\mu$ 가 커진다. 이때는 식 (15) 로 wafer 마다 $e_{\mathrm{model}}$ 을 구한다.
- Proposed Model 이 모든 wafer 의 NU 예측오차에 같은 값을 더하면 (bias 이동), $\mathrm{Var}(e_{\mathrm{model}}) = \mathrm{Var}(e_{\mathrm{base}})$ 여서 $r_e = 0$ 이지만 $E^q_{\mathrm{model}}$ 은 달라진다. Table 3 의 $e_{\mathrm{base}}$ 에 모두 0.5 를 더하면 $E_{\mathrm{model}}^{90}$ 은 1.3096%p 로, $E_{\mathrm{base}}^{90}$ 의 0.8888%p 보다 크다.
- 예측 상대오차가 wafer 마다 서로 다른 배율로 줄면 $r_{P_q}$ 가 $q$ 마다 달라질 수 있다. 이때는 P90, P95, P99 를 N 개 wafer 의 $|e_{\mathrm{model}}|$ 로 식 (5) 대로 직접 계산한다.

### 7.4. Interactive Simulation

개선 경우를 직접 바꾸어 계산해 보는 interactive chart 는 [GitHub Pages](https://ykim2718.github.io/Math/SPC/Variance-Reduction-Percentile-Error/variance-reduction-percentile-error.html) 에서 연다.

- 경우는 between-wafer 평균만 개선, within-wafer 분산만 개선 ($\delta_{\mu,\mathrm{base}} = \delta_{\mu,\mathrm{model}}$), between-wafer 평균과 within-wafer 분산을 함께 개선, 그리고 [5.5](#55-exact-mean-prediction) 의 세 경우 ($\delta_{\mu,\mathrm{base}} = 0$, $\delta_{\mu,\mathrm{model}} = 0$, $\delta_{\mu,\mathrm{base}} = \delta_{\mu,\mathrm{model}} = 0$) 가운데 하나를 고른다. 5.5 의 세 경우에서는 $\delta_\sigma$ 에만 $\sqrt{1 - r}$ 을 곱하고, $\delta_{\mu,\mathrm{base}} = 0$ 인 경우의 $\delta_{\mu,\mathrm{model}}$ 은 wafer 의 $\delta_{\mu,\mathrm{base}}$ 값을 그대로 쓴다.
- 개선하는 성분의 VRR $r$ 과 $q$ (90, 95, 99) 를 고르면, 개선하는 성분의 예측 상대오차에 $\sqrt{1 - r}$ 을 곱하고 식 (15) 로 wafer 마다 $e_{\mathrm{model}}$ 을 구한다.
- Wafer 는 Table 3 의 5 개 wafer 와 무작위 wafer 가운데 고른다. 무작위 wafer 는 $NU_{\mathrm{true}}$ 를 2% 에서 4% 사이 균등분포로, $\delta_{\mu,\mathrm{base}}$ 와 $\delta_{\sigma,\mathrm{base}}$ 를 평균 0 인 정규분포로 만들며, wafer 수와 두 표준편차를 바꿀 수 있다.
- Chart 에는 wafer 마다 $|e_{\mathrm{base}}|$ 와 $|e_{\mathrm{model}}|$ 이 점으로, 식 (22) 가 직선으로 그려지고, $E^q_{\mathrm{base}}$, $E^q_{\mathrm{model}}$, $\Delta E^q$, $r_{P_q}$, 식 (24) 의 값, $r_e$ 가 함께 나온다.
- Table 3 의 wafer 에서 $r = 75\%$, $q = 90$ 으로 두면 세 경우의 값이 Table 5 와 같다.

---

## Appendix A. Terminology

- **%p**: percentage point. 두 백분율 (%) 의 값을 그대로 뺀 차이.
- **absolute error**: 절대오차. 예측값에서 실측값을 뺀 값의 절댓값.
- **APC**: advanced process control. 공정 data 로 다음 공정의 조건을 조정하는 제어.
- **Baseline Model**: 견주는 기준인 기존 예측 model.
- **between-wafer variation**: N 개 wafer 에서 wafer 마다 하나씩 구한 값의 분산. 이 문서에서는 wafer 평균 두께 $\mu$ 의 wafer 사이 변동이며, $\mu$ 의 예측 정확도가 개선 대상이다.
- **first-order approximation**: 1차 근사. 작은 양의 곱과 거듭제곱을 버리고 1 차 항만 남긴 근사.
- **NU**: Non-Uniformity. Wafer 하나에서 두께의 표준편차를 평균으로 나눈 백분율.
- **percentile**: N 개 값을 오름차순으로 놓고 0 부터 센 위치 $(q/100)(N - 1)$ 에서 이웃한 두 값을 선형 보간한 값.
- **Proposed Model**: Baseline Model 과 견주는 새 예측 model.
- **relative prediction error**: 예측 상대오차. 예측값을 실측값으로 나눈 값에서 1 을 뺀 값.
- **VRR**: variance reduction ratio. 줄인 뒤의 분산을 줄이기 전의 분산으로 나눈 값을 1 에서 뺀 값.
- **within-wafer variation**: wafer 하나의 측정 위치마다 구한 두께의 분산 $\sigma^2$. 이 문서에서는 위치별 두께 분산의 예측 정확도가 개선 대상이다.

특수 기호는 아래처럼 읽는다.

- $\delta_{\mu}$, $\delta_{\sigma}$: 영어로 "delta mu", "delta sigma", 한국어로 "델타 뮤", "델타 시그마" 라 읽는다. 아래첨자 base, model 이 붙으면 그 뒤에 "base", "model" 을 이어 읽는다.
- $\left| e_{\mathrm{base}} \right|$: 영어로 "absolute value of e base", 한국어로 "e base 의 절댓값" 이라 읽는다.
- $\sqrt{1 - r}$: 영어로 "square root of one minus r", 한국어로 "1 빼기 r 의 제곱근" 이라 읽는다.
- $E^q$: 영어로 "E superscript q", 한국어로 "E 위첨자 q" 라 읽는다. 위첨자 $q$ 는 거듭제곱이 아니라 percentile 수준이다.
- $\Delta E^q$: 영어로 "delta E superscript q", 한국어로 "델타 E 위첨자 q" 라 읽는다.
- $\ll$: 영어로 "much less than", 한국어로 "보다 매우 작다" 라 읽는다.
- $:=$: 영어로 "is defined as", 한국어로 "로 정의한다" 라 읽는다.

## Appendix B. Derivation

### B.1. Equation (15)

```math
NU_{\mathrm{pred}} = \frac{\sigma_{\mathrm{true}} \left( 1 + \delta_\sigma \right)}{\mu_{\mathrm{true}} \left( 1 + \delta_\mu \right)} \times 100\% \hspace{19em} (26)
```

- 식 (26): 식 (11), (12) 를 $\mu_{\mathrm{pred}}$, $\sigma_{\mathrm{pred}}$ 에 대해 풀어 식 (8) 에 넣는다.

```math
NU_{\mathrm{pred}} = NU_{\mathrm{true}}\, \frac{1 + \delta_\sigma}{1 + \delta_\mu} \hspace{19em} (27)
```

- 식 (27): 식 (8) 에서 $NU_{\mathrm{true}} = \sigma_{\mathrm{true}} / \mu_{\mathrm{true}} \times 100\%$ 이다.

```math
e = NU_{\mathrm{true}} \left( \frac{1 + \delta_\sigma}{1 + \delta_\mu} - 1 \right) \hspace{19em} (28)
```

- 식 (28): 식 (9), (10) 에 식 (27) 을 넣고 $NU_{\mathrm{true}}$ 로 묶는다.

괄호 안을 통분하면 식 (15) 가 성립한다.

```math
e = NU_{\mathrm{true}}\, \frac{\delta_\sigma - \delta_\mu}{1 + \delta_\mu} \hspace{19em} (15)
```

### B.2. Equation (17)

```math
\mathrm{Var}(\delta_{\mu,\mathrm{model}}) = c_\mu^2\, \mathrm{Var}(\delta_{\mu,\mathrm{base}}) \hspace{19em} (29)
```

- 식 (29): 성분별 비례 축소의 $\delta_{\mu,\mathrm{model}} = c_\mu \delta_{\mu,\mathrm{base}}$ 에, 상수를 곱한 값의 분산은 그 상수의 제곱 배라는 분산의 성질을 쓴다.

```math
c_\mu = \sqrt{1 - r_\mu} \hspace{19em} (30)
```

- 식 (30): 식 (1) 에 식 (29) 를 넣어 $r_\mu = 1 - c_\mu^2$ 를 얻고, $c_\mu \ge 0$ 이므로 양의 제곱근을 취한다.

```math
c_\sigma = \sqrt{1 - r_\sigma} \hspace{19em} (31)
```

- 식 (31): 식 (2) 에 식 (29), (30) 과 같은 단계를 $\delta_\sigma$ 에 대해 밟는다.

```math
e_{\mathrm{model}} \approx NU_{\mathrm{true}} \left( c_\sigma\, \delta_{\sigma,\mathrm{base}} - c_\mu\, \delta_{\mu,\mathrm{base}} \right) \hspace{19em} (32)
```

- 식 (32): 식 (16) 을 Proposed Model 에 쓰고, 성분별 비례 축소의 두 식을 넣는다.

식 (13), (14), (30), (31) 을 넣으면 식 (17) 이 성립한다.

```math
e_{\mathrm{model}} \approx \sqrt{1 - r_\sigma}\, e_{\sigma,\mathrm{base}} - \sqrt{1 - r_\mu}\, e_{\mu,\mathrm{base}} \hspace{19em} (17)
```

### B.3. Equations (18), (19)

```math
e_{\mathrm{base}} \approx e_{\sigma,\mathrm{base}} - e_{\mu,\mathrm{base}} \hspace{19em} (33)
```

- 식 (33): 식 (16) 을 Baseline Model 에 쓰고, 식 (13), (14) 를 넣는다.

```math
e_{\mathrm{model}} \approx e_{\sigma,\mathrm{base}} - \sqrt{1 - r_\mu}\, e_{\mu,\mathrm{base}} \hspace{19em} (34)
```

- 식 (34): 식 (17) 에 $r_\sigma = 0$ 을 넣는다.

```math
e_{\mathrm{model}} \approx e_{\mathrm{base}} + e_{\mu,\mathrm{base}} - \sqrt{1 - r_\mu}\, e_{\mu,\mathrm{base}} \hspace{19em} (35)
```

- 식 (35): 식 (33) 에서 $e_{\sigma,\mathrm{base}} \approx e_{\mathrm{base}} + e_{\mu,\mathrm{base}}$ 를 식 (34) 에 넣는다.

$e_{\mu,\mathrm{base}}$ 의 항을 묶으면 식 (18) 이 성립한다.

```math
e_{\mathrm{model}} \approx e_{\mathrm{base}} + \left( 1 - \sqrt{1 - r_\mu} \right) e_{\mu,\mathrm{base}} \hspace{19em} (18)
```

```math
e_{\mathrm{model}} \approx \sqrt{1 - r_\sigma}\, e_{\sigma,\mathrm{base}} - e_{\mu,\mathrm{base}} \hspace{19em} (36)
```

- 식 (36): 식 (17) 에 $r_\mu = 0$ 을 넣는다.

```math
e_{\mathrm{model}} \approx \sqrt{1 - r_\sigma}\, e_{\sigma,\mathrm{base}} - e_{\sigma,\mathrm{base}} + e_{\mathrm{base}} \hspace{19em} (37)
```

- 식 (37): 식 (33) 에서 $e_{\mu,\mathrm{base}} \approx e_{\sigma,\mathrm{base}} - e_{\mathrm{base}}$ 를 식 (36) 에 넣는다.

$e_{\sigma,\mathrm{base}}$ 의 항을 묶으면 식 (19) 가 성립한다.

```math
e_{\mathrm{model}} \approx e_{\mathrm{base}} - \left( 1 - \sqrt{1 - r_\sigma} \right) e_{\sigma,\mathrm{base}} \hspace{19em} (19)
```

### B.4. Equation (20)

```math
\mathrm{Var}(e_{\mathrm{base}}) \approx V_\sigma + V_\mu - 2 C_{\sigma\mu} \hspace{19em} (38)
```

- 식 (38): 식 (33) 에, 두 값의 차의 분산은 두 분산의 합에서 공분산의 2 배를 뺀 값이라는 분산의 성질을 쓴다.

```math
\mathrm{Var}(e_{\mathrm{model}}) \approx (1 - r_\sigma) V_\sigma + (1 - r_\mu) V_\mu - 2 \sqrt{(1 - r_\sigma)(1 - r_\mu)}\, C_{\sigma\mu} \hspace{19em} (39)
```

- 식 (39): 식 (17) 에 같은 성질을 쓰고, 상수를 곱한 두 값의 공분산은 두 상수의 곱의 배라는 공분산의 성질을 쓴다.

식 (3) 에 식 (38), (39) 를 넣으면 식 (20) 이 성립한다.

```math
r_e \approx 1 - \frac{(1 - r_\sigma) V_\sigma + (1 - r_\mu) V_\mu - 2 \sqrt{(1 - r_\sigma)(1 - r_\mu)}\, C_{\sigma\mu}}{V_\sigma + V_\mu - 2 C_{\sigma\mu}} \hspace{19em} (20)
```

### B.5. Equation (21)

```math
e_{\mathrm{model}} \approx \sqrt{1 - r} \left( e_{\sigma,\mathrm{base}} - e_{\mu,\mathrm{base}} \right) \hspace{19em} (40)
```

- 식 (40): 식 (17) 에 $r_\mu = r_\sigma = r$ 을 넣고 $\sqrt{1 - r}$ 로 묶는다.

식 (33) 을 넣으면 식 (21) 이 성립한다.

```math
e_{\mathrm{model}} \approx \sqrt{1 - r}\, e_{\mathrm{base}} \hspace{19em} (21)
```

### B.6. Equations (22), (23), (24)

```math
\left| e_{\mathrm{model}} \right| \approx \sqrt{1 - r}\, \left| e_{\mathrm{base}} \right| \hspace{19em} (41)
```

- 식 (41): 식 (21) 의 양변에 절댓값을 취하며, $\sqrt{1 - r} \ge 0$ 이다.

```math
P_q\left( \left| e_{\mathrm{model}} \right| \right) \approx \sqrt{1 - r}\, P_q\left( \left| e_{\mathrm{base}} \right| \right) \hspace{19em} (42)
```

- 식 (42): 0 이상의 상수를 곱해도 N 개 값의 순서가 바뀌지 않고, 선형 보간은 이웃한 두 값의 가중 평균이므로 상수를 $P_q$ 밖으로 꺼낼 수 있다.

식 (4), (5) 에서 식 (42) 의 양변은 $E^q_{\mathrm{model}}$ 과 $\sqrt{1 - r} E^q_{\mathrm{base}}$ 이므로 근사식 식 (22) 가 성립한다.

```math
E^q_{\mathrm{model}} \approx \sqrt{1 - r}\, E^q_{\mathrm{base}} \hspace{19em} (22)
```

식 (6) 에 식 (22) 를 넣고 $E^q_{\mathrm{base}}$ 로 묶으면 근사식 식 (23) 이 성립한다.

```math
\Delta E^q \approx \left( \sqrt{1 - r} - 1 \right) E^q_{\mathrm{base}} \hspace{19em} (23)
```

식 (7) 에 식 (22) 를 넣고 $E^q_{\mathrm{base}}$ 를 약분하면 근사식 식 (24) 가 성립한다.

```math
r_{P_q} \approx 1 - \sqrt{1 - r} \hspace{19em} (24)
```

### B.7. Equation (25)

```math
\sqrt{1 - r} \approx 1 - r_{P_q} \hspace{19em} (43)
```

- 식 (43): 식 (24) 에서 $\sqrt{1 - r}$ 를 좌변으로, $r_{P_q}$ 를 우변으로 옮긴다.

```math
1 - r \approx \left( 1 - r_{P_q} \right)^2 \hspace{19em} (44)
```

- 식 (44): 식 (43) 의 양변이 0 이상이므로 양변을 제곱한다.

따라서 근사식 식 (25) 가 성립한다.

```math
r \approx 1 - \left( 1 - r_{P_q} \right)^2 \hspace{19em} (25)
```

## Appendix C. Dataset Template

[6.2](#62-three-improvement-cases) 의 세 경우를 계산하는 dataset 은 wafer 한 장을 한 행으로 하는 표 하나이다. 표의 열은 아래 Table 8 에서 경우마다 필요한 것을 고른다.

Table 8. Dataset columns

| Column           | Symbol                                     | Unit | Meaning                                  |
| :--------------: | :----------------------------------------: | :--: | :--------------------------------------: |
| wafer            | -                                          | -    | wafer ID                                 |
| mu_true          | $\mu_{\mathrm{true}}$                      | nm   | 실측 두께의 평균                         |
| sigma_true       | $\sigma_{\mathrm{true}}$                   | nm   | 실측 두께의 표준편차                     |
| mu_pred_base     | $\mu_{\mathrm{pred,base}}$                 | nm   | Baseline Model 이 예측한 두께의 평균     |
| sigma_pred_base  | $\sigma_{\mathrm{pred,base}}$              | nm   | Baseline Model 이 예측한 두께의 표준편차 |
| mu_pred_model    | Proposed Model 의 $\mu_{\mathrm{pred}}$    | nm   | Proposed Model 이 예측한 두께의 평균     |
| sigma_pred_model | Proposed Model 의 $\sigma_{\mathrm{pred}}$ | nm   | Proposed Model 이 예측한 두께의 표준편차 |

- `mu_true` 와 `sigma_true` 는 Baseline Model 과 Proposed Model 에 공통이다.
- 개선하지 않는 성분에서는 Proposed Model 의 예측값이 Baseline Model 의 예측값과 같으므로, 그 성분의 Proposed Model 열을 두지 않는다.
- 아래 예시의 `mu_true` 와 `sigma_true` 는 wafer 세 장의 실측값이다. Baseline Model 은 모든 wafer 에 train wafer 들의 평균 두께 617.1 nm 와, train wafer 들의 NU 평균 1.738% 에서 구한 $\sigma_{\mathrm{pred,base}} = 0.01738 \times 617.1 = 10.725$ nm 를 예측한다고 두었다. Proposed Model 의 예측값은 6.2 와 같이 개선하는 성분의 예측 상대오차에 0.5 를 곱해 만들었다.

### C.1. Between-Wafer Only ($r_\mu \gt 0$, $r_\sigma = 0$)

Table 9. Dataset for the between-wafer only case

| Wafer         | Mu_true | Sigma_true | Mu_pred_base | Sigma_pred_base | Mu_pred_model |
| :-----------: | :-----: | :--------: | :----------: | :-------------: | :-----------: |
| 20260123_0001 | 614.5   | 9.2        | 617.1        | 10.725          | 615.8         |
| 20260123_0002 | 614.4   | 10.2       | 617.1        | 10.725          | 615.8         |
| 20260123_0003 | 628.9   | 8.9        | 617.1        | 10.725          | 623.0         |

1. 식 (11) 로 wafer 마다 $\delta_{\mu,\mathrm{base}}$ 와 $\delta_{\mu,\mathrm{model}}$ 을 구하고, 식 (1) 로 $r_\mu$ 를 구한다.
2. 식 (8) 로 $NU_{\mathrm{true}}$, $NU_{\mathrm{pred,base}}$, $NU_{\mathrm{pred,model}}$ 을 구한다. $NU_{\mathrm{pred,model}}$ 에는 `mu_pred_model` 과 `sigma_pred_base` 를 쓴다.
3. 식 (9), (10) 으로 $e_{\mathrm{base}}$ 와 $e_{\mathrm{model}}$ 을 구하고, 그 절댓값의 $P_q$ 로 $E^q_{\mathrm{base}}$ 와 $E^q_{\mathrm{model}}$ 을 구한 뒤 식 (7) 로 $r_{P_q}$ 를 구한다.

### C.2. Within-Wafer Only ($r_\mu = 0$, $r_\sigma \gt 0$)

Table 10. Dataset for the within-wafer only case

| Wafer         | Mu_true | Sigma_true | Mu_pred_base | Sigma_pred_base | Sigma_pred_model |
| :-----------: | :-----: | :--------: | :----------: | :-------------: | :--------------: |
| 20260123_0001 | 614.5   | 9.2        | 617.1        | 10.725          | 9.963            |
| 20260123_0002 | 614.4   | 10.2       | 617.1        | 10.725          | 10.463           |
| 20260123_0003 | 628.9   | 8.9        | 617.1        | 10.725          | 9.812            |

1. 식 (12) 로 wafer 마다 $\delta_{\sigma,\mathrm{base}}$ 와 $\delta_{\sigma,\mathrm{model}}$ 을 구하고, 식 (2) 로 $r_\sigma$ 를 구한다.
2. 식 (8) 로 $NU_{\mathrm{true}}$, $NU_{\mathrm{pred,base}}$, $NU_{\mathrm{pred,model}}$ 을 구한다. $NU_{\mathrm{pred,model}}$ 에는 `mu_pred_base` 와 `sigma_pred_model` 을 쓴다.
3. 식 (9), (10) 으로 $e_{\mathrm{base}}$ 와 $e_{\mathrm{model}}$ 을 구하고, 그 절댓값의 $P_q$ 로 $E^q_{\mathrm{base}}$ 와 $E^q_{\mathrm{model}}$ 을 구한 뒤 식 (7) 로 $r_{P_q}$ 를 구한다.

### C.3. Between-Wafer and Within-Wafer ($r_\mu = r_\sigma = r$)

Table 11. Dataset for the between-wafer and within-wafer case

| Wafer         | Mu_true | Sigma_true | Mu_pred_base | Sigma_pred_base | Mu_pred_model | Sigma_pred_model |
| :-----------: | :-----: | :--------: | :----------: | :-------------: | :-----------: | :--------------: |
| 20260123_0001 | 614.5   | 9.2        | 617.1        | 10.725          | 615.8         | 9.963            |
| 20260123_0002 | 614.4   | 10.2       | 617.1        | 10.725          | 615.8         | 10.463           |
| 20260123_0003 | 628.9   | 8.9        | 617.1        | 10.725          | 623.0         | 9.812            |

1. 식 (11), (12) 로 wafer 마다 네 예측 상대오차를 구하고, 식 (1), (2) 로 $r_\mu$ 와 $r_\sigma$ 를 구한다.
2. 식 (8) 로 $NU_{\mathrm{true}}$, $NU_{\mathrm{pred,base}}$, $NU_{\mathrm{pred,model}}$ 을 구한다. $NU_{\mathrm{pred,model}}$ 에는 `mu_pred_model` 과 `sigma_pred_model` 을 쓴다.
3. 식 (9), (10) 으로 $e_{\mathrm{base}}$ 와 $e_{\mathrm{model}}$ 을 구하고, 그 절댓값의 $P_q$ 로 $E^q_{\mathrm{base}}$ 와 $E^q_{\mathrm{model}}$ 을 구한 뒤 식 (7) 로 $r_{P_q}$ 를 구한다.
4. $r_\mu$ 와 $r_\sigma$ 가 같으면 그 값을 $r$ 로 두고, 3 단계의 $r_{P_q}$ 를 식 (24) 의 $1 - \sqrt{1 - r}$ 과 견준다.
