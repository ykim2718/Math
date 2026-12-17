# Variance Reduction and Percentile NU Prediction Error
Version 17 | Created: 2026-12-17 | Updated: 2026-12-17 11:17 CST

- [1. Purpose](#1-purpose)
- [2. Summary](#2-summary)
- [3. Notations and Assumptions](#3-notations-and-assumptions)
- [4. Definitions](#4-definitions)
- [5. Practical Interpretation](#5-practical-interpretation)
    - [5.1. Within-Wafer Variance Reduction](#51-within-wafer-variance-reduction)
    - [5.2. Between-Wafer Variance Reduction](#52-between-wafer-variance-reduction)
- [6. Worked Example](#6-worked-example)
    - [6.1. Two Variance Reduction Targets](#61-two-variance-reduction-targets)
    - [6.2. P95 Relation](#62-p95-relation)
- [7. Application](#7-application)
    - [7.1. Choice of Variance Reduction Target](#71-choice-of-variance-reduction-target)
    - [7.2. Required VRR for a Target Reduction](#72-required-vrr-for-a-target-reduction)
    - [7.3. Conditions Where the Relation Fails](#73-conditions-where-the-relation-fails)
- [Appendix A. Terminology](#appendix-a-terminology)
- [Appendix B. Derivation](#appendix-b-derivation)
    - [B.1. Equation (10)](#b1-equation-10)
    - [B.2. Equation (11)](#b2-equation-11)
    - [B.3. Equation (12)](#b3-equation-12)
    - [B.4. Equation (14)](#b4-equation-14)
    - [B.5. Equations (15), (16), (17)](#b5-equations-15-16-17)
    - [B.6. Equation (18)](#b6-equation-18)

## 1. Purpose

**Problem Statement**:

- 반도체 wafer 의 NU (Non-Uniformity) 를 예측하는 Proposed Model 이 Baseline Model 보다 분산을 줄인 비율 (variance reduction ratio, VRR) 로, 예측의 절대오차 (absolute error) 에서 구한 $q$ 번째 percentile ($P_q$) 이 얼마나 줄어드는지를 구하는 식이 없다.

**Goal**:

1. VRR 과 $P_q$ 예측의 절대오차에서 구한 감소량, 감소율 사이의 관계식을 구한다. $q$ 는 90, 95, 99 같은 임의의 percentile 수준이다.
2. 분산 감소 대상을 within-wafer 분산인 예측 두께 분산과 between-wafer 분산인 NU 예측오차 분산의 두 가지로 나누어 관계식을 각각 구한다.

**Non-Goal**:

- 평균의 변동은 다루지 않는다.
- VRR 을 APC (advanced process control) 지표로 고른 근거는 다루지 않는다. 그 근거는 [APC Performance Metrics](../APC%20Performance%20Metrics/apc-performance-metrics-ko.md) 에 있다.
- Uniformity index 의 정의와 해석은 다루지 않는다. 그 내용은 [The Wafer Uniformity Index](../Uniformity/wafer-uniformity-index-ko.md) 에 있다.
- Percentile 수준 $q$ 를 고르는 근거는 다루지 않는다.

## 2. Summary

1. NU 예측오차가 모든 wafer 에서 같은 배율로 줄면, NU 예측오차 분산의 VRR $r$ 과 $P_q$ 예측의 절대오차에서 구한 감소율 $r_{P_q}$ 사이에 $r_{P_q} = 1 - \sqrt{1 - r}$ 가 $q$ 에 관계없이 성립한다.
    - 감소량은 $q$ 마다의 Baseline Model $P_q$ 예측의 절대오차에 비례하므로 $q$ 마다 다르다.
2. 1 의 관계식은 between-wafer 분산인 NU 예측오차 분산을 줄일 때 성립하고, within-wafer 분산인 예측 두께 분산을 줄일 때는 성립하지 않는다.
    - 예측 두께 분산을 줄이면 모든 wafer 의 NU 예측오차가 음의 방향으로 옮겨 가므로, Baseline Model 이 NU 를 과소예측한 wafer 에서는 예측의 절대오차가 커진다.
    - 예측 두께 분산의 VRR 과 Baseline Model 의 $P_q$ 만으로는 Proposed Model 의 $P_q$ 를 구할 수 없고, wafer 마다의 실측 NU 가 필요하다.

## 3. Notations and Assumptions

Table 1. Symbols

| Symbol                         | Meaning                                                                                        | Shape  | Assumption                              |
| :----------------------------: | :--------------------------------------------------------------------------------------------: | :----: | :-------------------------------------: |
| $N$                            | wafer 의 개수                                                                                  | scalar | $N \ge 2$                               |
| $\mu$                          | wafer 하나에서 두께의 평균                                                                     | scalar | $\mu \gt 0$                             |
| $\sigma$                       | wafer 하나에서 두께의 표준편차                                                                 | scalar | $\sigma \ge 0$                          |
| $\mu_{\mathrm{pred}}$          | wafer 하나에서 예측 두께의 평균                                                                | scalar | $\mu_{\mathrm{pred}} \gt 0$             |
| $\sigma_{\mathrm{pred,base}}$  | wafer 하나에서 Baseline Model 이 예측한 두께의 표준편차                                        | scalar | $\sigma_{\mathrm{pred,base}} \gt 0$     |
| $\sigma_{\mathrm{pred,model}}$ | wafer 하나에서 Proposed Model 이 예측한 두께의 표준편차                                        | scalar | $\sigma_{\mathrm{pred,model}} \ge 0$    |
| $NU$                           | wafer 하나에서 두께의 Non-Uniformity (%)                                                       | scalar | 없음                                    |
| $NU_{\mathrm{true}}$           | 실측 두께로 구한 $NU$                                                                          | scalar | 없음                                    |
| $NU_{\mathrm{pred,base}}$      | Baseline Model 의 예측 두께로 구한 $NU$                                                        | scalar | 없음                                    |
| $NU_{\mathrm{pred,model}}$     | Proposed Model 의 예측 두께로 구한 $NU$                                                        | scalar | 없음                                    |
| $e_{\mathrm{base}}$            | wafer 하나에서 Baseline Model 의 NU 예측오차 (%p)                                              | scalar | 없음                                    |
| $e_{\mathrm{model}}$           | wafer 하나에서 Proposed Model 의 NU 예측오차 (%p)                                              | scalar | 없음                                    |
| $\mathrm{Var}(\cdot)$          | N 개 wafer 의 값으로 구한 분산                                                                 | scalar | $\mathrm{Var}(e_{\mathrm{base}}) \gt 0$ |
| $q$                            | percentile 수준 (P90 이면 90)                                                                  | scalar | $0 \le q \le 100$                       |
| $P_q(\cdot)$                   | N 개 값을 오름차순으로 놓고 0 부터 센 위치 $(q/100)(N - 1)$ 에서 이웃한 두 값을 선형 보간한 값 | scalar | 없음                                    |
| $c$                            | 비례 축소에서 $e_{\mathrm{model}}$ 을 $e_{\mathrm{base}}$ 로 나눈 값                           | scalar | $c \ge 0$                               |

아래첨자 pred 는 예측값, true 는 실측값을 뜻하므로 hat 을 붙이지 않는다. 이 문서에 hat 을 붙인 기호는 없다. 아래첨자 base 는 Baseline Model, model 은 Proposed Model 을 뜻한다. 특수 기호를 읽는 법은 [Appendix A](#appendix-a-terminology) 에 있다.

문서의 식은 아래 가정에서 성립한다.

- VRR 은 0 이상 1 이하이다. 분산이 늘어 VRR 이 음수인 경우는 다루지 않는다.
- 예측 두께 분산을 줄이는 경우의 식은 두 model 의 $\mu_{\mathrm{pred}}$ 가 같고, 예측 두께 분산의 VRR 이 모든 wafer 에서 같을 때 성립한다.
- NU 예측오차 분산을 줄이는 경우의 식은 모든 wafer 에서 $e_{\mathrm{model}} = c\, e_{\mathrm{base}}$ 이고 $c$ 가 같을 때 성립한다. 이 문서는 이 조건을 비례 축소라 부른다.
- Baseline Model 의 $|e_{\mathrm{base}}|$ 로 구한 $P_q$ 는 0 보다 크다. 이 값이 감소율의 분모이다.

## 4. Definitions

> **Definition: Predicted thickness VRR**<br>
> 예측 두께 분산의 VRR $r_{\mathrm{thk}}$ 는 within-wafer 분산의 VRR 로, wafer 하나에서 Proposed Model 이 예측한 두께의 분산이 Baseline Model 이 예측한 두께의 분산보다 줄어든 비율이다.
> ```math
> r_{\mathrm{thk}} := 1 - \frac{\sigma^2_{\mathrm{pred,model}}}{\sigma^2_{\mathrm{pred,base}}} \hspace{19em} (1)
> ```

> **Definition: NU prediction error VRR**<br>
> NU 예측오차 분산의 VRR $r$ 은 between-wafer 분산의 VRR 로, N 개 wafer 에서 Proposed Model 의 NU 예측오차 분산이 Baseline Model 의 NU 예측오차 분산보다 줄어든 비율이다.
> ```math
> r := 1 - \frac{\mathrm{Var}(e_{\mathrm{model}})}{\mathrm{Var}(e_{\mathrm{base}})} \hspace{19em} (2)
> ```

> **Definition: Absolute error**<br>
> 예측의 절대오차는 wafer 하나에서 NU 예측오차의 절댓값 $\left| e_{\mathrm{base}} \right|$, $\left| e_{\mathrm{model}} \right|$ 이다.

> **Definition: Percentile absolute error**<br>
> $P_q$ 예측의 절대오차 $E^q_{\mathrm{base}}$, $E^q_{\mathrm{model}}$ 은 N 개 wafer 에서 예측의 절대오차를 모아 구한 $q$ 번째 percentile 이다.
> ```math
> E^q_{\mathrm{base}} := P_q\left( \left| e_{\mathrm{base}} \right| \right) \hspace{19em} (3)
> ```
> ```math
> E^q_{\mathrm{model}} := P_q\left( \left| e_{\mathrm{model}} \right| \right) \hspace{19em} (4)
> ```

> **Definition: Percentile error reduction**<br>
> $P_q$ 예측의 절대오차에서 구한 변화량 $\Delta E^q$ 는 $E^q_{\mathrm{model}}$ 에서 $E^q_{\mathrm{base}}$ 를 뺀 값이고, $\Delta E^q \lt 0$ 일 때 $-\Delta E^q$ 를 감소량이라 한다. 감소율 $r_{P_q}$ 는 $E^q_{\mathrm{model}}$ 이 $E^q_{\mathrm{base}}$ 보다 줄어든 비율이다.
> ```math
> \Delta E^q := E^q_{\mathrm{model}} - E^q_{\mathrm{base}} \hspace{19em} (5)
> ```
> ```math
> r_{P_q} := 1 - \frac{E^q_{\mathrm{model}}}{E^q_{\mathrm{base}}} \hspace{19em} (6)
> ```

> **Definition: NU and NU prediction error**<br>
> 아래 세 식은 $NU$, $e_{\mathrm{base}}$, $e_{\mathrm{model}}$ 을 계산한다. $NU_{\mathrm{true}}$ 는 실측 두께의 $\sigma$ 와 $\mu$ 로, $NU_{\mathrm{pred,base}}$ 와 $NU_{\mathrm{pred,model}}$ 은 각 model 이 예측한 두께의 표준편차와 $\mu_{\mathrm{pred}}$ 로 구한다.
> ```math
> NU := \frac{\sigma}{\mu} \times 100\% \hspace{19em} (7)
> ```
> ```math
> e_{\mathrm{base}} := NU_{\mathrm{pred,base}} - NU_{\mathrm{true}} \hspace{19em} (8)
> ```
> ```math
> e_{\mathrm{model}} := NU_{\mathrm{pred,model}} - NU_{\mathrm{true}} \hspace{19em} (9)
> ```

NU 의 정의는 within-wafer 와 between-wafer 로 나뉘지 않는다. 식 (7) 의 NU 는 wafer 하나에서 구하고, between-wafer 분산은 N 개 wafer 의 NU 예측오차로 구한다.

NU 예측오차가 양수이면 과대예측, 음수이면 과소예측이다. $\Delta E^q \lt 0$ 이면 $r_{P_q} \gt 0$ 이고, $P_q$ 예측의 절대오차가 줄어든 것이다.

## 5. Practical Interpretation

### 5.1. Within-Wafer Variance Reduction

두 model 의 $\mu_{\mathrm{pred}}$ 가 같으면, 식 (1), (7) 에서 Proposed Model 의 예측 NU 는 아래이다 (유도는 [B.1](#b1-equation-10)).

```math
NU_{\mathrm{pred,model}} = \sqrt{1 - r_{\mathrm{thk}}}\, NU_{\mathrm{pred,base}} \hspace{19em} (10)
```

식 (8), (9), (10) 에서 Proposed Model 의 NU 예측오차와 그 변화량은 아래이다 (유도는 [B.2](#b2-equation-11), [B.3](#b3-equation-12)).

```math
e_{\mathrm{model}} = \sqrt{1 - r_{\mathrm{thk}}}\, e_{\mathrm{base}} + \left( \sqrt{1 - r_{\mathrm{thk}}} - 1 \right) NU_{\mathrm{true}} \hspace{19em} (11)
```

```math
e_{\mathrm{model}} - e_{\mathrm{base}} = \left( \sqrt{1 - r_{\mathrm{thk}}} - 1 \right) \left( e_{\mathrm{base}} + NU_{\mathrm{true}} \right) \hspace{19em} (12)
```

식 (11) 을 wafer 마다 계산한 뒤 N 개 값으로 $P_q$ 를 구하면 Proposed Model 의 $P_q$ 예측의 절대오차이다.

```math
E^q_{\mathrm{model}} = P_q\left( \left| \sqrt{1 - r_{\mathrm{thk}}}\, e_{\mathrm{base}} + \left( \sqrt{1 - r_{\mathrm{thk}}} - 1 \right) NU_{\mathrm{true}} \right| \right) \hspace{19em} (13)
```

식 (8) 에서 식 (12) 의 $e_{\mathrm{base}} + NU_{\mathrm{true}}$ 는 $NU_{\mathrm{pred,base}}$ 이고 0 이상이다. $0 \lt r_{\mathrm{thk}} \le 1$ 이면 $\sqrt{1 - r_{\mathrm{thk}}} - 1 \lt 0$ 이다. 따라서 예측 두께의 분산을 줄이면 모든 wafer 의 NU 예측오차가 음의 방향으로 $\left( 1 - \sqrt{1 - r_{\mathrm{thk}}} \right) NU_{\mathrm{pred,base}}$ 만큼 옮겨 간다.

- 과소예측한 wafer ($e_{\mathrm{base}} \lt 0$) 에서는 NU 예측오차가 더 작은 음수가 되어 예측의 절대오차가 커진다.
- 과대예측한 wafer ($e_{\mathrm{base}} \gt 0$) 에서는 옮겨 간 양이 $2 e_{\mathrm{base}}$ 보다 작으면 예측의 절대오차가 줄고, 크면 커진다.
- 식 (13) 에 wafer 마다의 $NU_{\mathrm{true}}$ 가 들어 있으므로, $E^q_{\mathrm{base}}$ 와 $r_{\mathrm{thk}}$ 만으로는 $E^q_{\mathrm{model}}$ 을 구할 수 없다.

### 5.2. Between-Wafer Variance Reduction

비례 축소에서는 식 (2) 에서 $c = \sqrt{1 - r}$ 이므로, Proposed Model 의 NU 예측오차는 아래이다 (유도는 [B.4](#b4-equation-14)).

```math
e_{\mathrm{model}} = \sqrt{1 - r}\, e_{\mathrm{base}} \hspace{19em} (14)
```

식 (14) 에서 Proposed Model 의 $P_q$ 예측의 절대오차와 그 변화량, 감소율은 아래이다 (유도는 [B.5](#b5-equations-15-16-17)).

```math
E^q_{\mathrm{model}} = \sqrt{1 - r}\, E^q_{\mathrm{base}} \hspace{19em} (15)
```

```math
\Delta E^q = \left( \sqrt{1 - r} - 1 \right) E^q_{\mathrm{base}} \hspace{19em} (16)
```

```math
r_{P_q} = 1 - \sqrt{1 - r} \hspace{19em} (17)
```

목표 감소율 $r_{P_q}$ 에 필요한 VRR 은 식 (17) 을 $r$ 에 대해 푼 아래이다 (유도는 [B.6](#b6-equation-18)).

```math
r = 1 - \left( 1 - r_{P_q} \right)^2 \hspace{19em} (18)
```

- 식 (17) 에 $q$ 가 없으므로 감소율은 P90, P95, P99 에서 같다.
- 식 (16) 의 감소량은 $E^q_{\mathrm{base}}$ 에 비례하므로 $q$ 마다 다르다.
- $0 \lt r \lt 1$ 이면 $\sqrt{1 - r} \gt 1 - r$ 이므로 $r_{P_q} \lt r$ 이다.

식 (17) 로 구한 $r$ 마다의 감소율은 아래 Table 2 이다.

Table 2. Percentile error reduction for a given variance reduction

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

분산을 50% 줄이면 $P_q$ 예측의 절대오차는 29.29% 줄고, $P_q$ 예측의 절대오차를 50% 줄이려면 분산을 75% 줄여야 한다.

## 6. Worked Example

### 6.1. Two Variance Reduction Targets

Goal 2 의 두 분산 감소 대상을 N = 5 개 wafer 의 같은 값으로 계산한다. 두 VRR 을 모두 75% 로 두어 $\sqrt{1 - 0.75} = 0.5$ 이다.

Table 3. Five-wafer example with a VRR of 75%

| Wafer | $NU_{\mathrm{true}}$ (%) | $NU_{\mathrm{pred,base}}$ (%) | $e_{\mathrm{base}}$ (%p) | $NU_{\mathrm{pred,model}}$ (%) | $e_{\mathrm{model}}$, within-wafer (%p) | $e_{\mathrm{model}}$, between-wafer (%p) |
| :---: | :----------------------: | :---------------------------: | :----------------------: | :----------------------------: | :-------------------------------------: | :--------------------------------------: |
| 1     | 2.0                      | 3.0                           | 1.0                      | 1.50                           | -0.50                                   | 0.5                                      |
| 2     | 3.0                      | 2.0                           | -1.0                     | 1.00                           | -2.00                                   | -0.5                                     |
| 3     | 2.5                      | 3.5                           | 1.0                      | 1.75                           | -0.75                                   | 0.5                                      |
| 4     | 4.0                      | 3.0                           | -1.0                     | 1.50                           | -2.50                                   | -0.5                                     |
| 5     | 3.5                      | 5.5                           | 2.0                      | 2.75                           | -0.75                                   | 1.0                                      |

- $e_{\mathrm{base}}$ 는 식 (8) 로 구한다. $|e_{\mathrm{base}}|$ 를 오름차순으로 놓으면 1, 1, 1, 1, 2 이고, P90 의 위치는 $0.9 \times (5 - 1) = 3.6$ 이므로 $E_{\mathrm{base}}^{90} = 1 + 0.6 \times (2 - 1) = 1.6\%p$ 이다.
- Within-wafer 분산인 예측 두께 분산을 줄인 경우 ($r_{\mathrm{thk}} = 75\%$): $NU_{\mathrm{pred,model}}$ 은 식 (10) 의 $0.5\, NU_{\mathrm{pred,base}}$ 이고, within-wafer 열의 $e_{\mathrm{model}}$ 은 식 (9) 로 구한다. 절댓값을 오름차순으로 놓으면 0.5, 0.75, 0.75, 2.0, 2.5 이므로 $E_{\mathrm{model}}^{90} = 2.0 + 0.6 \times (2.5 - 2.0) = 2.3\%p$ 이다.
- Between-wafer 분산인 NU 예측오차 분산을 줄인 경우 ($r = 75\%$, 비례 축소): between-wafer 열의 $e_{\mathrm{model}}$ 은 식 (14) 의 $0.5\, e_{\mathrm{base}}$ 이며, 그 분산은 $e_{\mathrm{base}}$ 분산의 0.25 배여서 식 (2) 의 $r = 75\%$ 와 맞는다. 절댓값은 0.5, 0.5, 0.5, 0.5, 1.0 이므로 $E_{\mathrm{model}}^{90} = 0.5 + 0.6 \times (1.0 - 0.5) = 0.8\%p$ 이고, 식 (15) 의 $0.5 \times 1.6$ 과 같다.

두 경우의 P90 을 식 (5), (6) 으로 견주면 아래 Table 4 이다.

Table 4. P90 under the two variance reduction targets

| Target                             | $E_{\mathrm{base}}^{90}$ (%p) | $E_{\mathrm{model}}^{90}$ (%p) | $\Delta E^{90}$ (%p) | $r_{P_{90}}$ |
| :--------------------------------: | :---------------------------: | :----------------------------: | :------------------: | :----------: |
| Within-wafer: predicted thickness  | 1.6                           | 2.3                            | 0.7                  | -43.75%      |
| Between-wafer: NU prediction error | 1.6                           | 0.8                            | -0.8                 | 50.00%       |

예측 두께 분산을 줄인 경우에는 과소예측한 wafer 2, 4 에서 예측의 절대오차가 1.0 에서 2.0, 2.5 로 커져 P90 이 43.75% 커진다. NU 예측오차 분산을 줄인 경우의 감소율 50.00% 는 식 (17) 의 $1 - \sqrt{1 - 0.75}$ 와 같다.

### 6.2. P95 Relation

Goal 1 의 관계식을 $q = 95$, $r = 52\%$, $E_{\mathrm{base}}^{95} = 2.620\%p$ 에서 계산하면, 식 (15), (16), (17) 에서 아래 Table 5 이다.

Table 5. Worked example for P95

| Item                      | Value    |
| :-----------------------: | :------: |
| $E_{\mathrm{base}}^{95}$  | 2.620%p  |
| $E_{\mathrm{model}}^{95}$ | 1.815%p  |
| $\Delta E^{95}$           | -0.805%p |
| $r_{P_{95}}$              | 30.72%   |

식 (15), (17) 을 그리면 아래 Fig 1 이다.

<img src="variance-reduction-percentile-error-ko_fig/variance-reduction-percentile-error.svg" width="800" style="max-width: 100%;" alt="Fig 1">

Fig 1. Percentile absolute error under proportional error reduction

- (a) 회색 점선은 $E^q_{\mathrm{model}} = E^q_{\mathrm{base}}$ 이고, 실선은 $r = 25\%$, $50\%$, $75\%$ 에서 식 (15) 의 기울기 $\sqrt{1 - r}$ 인 직선이다. 검은 점선과 두 점은 Table 5 의 값이며, 빨간 세로선의 길이가 감소량 $0.805\%p$ 이다.
- (b) 식 (17) 의 $r_{P_q}$ 는 회색 점선 $r_{P_q} = r$ 보다 아래에 있고, 두 검은 점은 Table 2 의 $r = 50\%$, $75\%$ 행이다.
- Fig 1 은 같은 folder 의 [src/variance_reduction_percentile_figure.py](src/variance_reduction_percentile_figure.py) 로 그린다. `python3 src/variance_reduction_percentile_figure.py --output-folder variance-reduction-percentile-error-ko_fig` 로 실행하며, numpy 와 matplotlib 이 필요하다.
- $r$ 과 $E_{\mathrm{base}}^{95}$ 를 바꾸며 $E_{\mathrm{model}}^{95}$ 과 감소량, 감소율을 보는 interactive chart 는 [variance-reduction-percentile-error.html](variance-reduction-percentile-error.html) 이며, [GitHub Pages](https://ykim2718.github.io/Math/SPC/Variance-Reduction-Percentile-Error/variance-reduction-percentile-error.html) 에서 연다.

## 7. Application

### 7.1. Choice of Variance Reduction Target

Proposed Model 의 성능을 VRR 로 보고할 때 두 분산 감소 대상을 견주면 아래 Table 6 이다.

Table 6. Comparison of the two variance reduction targets

| Item                                    | Within-wafer variance  | Between-wafer variance |
| :-------------------------------------: | :--------------------: | :--------------------: |
| Variance target                         | 예측 두께              | NU 예측오차            |
| Values in one variance                  | wafer 하나의 측정 위치 | N 개 wafer             |
| Guaranteed $P_q$ reduction              | 없음                   | 비례 축소에서 있음     |
| Model $P_q$ from Baseline $P_q$ and VRR | 불가능                 | 비례 축소에서 가능     |
| $r_{P_q}$ across $q$                    | $q$ 마다 다를 수 있음  | 비례 축소에서 같음     |

### 7.2. Required VRR for a Target Reduction

$P_q$ 예측의 절대오차를 30% 줄이려면 식 (18) 에서 $r = 1 - (1 - 0.30)^2 = 51\%$ 의 NU 예측오차 분산 감소가 필요하다. 이 값은 비례 축소에서만 성립한다.

### 7.3. Conditions Where the Relation Fails

비례 축소가 성립하지 않으면 식 (14) 부터 식 (18) 까지가 성립하지 않는다.

- Proposed Model 이 모든 wafer 의 NU 예측오차에 같은 값을 더하면 (bias 이동), $\mathrm{Var}(e_{\mathrm{model}}) = \mathrm{Var}(e_{\mathrm{base}})$ 여서 $r = 0$ 이지만 $E^q_{\mathrm{model}}$ 은 달라진다. Table 3 의 $e_{\mathrm{base}}$ 에 모두 0.5 를 더하면 $E_{\mathrm{model}}^{90}$ 은 2.1%p 로, $E_{\mathrm{base}}^{90}$ 의 1.6%p 보다 크다.
- 예측의 절대오차가 큰 wafer 와 작은 wafer 의 NU 예측오차가 서로 다른 배율로 줄면 $r_{P_q}$ 가 $q$ 마다 달라질 수 있다. 이때는 P90, P95, P99 를 N 개 wafer 의 $|e_{\mathrm{model}}|$ 로 식 (4) 대로 직접 계산한다.

---

## Appendix A. Terminology

- **%p**: percentage point. 두 백분율 (%) 의 값을 그대로 뺀 차이.
- **absolute error**: 예측의 절대오차. 예측값에서 실측값을 뺀 값의 절댓값.
- **APC**: advanced process control. 공정 data 로 다음 공정의 조건을 조정하는 제어.
- **Baseline Model**: 견주는 기준인 기존 예측 model.
- **between-wafer variance**: N 개 wafer 에서 wafer 마다 하나씩 구한 값의 분산. 이 문서에서는 NU 예측오차의 분산이다.
- **NU**: Non-Uniformity. Wafer 하나에서 두께의 표준편차를 평균으로 나눈 백분율.
- **percentile**: N 개 값을 오름차순으로 놓고 0 부터 센 위치 $(q/100)(N - 1)$ 에서 이웃한 두 값을 선형 보간한 값.
- **Proposed Model**: Baseline Model 과 견주는 새 예측 model.
- **VRR**: variance reduction ratio. 줄인 뒤의 분산을 줄이기 전의 분산으로 나눈 값을 1 에서 뺀 값.
- **within-wafer variance**: wafer 하나의 측정 위치마다 구한 값의 분산. 이 문서에서는 예측 두께의 분산이다.

특수 기호는 아래처럼 읽는다.

- $\left| e_{\mathrm{base}} \right|$: 영어로 "absolute value of e base", 한국어로 "e base 의 절댓값" 이라 읽는다.
- $\sqrt{1 - r}$: 영어로 "square root of one minus r", 한국어로 "1 빼기 r 의 제곱근" 이라 읽는다.
- $E^q$: 영어로 "E superscript q", 한국어로 "E 위첨자 q" 라 읽는다. 위첨자 $q$ 는 거듭제곱이 아니라 percentile 수준이다.
- $\Delta E^q$: 영어로 "delta E superscript q", 한국어로 "델타 E 위첨자 q" 라 읽는다.
- $:=$: 영어로 "is defined as", 한국어로 "로 정의한다" 라 읽는다.

## Appendix B. Derivation

### B.1. Equation (10)

```math
\frac{NU_{\mathrm{pred,model}}}{NU_{\mathrm{pred,base}}} = \frac{\sigma_{\mathrm{pred,model}} / \mu_{\mathrm{pred}}}{\sigma_{\mathrm{pred,base}} / \mu_{\mathrm{pred}}} = \frac{\sigma_{\mathrm{pred,model}}}{\sigma_{\mathrm{pred,base}}} \hspace{19em} (19)
```

- 식 (19): 식 (7) 에 두 model 의 예측 두께를 넣고, 두 model 에서 같은 $\mu_{\mathrm{pred}}$ 를 약분한다.

```math
\frac{NU_{\mathrm{pred,model}}}{NU_{\mathrm{pred,base}}} = \sqrt{1 - r_{\mathrm{thk}}} \hspace{19em} (20)
```

- 식 (20): 식 (1) 에서 $\sigma^2_{\mathrm{pred,model}} / \sigma^2_{\mathrm{pred,base}} = 1 - r_{\mathrm{thk}}$ 이고, 두 표준편차가 0 이상이므로 양변의 제곱근을 취한다.

따라서 식 (10) 이 성립한다.

```math
NU_{\mathrm{pred,model}} = \sqrt{1 - r_{\mathrm{thk}}}\, NU_{\mathrm{pred,base}} \hspace{19em} (10)
```

### B.2. Equation (11)

```math
e_{\mathrm{model}} = \sqrt{1 - r_{\mathrm{thk}}}\, NU_{\mathrm{pred,base}} - NU_{\mathrm{true}} \hspace{19em} (21)
```

- 식 (21): 식 (9) 에 식 (10) 을 넣는다.

```math
e_{\mathrm{model}} = \sqrt{1 - r_{\mathrm{thk}}} \left( e_{\mathrm{base}} + NU_{\mathrm{true}} \right) - NU_{\mathrm{true}} \hspace{19em} (22)
```

- 식 (22): 식 (8) 에서 $NU_{\mathrm{pred,base}} = e_{\mathrm{base}} + NU_{\mathrm{true}}$ 이다.

분배법칙으로 전개하고 $NU_{\mathrm{true}}$ 의 항을 묶으면 식 (11) 이 성립한다.

```math
e_{\mathrm{model}} = \sqrt{1 - r_{\mathrm{thk}}}\, e_{\mathrm{base}} + \left( \sqrt{1 - r_{\mathrm{thk}}} - 1 \right) NU_{\mathrm{true}} \hspace{19em} (11)
```

### B.3. Equation (12)

```math
e_{\mathrm{model}} - e_{\mathrm{base}} = \left( \sqrt{1 - r_{\mathrm{thk}}} - 1 \right) e_{\mathrm{base}} + \left( \sqrt{1 - r_{\mathrm{thk}}} - 1 \right) NU_{\mathrm{true}} \hspace{19em} (23)
```

- 식 (23): 식 (11) 의 양변에서 $e_{\mathrm{base}}$ 를 뺀다.

공통 인수 $\sqrt{1 - r_{\mathrm{thk}}} - 1$ 로 묶으면 식 (12) 가 성립한다.

```math
e_{\mathrm{model}} - e_{\mathrm{base}} = \left( \sqrt{1 - r_{\mathrm{thk}}} - 1 \right) \left( e_{\mathrm{base}} + NU_{\mathrm{true}} \right) \hspace{19em} (12)
```

### B.4. Equation (14)

```math
\mathrm{Var}(e_{\mathrm{model}}) = c^2\, \mathrm{Var}(e_{\mathrm{base}}) \hspace{19em} (24)
```

- 식 (24): 비례 축소의 $e_{\mathrm{model}} = c\, e_{\mathrm{base}}$ 에, 상수 $c$ 를 곱한 값의 분산은 $c^2$ 배라는 분산의 성질을 쓴다.

```math
r = 1 - c^2 \hspace{19em} (25)
```

- 식 (25): 식 (2) 에 식 (24) 를 넣는다.

```math
c = \sqrt{1 - r} \hspace{19em} (26)
```

- 식 (26): $c \ge 0$ 이므로 식 (25) 를 $c$ 에 대해 풀 때 양의 제곱근을 취한다.

따라서 식 (14) 가 성립한다.

```math
e_{\mathrm{model}} = \sqrt{1 - r}\, e_{\mathrm{base}} \hspace{19em} (14)
```

### B.5. Equations (15), (16), (17)

```math
\left| e_{\mathrm{model}} \right| = \sqrt{1 - r}\, \left| e_{\mathrm{base}} \right| \hspace{19em} (27)
```

- 식 (27): 식 (14) 의 양변에 절댓값을 취하고, $\sqrt{1 - r} \ge 0$ 이다.

```math
P_q\left( \left| e_{\mathrm{model}} \right| \right) = \sqrt{1 - r}\, P_q\left( \left| e_{\mathrm{base}} \right| \right) \hspace{19em} (28)
```

- 식 (28): 0 이상의 상수를 곱해도 N 개 값의 순서가 바뀌지 않고, 선형 보간은 이웃한 두 값의 가중 평균이므로 상수를 $P_q$ 밖으로 꺼낼 수 있다.

식 (3), (4) 에서 식 (28) 의 양변은 $E^q_{\mathrm{model}}$ 과 $\sqrt{1 - r}\, E^q_{\mathrm{base}}$ 이므로 식 (15) 가 성립한다.

```math
E^q_{\mathrm{model}} = \sqrt{1 - r}\, E^q_{\mathrm{base}} \hspace{19em} (15)
```

식 (5) 에 식 (15) 를 넣고 $E^q_{\mathrm{base}}$ 로 묶으면 식 (16) 이 성립한다.

```math
\Delta E^q = \left( \sqrt{1 - r} - 1 \right) E^q_{\mathrm{base}} \hspace{19em} (16)
```

식 (6) 에 식 (15) 를 넣고 $E^q_{\mathrm{base}}$ 를 약분하면 식 (17) 이 성립한다.

```math
r_{P_q} = 1 - \sqrt{1 - r} \hspace{19em} (17)
```

### B.6. Equation (18)

```math
\sqrt{1 - r} = 1 - r_{P_q} \hspace{19em} (29)
```

- 식 (29): 식 (17) 에서 $\sqrt{1 - r}$ 를 좌변으로, $r_{P_q}$ 를 우변으로 옮긴다.

```math
1 - r = \left( 1 - r_{P_q} \right)^2 \hspace{19em} (30)
```

- 식 (30): 식 (29) 의 양변이 0 이상이므로 양변을 제곱한다.

따라서 식 (18) 이 성립한다.

```math
r = 1 - \left( 1 - r_{P_q} \right)^2 \hspace{19em} (18)
```
