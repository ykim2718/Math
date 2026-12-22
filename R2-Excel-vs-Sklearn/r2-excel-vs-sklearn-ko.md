# R2 in Excel and scikit-learn: Mean Square and Sum of Squares
Version 2 | Created: 2026-12-22 | Updated: 2026-12-22 06:03 UTC<br>
총 644 줄 | 읽기 약 50 분 | 이해 약 3 시간 (이공계 학부 4학년 기준)

- [1. Purpose](#1-purpose)
- [2. Summary](#2-summary)
- [3. Notations and Assumptions](#3-notations-and-assumptions)
    - [3.1 Notations](#31-notations)
    - [3.2 Assumptions](#32-assumptions)
- [4. Definitions](#4-definitions)
- [5. Practical Interpretation](#5-practical-interpretation)
    - [5.1 SS Form](#51-ss-form)
    - [5.2 MSQ Form](#52-msq-form)
    - [5.3 Two Denominators of the Error](#53-two-denominators-of-the-error)
    - [5.4 Why Excel Reports MSQ](#54-why-excel-reports-msq)
- [6. Worked Example](#6-worked-example)
    - [6.1 Excel Regression Table](#61-excel-regression-table)
    - [6.2 Three R2 Values](#62-three-r2-values)
    - [6.3 Effect of n and p](#63-effect-of-n-and-p)
- [7. Application](#7-application)
    - [7.1 Regression without Intercept](#71-regression-without-intercept)
    - [7.2 New Data](#72-new-data)
    - [7.3 Choice of R2](#73-choice-of-r2)
- [8. Historical Background](#8-historical-background)
- [References](#references)
- [Appendix A. Terminology](#appendix-a-terminology)
    - [A.1 Glossary](#a1-glossary)
    - [A.2 Abbreviations](#a2-abbreviations)
    - [A.3 Symbol Pronunciation](#a3-symbol-pronunciation)
- [Appendix B. Derivation](#appendix-b-derivation)
    - [B.1 Split of SST](#b1-split-of-sst)
    - [B.2 Expected Value of the Error MSQ](#b2-expected-value-of-the-error-msq)
    - [B.3 Adjusted R Square from R Square](#b3-adjusted-r-square-from-r-square)
    - [B.4 R Square without Intercept](#b4-r-square-without-intercept)
- [Appendix C. Computation in Excel and Python](#appendix-c-computation-in-excel-and-python)

## 1. Purpose

**Problem Statement**:

- Excel 의 회귀분석 출력에는 MSQ 가 있고, scikit-learn 의 `r2_score` 는 1 - SSE/SST 로 계산한다. 그래서 두 도구가 R² 를 다른 식으로 구한다고 읽기 쉽다.

**Goal**:

1. Excel 의 R Square, Adjusted R Square 와 scikit-learn 의 `r2_score` 의 수학적 관계식을 구한다.
2. Excel 의 R Square, Adjusted R Square 와 scikit-learn 의 `r2_score` 가 같을 때와 다를 때를 구분한다.
3. Excel 이 MSQ 를 출력하는 통계적 이유를 설명한다.
4. SST, SSE, MSQ 와 R² 가 만들어진 역사적 배경을 정리한다.

**Non-Goal**:

- R² 가 얼마 이상이어야 좋은 model 인지는 정하지 않는다.
- 비선형 회귀와 가중 회귀의 R² 는 다루지 않는다.
- 절편을 뺀 회귀의 Adjusted R Square 는 다루지 않는다. Microsoft 문서에 그 식이 없다.

## 2. Summary

1. 절편이 있는 회귀에서 R Square 는 `r2_score` 와 같은 식이고, Adjusted R Square 는 `r2_score`, 표본 수, feature 수로 정해진다 ([식 (10)](#eq-10), [식 (12)](#eq-12)).
2. 적합에 쓴 data 에서 R Square 와 `r2_score` 는 절편이 있으면 같고, 절편을 빼면 R Square 가 크거나 같다 ([꼭지 7](#7-application)).
    - Adjusted R Square 는 SSE 가 0 이 아니면 `r2_score` 보다 작다 ([식 (13)](#eq-13)).
3. Excel 이 출력하는 MSQ 는 오차분산의 비편향 추정, F 검정, Adjusted R Square 에 쓰인다 ([5.4](#54-why-excel-reports-msq)).
4. R² 는 분산의 비율을 묻는 연구에서, SST 와 SSE 의 분해와 MSQ 는 Fisher 의 ANOVA 에서 나왔다 ([꼭지 8](#8-historical-background)).

## 3. Notations and Assumptions

### 3.1 Notations

Table 1. Symbols

| Symbol                     | Meaning                                           | Shape   | Unit  | Assumption              |
| :------------------------: | :-----------------------------------------------: | :-----: | :---: | :---------------------: |
| $`n`$                      | 표본 수                                           | integer | -     | $`n \gt p + 1`$         |
| $`p`$                      | feature 수. 절편은 세지 않는다                    | integer | -     | $`p \ge 1`$             |
| $`i`$                      | 표본 번호                                         | integer | -     | $`1 \le i \le n`$       |
| $`x`$                      | feature. 예에서는 증착 시간                       | scalar  | min   | -                       |
| $`y`$, $`y_i`$             | target 과 그 $`i`$ 번째 실제 값                   | scalar  | nm    | -                       |
| $`\hat{y}`$, $`\hat{y}_i`$ | model 이 구한 target 의 예측값과 그 $`i`$ 번째 값 | scalar  | nm    | -                       |
| $`\bar{y}`$                | 실제 값 $`n`$ 개의 평균                           | scalar  | nm    | -                       |
| $`\beta_0`$                | 회귀의 절편                                       | scalar  | nm    | -                       |
| $`\mathrm{SST}`$           | 실제 값이 평균에서 벗어난 제곱합                  | scalar  | nm²   | $`\mathrm{SST} \gt 0`$  |
| $`\mathrm{SSE}`$           | 실제 값과 예측값의 차이를 제곱해 더한 값          | scalar  | nm²   | $`\mathrm{SSE} \ge 0`$  |
| $`\mathrm{SSR}`$           | SST 에서 SSE 를 뺀 값                             | scalar  | nm²   | -                       |
| $`\mathrm{MS}_T`$          | SST 를 그 df 로 나눈 값                           | scalar  | nm²   | -                       |
| $`\mathrm{MS}_E`$          | SSE 를 그 df 로 나눈 값                           | scalar  | nm²   | -                       |
| $`\mathrm{MS}_R`$          | SSR 을 그 df 로 나눈 값                           | scalar  | nm²   | -                       |
| $`\mathrm{MSE}_n`$         | SSE 를 표본 수로 나눈 값                          | scalar  | nm²   | -                       |
| $`F`$                      | 회귀의 MSQ 를 오차의 MSQ 로 나눈 값               | scalar  | -     | $`\mathrm{MS}_E \gt 0`$ |
| $`\sigma^2`$               | 오차분산의 참값                                   | scalar  | nm²   | $`\sigma^2 \gt 0`$      |

Excel 의 ANOVA 표에서 열 이름 `MS` 가 MSQ 이다. Hat 을 붙인 $`\hat{y}_i`$ 는 예측값이다. 기호를 읽는 법은 [A.3](#a3-symbol-pronunciation) 에 있다.

### 3.2 Assumptions

**Assumptions**:

- $`n \gt p + 1`$ 이다. $`\mathrm{MS}_E`$ 의 분모가 양수이다.
- $`\mathrm{SST} \gt 0`$ 이다. 실제 값이 모두 같지는 않다.
- Feature 사이에 완전한 선형 관계가 없다.
- F 검정과 $`\mathrm{MS}_E`$ 의 비편향성에는 조건이 더 필요하다. 오차의 평균은 0, 분산은 $`\sigma^2`$ 이고 서로 상관이 없다. F 검정에는 오차의 정규분포도 필요하다.

**Design Decisions**:

- 별도로 적지 않으면 회귀에 절편이 있다. `LINEST` 와 `LinearRegression` 의 기본 설정이다.
- MSQ 는 제곱합을 df 로 나눈 값에만 쓴다. $`n`$ 으로 나눈 값은 $`\mathrm{MSE}_n`$ 으로 적어 둘을 가른다.

## 4. Definitions

> **Definition: SST, SSE and SSR**<br>
> 아래 세 식은 $`\mathrm{SST}`$, $`\mathrm{SSE}`$, $`\mathrm{SSR}`$ 을 계산한다.
> ```math
> \mathrm{SST} := \sum_{i=1}^{n} (y_i - \bar{y})^2 \hspace{19em} (1)
> ```
> ```math
> \mathrm{SSE} := \sum_{i=1}^{n} (y_i - \hat{y}_i)^2 \hspace{19em} (2)
> ```
> ```math
> \mathrm{SSR} := \mathrm{SST} - \mathrm{SSE} \hspace{19em} (3)
> ```

> **Definition: MSQ**<br>
> MSQ 는 제곱합을 그 제곱합의 df 로 나눈 값이다. 아래 세 식은 $`\mathrm{MS}_T`$, $`\mathrm{MS}_E`$, $`\mathrm{MS}_R`$ 을 계산한다.
> ```math
> \mathrm{MS}_T := \frac{\mathrm{SST}}{n - 1} \hspace{19em} (4)
> ```
> ```math
> \mathrm{MS}_E := \frac{\mathrm{SSE}}{n - p - 1} \hspace{19em} (5)
> ```
> ```math
> \mathrm{MS}_R := \frac{\mathrm{SSR}}{p} \hspace{19em} (6)
> ```

> **Definition: R Square in Excel**<br>
> Excel 의 R Square 는 SSR 이 SST 에서 차지하는 비율이다.
> ```math
> R^2_{\mathrm{xl}} := \frac{\mathrm{SSR}}{\mathrm{SST}} \hspace{19em} (7)
> ```

> **Definition: r2_score in scikit-learn**<br>
> `r2_score` 는 SSE 를 SST 로 나눈 값을 1 에서 뺀 값이다.
> ```math
> R^2_{\mathrm{sk}} := 1 - \frac{\mathrm{SSE}}{\mathrm{SST}} \hspace{19em} (8)
> ```

> **Definition: Adjusted R Square**<br>
> Adjusted R Square 는 오차의 MSQ 를 전체의 MSQ 로 나눈 값을 1 에서 뺀 값이다.
> ```math
> R^2_{\mathrm{adj}} := 1 - \frac{\mathrm{MS}_E}{\mathrm{MS}_T} \hspace{19em} (9)
> ```

각 식의 출처는 아래이다.

- **식 (3), 식 (7)**: Microsoft 의 `LINEST` 문서는 ssreg = sstotal - ssresid, r² = ssreg/sstotal 로 적는다 [[1](#ref-1)]. Excel 의 회귀분석 도구는 `LINEST` 를 쓴다 [[2](#ref-2)].
- **식 (8)**: scikit-learn 의 문서와 1.10.0 판의 source code 에서 확인했다 [[3](#ref-3)]. `LinearRegression` 의 `score` 도 `r2_score` 를 부른다.
- **식 (9)**: Microsoft 문서에는 식이 없다. Excel 출력 예의 0.6050 이 이 식으로 구한 값과 같다 [[4](#ref-4)].

## 5. Practical Interpretation

식 (7) 과 식 (8) 은 제곱합의 비이고, 식 (9) 는 MSQ 의 비이다.

### 5.1 SS Form

식 (3) 을 식 (7) 에 넣으면 R Square 는 `r2_score` 의 식이 된다.

<a id="eq-10"></a>

```math
R^2_{\mathrm{xl}} = \frac{\mathrm{SST} - \mathrm{SSE}}{\mathrm{SST}} = 1 - \frac{\mathrm{SSE}}{\mathrm{SST}} = R^2_{\mathrm{sk}} \hspace{14em} (10)
```

이 등식에는 두 조건이 있다.

- 회귀에 절편이 있다. Excel 은 절편을 뺀 회귀에서 SST 대신 다른 제곱합을 쓴다.
- 두 도구가 같은 실제 값과 예측값을 쓴다.

예측값이 평균에서 벗어난 제곱합을 SSR 의 정의로 쓰는 자료도 있다 [[4](#ref-4)]. 절편이 있는 OLS 에서는 두 정의의 값이 같다. 증명은 [B.1](#b1-split-of-sst) 에 있다.

```math
\mathrm{SSR} = \sum_{i=1}^{n} (\hat{y}_i - \bar{y})^2 \hspace{19em} (11)
```

### 5.2 MSQ Form

식 (8) 의 SSE 와 SST 를 각각의 MSQ 로 바꾸면 Adjusted R Square 이다. 두 값의 관계는 아래 두 식이다. 유도는 [B.3](#b3-adjusted-r-square-from-r-square) 에 있다.

<a id="eq-12"></a>

```math
R^2_{\mathrm{adj}} = 1 - (1 - R^2_{\mathrm{sk}}) \frac{n - 1}{n - p - 1} \hspace{19em} (12)
```

<a id="eq-13"></a>

```math
R^2_{\mathrm{sk}} - R^2_{\mathrm{adj}} = (1 - R^2_{\mathrm{sk}}) \frac{p}{n - p - 1} \hspace{19em} (13)
```

- 식 (13) 의 오른쪽 변은 0 이상이다. 두 값은 SSE 가 0 일 때만 같다.
- Feature 를 더하면 SSE 는 늘지 않는다. 그래서 $`R^2_{\mathrm{sk}}`$ 는 쓸모없는 feature 를 더해도 내려가지 않는다.
- $`\mathrm{MS}_T`$ 는 feature 수와 무관하다. $`R^2_{\mathrm{adj}}`$ 는 feature 를 더해 $`\mathrm{MS}_E`$ 가 줄 때만 오른다.

$`\mathrm{MS}_R / \mathrm{MS}_T`$ 는 R² 가 아니다. 식 (3) 에서 $`\mathrm{SST} = \mathrm{SSR} + \mathrm{SSE}`$ 이지만, 서로 다른 df 로 나눈 MSQ 에는 이런 등식이 없다.

### 5.3 Two Denominators of the Error

ANOVA 의 $`\mathrm{MS}_E`$ 와 scikit-learn 의 `mean_squared_error` 는 분모가 다르다. `mean_squared_error` 의 식은 아래이다.

```math
\mathrm{MSE}_n := \frac{\mathrm{SSE}}{n} \hspace{19em} (14)
```

SSE 와 SST 를 모두 $`n`$ 으로 나누면 $`n`$ 이 약분되어 R² 는 그대로이다.

```math
1 - \frac{\mathrm{SSE} / n}{\mathrm{SST} / n} = 1 - \frac{\mathrm{SSE}}{\mathrm{SST}} \hspace{19em} (15)
```

분자와 분모를 서로 다른 df 로 나눌 때 R² 가 바뀐다.

### 5.4 Why Excel Reports MSQ

Excel 의 회귀분석 출력에는 `df`, `SS`, `MS`, `F`, `Significance F` 를 열로 둔 ANOVA 표가 있다 [[4](#ref-4)]. Microsoft 의 두 문서 [[1](#ref-1)], [[2](#ref-2)] 에는 이 형식을 고른 이유가 없다. 아래 세 가지는 MSQ 가 회귀분석에서 맡는 통계적 역할이다.

1. **오차분산의 추정**: $`\mathrm{MS}_E`$ 의 기댓값은 $`\sigma^2`$ 이다. $`\mathrm{MSE}_n`$ 의 기댓값은 $`\sigma^2 (n-p-1)/n`$ 으로 $`\sigma^2`$ 보다 작다. 유도는 [B.2](#b2-expected-value-of-the-error-msq) 에 있다. Excel 의 Standard Error 는 $`\sqrt{\mathrm{MS}_E}`$ 이고, 계수의 표준오차, t 값, 신뢰구간도 $`\mathrm{MS}_E`$ 로 구한다.
2. **F 검정**: 모든 기울기가 0 이라는 가설을 식 (16) 의 비로 검정한다. 가설이 참이면 분자와 분모의 기댓값이 모두 $`\sigma^2`$ 이고, F 는 df 가 $`p`$ 와 $`n-p-1`$ 인 F 분포를 따른다.
3. **Adjusted R Square**: 식 (9) 는 $`\mathrm{MS}_E`$ 와 $`\mathrm{MS}_T`$ 의 비이다.

```math
F := \frac{\mathrm{MS}_R}{\mathrm{MS}_E} \hspace{19em} (16)
```

`r2_score` 는 실제 값과 예측값만 받는다. 이 두 값에는 $`p`$ 가 없어 `r2_score` 로는 $`\mathrm{MS}_E`$ 를 구할 수 없다.

## 6. Worked Example

증착 시간 $`x`$ (min) 로 막 두께 $`y`$ (nm) 를 예측하는 작은 예이다. Wafer 다섯 장의 값은 계산을 따라가기 쉽게 만든 것이다.

Table 2. Example data and OLS fit

| Wafer | $`x_i`$ (min) | $`y_i`$ (nm) | $`\hat{y}_i`$ (nm) | $`y_i - \hat{y}_i`$ (nm) |
| :---: | :-----------: | :----------: | :----------------: | :----------------------: |
| 1     | 1             | 2            | 2.8                | -0.8                     |
| 2     | 2             | 4            | 3.4                | 0.6                      |
| 3     | 3             | 5            | 4.0                | 1.0                      |
| 4     | 4             | 4            | 4.6                | -0.6                     |
| 5     | 5             | 5            | 5.2                | -0.2                     |

OLS 로 구한 식은 $`\hat{y} = 2.2 + 0.6x`$ 이고 $`\bar{y} = 4`$ 이다.

### 6.1 Excel Regression Table

Goal 3 의 MSQ 를 ANOVA 표로 확인한다.

Table 3. ANOVA table of the example

| Source     | df    | SS    | MS    | F     |
| :--------: | :---: | :---: | :---: | :---: |
| Regression | 1     | 3.6   | 3.6   | 4.5   |
| Residual   | 3     | 2.4   | 0.8   | -     |
| Total      | 4     | 6.0   | 1.5   | -     |

Excel 은 Total 행의 MS 를 비워 둔다 [[4](#ref-4)]. 표의 1.5 는 식 (4) 로 구한 값이다.

- SS 열에서는 $`3.6 + 2.4 = 6.0`$ 이다.
- MS 열에서는 $`3.6 + 0.8 = 4.4`$ 로, Total 의 1.5 와 다르다.
- Standard Error 는 $`\sqrt{0.8} = 0.8944`$ nm 이다.
- $`F = 3.6 / 0.8 = 4.5`$ 이다.

### 6.2 Three R2 Values

Goal 1 의 세 값을 Table 3 의 값으로 계산한다.

```math
R^2_{\mathrm{xl}} = \frac{3.6}{6.0} = 0.6 \hspace{19em} (17)
```

```math
R^2_{\mathrm{sk}} = 1 - \frac{2.4}{6.0} = 0.6 \hspace{19em} (18)
```

```math
R^2_{\mathrm{adj}} = 1 - \frac{0.8}{1.5} = 0.4667 \hspace{19em} (19)
```

- 식 (17) 과 식 (18) 의 값은 식 (10) 대로 같다.
- $`R^2_{\mathrm{sk}}`$ 와 $`R^2_{\mathrm{adj}}`$ 의 차이는 0.1333 이고, 식 (13) 의 $`0.4 \times 1/3`$ 과 같다.
- $`\mathrm{MS}_R / \mathrm{MS}_T = 3.6 / 1.5 = 2.4`$ 는 1 을 넘어 R² 로 쓸 수 없다.

### 6.3 Effect of n and p

$`R^2_{\mathrm{sk}} = 0.6`$ 을 고정하고 식 (12) 를 계산하면 아래 Table 4 이다.

Table 4. Adjusted R Square at r2_score = 0.6

| $`n`$ | $`p`$ | $`R^2_{\mathrm{adj}}`$ |
| :---: | :---: | :--------------------: |
| 5     | 1     | 0.4667                 |
| 5     | 2     | 0.2000                 |
| 5     | 3     | -0.6000                |
| 20    | 3     | 0.5250                 |
| 100   | 3     | 0.5875                 |
| 1000  | 3     | 0.5988                 |

$`n = 5`$, $`p = 3`$ 이면 $`R^2_{\mathrm{adj}}`$ 는 음수이다. $`n = 1000`$ 이면 $`R^2_{\mathrm{sk}}`$ 와의 차이는 0.0012 이다.

## 7. Application

세 값이 같을 때와 다를 때는 아래 Table 5 로 나뉜다.

Table 5. When the values agree

| #     | Case                                                       | R Square vs `r2_score`                             | Adjusted R Square vs `r2_score`                     |
| :---: | :--------------------------------------------------------: | :------------------------------------------------: | :-------------------------------------------------: |
| 1     | $`\beta_0 \in \mathbb{R}`$, $`\mathrm{SSE} \gt 0`$         | $`R^2_{\mathrm{xl}} = R^2_{\mathrm{sk}}`$          | $`R^2_{\mathrm{adj}} \lt R^2_{\mathrm{sk}}`$        |
| 2     | $`\beta_0 \in \mathbb{R}`$, $`\mathrm{SSE} = 0`$           | $`R^2_{\mathrm{xl}} = R^2_{\mathrm{sk}} = 1`$      | $`R^2_{\mathrm{adj}} = R^2_{\mathrm{sk}} = 1`$      |
| 3     | $`\beta_0 = 0`$, $`\mathrm{SSE} \gt 0`$, $`\bar{y} \ne 0`$ | $`R^2_{\mathrm{xl},0} \gt R^2_{\mathrm{sk}}`$      | -                                                   |
| 4     | $`\beta_0 = 0`$, $`\mathrm{SSE} \gt 0`$, $`\bar{y} = 0`$   | $`R^2_{\mathrm{xl},0} = R^2_{\mathrm{sk}}`$        | -                                                   |
| 5     | $`\beta_0 = 0`$, $`\mathrm{SSE} = 0`$                      | $`R^2_{\mathrm{xl},0} = R^2_{\mathrm{sk}} = 1`$    | -                                                   |
| 6     | 새 data                                                    | $`R^2_{\mathrm{xl}} \lesseqgtr R^2_{\mathrm{sk}}`$ | $`R^2_{\mathrm{adj}} \lesseqgtr R^2_{\mathrm{sk}}`$ |

- **1 에서 5**: 적합에 쓴 data 의 값이다. $`\beta_0 \in \mathbb{R}`$ 은 절편을 추정한 회귀, $`\beta_0 = 0`$ 은 절편을 뺀 회귀이다.
- **1, 2**: 식 (10) 과 식 (13) 의 결과이다.
- **3, 4, 5**: 절편을 뺀 회귀의 R Square 를 $`R^2_{\mathrm{xl},0}`$ 으로 적는다. 근거는 [7.1](#71-regression-without-intercept) 에 있다.
- **6**: `r2_score` 만 새 data 로 구한 값이다. $`\lesseqgtr`$ 는 대소가 정해지지 않는다는 뜻이다. 설명은 [7.2](#72-new-data) 에 있다.

### 7.1 Regression without Intercept

절편을 빼면 Excel 은 $`\bar{y}`$ 를 빼지 않은 제곱합을 전체 제곱합으로 쓴다 [[1](#ref-1)]. `r2_score` 는 이때도 식 (1) 의 SST 를 쓴다.

```math
R^2_{\mathrm{xl},0} := 1 - \frac{\mathrm{SSE}}{\sum_{i=1}^{n} y_i^2} \hspace{19em} (20)
```

같은 예측값에서 두 값의 관계는 아래 식이다. 유도는 [B.4](#b4-r-square-without-intercept) 에 있다.

<a id="eq-21"></a>

```math
1 - R^2_{\mathrm{xl},0} = (1 - R^2_{\mathrm{sk}}) \frac{\mathrm{SST}}{\mathrm{SST} + n \bar{y}^2} \hspace{16em} (21)\ \text{🌳}
```

식 (21) 의 분수는 1 이하이다. 그래서 $`R^2_{\mathrm{xl},0}`$ 은 $`R^2_{\mathrm{sk}}`$ 보다 크거나 같다. 두 값은 $`\bar{y} = 0`$ 이거나 SSE 가 0 일 때만 같다.

Table 2 의 data 에서 절편 없는 OLS 는 $`\hat{y} = 1.2x`$, $`\mathrm{SSE} = 6.8`$, $`\sum_i y_i^2 = 86`$ 이다.

```math
R^2_{\mathrm{xl},0} = 1 - \frac{6.8}{86} = 0.9209 \hspace{19em} (22)
```

```math
R^2_{\mathrm{sk}} = 1 - \frac{6.8}{6.0} = -0.1333 \hspace{19em} (23)
```

- 0.9209 는 모든 예측값을 0 으로 둔 기준과 견준 값이다.
- -0.1333 은 모든 예측값을 $`\bar{y}`$ 로 둔 기준과 견준 값이다.
- 절편을 빼면 R Square 는 0.6 에서 0.9209 로 오르지만, SSE 는 2.4 에서 6.8 로 늘어난다.

Kvålseth 는 이처럼 서로 다른 R² 의 정의를 견주었다 [[5](#ref-5)].

### 7.2 New Data

Excel 의 R Square 와 Adjusted R Square 는 적합에 쓴 data 로만 계산된다. `r2_score` 는 새 data 의 실제 값과 예측값도 받는다.

Excel 의 `RSQ` 는 새 data 에서 `r2_score` 를 대신하지 못한다. `RSQ` 는 두 열의 Pearson 상관계수를 제곱한 값이다 [[6](#ref-6)]. 상관계수는 예측값에 상수를 더하거나 양수를 곱해도 바뀌지 않는다.

새 wafer 세 장의 두께가 예측값보다 모두 1 nm 작은 예는 아래 Table 6 이다.

Table 6. New wafers with a constant offset

| Wafer | Actual (nm) | Predicted (nm) | Error (nm) |
| :---: | :---------: | :------------: | :--------: |
| 6     | 1.8         | 2.8            | -1.0       |
| 7     | 2.4         | 3.4            | -1.0       |
| 8     | 3.0         | 4.0            | -1.0       |

- `RSQ` 는 1 이다. 1 nm 의 offset 이 드러나지 않는다.
- `r2_score` 는 $`1 - 3 / 0.72 = -3.1667`$ 이다. 새 data 의 평균으로 예측했을 때보다 SSE 가 크다.

### 7.3 Choice of R2

목적별로 쓸 값은 아래 Table 7 이다.

Table 7. Which value to use

| Purpose                       | Value  | Excel             | scikit-learn                  |
| :---------------------------: | :----: | :---------------: | :---------------------------: |
| 적합한 data 의 설명 비율      | 식 (8) | R Square          | `r2_score`                    |
| Feature 수가 다른 OLS 의 비교 | 식 (9) | Adjusted R Square | `r2_score` 를 식 (12) 에 대입 |
| 새 data 의 예측 채점          | 식 (8) | `1-SUMXMY2/DEVSQ` | `r2_score`                    |

새 data 의 채점에 Adjusted R Square 를 쓰지 않는다. 식 (5) 의 $`n - p - 1`$ 은 같은 data 로 계수 $`p + 1`$ 개를 추정했을 때의 df 이다.

## 8. Historical Background

R² 와 MSQ 는 서로 다른 질문에서 나와 회귀의 ANOVA 표에서 만났다.

Table 8. Timeline

| Year  | Event                                                                         | Source                           |
| :---: | :---------------------------------------------------------------------------: | :------------------------------: |
| 1921  | Wright 의 논문. 결정계수가 처음 발표된 문헌으로 꼽힌다                        | [[7](#ref-7)]                    |
| 1921  | Fisher 가 ANOVA 를 처음 자료 분석에 쓴다                                      | [[8](#ref-8)]                    |
| 1923  | Fisher 와 Mackenzie 가 감자 품종과 비료의 수확량 차이를 ANOVA 로 분석한다     | [[9](#ref-9)]                    |
| 1925  | Fisher 의 책이 MSQ 의 계산과 회귀의 ANOVA 표를 싣는다                         | [[10](#ref-10)], [[11](#ref-11)] |
| 1930  | Ezekiel 의 책. 가장 널리 쓰이는 Adjusted R Square 의 제안으로 꼽힌다          | [[7](#ref-7)]                    |
| 1934  | Wright 가 제곱한 path coefficient 를 coefficient of determination 이라 부른다 | [[12](#ref-12)]                  |
| 1985  | Kvålseth 가 R² 의 여러 정의를 견준다                                          | [[5](#ref-5)]                    |

- **R²**: Wright 는 제곱한 path coefficient 를 결과 변수의 분산 가운데 그 원인이 맡은 비율로 설명했다 [[12](#ref-12)].
- **SST 와 SSE**: Fisher 는 1925 년 책에서 target 의 제곱합을 회귀에서 벗어난 제곱합과 회귀의 제곱합으로 나누고, df 를 각각 $`n - 1`$, $`n - p - 1`$, $`p`$ 로 적었다 [[11](#ref-11)]. 식 (3) 의 세 양과 같은 분해이다.
- **MSQ**: Fisher 는 제곱합을 df 로 나누어 두 분산을 견주었다 [[10](#ref-10)]. 회귀와 target 이 무관하면 제곱합은 df 에 거의 비례해 나뉜다 [[11](#ref-11)]. 그래서 df 로 나눈 값끼리 견준다.
- **R² 와 MSQ 의 만남**: Fisher 는 중상관계수의 유의성 검정이 회귀의 MSQ 가 오차의 MSQ 보다 큰지를 보는 검정과 똑같다고 적었다 [[11](#ref-11)]. 당시에는 두 MSQ 의 비에 자연로그를 취해 반으로 나눈 z 를 썼다 [[10](#ref-10)]. 지금의 F 분포는 Fisher 와 Snedecor 의 이름을 함께 쓴다 [[13](#ref-13)].
- **Adjusted R Square**: 분모가 $`n`$ 인 두 분산 추정값을 비편향 추정값으로 바꾼 것이다 [[14](#ref-14)].

Excel 의 ANOVA 표는 Fisher 가 1925 년 책에 실은 회귀의 ANOVA 와 같은 제곱합과 df 를 쓴다. Excel 이 그 책을 따랐다는 기록은 확인하지 못했다.

## References

<a id="ref-1"></a>[1] Microsoft. [LINEST function](https://support.microsoft.com/en-us/excel/functions/linest-function). *Microsoft Support*.<br>
<a id="ref-2"></a>[2] Microsoft. [Use the Analysis ToolPak to perform complex data analysis](https://support.microsoft.com/en-us/excel/use-the-analysis-toolpak-to-perform-complex-data-analysis). *Microsoft Support*.<br>
<a id="ref-3"></a>[3] scikit-learn developers. [r2_score](https://scikit-learn.org/stable/modules/generated/sklearn.metrics.r2_score.html). *scikit-learn documentation*.<br>
<a id="ref-4"></a>[4] Cameron, A. C. (2009). [EXCEL 2007: Multiple Regression](https://cameron.econ.ucdavis.edu/excel/ex61multipleregression.html). University of California, Davis.<br>
<a id="ref-5"></a>[5] Kvålseth, T. O. (1985). [Cautionary Note about R²](https://doi.org/10.1080/00031305.1985.10479448). *The American Statistician*, 39(4), 279–285.<br>
<a id="ref-6"></a>[6] Microsoft. [RSQ function](https://support.microsoft.com/en-us/excel/functions/rsq-function). *Microsoft Support*.<br>
<a id="ref-7"></a>[7] Wikipedia. [Coefficient of determination](https://en.wikipedia.org/wiki/Coefficient_of_determination).<br>
<a id="ref-8"></a>[8] Wikipedia. [Analysis of variance](https://en.wikipedia.org/wiki/Analysis_of_variance).<br>
<a id="ref-9"></a>[9] Fisher, R. A., & Mackenzie, W. A. (1923). [Studies in crop variation. II. The manurial response of different potato varieties](https://doi.org/10.1017/S0021859600003592). *The Journal of Agricultural Science*, 13, 311–320.<br>
<a id="ref-10"></a>[10] Fisher, R. A. (1925). [Statistical Methods for Research Workers, Chapter VII](https://psychclassics.yorku.ca/Fisher/Methods/chap7.htm). *Classics in the History of Psychology*, York University.<br>
<a id="ref-11"></a>[11] Fisher, R. A. (1925). [Statistical Methods for Research Workers, Chapter VIII](https://psychclassics.yorku.ca/Fisher/Methods/chap8.htm). *Classics in the History of Psychology*, York University.<br>
<a id="ref-12"></a>[12] Wright, S. (1934). [The Method of Path Coefficients](https://doi.org/10.1214/aoms/1177732676). *The Annals of Mathematical Statistics*, 5(3), 161–215.<br>
<a id="ref-13"></a>[13] Wikipedia. [F-distribution](https://en.wikipedia.org/wiki/F-distribution).<br>
<a id="ref-14"></a>[14] Karch, J. (2020). [Improving on Adjusted R-Squared](https://doi.org/10.1525/collabra.343). *Collabra: Psychology*, 6(1), 45.

---

## Appendix A. Terminology

### A.1 Glossary

- **df**: 제곱합을 이루는 항 가운데 서로 독립으로 정해지는 값의 개수. 절편이 있는 회귀에서 SST 는 $`n - 1`$, SSE 는 $`n - p - 1`$, SSR 은 $`p`$.
- **F 분포**: 서로 독립인 두 카이제곱 변수를 각각의 df 로 나눈 뒤 그 둘을 나눈 값의 분포.
- **path coefficient**: 표준화한 변수로 적은 회귀식에서 한 원인 변수의 계수.
- **Pearson 상관계수**: 두 변수의 공분산을 두 표준편차의 곱으로 나눈 값.
- **비편향 추정**: 추정값의 기댓값이 추정하려는 모수와 같은 추정.
- **중상관계수**: 절편이 있는 OLS 에서 실제 값과 예측값의 Pearson 상관계수. 제곱하면 식 (8) 의 값이다.

### A.2 Abbreviations

- **ANOVA**: Analysis of Variance
- **df**: degrees of freedom
- **MS**: Mean Square
- **MSE**: Mean Squared Error
- **MSQ**: Mean Square
- **OLS**: Ordinary Least Squares
- **SS**: Sum of Squares
- **SSE**: Sum of Squared Errors
- **SSR**: Regression Sum of Squares
- **SST**: Total Sum of Squares

### A.3 Symbol Pronunciation

- $`\hat{y}`$: 영어로 "y hat", 한국어로 "와이 햇" 이라 읽는다.
- $`\bar{y}`$: 영어로 "y bar", 한국어로 "와이 바" 라 읽는다.
- $`\beta_0`$: 영어로 "beta zero", 한국어로 "베타 제로" 라 읽는다.
- $`\lesseqgtr`$: 영어로 "less than, equal to, or greater than", 한국어로 "작거나 같거나 크다" 라 읽는다.
- $`\sum`$: 영어로 "sum", 한국어로 "합" 이라 읽는다.
- $`\mathbf{H}^\top`$: 영어로 "H transpose", 한국어로 "에이치 트랜스포즈" 라 읽는다.
- $`\sqrt{\mathrm{MS}_E}`$: 영어로 "square root of MS E", 한국어로 "루트 엠에스 이" 라 읽는다.
- $`:=`$: 영어로 "is defined as", 한국어로 "정의한다" 라 읽는다.

## Appendix B. Derivation

### B.1 Split of SST

실제 값의 편차를 $`y_i - \bar{y} = (y_i - \hat{y}_i) + (\hat{y}_i - \bar{y})`$ 로 나누어 제곱하고 더한다.

```math
\mathrm{SST} = \mathrm{SSE} + \sum_{i=1}^{n} (\hat{y}_i - \bar{y})^2 + 2 \sum_{i=1}^{n} (y_i - \hat{y}_i)(\hat{y}_i - \bar{y}) \hspace{8em} (24)
```

- 식 (24): 제곱의 전개와 식 (1), 식 (2) 의 정의이다.

```math
\sum_{i=1}^{n} (y_i - \hat{y}_i)\hat{y}_i = 0 \hspace{19em} (25)
```

- 식 (25): OLS 의 잔차는 모든 feature 열, 절편 열과 직교한다. 예측값은 그 열들의 선형결합이다.

```math
\sum_{i=1}^{n} (y_i - \hat{y}_i) = 0 \hspace{19em} (26)
```

- 식 (26): 절편 열은 모든 원소가 1 이다. 잔차가 이 열과 직교하면 잔차의 합은 0 이다.

식 (25) 에서, $`\bar{y}`$ 를 곱한 식 (26) 을 빼면 식 (24) 의 마지막 항은 0 이다. 남은 식에 식 (3) 을 쓰면 식 (11) 이 성립한다.

```math
\mathrm{SSR} = \sum_{i=1}^{n} (\hat{y}_i - \bar{y})^2 \hspace{19em} (11)
```

### B.2 Expected Value of the Error MSQ

$`\mathbf{X} \in \mathbb{R}^{n \times (p+1)}`$ 는 절편 열을 포함한 design matrix, $`\mathbf{H} = \mathbf{X}(\mathbf{X}^\top \mathbf{X})^{-1}\mathbf{X}^\top \in \mathbb{R}^{n \times n}`$ 는 hat matrix, $`\mathbf{u} \in \mathbb{R}^n`$ 은 분산이 $`\sigma^2`$ 인 오차 vector 이다. 잔차 vector 는 $`(\mathbf{I} - \mathbf{H})\mathbf{u}`$ 이다.

```math
\mathrm{SSE} = \mathbf{u}^\top (\mathbf{I} - \mathbf{H}) \mathbf{u} \hspace{19em} (27)
```

- 식 (27): $`\mathbf{I} - \mathbf{H}`$ 는 대칭이고 제곱해도 자기 자신이다.

```math
\mathrm{E}[\mathrm{SSE}] = \sigma^2 \, \mathrm{tr}(\mathbf{I} - \mathbf{H}) \hspace{19em} (28)
```

- 식 (28): 오차의 평균은 0 이고 공분산행렬은 $`\sigma^2 \mathbf{I}`$ 이다.

```math
\mathrm{E}[\mathrm{SSE}] = \sigma^2 (n - p - 1) \hspace{19em} (29)
```

- 식 (29): $`\mathrm{tr}(\mathbf{H}) = \mathrm{tr}((\mathbf{X}^\top \mathbf{X})^{-1}\mathbf{X}^\top \mathbf{X}) = p + 1`$ 이다.

```math
\mathrm{E}[\mathrm{MS}_E] = \sigma^2 \hspace{19em} (30)
```

- 식 (30): 식 (29) 를 $`n - p - 1`$ 로 나눈 것이다.

따라서 $`\mathrm{MS}_E`$ 는 $`\sigma^2`$ 의 비편향 추정값이다. 식 (29) 를 $`n`$ 으로 나누면 $`\mathrm{MSE}_n`$ 의 기댓값은 $`\sigma^2 (n-p-1)/n`$ 이다.

### B.3 Adjusted R Square from R Square

```math
R^2_{\mathrm{adj}} = 1 - \frac{\mathrm{SSE} / (n - p - 1)}{\mathrm{SST} / (n - 1)} \hspace{19em} (31)
```

- 식 (31): 식 (9) 에 식 (4) 와 식 (5) 를 넣은 것이다.

식 (8) 에서 $`\mathrm{SSE}/\mathrm{SST} = 1 - R^2_{\mathrm{sk}}`$ 이다. 따라서 식 (12) 가 성립한다.

```math
R^2_{\mathrm{adj}} = 1 - (1 - R^2_{\mathrm{sk}}) \frac{n - 1}{n - p - 1} \hspace{19em} (12)
```

```math
R^2_{\mathrm{sk}} - R^2_{\mathrm{adj}} = (1 - R^2_{\mathrm{sk}}) \left( \frac{n - 1}{n - p - 1} - 1 \right) \hspace{12em} (32)
```

- 식 (32): $`R^2_{\mathrm{sk}}`$ 에서 식 (12) 를 빼고 $`1 - R^2_{\mathrm{sk}}`$ 로 묶은 것이다.

괄호 안은 $`p / (n - p - 1)`$ 이다. 따라서 식 (13) 이 성립한다.

```math
R^2_{\mathrm{sk}} - R^2_{\mathrm{adj}} = (1 - R^2_{\mathrm{sk}}) \frac{p}{n - p - 1} \hspace{19em} (13)
```

### B.4 R Square without Intercept

```math
\sum_{i=1}^{n} y_i^2 = \mathrm{SST} + n \bar{y}^2 \hspace{19em} (33)
```

- 식 (33): 식 (1) 의 제곱을 전개하고 $`\sum_i y_i = n \bar{y}`$ 를 쓴 것이다.

```math
1 - R^2_{\mathrm{xl},0} = \frac{\mathrm{SSE}}{\mathrm{SST}} \cdot \frac{\mathrm{SST}}{\mathrm{SST} + n \bar{y}^2} \hspace{16em} (34)
```

- 식 (34): 식 (20) 에 식 (33) 을 넣고 분자와 분모에 SST 를 곱한 것이다.

식 (8) 에서 $`\mathrm{SSE}/\mathrm{SST} = 1 - R^2_{\mathrm{sk}}`$ 이다. 따라서 식 (21) 이 성립한다.

```math
1 - R^2_{\mathrm{xl},0} = (1 - R^2_{\mathrm{sk}}) \frac{\mathrm{SST}}{\mathrm{SST} + n \bar{y}^2} \hspace{16em} (21)\ \text{🌳}
```

## Appendix C. Computation in Excel and Python

Table 2 의 $`x`$ 를 `A1:A5`, $`y`$ 를 `B1:B5` 에 두고 Table 6 의 실제 값을 `C1:C3`, 예측값을 `D1:D3` 에 둔다.

Table 9. Excel formulas

| Value                   | Formula                                                    | Result  |
| :---------------------: | :--------------------------------------------------------: | :-----: |
| R Square                | `=INDEX(LINEST(B1:B5,A1:A5,TRUE,TRUE),3,1)`                | 0.6     |
| Standard Error          | `=INDEX(LINEST(B1:B5,A1:A5,TRUE,TRUE),3,2)`                | 0.8944  |
| F                       | `=INDEX(LINEST(B1:B5,A1:A5,TRUE,TRUE),4,1)`                | 4.5     |
| Adjusted R Square       | `=1-INDEX(LINEST(B1:B5,A1:A5,TRUE,TRUE),3,2)^2/VAR(B1:B5)` | 0.4667  |
| R Square, no intercept  | `=INDEX(LINEST(B1:B5,A1:A5,FALSE,TRUE),3,1)`               | 0.9209  |
| RSQ on new data         | `=RSQ(C1:C3,D1:D3)`                                        | 1       |
| 1 - SSE/SST on new data | `=1-SUMXMY2(C1:C3,D1:D3)/DEVSQ(C1:C3)`                     | -3.1667 |

아래 code 는 같은 값을 Python 으로 구한다.

```python
# Python
import numpy as np
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_squared_error, r2_score

X = np.array([1.0, 2.0, 3.0, 4.0, 5.0]).reshape(-1, 1)  # deposition time (min)
y = np.array([2.0, 4.0, 5.0, 4.0, 5.0])  # film thickness (nm)
n, p = X.shape

# 1. Fit with an intercept
y_hat = LinearRegression().fit(X=X, y=y).predict(X=X)
sst = np.sum((y - y.mean()) ** 2)
sse = np.sum((y - y_hat) ** 2)
ssr = sst - sse  # as documented for LINEST
ms_e = sse / (n - p - 1)
ms_t = sst / (n - 1)
print(f"R Square          {ssr / sst:.4f}")
print(f"r2_score          {r2_score(y_true=y, y_pred=y_hat):.4f}")
print(f"Adjusted R Square {1 - ms_e / ms_t:.4f}")
print(f"MS_E              {ms_e:.4f}")
print(f"MSE_n             {mean_squared_error(y_true=y, y_pred=y_hat):.4f}")
print(f"F                 {(ssr / p) / ms_e:.4f}")

# 2. Fit without an intercept
y_hat_0 = LinearRegression(fit_intercept=False).fit(X=X, y=y).predict(X=X)
sse_0 = np.sum((y - y_hat_0) ** 2)
print(f"R Square          {1 - sse_0 / np.sum(y ** 2):.4f}")
print(f"r2_score          {r2_score(y_true=y, y_pred=y_hat_0):.4f}")

# 3. New wafers with a constant offset of -1 nm
y_new = np.array([1.8, 2.4, 3.0])
y_new_hat = np.array([2.8, 3.4, 4.0])
print(f"RSQ               {np.corrcoef(y_new, y_new_hat)[0, 1] ** 2:.4f}")
print(f"r2_score          {r2_score(y_true=y_new, y_pred=y_new_hat):.4f}")
```

출력은 아래이다.

```text
R Square          0.6000
r2_score          0.6000
Adjusted R Square 0.4667
MS_E              0.8000
MSE_n             0.4800
F                 4.5000
R Square          0.9209
r2_score          -0.1333
RSQ               1.0000
r2_score          -3.1667
```
