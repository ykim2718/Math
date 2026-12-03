# R2 Decomposition into Between-Wafer and Within-Wafer
Version 21 | Created: 2026-12-01 | Updated: 2026-12-03 17:16 UTC

- [1. Purpose](#1-purpose)
- [2. Summary](#2-summary)
- [3. Notations and Assumptions](#3-notations-and-assumptions)
- [4. Definitions](#4-definitions)
- [5. Practical Interpretation](#5-practical-interpretation)
    - [5.1 Weight of the Between-Wafer Term](#51-weight-of-the-between-wafer-term)
    - [5.2 Error Contribution and Error Fraction](#52-error-contribution-and-error-fraction)
    - [5.3 Separately Predicted Wafer Average](#53-separately-predicted-wafer-average)
- [6. Worked Example](#6-worked-example)
- [7. Application](#7-application)
- [Appendix A. Terminology](#appendix-a-terminology)
- [Appendix B. Derivation](#appendix-b-derivation)
    - [B.1 Sums of Squares](#b1-sums-of-squares)
    - [B.2 Weighted Average](#b2-weighted-average)

## 1. Purpose

**Problem Statement**:<br>
반도체 wafer 의 전체 측정값으로 구한 R2_all 하나만으로는, 예측오차가 wafer 평균을 맞히지 못해서 생겼는지 wafer 안의 측정 위치 사이 차이를 맞히지 못해서 생겼는지 가릴 수 없다.

**Goal**:

1. R2_all 을 wafer 평균값으로 구한 between-wafer R² (R2_avgw) 와 wafer 안 편차로 구한 within-wafer R² (R2_dev) 의 가중 평균으로 나누는 항등식을 유도하고 증명한다.
2. 항등식이 성립하는 조건과, 조건이 깨질 때 생기는 차이를 보인다.
3. 실제 wafer 데이터로 두 R² 가 R2_all 의 설명하지 못한 비율에 얼마씩 기여하는지 보인다.

**Non-Goal**:

- 본 문서는 centered R² 를 사용하며, 측정값과 예측값의 상관계수 제곱으로 구한 R² 는 다루지 않는다.
- 동일한 측정 위치를 갖는 wafer 데이터만 대상으로 한다.
- R² 의 목표값 설정과 목표 달성 판정의 신뢰성은 다루지 않는다.

## 2. Summary

- R2_all 은 between-wafer R² 인 R2_avgw 와 within-wafer R² 인 R2_dev 를, 측정값만으로 정해져 예측값과 무관한 가중치 $`f`$ 로 평균한 값이다.
- 이 항등식은 측정값의 편차를 wafer 평균 성분과 spatial deviation 성분으로 직교 분해 (orthogonal decomposition) 한 데서 나오는 대수적 항등식이어서, model 과 algorithm 에 무관하고 정규성이나 독립 가정 없이 test 데이터에서도 성립한다.
- 같은 꼴로 R2_all 의 설명하지 못한 비율은 between-wafer error contribution 과 within-wafer error contribution 의 합이 되어, 어느 쪽 예측오차가 R2_all 을 낮추는지를 숫자로 가릴 수 있다.

## 3. Notations and Assumptions

Table 1. Symbols

| Symbol                          | Meaning                                                                                                                                                                                                           | Shape   | Assumption             |
| :-----------------------------: | :---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------: | :-----: | :--------------------: |
| $`M`$                           | wafer 수                                                                                                                                                                                                          | integer | $`M \ge 2`$            |
| $`N`$                           | wafer 한 장에서 측정하는 위치의 수                                                                                                                                                                                | integer | $`N \ge 2`$            |
| $`i`$                           | wafer 번호                                                                                                                                                                                                        | integer | $`1 \le i \le M`$      |
| $`j`$, $`k`$                    | 측정 위치의 번호                                                                                                                                                                                                  | integer | $`1 \le j, k \le N`$   |
| $`y_{ij}`$                      | wafer $`i`$ 의 측정 위치 $`j`$ 에서 측정값                                                                                                                                                                        | scalar  | -                      |
| $`\hat{y}_{ij}`$                | wafer $`i`$ 의 측정 위치 $`j`$ 에 대한 예측값                                                                                                                                                                     | scalar  | -                      |
| $`\hat{y}_{iw}`$                | wafer $`i`$ 의 wafer 평균에 대한 예측값                                                                                                                                                                           | scalar  | -                      |
| $`\bar{y}`$                     | 측정값 $`MN`$ 개의 평균                                                                                                                                                                                           | scalar  | -                      |
| $`\bar{y}_{i\cdot}`$            | wafer $`i`$ 의 측정값 $`N`$ 개의 평균, 곧 wafer 평균                                                                                                                                                              | scalar  | -                      |
| $`\bar{\hat{y}}_{i\cdot}`$      | wafer $`i`$ 의 측정 위치 예측값 $`N`$ 개의 평균                                                                                                                                                                   | scalar  | -                      |
| $`\hat{y}'_{ij}`$               | wafer 평균 예측값 $`\hat{y}_{iw}`$ 에 맞추어 고친 측정 위치 예측값                                                                                                                                                | scalar  | -                      |
| $`\mathrm{SST}`$                | 측정값이 그 집계 수준의 평균에서 벗어난 제곱합 (total sum of squares), $`\sum (y - \bar{y})^2`$                                                                                                                   | scalar  | $`\mathrm{SST} \gt 0`$ |
| $`\mathrm{SSE}`$                | 측정값과 예측값의 차이의 제곱합 (sum of squared errors), $`\sum (y - \hat{y})^2`$                                                                                                                                 | scalar  | $`\mathrm{SSE} \ge 0`$ |
| $`f`$                           | between-wafer variance fraction. 측정값의 전체 변동 $`\mathrm{SST}_{\mathrm{all}}`$ 가운데 wafer 평균이 서로 달라 생기는 변동이 차지하는 비율, $`N\, \mathrm{SST}_{\mathrm{avgw}} / \mathrm{SST}_{\mathrm{all}}`$ | scalar  | $`0 \lt f \lt 1`$      |
| $`\sigma^2_{\mathrm{between}}`$ | wafer 평균 $`M`$ 개의 분산, 자유도 보정 없이 $`M`$ 으로 나눈 $`\mathrm{SST}_{\mathrm{avgw}} / M`$                                                                                                                 | scalar  | -                      |
| $`\sigma^2_{\mathrm{within}}`$  | spatial deviation $`MN`$ 개의 분산, 자유도 보정 없이 $`MN`$ 으로 나눈 $`\mathrm{SST}_{\mathrm{dev}} / (MN)`$                                                                                                      | scalar  | -                      |

SST, SSE 의 아래첨자 $`\mathrm{all}`$ 은 측정값 $`MN`$ 개, $`\mathrm{avgw}`$ 는 wafer 평균값, $`\mathrm{dev}`$ 는 측정값과 그 wafer 평균의 차이, 곧 wafer 안의 측정 위치 사이 차이인 spatial deviation 을 뜻한다. $`\hat{y}_{iw}`$ 의 둘째 아래첨자 $`w`$ 는 측정 위치 번호가 아니라 wafer 한 장에 하나인 값임을 뜻한다. Hat 을 붙인 기호는 예측값이며, prime 을 붙인 $`\hat{y}'_{ij}`$ 는 [5.3](#53-separately-predicted-wafer-average) 의 식 (15) 로 고친 예측값이다. 특수 기호를 읽는 법은 [Appendix A](#appendix-a-terminology) 에 있다.

이 문서의 식은 아래 세 가정에서 성립한다.

- 모든 wafer 가 같은 측정 위치 $`N`$ 곳을 갖는다.
- $`\mathrm{SST}_{\mathrm{all}}`$, $`\mathrm{SST}_{\mathrm{avgw}}`$, $`\mathrm{SST}_{\mathrm{dev}}`$ 가 모두 0 보다 크다.
- R² 는 1 에서 SSE 를 SST 로 나눈 값을 뺀 centered R² 이다.

## 4. Definitions

> **Definition: R2_all**<br>
> R2_all 은 측정값 $`MN`$ 개를 모두 전체 평균 하나로 예측할 때의 제곱오차합에 견주어, 측정 위치 예측값이 제곱오차합을 줄인 비율이다.
> ```math
> \mathrm{SST}_{\mathrm{all}} := \sum_{i=1}^{M} \sum_{j=1}^{N} \left( y_{ij} - \bar{y} \right)^2
> \hspace{19em} (1)
> ```
> ```math
> \mathrm{SSE}_{\mathrm{all}} := \sum_{i=1}^{M} \sum_{j=1}^{N} \left( y_{ij} - \hat{y}_{ij} \right)^2
> \hspace{19em} (2)
> ```
> ```math
> R^2_{\mathrm{all}} := 1 - \frac{\mathrm{SSE}_{\mathrm{all}}}{\mathrm{SST}_{\mathrm{all}}}
> \hspace{19em} (3)
> ```

> **Definition: R2_avgw**<br>
> R2_avgw 는 wafer 평균 $`M`$ 개를 모두 그 평균 하나로 예측할 때의 제곱오차합에 견주어, wafer 평균 예측값이 제곱오차합을 줄인 비율이다. Wafer 사이의 차이를 맞히는 정도이므로 between-wafer R² 라 부른다.
> ```math
> \mathrm{SST}_{\mathrm{avgw}} := \sum_{i=1}^{M} \left( \bar{y}_{i\cdot} - \bar{y} \right)^2
> \hspace{19em} (4)
> ```
> ```math
> \mathrm{SSE}_{\mathrm{avgw}} := \sum_{i=1}^{M} \left( \bar{y}_{i\cdot} - \hat{y}_{iw} \right)^2
> \hspace{19em} (5)
> ```
> ```math
> R^2_{\mathrm{avgw}} := 1 - \frac{\mathrm{SSE}_{\mathrm{avgw}}}{\mathrm{SST}_{\mathrm{avgw}}}
> \hspace{19em} (6)
> ```

> **Definition: R2_dev**<br>
> R2_dev 는 wafer 마다 측정값에서 그 wafer 평균을 뺀 spatial deviation 을 모두 그 평균인 0 으로 예측할 때의 제곱오차합에 견주어, 측정 위치 예측값에서 그 wafer 의 측정 위치 예측값 평균을 뺀 편차가 제곱오차합을 줄인 비율이다. Wafer 안의 측정 위치 사이 차이를 맞히는 정도이므로 within-wafer R² 라 부른다. 편차는 wafer 마다 구하지만, R2_dev 는 wafer 마다 하나씩이 아니라 모든 wafer 의 제곱합을 합쳐 하나를 구한다.
> ```math
> \mathrm{SST}_{\mathrm{dev}} := \sum_{i=1}^{M} \sum_{j=1}^{N} \left( y_{ij} - \bar{y}_{i\cdot} \right)^2
> \hspace{19em} (7)
> ```
> ```math
> \mathrm{SSE}_{\mathrm{dev}} := \sum_{i=1}^{M} \sum_{j=1}^{N} \left( y_{ij} - \bar{y}_{i\cdot} - \hat{y}_{ij} + \bar{\hat{y}}_{i\cdot} \right)^2
> \hspace{19em} (8)
> ```
> ```math
> R^2_{\mathrm{dev}} := 1 - \frac{\mathrm{SSE}_{\mathrm{dev}}}{\mathrm{SST}_{\mathrm{dev}}}
> \hspace{19em} (9)
> ```

식 (8) 의 괄호 안 $`y_{ij} - \bar{y}_{i\cdot} - \hat{y}_{ij} + \bar{\hat{y}}_{i\cdot}`$ 은 아래 두 꼴로 묶을 수 있으며, 두 꼴은 같은 값이다.

- $`(y_{ij} - \bar{y}_{i\cdot}) - (\hat{y}_{ij} - \bar{\hat{y}}_{i\cdot})`$: 측정값의 spatial deviation 에서 예측값의 spatial deviation 을 뺀 값, 곧 spatial deviation 의 예측오차이다.
- $`(y_{ij} - \hat{y}_{ij}) - (\bar{y}_{i\cdot} - \bar{\hat{y}}_{i\cdot})`$: 측정 위치 $`j`$ 의 예측오차에서 wafer $`i`$ 의 측정 위치 $`N`$ 곳 예측오차 평균을 뺀 값, 곧 예측오차 가운데 wafer 안에서 측정 위치마다 달라지는 부분이다.
- 그래서 모든 측정 위치의 예측값이 같은 크기만큼 어긋나 예측오차가 wafer 안에서 일정하면, 괄호 안은 0 이 되어 $`\mathrm{SSE}_{\mathrm{dev}}`$ 에 들어가지 않는다.

> **Theorem: Between-wafer and within-wafer decomposition**<br>
> 측정값만으로 정해지는 가중치 $`f`$ 로 R2_all 은 R2_avgw 와 R2_dev 의 가중 평균이다.
> ```math
> f := \frac{N\, \mathrm{SST}_{\mathrm{avgw}}}{\mathrm{SST}_{\mathrm{all}}}
> \hspace{19em} (10)
> ```
> ```math
> R^2_{\mathrm{all}} = f\, R^2_{\mathrm{avgw}} + (1 - f)\, R^2_{\mathrm{dev}}
> \hspace{19em} (11)\ \text{🌳}
> ```
> 이 항등식은 wafer 평균 예측값이 측정 위치 예측값의 평균, 곧 모든 wafer 에서 $`\hat{y}_{iw} = \bar{\hat{y}}_{i\cdot}`$ 이면 언제나 성립한다. 측정 위치 예측과 따로 예측한 $`\hat{y}_{iw}`$ 를 쓰면, $`\hat{y}_{iw}`$ 로 구한 SSE_avgw 가 $`\bar{\hat{y}}_{i\cdot}`$ 로 구한 SSE_avgw 와 같을 때에만 성립한다.

증명은 [B.1](#b1-sums-of-squares) 과 [B.2](#b2-weighted-average) 에 있다.

- 식 (11) 은 $`0 \lt f \lt 1`$ 인 가중 평균이어서 $`\min(R^2_{\mathrm{avgw}}, R^2_{\mathrm{dev}}) \le R^2_{\mathrm{all}} \le \max(R^2_{\mathrm{avgw}}, R^2_{\mathrm{dev}})`$ 이며, 곱 R2_avgw × R2_dev 와는 다르다.
- 식 (11) 을 $`R^2_{\mathrm{all}} - R^2_{\mathrm{dev}} = f (R^2_{\mathrm{avgw}} - R^2_{\mathrm{dev}})`$ 로 옮겨 적으면, R2_all 은 R2_dev 에서 R2_avgw 쪽으로 두 값의 차이의 $`f`$ 배만큼 옮겨 간 값이다. 그래서 R2_avgw 가 높고 $`f`$ 가 크면, R2_dev 가 낮아도 R2_all 이 높게 나온다.

## 5. Practical Interpretation

R2_all 의 설명하지 못한 비율은 식 (11) 을 1 에서 빼어 아래 식 (12) 처럼 between-wafer error contribution 과 within-wafer error contribution 의 합으로 적힌다.

```math
1 - R^2_{\mathrm{all}} = f \left( 1 - R^2_{\mathrm{avgw}} \right) + (1 - f) \left( 1 - R^2_{\mathrm{dev}} \right)
\hspace{19em} (12)
```

### 5.1 Weight of the Between-Wafer Term

가중치 $`f`$ 는 between-wafer variance fraction 이다. $`f`$ 는 측정값만으로 정해지며, 전체 변동 $`\mathrm{SST}_{\mathrm{all}}`$ 가운데 wafer 평균이 서로 달라 생기는 비율이다. [B.1](#b1-sums-of-squares) 의 식 (20) 로 $`\mathrm{SST}_{\mathrm{all}}`$ 은 $`N\, \mathrm{SST}_{\mathrm{avgw}}`$ 와 $`\mathrm{SST}_{\mathrm{dev}}`$ 의 합이므로, $`1 - f`$ 는 wafer 안의 spatial deviation 이 차지하는 비율이다. 식 (10) 의 분자와 분모를 $`MN`$ 으로 나누면 $`f`$ 는 아래 식 (13) 처럼 두 분산의 비율이다.

```math
f = \frac{\sigma^2_{\mathrm{between}}}{\sigma^2_{\mathrm{between}} + \sigma^2_{\mathrm{within}}}
\hspace{19em} (13)
```

- 식 (13): $`\sigma^2_{\mathrm{between}}`$ 과 $`\sigma^2_{\mathrm{within}}`$ 은 자유도 보정 없이 $`M`$ 과 $`MN`$ 으로 나눈 분산이다. 자유도로 나누면 식 (13) 은 성립하지 않는다.
- 그래서 $`f`$ 는 예측과 무관하게, 측정값의 변동이 wafer 사이와 wafer 안에 어떻게 나뉘는지를 보이는 공정 변동 구조의 지표이다.

- $`f`$ 가 1 에 가까우면 wafer 사이 변동이 크고, R2_all 은 R2_avgw 에 가깝다.
- $`f`$ 가 0 에 가까우면 wafer 안 변동이 크고, R2_all 은 R2_dev 에 가깝다.
- 예측을 고쳐도 $`f`$ 는 바뀌지 않으므로, R2_all 의 변화는 R2_avgw 의 변화에 $`f`$ 를, R2_dev 의 변화에 $`1 - f`$ 를 곱한 합이다.

### 5.2 Error Contribution and Error Fraction

식 (12) 의 첫 항 $`f (1 - R^2_{\mathrm{avgw}})`$ 는 wafer 평균을 맞히지 못해 생긴 between-wafer error contribution 이고, 둘째 항 $`(1 - f)(1 - R^2_{\mathrm{dev}})`$ 는 wafer 안의 측정 위치 사이 차이를 맞히지 못해 생긴 within-wafer error contribution 이다. 같은 두 SSE 성분을 $`\mathrm{SST}_{\mathrm{all}}`$ 대신 $`\mathrm{SSE}_{\mathrm{all}}`$ 로 나누면 error fraction 이며, 두 정의는 아래 Table 2 이다.

Table 2. Error contribution and error fraction

| Name               | Between-wafer                                                      | Within-wafer                                                  | Sum                        |
| :----------------: | :----------------------------------------------------------------: | :-----------------------------------------------------------: | :------------------------: |
| Error contribution | $`N\, \mathrm{SSE}_{\mathrm{avgw}} / \mathrm{SST}_{\mathrm{all}}`$ | $`\mathrm{SSE}_{\mathrm{dev}} / \mathrm{SST}_{\mathrm{all}}`$ | $`1 - R^2_{\mathrm{all}}`$ |
| Error fraction     | $`N\, \mathrm{SSE}_{\mathrm{avgw}} / \mathrm{SSE}_{\mathrm{all}}`$ | $`\mathrm{SSE}_{\mathrm{dev}} / \mathrm{SSE}_{\mathrm{all}}`$ | 1                          |

- [B.1](#b1-sums-of-squares) 의 식 (21) 대로 $`\mathrm{SSE}_{\mathrm{all}} = N\, \mathrm{SSE}_{\mathrm{avgw}} + \mathrm{SSE}_{\mathrm{dev}}`$ 이므로, between-wafer 열의 SSE 에는 $`N`$ 을 곱한다. $`\mathrm{SSE}_{\mathrm{avgw}}`$ 는 측정 위치 예측값의 평균으로 구한 값이다.
- Error contribution 행은 식 (21) 을 $`\mathrm{SST}_{\mathrm{all}}`$ 로 나눈 것이어서 식 (12) 의 두 항과 같다.
- Error fraction 은 error contribution 을 $`1 - R^2_{\mathrm{all}}`$ 로 나눈 값이며, $`\mathrm{SSE}_{\mathrm{all}} \gt 0`$ 일 때만 정의된다. 전체 제곱오차 가운데 각 성분이 차지하는 비율이어서, R2_all 을 낮추는 예측오차 가운데 어느 쪽이 얼마를 차지하는지를 보인다.
- R2_avgw 가 높아도 $`1 - f`$ 가 크고 R2_dev 가 낮으면, R2_all 을 낮추는 것은 within-wafer error contribution 이다.
- Test 데이터에서는 SSE 가 SST 보다 커서 R² 가 음수일 수 있고, 그때 $`1 - R^2`$ 와 error contribution 은 1 을 넘을 수 있다. 그래서 0 과 1 사이의 비율로 읽을 수 있는 것은 $`1 - R^2`$ 가 아니라 error fraction 이다. 식 (12) 와 error fraction 의 합이 1 인 것은 R² 가 음수여도 성립한다.

### 5.3 Separately Predicted Wafer Average

R2_avgw 는 식 (5) 의 wafer 평균 예측값으로 무엇을 쓰느냐에 따라 R2_avgw, $`\bar{\hat{y}}_{i\cdot}`$ 와 R2_avgw, $`\hat{y}_{iw}`$ 의 두 경우로 나뉘며, 식 (11) 의 성립 여부는 두 경우에서 다르다.

#### R2_avgw with $`\bar{\hat{y}}_{i\cdot}`$

R2_avgw, $`\bar{\hat{y}}_{i\cdot}`$ 는 측정 위치 예측값의 평균 $`\bar{\hat{y}}_{i\cdot}`$ 을 wafer 평균 예측값으로 쓴 R2_avgw 이며, 이것을 넣은 식 (11) 은 언제나 성립한다.

- [B.1](#b1-sums-of-squares) 의 식 (21) 이 $`\hat{y}_{iw} = \bar{\hat{y}}_{i\cdot}`$ 에서 성립하므로, R2_avgw, $`\hat{y}_{iw}`$ 와의 차이가 아무리 커도 이 경우의 식 (11) 은 바뀌지 않는다.

#### R2_avgw with $`\hat{y}_{iw}`$

R2_avgw, $`\hat{y}_{iw}`$ 는 측정 위치 예측과 따로 예측한 $`\hat{y}_{iw}`$ 를 쓴 R2_avgw 이며, 이것을 넣은 식 (11) 은 아래 식 (14) 가 성립할 때에만 성립한다.

```math
\sum_{i=1}^{M} \left( \bar{y}_{i\cdot} - \hat{y}_{iw} \right)^2 = \sum_{i=1}^{M} \left( \bar{y}_{i\cdot} - \bar{\hat{y}}_{i\cdot} \right)^2
\hspace{19em} (14)
```

- 식 (14): SSE_all 과 SSE_dev 는 측정 위치 예측값만으로 정해지므로, $`f \gt 0`$ 에서 식 (11) 의 양변이 같으려면 두 R2_avgw 의 SSE_avgw 가 같아야 한다. 정리의 조건 $`\hat{y}_{iw} = \bar{\hat{y}}_{i\cdot}`$ 은 식 (14) 를 만족하는 한 경우여서 충분조건이며, 필요충분조건은 식 (14) 이다.
- 식 (14) 가 성립하지 않으면 식 (11) 의 오른쪽 변은 R2_all 과 $`f`$ × (R2_avgw, $`\hat{y}_{iw}`$ − R2_avgw, $`\bar{\hat{y}}_{i\cdot}`$) 만큼 어긋나므로, 두 R2_avgw 의 차이가 클수록 어긋남도 커진다. 따로 예측한 wafer 평균이 측정 위치 예측값의 평균보다 wafer 평균을 잘 맞히면 오른쪽 변이 R2_all 보다 크고, 못 맞히면 작다. 즉, 잘 맞히면 R2_all 을 실제보다 크게 예상하고, 못 맞히면 R2_all 을 실제보다 작게 예상한다.

따로 예측한 $`\hat{y}_{iw}`$ 를 그대로 쓰려면, 측정 위치 예측값을 아래 식 (15) 로 고쳐 그 wafer 평균을 $`\hat{y}_{iw}`$ 에 맞춘다. 이를 prediction reconciliation 이라 한다.

```math
\hat{y}'_{ij} = \hat{y}_{ij} - \bar{\hat{y}}_{i\cdot} + \hat{y}_{iw}
\hspace{19em} (15)
```

- 식 (15): 고친 예측값 $`\hat{y}'_{ij}`$ 의 wafer 평균은 $`\hat{y}_{iw}`$ 이고 spatial deviation 은 고치기 전과 같아, SSE_dev 와 R2_dev 가 바뀌지 않는다.
- 그래서 고친 예측값 $`\hat{y}'_{ij}`$ 로 구한 R2_all 을 쓰면, R2_avgw, $`\hat{y}_{iw}`$ 를 넣어도 두 R2_avgw 의 차이와 상관없이 식 (11) 이 성립한다.

## 6. Worked Example

Wafer 3 장, 측정 위치 2 곳의 측정값과 예측값으로 Goal 의 세 항목을 차례로 계산한다. 입력은 아래 Table 3 이다.

Table 3. Measured and predicted values of the example

| Wafer i | y_i1 | y_i2 | Predicted y_i1 | Predicted y_i2 | Wafer average | Mean of location predictions | Predicted wafer average |
| :-----: | :--: | :--: | :------------: | :------------: | :-----------: | :--------------------------: | :---------------------: |
| 1       | 10   | 12   | 11             | 12             | 11            | 11.5                         | 11.5                    |
| 2       | 13   | 15   | 13             | 14             | 14            | 13.5                         | 13.0                    |
| 3       | 16   | 20   | 15             | 19             | 18            | 17.0                         | 18.0                    |

- Predicted wafer average 열은 측정 위치 예측과 따로 구한 wafer 평균 예측값이다. Wafer 2 와 3 에서 측정 위치 예측값의 평균과 다르다.
- 전체 평균은 86 / 6 = 14.3333 이다.

Goal 의 항목 1 인 항등식은 식 (1) 부터 식 (11) 로 구한 아래 Table 4 의 값으로 확인한다.

Table 4. Sums of squares and R2 of the example

| Quantity | Calculation                                         | Value   |
| :------: | :-------------------------------------------------: | :-----: |
| SST_all  | 식 (1)                                              | 61.3333 |
| SST_avgw | (11 - 14.3333)² + (14 - 14.3333)² + (18 - 14.3333)² | 24.6667 |
| SST_dev  | 1 + 1 + 1 + 1 + 4 + 4                               | 12      |
| SSE_all  | 1 + 0 + 0 + 1 + 1 + 1                               | 4       |
| SSE_avgw | 측정 위치 예측값의 평균으로 0.25 + 0.25 + 1         | 1.5     |
| SSE_dev  | 식 (8)                                              | 1       |
| R2_all   | 1 - 4 / 61.3333                                     | 0.9348  |
| R2_avgw  | 1 - 1.5 / 24.6667                                   | 0.9392  |
| R2_dev   | 1 - 1 / 12                                          | 0.9167  |
| f        | 2 × 24.6667 / 61.3333                               | 0.8043  |

- 식 (11): 0.8043 × 0.9392 + 0.1957 × 0.9167 = 0.9348 이 R2_all 과 같다.
- 곱 0.9392 × 0.9167 = 0.8610 은 R2_all 과 다르다.
- [B.1](#b1-sums-of-squares) 의 식 (20): 2 × 24.6667 + 12 = 61.3333 이 SST_all 과 같다.

Goal 의 항목 2 인 성립 조건은 따로 구한 wafer 평균 예측값으로 확인한다.

- Table 3 의 Predicted wafer average 로 구한 SSE_avgw 는 0.25 + 1 + 0 = 1.25 이고 R2_avgw 는 1 - 1.25 / 24.6667 = 0.9493 이다. 측정 위치 예측값의 평균으로 구한 1.5 와 달라 식 (14) 가 성립하지 않는다.
- 식 (11) 의 오른쪽 변은 0.8043 × 0.9493 + 0.1957 × 0.9167 = 0.9429 여서, R2_all 0.9348 과 0.8043 × (0.9493 - 0.9392) = 0.0082 만큼 어긋난다.
- 식 (15) 로 고친 예측값은 wafer 2 에서 12.5, 13.5, wafer 3 에서 16, 20 이고, wafer 1 은 그대로이다. 고친 예측값의 SSE_all 은 3.5, R2_all 은 1 - 3.5 / 61.3333 = 0.9429 로 위의 오른쪽 변과 같다.
- Wafer 3 의 Predicted wafer average 가 17.5 이면 SSE_avgw 는 0.25 + 1 + 0.25 = 1.5 로 측정 위치 예측값의 평균으로 구한 값과 같아, $`\hat{y}_{iw}`$ 가 wafer 2 와 3 에서 측정 위치 예측값의 평균과 달라도 식 (11) 이 성립한다. 정리의 조건이 충분조건일 뿐임을 보이는 예이다.

Goal 의 항목 3 인 두 error contribution 은 식 (12) 로 구한다.

- Between-wafer error contribution: 0.8043 × (1 - 0.9392) = 0.0489
- Within-wafer error contribution: 0.1957 × (1 - 0.9167) = 0.0163
- 두 error contribution 의 합 0.0652 가 1 - 0.9348 과 같다.
- Between-wafer error fraction 은 2 × 1.5 / 4 = 0.75, within-wafer error fraction 은 1 / 4 = 0.25 이다. 이 예에서 R2_all 을 낮추는 것은 주로 wafer 평균을 맞히지 못한 오차이다.

## 7. Application

반도체 wafer 44 장의 측정 위치 13 곳에서 측정한 값과 예측값 ([data/u0_actuals_and_predictions.csv](data/u0_actuals_and_predictions.csv)) 에 식 (11) 과 식 (12) 를 적용하면 아래 Table 5 이다.

Table 5. Between-wafer and within-wafer decomposition of the measured data

| Quantity                            | Values used | Value       |
| :---------------------------------: | :---------: | :---------: |
| SST_all                             | Measured    | 464746.9398 |
| N SST_avgw                          | Measured    | 309794.0560 |
| SST_dev                             | Measured    | 154952.8842 |
| σ²_between                          | Measured    | 541.5980    |
| σ²_within                           | Measured    | 270.8967    |
| f                                   | Measured    | 0.6666      |
| R2_all                              | Predicted   | 0.8213      |
| R2_avgw, $`\bar{\hat{y}}_{i\cdot}`$ | Predicted   | 0.9460      |
| R2_avgw, $`\hat{y}_{iw}`$           | Predicted   | 0.9436      |
| R2_dev                              | Predicted   | 0.5721      |
| Between-wafer error contribution    | Predicted   | 0.0360      |
| Within-wafer error contribution     | Predicted   | 0.1427      |
| Between-wafer error fraction        | Predicted   | 0.2015      |
| Within-wafer error fraction         | Predicted   | 0.7985      |
| R2_all, reconciled to `pred_avg`    | Predicted   | 0.8197      |

- 측정값 $`y_{ij}`$ 는 `true_p1` 부터 `true_p13`, 측정 위치 예측값 $`\hat{y}_{ij}`$ 는 `pred_p1` 부터 `pred_p13`, 따로 구한 wafer 평균 예측값은 `pred_avg` 열이다.
- 식 (11): 측정 위치 예측값의 평균으로 구한 R2_avgw 를 넣으면 0.6666 × 0.9460 + 0.3334 × 0.5721 = 0.8213 이 R2_all 과 같다. `pred_avg` 로 구한 0.9436 을 넣으면 0.8197 이어서, 5.3 대로 0.6666 × (0.9460 - 0.9436) = 0.0016 만큼 어긋난다. 식 (15) 로 `pred_avg` 에 맞추어 고친 예측값의 R2_all 은 이 0.8197 과 같다.
- 식 (11) 을 옮겨 적은 꼴로 보면, R2_all 0.8213 은 R2_dev 0.5721 에 0.6666 × (0.9460 - 0.5721) = 0.2493 을 더한 값이다. R2_dev 가 낮아도 R2_avgw 가 높고 $`f`$ 가 커서 R2_all 이 높게 나온다.
- 식 (13): 541.5980 / (541.5980 + 270.8967) = 0.6666 이 $`f`$ 와 같다. Wafer 평균의 분산이 spatial deviation 의 분산의 약 두 배이다.
- 식 (12): 설명하지 못한 비율 0.1787 가운데 within-wafer error contribution 이 0.1427 이고, within-wafer error fraction 은 0.7985 이다. R2_avgw 는 0.95 근처로 높지만 R2_dev 가 0.5721 로 낮아, R2_all 을 낮추는 것은 주로 wafer 안의 측정 위치 사이 차이를 맞히지 못한 오차이다.
- 그래서 이 데이터에서 R2_all 을 올리려면 wafer 평균보다 wafer 안의 측정 위치 사이 차이를 맞히는 예측을 먼저 고쳐야 한다. R2_dev 를 0.1 올리면 R2_all 이 0.3334 × 0.1 = 0.0333 오르고, R2_avgw 를 0.01 올리면 0.6666 × 0.01 = 0.0067 오른다.
- 두 error contribution 은 개선 가능량 (improvement potential) 이기도 하다. R2_dev 를 1 까지 올리면 R2_all 이 최대 0.1427, R2_avgw 를 1 까지 올리면 최대 0.0360 오른다. 각 R² 를 올리는 데 드는 비용은 이 문서가 다루지 않는다.

Table 5 의 값은 같은 folder 의 [src/r2_between_within.py](src/r2_between_within.py) 로 구했다. 이 script 는 CSV 에서 제곱합, $`f`$, 네 R², 두 error contribution, 두 error fraction 과 `pred_avg` 에 맞추어 고친 예측값의 R2_all 을 계산해 출력하며, 문서 folder 에서 `python3 src/r2_between_within.py` 로 실행한다.

---

## Appendix A. Terminology

- **between-wafer R²**: wafer 평균값으로 구한 R2_avgw. wafer 사이의 차이를 맞히는 정도.
- **centered R²**: 분모의 SST 를 그 집계 수준의 측정값 평균에서 벗어난 제곱합으로 두는 R².
- **error contribution**: 식 (12) 에서 1 - R2_all 을 이루는 두 항 가운데 하나. SSE 의 한 성분을 SST_all 로 나눈 값이며, 두 error contribution 의 합은 1 - R2_all.
- **error fraction**: SSE 의 한 성분을 SSE_all 로 나눈 값. 두 error fraction 의 합은 1.
- **improvement potential**: 한 R² 를 1 까지 올릴 때 R2_all 이 오를 수 있는 최대값. 그 R² 의 error contribution 과 같다.
- **orthogonal decomposition**: 측정값의 편차를 내적이 0 인 두 성분, 곧 wafer 평균 성분과 spatial deviation 성분으로 나누는 것. 교차항이 0 이 되어 제곱합이 두 성분의 제곱합의 합이 된다.
- **prediction reconciliation**: 측정 위치 예측값의 wafer 평균을 따로 예측한 wafer 평균 예측값에 맞추어 고치는 것. 식 (15).
- **spatial deviation**: wafer 마다 측정값에서 그 wafer 평균을 뺀 값. wafer 안의 측정 위치 사이 차이.
- **within-wafer R²**: 측정값과 그 wafer 평균의 차이로 구한 R2_dev. wafer 안의 측정 위치 사이 차이를 맞히는 정도.

특수 기호는 아래처럼 읽는다.

- $`\hat{y}`$: 영어로 "y hat", 한국어로 "와이 햇" 이라 읽는다.
- $`\bar{y}`$: 영어로 "y bar", 한국어로 "와이 바" 라 읽는다.
- $`\bar{\hat{y}}`$: 영어로 "y hat bar", 한국어로 "와이 햇 바" 라 읽는다.
- $`\hat{y}'`$: 영어로 "y hat prime", 한국어로 "와이 햇 프라임" 이라 읽는다.
- $`\sum`$: 영어로 "sum", 한국어로 "합" 이라 읽는다.
- $`:=`$: 영어로 "is defined as", 한국어로 "정의한다" 라 읽는다.

## Appendix B. Derivation

### B.1 Sums of Squares

식 (1) 의 $`y_{ij} - \bar{y}`$ 를 $`(\bar{y}_{i\cdot} - \bar{y}) + (y_{ij} - \bar{y}_{i\cdot})`$ 로 나누어 제곱을 전개하면 아래 식 (16) 이다.

```math
\mathrm{SST}_{\mathrm{all}} = \sum_{i=1}^{M} \sum_{j=1}^{N} \left( \bar{y}_{i\cdot} - \bar{y} \right)^2 + 2 \sum_{i=1}^{M} \sum_{j=1}^{N} \left( \bar{y}_{i\cdot} - \bar{y} \right) \left( y_{ij} - \bar{y}_{i\cdot} \right) + \sum_{i=1}^{M} \sum_{j=1}^{N} \left( y_{ij} - \bar{y}_{i\cdot} \right)^2
\hspace{19em} (16)
```

- 식 (16): 두 괄호의 합을 제곱하면 첫 괄호의 제곱, 두 괄호 곱의 2 배, 둘째 괄호의 제곱의 합이므로, 이중합을 세 항으로 나누었다.

식 (16) 의 첫 항에서 $`\bar{y}_{i\cdot} - \bar{y}`$ 은 wafer 번호 $`i`$ 에만 따라 정해지고 측정 위치 번호 $`j`$ 를 갖지 않는다. 그래서 안쪽 합 $`\sum_{j=1}^{N}`$ 은 같은 값을 $`N`$ 번 더한다.

```math
\sum_{i=1}^{M} \sum_{j=1}^{N} \left( \bar{y}_{i\cdot} - \bar{y} \right)^2 = \sum_{i=1}^{M} N \left( \bar{y}_{i\cdot} - \bar{y} \right)^2
\hspace{19em} (17)
```

- 식 (17): $`j`$ 에 따라 바뀌지 않는 값 $`(\bar{y}_{i\cdot} - \bar{y})^2`$ 을 $`j = 1`$ 부터 $`N`$ 까지 더하면 그 값의 $`N`$ 배이다.

```math
\sum_{i=1}^{M} \sum_{j=1}^{N} \left( \bar{y}_{i\cdot} - \bar{y} \right)^2 = N \sum_{i=1}^{M} \left( \bar{y}_{i\cdot} - \bar{y} \right)^2
\hspace{19em} (18)
```

- 식 (18): 모든 wafer 에 같은 상수 $`N`$ 을 합 밖으로 꺼냈다.

식 (18) 의 오른쪽 변에 남은 합은 아래 식 (4) 의 $`\mathrm{SST}_{\mathrm{avgw}}`$ 이다.

```math
\mathrm{SST}_{\mathrm{avgw}} := \sum_{i=1}^{M} \left( \bar{y}_{i\cdot} - \bar{y} \right)^2
\hspace{19em} (4)
```

```math
\sum_{i=1}^{M} \sum_{j=1}^{N} \left( \bar{y}_{i\cdot} - \bar{y} \right)^2 = N\, \mathrm{SST}_{\mathrm{avgw}}
\hspace{19em} (19)
```

- 식 (19): 식 (18) 의 오른쪽 합에 식 (4) 를 넣었다.

식 (16) 의 나머지 두 항은 아래 두 항목이다.

- 둘째 항은 0 이다. $`j`$ 를 갖지 않는 $`\bar{y}_{i\cdot} - \bar{y}`$ 를 안쪽 합 밖으로 꺼내면 $`\sum_{j} (y_{ij} - \bar{y}_{i\cdot})`$ 이 남고, $`\bar{y}_{i\cdot}`$ 이 wafer $`i`$ 의 측정값 $`N`$ 개의 평균이어서 이 합은 $`N \bar{y}_{i\cdot} - N \bar{y}_{i\cdot} = 0`$ 이다. 곧 wafer 평균 성분과 spatial deviation 성분은 직교한다.
- 셋째 항은 아래 식 (7) 의 $`\mathrm{SST}_{\mathrm{dev}}`$ 이다.

```math
\mathrm{SST}_{\mathrm{dev}} := \sum_{i=1}^{M} \sum_{j=1}^{N} \left( y_{ij} - \bar{y}_{i\cdot} \right)^2
\hspace{19em} (7)
```

식 (16) 의 첫 항에 식 (19) 를, 둘째 항에 0 을, 셋째 항에 식 (7) 을 넣으면 아래 식 (20) 가 성립한다.

```math
\mathrm{SST}_{\mathrm{all}} = N\, \mathrm{SST}_{\mathrm{avgw}} + \mathrm{SST}_{\mathrm{dev}}
\hspace{19em} (20)
```

$`\hat{y}_{iw} = \bar{\hat{y}}_{i\cdot}`$ 이면 식 (2) 의 $`y_{ij} - \hat{y}_{ij}`$ 는 $`(\bar{y}_{i\cdot} - \hat{y}_{iw}) + (y_{ij} - \bar{y}_{i\cdot} - \hat{y}_{ij} + \bar{\hat{y}}_{i\cdot})`$ 이고, 같은 방법으로 전개하면 아래 식 (21) 이다.

```math
\mathrm{SSE}_{\mathrm{all}} = N\, \mathrm{SSE}_{\mathrm{avgw}} + \mathrm{SSE}_{\mathrm{dev}}
\hspace{19em} (21)
```

- 식 (21): 둘째 괄호는 wafer 마다 $`j`$ 에 대해 더하면 0 이어서 교차항이 0 이다. 첫 항의 합은 식 (5) 의 $`N`$ 배이고, 둘째 항의 합은 식 (8) 이다.

### B.2 Weighted Average

식 (21) 을 $`\mathrm{SST}_{\mathrm{all}}`$ 로 나누면 아래 식 (22) 이다.

```math
\frac{\mathrm{SSE}_{\mathrm{all}}}{\mathrm{SST}_{\mathrm{all}}} = \frac{N\, \mathrm{SST}_{\mathrm{avgw}}}{\mathrm{SST}_{\mathrm{all}}} \cdot \frac{\mathrm{SSE}_{\mathrm{avgw}}}{\mathrm{SST}_{\mathrm{avgw}}} + \frac{\mathrm{SST}_{\mathrm{dev}}}{\mathrm{SST}_{\mathrm{all}}} \cdot \frac{\mathrm{SSE}_{\mathrm{dev}}}{\mathrm{SST}_{\mathrm{dev}}}
\hspace{19em} (22)
```

- 식 (22): 첫 항은 $`\mathrm{SST}_{\mathrm{avgw}}`$, 둘째 항은 $`\mathrm{SST}_{\mathrm{dev}}`$ 를 곱하고 나누었다.

식 (22) 의 첫 분수는 식 (10) 의 $`f`$ 이고, 식 (20) 로 $`\mathrm{SST}_{\mathrm{dev}} / \mathrm{SST}_{\mathrm{all}} = 1 - f`$ 이다. 남은 분수는 식 (3), 식 (6), 식 (9) 로 각 R² 를 1 에서 뺀 값이므로 식 (12) 가 성립한다.

```math
1 - R^2_{\mathrm{all}} = f \left( 1 - R^2_{\mathrm{avgw}} \right) + (1 - f) \left( 1 - R^2_{\mathrm{dev}} \right)
\hspace{19em} (12)
```

식 (12) 의 오른쪽 변을 전개하면 $`f + (1 - f) = 1`$ 이므로 1 에서 $`f\, R^2_{\mathrm{avgw}} + (1 - f)\, R^2_{\mathrm{dev}}`$ 를 뺀 값이고, 양변을 1 에서 빼면 식 (11) 이 성립한다.

```math
R^2_{\mathrm{all}} = f\, R^2_{\mathrm{avgw}} + (1 - f)\, R^2_{\mathrm{dev}}
\hspace{19em} (11)\ \text{🌳}
```
