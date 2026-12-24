# R2 in Excel and scikit-learn
Version 13 | Created: 2026-12-22 | Updated: 2026-12-24 04:31 UTC<br>
총 482 줄 | 읽기 약 30 분 | 이해 약 2 시간 (이공계 학부 4학년 기준)

- [1. Purpose](#1-purpose)
- [2. Summary](#2-summary)
- [3. Notations and Assumptions](#3-notations-and-assumptions)
    - [3.1 Notations](#31-notations)
    - [3.2 Assumptions](#32-assumptions)
- [4. Definitions](#4-definitions)
- [5. Practical Interpretation](#5-practical-interpretation)
    - [5.1 Excel R2 with the Feature](#51-excel-r2-with-the-feature)
    - [5.2 Excel R2 with the Prediction](#52-excel-r2-with-the-prediction)
    - [5.3 Properties of Excel R2](#53-properties-of-excel-r2)
- [6. Worked Example](#6-worked-example)
    - [6.1 Excel R2 and r2_score of the OLS Fit](#61-excel-r2-and-r2_score-of-the-ols-fit)
    - [6.2 Four Predictions with One Excel R2](#62-four-predictions-with-one-excel-r2)
- [7. Application](#7-application)
    - [7.1 Regression without Intercept](#71-regression-without-intercept)
    - [7.2 Choice of R2](#72-choice-of-r2)
- [8. Historical Background](#8-historical-background)
- [References](#references)
- [Appendix A. Terminology](#appendix-a-terminology)
    - [A.1 Glossary](#a1-glossary)
    - [A.2 Abbreviations](#a2-abbreviations)
    - [A.3 Symbol Pronunciation](#a3-symbol-pronunciation)
- [Appendix B. Derivation](#appendix-b-derivation)
    - [B.1 Excel R2 and the Residual of OLS](#b1-excel-r2-and-the-residual-of-ols)
    - [B.2 Difference between Excel R2 and r2_score](#b2-difference-between-excel-r2-and-r2_score)
- [Appendix C. Computation in Excel and Python](#appendix-c-computation-in-excel-and-python)

## 1. Purpose

**Problem Statement**:

- Excel의 R2와 sklearn의 `r2_score` 값이 모두 R2 라고 불리지만 값이 다르다.

**Goal**:

1. Excel R2와 scikit-learn의 `r2_score`의 수학 정의식을 비교한다.
2. Excel R² 와 `r2_score` 의 값이 같을 때와 다를 때를 구분한다.
3. 목적별로 두 값 가운데 쓸 값을 정한다.
4. 두 정의식이 나온 역사적 배경을 정리한다.

**Non-Goal**:

- R² 가 얼마 이상이어야 좋은 model 인지는 정하지 않는다.
- 비선형 회귀와 가중 회귀의 적합 방법은 다루지 않는다.
- Adjusted R Square 와 ANOVA 표는 다루지 않는다.

## 2. Summary

1. Excel R² 는 상관계수의 제곱이고, `r2_score` 는 SSE 를 SST 로 나눈 값을 1 에서 뺀 값이다 ([식 (4)](#eq-4), [식 (5)](#eq-5)).
    - 실제 값과 예측값으로 구한 Excel R² 는 `r2_score` 에 0 이상의 항 하나를 더한 값이다 ([식 (7)](#eq-7)).
2. 절편이 있는 OLS 를 적합한 data 에서는 두 값이 같고, 그 밖의 예측에서는 Excel R² 가 크거나 같다 ([꼭지 7](#7-application)).
3. 실제 값과 예측값의 정확도는 `r2_score` 로, 선형 관계는 Excel R² 로 잰다 ([7.2](#72-choice-of-r2)).
4. Excel R² 의 식은 19 세기의 상관계수에서 나왔고, `r2_score` 의 SST 와 SSE 는 Fisher 가 1925 년 책에서 나눈 제곱합과 같은 양이다 ([꼭지 8](#8-historical-background)).

## 3. Notations and Assumptions

### 3.1 Notations

Table 1. Symbols

| Symbol                     | Meaning                                                             | Shape   | Unit                | Assumption             |
| :------------------------: | :-----------------------------------------------------------------: | :-----: | :-----------------: | :--------------------: |
| $`n`$                      | 표본 수                                                             | integer | -                   | $`n \ge 2`$            |
| $`i`$                      | 표본 번호                                                           | integer | -                   | $`1 \le i \le n`$      |
| $`x`$, $`x_i`$             | feature 와 그 $`i`$ 번째 값. 예에서는 증착 시간                     | scalar  | min                 | -                      |
| $`y`$, $`y_i`$             | target 과 그 $`i`$ 번째 실제 값                                     | scalar  | nm                  | -                      |
| $`\hat{y}`$, $`\hat{y}_i`$ | model 이 구한 target 의 예측값과 그 $`i`$ 번째 값                   | scalar  | nm                  | -                      |
| $`z`$, $`z_i`$             | Excel R² 의 둘째 인자와 그 $`i`$ 번째 값. $`x`$ 나 $`\hat{y}`$ 이다 | scalar  | min 또는 nm         | -                      |
| $`\bar{y}`$, $`\bar{z}`$   | $`y_i`$ 의 평균과 $`z_i`$ 의 평균                                   | scalar  | 각 변수의 단위      | -                      |
| $`\mathrm{SST}`$           | 실제 값에서 평균을 뺀 편차를 제곱해 더한 값                         | scalar  | nm²                 | $`\mathrm{SST} \gt 0`$ |
| $`\mathrm{SSE}`$           | 실제 값과 예측값의 차이를 제곱해 더한 값                            | scalar  | nm²                 | $`\mathrm{SSE} \ge 0`$ |
| $`S_{zz}`$                 | $`z_i`$ 에서 평균을 뺀 편차를 제곱해 더한 값                        | scalar  | $`z`$ 단위의 제곱   | $`S_{zz} \gt 0`$       |
| $`S_{yz}`$                 | $`y_i`$ 의 편차와 $`z_i`$ 의 편차를 곱해 더한 값                    | scalar  | nm × $`z`$ 단위     | -                      |
| $`r_{yz}`$                 | $`y`$ 와 $`z`$ 의 Pearson 상관계수                                  | scalar  | -                   | -                      |
| $`a`$, $`b`$               | $`y`$ 를 $`z`$ 에 회귀한 OLS 의 절편과 기울기                       | scalar  | nm, nm / $`z`$ 단위 | -                      |

Hat 을 붙인 $`\hat{y}_i`$ 는 예측값이다. 기호를 읽는 법은 [A.3](#a3-symbol-pronunciation) 에 있다.

### 3.2 Assumptions

**Assumptions**:

- $`\mathrm{SST} \gt 0`$ 이다. 실제 값이 모두 같지는 않다.
- $`S_{zz} \gt 0`$ 이다. Excel R² 의 둘째 인자가 모두 같지는 않다.

**Design Decisions**:

- Excel R² 는 `RSQ` 함수의 값으로 둔다. 절편이 있는 OLS 를 적합한 data 에서는 `LINEST` 의 R² 도 같은 값이다.
- 별도로 적지 않으면 Excel R² 의 첫 인자는 실제 값 $`y`$ 이다. 둘째 인자만 바꾸어 두 쓰임을 견준다.
- 별도로 적지 않으면 회귀에 절편이 있다. `LINEST` 와 `LinearRegression` 의 기본 설정이다.

## 4. Definitions

> **Definition: SST and SSE**<br>
> 아래 두 식은 $`\mathrm{SST}`$, $`\mathrm{SSE}`$ 를 계산한다.
> ```math
> \mathrm{SST} := \sum_{i=1}^{n} (y_i - \bar{y})^2 \hspace{19em} (1)
> ```
> ```math
> \mathrm{SSE} := \sum_{i=1}^{n} (y_i - \hat{y}_i)^2 \hspace{19em} (2)
> ```

<a id="eq-4"></a>

> **Definition: R2 in Excel**<br>
> Excel R² 는 두 인자의 Pearson 상관계수를 제곱한 값이다. $`S_{yz}`$ 는 $`(y_i - \bar{y})(z_i - \bar{z})`$ 의 합, $`S_{zz}`$ 는 $`(z_i - \bar{z})^2`$ 의 합이다.
> ```math
> r_{yz} := \frac{S_{yz}}{\sqrt{\mathrm{SST} \, S_{zz}}} \hspace{19em} (3)
> ```
> ```math
> R^2_{\mathrm{xl}}(y, z) := r_{yz}^2 = \frac{S_{yz}^2}{\mathrm{SST} \, S_{zz}} \hspace{17em} (4)
> ```

<a id="eq-5"></a>

> **Definition: r2_score in scikit-learn**<br>
> `r2_score` 는 SSE 를 SST 로 나눈 값을 1 에서 뺀 값이다.
> ```math
> R^2_{\mathrm{sk}} := 1 - \frac{\mathrm{SSE}}{\mathrm{SST}} \hspace{19em} (5)
> ```

각 식의 출처는 아래이다.

- **식 (4)**: Microsoft 의 문서는 `RSQ(known_y's, known_x's)` 를 Pearson 상관계수의 제곱으로 정의한다 [[1](#ref-1)].
- **식 (5)**: scikit-learn 의 문서에 있다 [[2](#ref-2)]. `LinearRegression` 의 `score` 도 `r2_score` 를 부른다.

## 5. Practical Interpretation

두 정의식은 재는 양이 다르다.

- **Excel R², 식 (4)**: $`y_i`$ 의 편차와 $`z_i`$ 의 편차의 곱으로 계산한다. 두 변수의 선형 관계의 세기이다.
- **`r2_score`, 식 (5)**: $`y_i`$ 와 $`\hat{y}_i`$ 의 차이로 계산한다. 예측값이 실제 값에 가까운 정도이다.

Excel R² 의 둘째 인자에는 feature $`x`$ 나 예측값 $`\hat{y}`$ 를 넣는다. `r2_score` 는 예측값만 받는다.

### 5.1 Excel R2 with the Feature

Feature 가 하나이고 절편이 있는 OLS 를 적합한 data 에서는 Excel R² 가 `r2_score` 와 같다. 증명은 [B.1](#b1-excel-r2-and-the-residual-of-ols) 에 있다.

<a id="eq-6"></a>

```math
R^2_{\mathrm{xl}}(y, x) = R^2_{\mathrm{sk}} \hspace{19em} (6)
```

- Microsoft 의 문서는 `RSQ` 를 $`y`$ 의 분산 가운데 $`x`$ 의 분산으로 설명되는 비율로 해석한다 [[1](#ref-1)].
- Excel R² 는 model 을 적합하지 않고 $`x`$ 와 $`y`$ 만으로 구한다.
- 두 인자의 data 수가 다르면 `RSQ` 는 `#N/A` 를 돌려준다 [[1](#ref-1)]. 그래서 feature 여러 열을 둘째 인자에 한꺼번에 넣을 수 없다. 이때는 $`\hat{y}`$ 를 넣는다.

### 5.2 Excel R2 with the Prediction

어떤 model 의 예측값이든 Excel R² 와 `r2_score` 의 차이는 아래 식이다. $`a`$, $`b`$ 는 $`y`$ 를 $`\hat{y}`$ 에 회귀한 OLS 의 절편과 기울기이다. 유도는 [B.2](#b2-difference-between-excel-r2-and-r2_score) 에 있다.

<a id="eq-7"></a>

```math
R^2_{\mathrm{xl}}(y, \hat{y}) - R^2_{\mathrm{sk}} = \frac{1}{\mathrm{SST}} \sum_{i=1}^{n} (a + b \hat{y}_i - \hat{y}_i)^2 \hspace{12em} (7)
```

오른쪽 변은 제곱합이다. 따라서 아래 부등식이 성립한다.

<a id="eq-8"></a>

```math
R^2_{\mathrm{sk}} \le R^2_{\mathrm{xl}}(y, \hat{y}) \hspace{19em} (8)\ \text{🌳}
```

- 두 값은 $`a = 0`$, $`b = 1`$ 일 때만 같다.
- 절편이 있는 OLS 를 적합한 data 에서는 feature 수와 무관하게 $`a = 0`$, $`b = 1`$ 이다.
- $`R^2_{\mathrm{xl}}(y, \hat{y})`$ 는 예측값을 $`a + b\hat{y}_i`$ 로 보정한 뒤의 `r2_score` 이다. 이 보정으로 줄어드는 오차는 Excel R² 에 나타나지 않는다.

### 5.3 Properties of Excel R2

Excel R² 는 상관계수의 성질을 이어받는다. 식 (9) 의 $`c`$ 는 임의의 상수이고 $`d`$ 는 0 이 아닌 상수이다.

```math
R^2_{\mathrm{xl}}(y, c + d z) = R^2_{\mathrm{xl}}(y, z) \hspace{19em} (9)
```

```math
R^2_{\mathrm{xl}}(y, z) = R^2_{\mathrm{xl}}(z, y) \hspace{19em} (10)
```

Table 2. Properties of the two values

| Property                         | Excel R²      | `r2_score`                |
| :------------------------------: | :-----------: | :-----------------------: |
| Range                            | 0 이상 1 이하 | 1 이하. 음수도 나온다     |
| Constant added to the prediction | 같은 값       | 바뀔 수 있다              |
| Prediction multiplied by $`d`$   | 같은 값       | 바뀔 수 있다              |
| Two arguments swapped            | 같은 값       | 바뀔 수 있다              |

## 6. Worked Example

증착 시간 $`x`$ (min) 로 막 두께 $`y`$ (nm) 를 예측하는 작은 예이다. Wafer 다섯 장의 값은 계산을 따라가기 쉽게 만든 것이다.

Table 3. Example data and OLS fit

| Wafer | $`x_i`$ (min) | $`y_i`$ (nm) | $`\hat{y}_i`$ (nm) | $`y_i - \hat{y}_i`$ (nm) |
| :---: | :-----------: | :----------: | :----------------: | :----------------------: |
| 1     | 1             | 2            | 2.8                | -0.8                     |
| 2     | 2             | 4            | 3.4                | 0.6                      |
| 3     | 3             | 5            | 4.0                | 1.0                      |
| 4     | 4             | 4            | 4.6                | -0.6                     |
| 5     | 5             | 5            | 5.2                | -0.2                     |

OLS 로 구한 식은 $`\hat{y} = 2.2 + 0.6x`$ 이고 $`\bar{y} = 4`$ 이다.

### 6.1 Excel R2 and r2_score of the OLS Fit

Goal 1 의 두 값을 Table 3 으로 계산한다. $`\mathrm{SST} = 6`$, $`\mathrm{SSE} = 2.4`$ 이고, $`z = x`$ 로 두면 $`S_{yz} = 6`$, $`S_{zz} = 10`$ 이다.

```math
R^2_{\mathrm{xl}}(y, x) = \frac{6^2}{6 \times 10} = 0.6 \hspace{19em} (11)
```

```math
R^2_{\mathrm{sk}} = 1 - \frac{2.4}{6} = 0.6 \hspace{19em} (12)
```

두 값은 식 (6) 대로 같다. $`\hat{y}`$ 는 $`x`$ 에 0.6 을 곱하고 2.2 를 더한 값이다. 그래서 식 (9) 대로 $`R^2_{\mathrm{xl}}(y, \hat{y})`$ 도 0.6 이다.

### 6.2 Four Predictions with One Excel R2

Goal 2 의 두 값이 다른 경우를 같은 $`y`$ 로 계산한다.

Table 4. Excel R2 and r2_score of four predictions

| #     | Prediction (nm)        | $`\mathrm{SSE}`$ (nm²) | $`R^2_{\mathrm{xl}}(y, \hat{y})`$ | $`R^2_{\mathrm{sk}}`$ | Difference |
| :---: | :--------------------: | :--------------------: | :-------------------------------: | :-------------------: | :--------: |
| 1     | $`2.2 + 0.6x`$         | 2.4                    | 0.6                               | 0.6                   | 0          |
| 2     | $`3.2 + 0.6x`$         | 7.4                    | 0.6                               | -0.2333               | 0.8333     |
| 3     | $`1.2x`$               | 6.8                    | 0.6                               | -0.1333               | 0.7333     |
| 4     | $`5.8 - 0.6x`$         | 16.8                   | 0.6                               | -1.8                  | 2.4        |

- **1**: Table 3 의 OLS 이다.
- **2**: 1 의 예측값에 1 nm 를 더한 것이다. $`a = -1`$, $`b = 1`$ 이고, 차이는 식 (7) 대로 $`5 \times 1^2 / 6 = 0.8333`$ 이다.
- **3**: 절편을 뺀 OLS 이다.
- **4**: 증착 시간이 늘면 두께가 준다고 예측한다. 상관계수는 음수이지만 제곱하면 부호가 사라진다.

네 예측의 Excel R² 는 모두 0.6 이다. 네 예측의 차이는 `r2_score` 에만 나타난다.

## 7. Application

Excel R² 와 `r2_score` 가 같을 때와 다를 때는 아래 Table 5 로 나뉜다.

Table 5. When the values agree

| #     | Case                                             | Relation                                                                        |
| :---: | :----------------------------------------------: | :-----------------------------------------------------------------------------: |
| 1     | 절편이 있는 OLS, feature 하나, 적합한 data       | $`R^2_{\mathrm{xl}}(y, x) = R^2_{\mathrm{xl}}(y, \hat{y}) = R^2_{\mathrm{sk}}`$ |
| 2     | 절편이 있는 OLS, feature 여럿, 적합한 data       | $`R^2_{\mathrm{xl}}(y, \hat{y}) = R^2_{\mathrm{sk}}`$                           |
| 3     | 절편을 뺀 OLS                                    | $`R^2_{\mathrm{xl}}(y, \hat{y}) \ge R^2_{\mathrm{sk}}`$                         |
| 4     | 새 data 의 예측, OLS 가 아닌 model 의 예측       | $`R^2_{\mathrm{xl}}(y, \hat{y}) \ge R^2_{\mathrm{sk}}`$                         |

3 과 4 에서 등호가 성립하는 조건은 [5.2](#52-excel-r2-with-the-prediction) 의 $`a = 0`$, $`b = 1`$ 이다.

### 7.1 Regression without Intercept

`RSQ` 에는 절편을 빼는 인자가 없다. 절편을 뺀 회귀의 R² 는 `LINEST` 로 구하고, 이 값을 $`R^2_{\mathrm{xl},0}`$ 으로 적는다. `LINEST` 는 이때 SST 대신 $`\bar{y}`$ 를 빼지 않은 제곱합을 쓴다 [[3](#ref-3)].

```math
R^2_{\mathrm{xl},0} := 1 - \frac{\mathrm{SSE}}{\sum_{i=1}^{n} y_i^2} \hspace{19em} (13)
```

Table 4 의 셋째 예측 $`\hat{y} = 1.2x`$ 에서 $`\sum_i y_i^2 = 86`$ 이고, 세 값은 모두 다르다.

Table 6. Three values without an intercept

| Value                             | Computation      | Result  |
| :-------------------------------: | :--------------: | :-----: |
| $`R^2_{\mathrm{xl}}(y, \hat{y})`$ | 식 (4)           | 0.6     |
| $`R^2_{\mathrm{xl},0}`$           | $`1 - 6.8 / 86`$ | 0.9209  |
| $`R^2_{\mathrm{sk}}`$             | $`1 - 6.8 / 6`$  | -0.1333 |

- 0.6 은 예측값을 $`a + b\hat{y}_i`$ 로 보정한 뒤의 `r2_score` 이다.
- 0.9209 는 모든 예측값을 0 으로 둔 기준과 견준 값이다.
- -0.1333 은 모든 예측값을 $`\bar{y}`$ 로 둔 기준과 견준 값이다.

Kvålseth 는 이처럼 서로 다른 R² 의 정의를 견주었다 [[4](#ref-4)].

### 7.2 Choice of R2

목적별로 쓸 값은 아래 Table 7 이다.

Table 7. Which value to use

| Case  | Purpose                                    | Value                             | Excel                         | Python                           |
| :---: | :----------------------------------------: | :-------------------------------: | :---------------------------: | :------------------------------: |
| 1     | Feature 하나로 적합한 OLS 의 설명 비율     | $`R^2_{\mathrm{xl}}(y, x)`$       | `RSQ(y, x)`                   | `r2_score`                       |
| 2     | Feature 여럿으로 적합한 OLS 의 설명 비율   | $`R^2_{\mathrm{xl}}(y, \hat{y})`$ | `RSQ(y, y_hat)`               | `r2_score`                       |
| 3     | 실제 값과 예측값의 정확도                  | $`R^2_{\mathrm{sk}}`$             | `1-SUMXMY2(y,y_hat)/DEVSQ(y)` | `r2_score`                       |
| 4     | 실제 값과 예측값의 선형 관계               | $`R^2_{\mathrm{xl}}(y, \hat{y})`$ | `RSQ(y, y_hat)`               | `np.corrcoef(y, y_hat)[0, 1]**2` |

- **Case 1, 2**: OLS 에는 절편이 있다.
- **Case 3**: `SUMXMY2` 는 두 배열의 차이를 제곱해 더한 값 [[5](#ref-5)], `DEVSQ` 는 각 값에서 평균을 뺀 편차를 제곱해 더한 값이다 [[6](#ref-6)]. 두 값은 식 (2) 의 SSE 와 식 (1) 의 SST 이다. 이 정확도를 Excel R² 로 재면, 식 (8) 대로 `r2_score` 보다 크거나 같은 값이 나온다.
- **Case 4**: Case 3 의 정확도와 Case 4 의 선형 관계는 $`a`$ 와 $`b`$ 가 0 과 1 에서 벗어난 것을 오차로 세는지가 다르다. $`a`$, $`b`$ 는 $`y`$ 를 $`\hat{y}`$ 에 회귀한 OLS 의 절편과 기울기이다.
    - **정확도 (`r2_score`)**: 오차로 센다. $`\hat{y}_i`$ 가 $`y_i`$ 와 같아야 한다. 식 (5) 는 차이 $`y_i - \hat{y}_i`$ 를 제곱해 더한 SSE 를 쓴다.
    - **선형 관계 (Excel R²)**: 오차로 세지 않는다. $`y_i`$ 가 $`a + b\hat{y}_i`$ 로 설명되면 된다. 식 (4) 는 $`y_i`$ 의 편차와 $`\hat{y}_i`$ 의 편차를 곱해 더한 $`S_{yz}`$ 를 쓴다.
    - **예**: Table 4 의 2 는 OLS 의 예측값을 모두 1 nm 씩 키운 것이다. 선형 관계는 그대로여서 Excel R² 는 0.6 이다. `r2_score` 는 0.6 에서 -0.2333 으로 내려간다.

## 8. Historical Background

Excel R² 의 식은 상관계수에서 나왔고, `r2_score` 의 SST 와 SSE 는 Fisher 의 제곱합 분해에 있는 양이다.

Table 8. Timeline

| Year      | Event                                                                         | Source          |
| :-------: | :---------------------------------------------------------------------------: | :-------------: |
| 1844      | Bravais 가 상관계수의 수학 공식을 유도해 발표한다                             | [[7](#ref-7)]   |
| 1880 년대 | Galton 이 상관계수의 바탕이 된 생각을 내놓고, 뒤에 Pearson 이 발전시킨다      | [[7](#ref-7)]   |
| 1921      | Wright 의 논문. 결정계수가 처음 발표된 문헌으로 꼽힌다                        | [[8](#ref-8)]   |
| 1925      | Fisher 의 책이 target 의 제곱합을 둘로 나눈 회귀의 ANOVA 표를 싣는다          | [[9](#ref-9)]   |
| 1934      | Wright 가 제곱한 path coefficient 를 coefficient of determination 이라 부른다 | [[10](#ref-10)] |
| 1985      | Kvålseth 가 R² 의 여러 정의를 견준다                                          | [[4](#ref-4)]   |

- **상관계수의 제곱**: 절편이 있고 feature 가 하나인 회귀에서 결정계수는 상관계수의 제곱이다 [[8](#ref-8)]. 식 (6) 과 같은 결과이다.
- **제곱합의 분해**: Fisher 는 target 의 제곱합을 회귀에서 벗어난 제곱합과 회귀의 제곱합으로 나누었다 [[9](#ref-9)]. 앞의 것이 SSE 이고, 나누기 전의 제곱합이 SST 이다.
- **결정계수**: Wright 는 제곱한 path coefficient 를 결과 변수의 분산 가운데 그 원인이 맡은 비율로 설명했다 [[10](#ref-10)].

## References

<a id="ref-1"></a>[1] Microsoft. [RSQ function](https://support.microsoft.com/en-us/excel/functions/rsq-function). *Microsoft Support*.<br>
<a id="ref-2"></a>[2] scikit-learn developers. [r2_score](https://scikit-learn.org/stable/modules/generated/sklearn.metrics.r2_score.html). *scikit-learn documentation*.<br>
<a id="ref-3"></a>[3] Microsoft. [LINEST function](https://support.microsoft.com/en-us/excel/functions/linest-function). *Microsoft Support*.<br>
<a id="ref-4"></a>[4] Kvålseth, T. O. (1985). [Cautionary Note about R²](https://doi.org/10.1080/00031305.1985.10479448). *The American Statistician*, 39(4), 279–285.<br>
<a id="ref-5"></a>[5] Microsoft. [SUMXMY2 function](https://support.microsoft.com/en-us/excel/functions/sumxmy2-function). *Microsoft Support*.<br>
<a id="ref-6"></a>[6] Microsoft. [DEVSQ function](https://support.microsoft.com/en-us/excel/functions/devsq-function). *Microsoft Support*.<br>
<a id="ref-7"></a>[7] Wikipedia. [Pearson correlation coefficient](https://en.wikipedia.org/wiki/Pearson_correlation_coefficient).<br>
<a id="ref-8"></a>[8] Wikipedia. [Coefficient of determination](https://en.wikipedia.org/wiki/Coefficient_of_determination).<br>
<a id="ref-9"></a>[9] Fisher, R. A. (1925). [Statistical Methods for Research Workers, Chapter VIII](https://psychclassics.yorku.ca/Fisher/Methods/chap8.htm). *Classics in the History of Psychology*, York University.<br>
<a id="ref-10"></a>[10] Wright, S. (1934). [The Method of Path Coefficients](https://doi.org/10.1214/aoms/1177732676). *The Annals of Mathematical Statistics*, 5(3), 161–215.

---

## Appendix A. Terminology

### A.1 Glossary

- **path coefficient**: 표준화한 변수로 적은 회귀식에서 한 원인 변수의 계수.
- **결정계수**: 결과 변수의 분산 가운데 원인 변수가 설명하는 비율. R² 로 적는다.

### A.2 Abbreviations

- **ANOVA**: Analysis of Variance
- **OLS**: Ordinary Least Squares
- **SSE**: Sum of Squared Errors
- **SST**: Total Sum of Squares

### A.3 Symbol Pronunciation

- $`\hat{y}`$: 영어로 "y hat", 한국어로 "와이 햇" 이라 읽는다.
- $`\bar{y}`$: 영어로 "y bar", 한국어로 "와이 바" 라 읽는다.
- $`\sum`$: 영어로 "sum", 한국어로 "합" 이라 읽는다.
- $`:=`$: 영어로 "is defined as", 한국어로 "정의한다" 라 읽는다.

## Appendix B. Derivation

### B.1 Excel R2 and the Residual of OLS

$`y`$ 를 $`z`$ 에 회귀한 OLS 의 계수는 $`b = S_{yz} / S_{zz}`$, $`a = \bar{y} - b\bar{z}`$ 이다.

```math
\sum_{i=1}^{n} (y_i - a - b z_i)^2 = \sum_{i=1}^{n} \left( (y_i - \bar{y}) - b (z_i - \bar{z}) \right)^2 \hspace{8em} (14)
```

- 식 (14): $`a = \bar{y} - b\bar{z}`$ 를 넣은 것이다.

```math
\sum_{i=1}^{n} (y_i - a - b z_i)^2 = \mathrm{SST} - 2 b S_{yz} + b^2 S_{zz} \hspace{12em} (15)
```

- 식 (15): 제곱을 전개하고 SST, $`S_{yz}`$, $`S_{zz}`$ 의 정의를 쓴 것이다.

```math
\sum_{i=1}^{n} (y_i - a - b z_i)^2 = \mathrm{SST} - \frac{S_{yz}^2}{S_{zz}} \hspace{15em} (16)
```

- 식 (16): $`b = S_{yz} / S_{zz}`$ 를 넣은 것이다.

```math
\sum_{i=1}^{n} (y_i - a - b z_i)^2 = \mathrm{SST} \left( 1 - R^2_{\mathrm{xl}}(y, z) \right) \hspace{12em} (17)
```

- 식 (17): SST 로 묶고 식 (4) 를 쓴 것이다.

$`z = x`$ 이면 $`a + b x_i`$ 는 feature 가 하나인 OLS 의 예측값이고, 식 (17) 의 왼쪽 변은 SSE 이다. 양변을 SST 로 나누고 식 (5) 를 쓰면 식 (6) 이 성립한다.

```math
R^2_{\mathrm{xl}}(y, x) = R^2_{\mathrm{sk}} \hspace{19em} (6)
```

### B.2 Difference between Excel R2 and r2_score

$`z = \hat{y}`$ 로 두고 $`y_i - \hat{y}_i = (y_i - a - b\hat{y}_i) + (a + b\hat{y}_i - \hat{y}_i)`$ 로 나눈다.

```math
\sum_{i=1}^{n} (y_i - a - b\hat{y}_i)(a + b\hat{y}_i - \hat{y}_i) = 0 \hspace{14em} (18)
```

- 식 (18): 첫 괄호는 $`y`$ 를 $`\hat{y}`$ 에 회귀한 OLS 의 잔차이다. 이 잔차는 상수 열, $`\hat{y}`$ 열과 직교하고, 둘째 괄호는 두 열의 선형결합이다.

```math
\mathrm{SSE} = \sum_{i=1}^{n} (y_i - a - b\hat{y}_i)^2 + \sum_{i=1}^{n} (a + b\hat{y}_i - \hat{y}_i)^2 \hspace{8em} (19)
```

- 식 (19): $`y_i - \hat{y}_i`$ 의 제곱을 전개하고 식 (18) 을 쓴 것이다.

```math
\mathrm{SSE} = \mathrm{SST} \left( 1 - R^2_{\mathrm{xl}}(y, \hat{y}) \right) + \sum_{i=1}^{n} (a + b\hat{y}_i - \hat{y}_i)^2 \hspace{8em} (20)
```

- 식 (20): 첫 합에 식 (17) 을 쓴 것이다.

양변을 SST 로 나누고 식 (5) 를 쓰면 식 (7) 이 성립한다.

```math
R^2_{\mathrm{xl}}(y, \hat{y}) - R^2_{\mathrm{sk}} = \frac{1}{\mathrm{SST}} \sum_{i=1}^{n} (a + b \hat{y}_i - \hat{y}_i)^2 \hspace{12em} (7)
```

- **등호의 조건**: 오른쪽 변이 0 이면 모든 $`i`$ 에서 $`a + (b - 1)\hat{y}_i = 0`$ 이다. 예측값이 모두 같지는 않으므로 $`b = 1`$, $`a = 0`$ 이다.
- **절편이 있는 OLS**: 적합한 data 에서 잔차 $`y_i - \hat{y}_i`$ 는 절편 열과 모든 feature 열에 직교한다. $`\hat{y}`$ 는 그 열들의 선형결합이다. 잔차가 상수 열과 $`\hat{y}`$ 열에 직교하면 $`\hat{y}`$ 자신이 $`y`$ 를 $`\hat{y}`$ 에 회귀한 OLS 의 예측값이다. 따라서 $`a = 0`$, $`b = 1`$ 이다.

## Appendix C. Computation in Excel and Python

Table 3 의 $`x`$ 를 `A1:A5`, $`y`$ 를 `B1:B5`, OLS 의 $`\hat{y}`$ 를 `C1:C5` 에 두고, `C1:C5` 에 1 nm 를 더한 값을 `D1:D5` 에 둔다.

Table 9. Excel formulas

| Value                                         | Formula                                      | Result  |
| :-------------------------------------------: | :------------------------------------------: | :-----: |
| $`R^2_{\mathrm{xl}}(y, x)`$                   | `=RSQ(B1:B5,A1:A5)`                          | 0.6     |
| $`R^2_{\mathrm{xl}}(y, \hat{y})`$, OLS        | `=RSQ(B1:B5,C1:C5)`                          | 0.6     |
| $`R^2_{\mathrm{sk}}`$, OLS                    | `=1-SUMXMY2(B1:B5,C1:C5)/DEVSQ(B1:B5)`       | 0.6     |
| $`R^2_{\mathrm{xl}}(y, \hat{y})`$, OLS + 1 nm | `=RSQ(B1:B5,D1:D5)`                          | 0.6     |
| $`R^2_{\mathrm{sk}}`$, OLS + 1 nm             | `=1-SUMXMY2(B1:B5,D1:D5)/DEVSQ(B1:B5)`       | -0.2333 |
| $`R^2_{\mathrm{xl},0}`$                       | `=INDEX(LINEST(B1:B5,A1:A5,FALSE,TRUE),3,1)` | 0.9209  |

아래 code 는 Table 4 의 Excel R² 와 `r2_score` 를 Python 으로 구한다.

```python
# Python
import numpy as np
from sklearn.linear_model import LinearRegression
from sklearn.metrics import r2_score


def excel_r2(y: np.ndarray, z: np.ndarray) -> float:
    """Return the squared Pearson correlation, as RSQ does in Excel."""
    return np.corrcoef(x=y, y=z)[0, 1] ** 2


X = np.array([1.0, 2.0, 3.0, 4.0, 5.0]).reshape(-1, 1)  # deposition time (min)
y = np.array([2.0, 4.0, 5.0, 4.0, 5.0])  # film thickness (nm)
y_hat = LinearRegression().fit(X=X, y=y).predict(X=X)

predictions = {
    "OLS": y_hat,
    "OLS + 1 nm": y_hat + 1.0,
    "OLS, no intercept": LinearRegression(fit_intercept=False).fit(X=X, y=y).predict(X=X),
    "Reversed slope": 2.0 * y.mean() - y_hat,
}
print(f"Excel R2 (y, x) = {excel_r2(y=y, z=X[:, 0]):.4f}")
for name, prediction in predictions.items():
    r2_xl = excel_r2(y=y, z=prediction)
    r2_sk = r2_score(y_true=y, y_pred=prediction)
    print(f"{name:<18} Excel R2 {r2_xl:.4f}  r2_score {r2_sk:.4f}")
```

출력은 아래이다.

```text
Excel R2 (y, x) = 0.6000
OLS                Excel R2 0.6000  r2_score 0.6000
OLS + 1 nm         Excel R2 0.6000  r2_score -0.2333
OLS, no intercept  Excel R2 0.6000  r2_score -0.1333
Reversed slope     Excel R2 0.6000  r2_score -1.8000
```
