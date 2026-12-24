# Standard Deviation of Standard Deviations
Version 3 | Created: 2026-12-24 | Updated: 2026-12-24 19:29 UTC<br>
총 618 줄 | 읽기 약 40 분 | 이해 약 2.5 시간 (이공계 학부 4학년 기준)<br>
Interactive charts: [https://ykim2718.github.io/Math/Standard-Deviation-of-Standard-Deviations/standard-deviation-of-standard-deviations-interactive-ko.html](https://ykim2718.github.io/Math/Standard-Deviation-of-Standard-Deviations/standard-deviation-of-standard-deviations-interactive-ko.html)

- [1. Introduction](#1-introduction)
- [2. Mathematical Definition](#2-mathematical-definition)
    - [2.1 Notation](#21-notation)
    - [2.2 First-Level Statistics](#22-first-level-statistics)
    - [2.3 Second-Level Statistics](#23-second-level-statistics)
- [3. Mathematical and Physical Interpretation](#3-mathematical-and-physical-interpretation)
    - [3.1 Hierarchical Variability](#31-hierarchical-variability)
    - [3.2 Physical Dimension](#32-physical-dimension)
    - [3.3 Physical Applications](#33-physical-applications)
- [4. Numerical Example](#4-numerical-example)
    - [4.1 Identical Mean of Standard Deviations](#41-identical-mean-of-standard-deviations)
    - [4.2 Effect of the SD of SD](#42-effect-of-the-sd-of-sd)
- [5. Relationship with Total Variance](#5-relationship-with-total-variance)
    - [5.1 Law of Total Variance](#51-law-of-total-variance)
    - [5.2 Three-Term Variance Decomposition](#52-three-term-variance-decomposition)
    - [5.3 Physical Interpretation](#53-physical-interpretation)
    - [5.4 Relative Contribution to Total Variance](#54-relative-contribution-to-total-variance)
    - [5.5 Unequal Group Sizes](#55-unequal-group-sizes)
- [6. Normalization and RMS Relationship](#6-normalization-and-rms-relationship)
    - [6.1 Coefficient of Variation of Standard Deviations](#61-coefficient-of-variation-of-standard-deviations)
    - [6.2 RMS of Standard Deviations](#62-rms-of-standard-deviations)
- [7. Statistical Estimation](#7-statistical-estimation)
    - [7.1 Intrinsic and Sampling Variability](#71-intrinsic-and-sampling-variability)
    - [7.2 Sampling Distribution of the Standard Deviation](#72-sampling-distribution-of-the-standard-deviation)
    - [7.3 Effect of Sample Size](#73-effect-of-sample-size)
    - [7.4 Separation of Intrinsic and Sampling Variability](#74-separation-of-intrinsic-and-sampling-variability)
- [8. Relationship with Other Statistical Concepts](#8-relationship-with-other-statistical-concepts)
    - [8.1 Related Concepts](#81-related-concepts)
    - [8.2 Higher-Order Moments](#82-higher-order-moments)
- [9. Application to System Evaluation](#9-application-to-system-evaluation)
    - [9.1 Two-Dimensional Evaluation](#91-two-dimensional-evaluation)
    - [9.2 Variability Reduction Metrics](#92-variability-reduction-metrics)
- [10. Conclusion](#10-conclusion)
- [References](#references)
- [Appendix A. Terminology](#appendix-a-terminology)
- [Appendix B. Interactive Charts](#appendix-b-interactive-charts)

## 1. Introduction

표준편차 (standard deviation, SD) 는 데이터가 평균을 중심으로 얼마나 흩어져 있는지를 나타낸다. 여러 집단의 표준편차를 구한 뒤, 그 표준편차들의 표준편차를 다시 구하면 무엇을 뜻하는가?

**표준편차의 표준편차 (SD of SD) 는 산포 자체의 변동성 (variability of variability) 을 나타낸다.** 이 값을 쓰면 아래 세 가지를 구분할 수 있다.

- 개별 집단 내부의 산포 수준
- 전체 집단의 평균 산포 수준
- 집단 간 산포 수준의 일관성

이 문서는 집단과 관측값의 두 계층으로 된 데이터를 대상으로 정의, 전체 분산과의 관계, 물리적 의미, 추정오차, 응용을 다룬다.

## 2. Mathematical Definition

### 2.1 Notation

관측값이 각각 $`N`$ 개인 데이터 집단이 $`M`$ 개 있다고 하자.

Table 1. Symbols

| Symbol | Definition |
| :---: | :---: |
| $`M`$, $`N`$ | 집단 개수, 집단별 관측값 개수 |
| $`x_{ij}`$ | $`i`$ 번째 집단의 $`j`$ 번째 관측값 |
| $`\mu_i`$, $`\sigma_i`$ | $`i`$ 번째 집단의 평균, 표준편차 |
| $`\mu`$ | 전체 데이터의 평균 |
| $`\bar{\sigma}`$ | 집단별 표준편차의 평균 |
| $`\sigma_\sigma`$ | 집단별 표준편차의 표준편차 |
| $`\sigma_\mu`$ | 집단별 평균의 표준편차 |
| $`\sigma_{\mathrm{total}}`$ | 전체 데이터의 표준편차 |

### 2.2 First-Level Statistics

집단마다 평균과 표준편차를 구한다.

<a id="eq-1"></a>

```math
\mu_i = \frac{1}{N} \sum_{j=1}^{N} x_{ij}, \qquad \sigma_i = \sqrt{\frac{1}{N} \sum_{j=1}^{N} (x_{ij} - \mu_i)^2} \hspace{8em} (1)
```

### 2.3 Second-Level Statistics

집단별 표준편차 $`\sigma_1, \ldots, \sigma_M`$ 을 새로운 데이터로 보고 평균과 표준편차를 구한다.

<a id="eq-2"></a>

```math
\bar{\sigma} = \frac{1}{M} \sum_{i=1}^{M} \sigma_i \hspace{8em} (2)
```

<a id="eq-3"></a>

```math
\boxed{\sigma_\sigma = \sqrt{\frac{1}{M} \sum_{i=1}^{M} (\sigma_i - \bar{\sigma})^2}} \hspace{8em} (3)
```

SD 를 연산자로 쓰면, 집단 안에서 ($`j`$) 한 번, 집단 사이에서 ($`i`$) 한 번 적용한 것이다.

<a id="eq-4"></a>

```math
\sigma_\sigma = \mathrm{SD}_i \left( \mathrm{SD}_j (x_{ij}) \right) \hspace{8em} (4)
```

여기서는 관측된 데이터를 요약하는 기술통계량으로 정의하므로 분모가 $`M`$ 과 $`N`$ 이다. $`N - 1`$ 로 나누는 표본 추정량은 [7절](#7-statistical-estimation) 에서 따로 다룬다.

<img src="standard-deviation-of-standard-deviations-ko_fig/fig1.svg" width="606" style="max-width: 100%;" alt="Fig 1">

Fig 1. 집단 내부의 산포를 구한 뒤 집단 간 산포의 변동성을 계산하는 두 단계

## 3. Mathematical and Physical Interpretation

### 3.1 Hierarchical Variability

Table 2. Meaning of each statistic

| Statistic | Mathematical meaning | Physical meaning |
| :---: | :---: | :---: |
| $`\sigma_i`$ | Within-group SD | 개별 집단 내 산포 |
| $`\bar{\sigma}`$ | Mean of SD | 평균 산포 수준 |
| $`\sigma_\sigma`$ | SD of SD | 산포 수준의 집단 간 변동성 |
| $`\sigma_\mu`$ | SD of means | 평균 수준의 집단 간 변동성 |

$`\bar{\sigma}`$ 는 산포의 크기 (magnitude of variability), $`\sigma_\sigma`$ 는 산포의 변동성 (variability of variability) 이다.

### 3.2 Physical Dimension

원래 관측값의 단위를 $`U`$ 라 하면 각 통계량의 단위는 Table 3 과 같다.

Table 3. Dimension of each statistic

| Statistic | Dimension |
| :---: | :---: |
| Mean, SD | $`U`$ |
| Variance | $`U^2`$ |
| Mean of SD, SD of SD | $`U`$ |
| Variance of SD | $`U^2`$ |

표준편차의 표준편차는 원래 관측값과 단위가 같다. 관측값이 길이이면 길이의 차이, 온도이면 온도 차이의 단위를 갖는다.

### 3.3 Physical Applications

Table 4. Group, SD and SD of SD by field

| Field | Group | SD | SD of SD |
| :---: | :---: | :---: | :---: |
| 반도체 | Wafer | Wafer 내 두께 산포 | Wafer 간 두께 산포의 변동 |
| 제조업 | 생산 batch | 제품 치수 산포 | Batch 간 치수 산포의 변동 |
| 금융 | 시간 구간 | 수익률 변동성 | 구간 간 변동성의 변화 |
| 기상학 | 지역, 기간 | 온도 산포 | 지역 간, 기간 간 산포 차이 |
| 의학 | 환자 | 환자별 혈압 변동성 | 환자 간 변동성 차이 |
| AI/ML | 데이터 집단 | 예측오차 산포 | 집단 간 오차 산포 차이 |
| 신호처리 | Signal segment | 신호 산포 | 구간 간 산포의 변동 |
| 계측학 | 측정 실험 | 측정 산포 | 실험 간 정밀도의 변동 |

## 4. Numerical Example

### 4.1 Identical Mean of Standard Deviations

평균 산포가 같은 두 시스템 A, B 를 비교한다.

Table 5. Group standard deviations of two systems

| Group | System A | System B |
| :---: | :---: | :---: |
| 1 | 2.0 | 0.5 |
| 2 | 2.0 | 1.0 |
| 3 | 2.0 | 2.0 |
| 4 | 2.0 | 3.0 |
| 5 | 2.0 | 3.5 |
| **Mean of SD** | **2.000** | **2.000** |
| **SD of SD** | **0.000** | **1.140** |

System B 의 값은 [식 (3)](#eq-3) 에 그대로 넣어 구한다.

```math
\sigma_\sigma = \sqrt{\frac{(-1.5)^2 + (-1.0)^2 + 0^2 + 1.0^2 + 1.5^2}{5}} = \sqrt{1.3} \approx 1.140
```

<img src="standard-deviation-of-standard-deviations-ko_fig/fig2.svg" width="606" style="max-width: 100%;" alt="Fig 2">

Fig 2. 평균 산포는 같지만 산포의 일관성이 다른 두 시스템

System A 는 모든 집단의 산포가 같고, System B 는 집단마다 산포가 다르다. 평균 표준편차만으로는 두 시스템을 구분할 수 없다.

### 4.2 Effect of the SD of SD

Fig 3 은 평균 $`\bar{\sigma}`$ 를 2.0 으로 고정하고 $`\sigma_\sigma`$ 만 0, 0.5, 1.0 으로 바꾼 것이다. $`\sigma_\sigma`$ 가 커질수록 집단별 막대의 높이 차이가 커진다. CV 는 $`\sigma_\sigma`$ 를 $`\bar{\sigma}`$ 로 나눈 값이며 [6.1](#61-coefficient-of-variation-of-standard-deviations) 에서 정의한다.

<img src="standard-deviation-of-standard-deviations-ko_fig/fig3.svg" width="606" style="max-width: 100%;" alt="Fig 3">

Fig 3. 평균이 같을 때 표준편차의 표준편차에 따른 집단별 표준편차 (세로축은 집단별 표준편차)

## 5. Relationship with Total Variance

### 5.1 Law of Total Variance

전체 평균과 전체 분산은 $`MN`$ 개의 관측값 모두로 구한다.

<a id="eq-5"></a>

```math
\mu = \frac{1}{MN} \sum_{i=1}^{M} \sum_{j=1}^{N} x_{ij}, \qquad \sigma_{\mathrm{total}}^2 = \frac{1}{MN} \sum_{i=1}^{M} \sum_{j=1}^{N} (x_{ij} - \mu)^2 \hspace{4em} (5)
```

전체 분산은 집단 내 분산의 평균과 집단 평균의 분산으로 나뉜다.

<a id="eq-6"></a>

```math
\boxed{\sigma_{\mathrm{total}}^2 = \frac{1}{M} \sum_{i=1}^{M} \sigma_i^2 + \sigma_\mu^2}, \qquad \sigma_\mu^2 = \frac{1}{M} \sum_{i=1}^{M} (\mu_i - \mu)^2 \hspace{4em} (6)
```

**증명.** 편차를 집단 안의 편차와 집단 사이의 편차로 나눈다.

```math
x_{ij} - \mu = (x_{ij} - \mu_i) + (\mu_i - \mu)
```

양변을 제곱하여 모두 더하면 교차항은 아래와 같다. 집단마다 $`\sum_j (x_{ij} - \mu_i) = 0`$ 이므로 교차항은 0 이다.

```math
2 \sum_{i=1}^{M} (\mu_i - \mu) \sum_{j=1}^{N} (x_{ij} - \mu_i) = 0
```

남은 두 제곱합을 $`MN`$ 으로 나누면 [식 (6)](#eq-6) 이 된다.

### 5.2 Three-Term Variance Decomposition

[식 (3)](#eq-3) 을 제곱하여 전개하면, 분산은 제곱의 평균에서 평균의 제곱을 뺀 값이 된다.

<a id="eq-7"></a>

```math
\sigma_\sigma^2 = \frac{1}{M} \sum_{i=1}^{M} (\sigma_i - \bar{\sigma})^2 = \frac{1}{M} \sum_{i=1}^{M} \sigma_i^2 - \bar{\sigma}^2 \hspace{8em} (7)
```

이를 집단 내 분산의 평균에 대해 정리한다.

<a id="eq-8"></a>

```math
\frac{1}{M} \sum_{i=1}^{M} \sigma_i^2 = \bar{\sigma}^2 + \sigma_\sigma^2 \hspace{8em} (8)
```

[식 (8)](#eq-8) 을 [식 (6)](#eq-6) 에 넣으면 전체 분산이 세 항으로 나뉜다.

<a id="eq-9"></a>

```math
\boxed{\sigma_{\mathrm{total}}^2 = \bar{\sigma}^2 + \sigma_\sigma^2 + \sigma_\mu^2} \hspace{8em} (9)
```

이 항등식은 집단마다 관측값 개수가 같고, 모든 통계량을 [2절](#2-mathematical-definition) 의 정의로 구할 때 성립한다. 정규성이나 독립성 가정은 필요하지 않다.

<img src="standard-deviation-of-standard-deviations-ko_fig/fig4.svg" width="606" style="max-width: 100%;" alt="Fig 4">

Fig 4. 전체 분산의 두 성분 분해와 세 성분 분해

### 5.3 Physical Interpretation

Table 6. Meaning of the three components

| Component | Physical meaning |
| :---: | :---: |
| $`\bar{\sigma}^2`$ | 평균 집단 내 산포 수준의 제곱 |
| $`\sigma_\sigma^2`$ | 집단 간 산포 수준의 변동성 (분산) |
| $`\sigma_\mu^2`$ | 집단 간 평균 수준의 변동성 (분산) |

세 항은 수학적 성분이며, 물리적으로 독립인 세 원인에서 나온다는 뜻은 아니다.

[4.1](#41-identical-mean-of-standard-deviations) 의 두 시스템에서 집단 평균도 모두 같다고 하면 ($`\sigma_\mu = 0`$), 전체 분산은 A 가 $`2^2 + 0 = 4.0`$, B 가 $`2^2 + 1.3 = 5.3`$ 이다.

### 5.4 Relative Contribution to Total Variance

$`\sigma_{\mathrm{total}}^2 \gt 0`$ 일 때 각 항을 전체 분산으로 나누면 기여도가 되고, 세 기여도의 합은 1 이다.

<a id="eq-10"></a>

```math
C_{\bar{\sigma}} = \frac{\bar{\sigma}^2}{\sigma_{\mathrm{total}}^2}, \qquad C_{\sigma_\sigma} = \frac{\sigma_\sigma^2}{\sigma_{\mathrm{total}}^2}, \qquad C_{\sigma_\mu} = \frac{\sigma_\mu^2}{\sigma_{\mathrm{total}}^2} \hspace{4em} (10)
```

Table 7 과 Fig 5 는 세 시스템의 기여도이다. System C 는 세 성분이 모두 있는 예이다.

Table 7. Contribution of the three components

| System | $`\bar{\sigma}`$ | $`\sigma_\sigma`$ | $`\sigma_\mu`$ | $`\sigma_{\mathrm{total}}^2`$ | $`C_{\bar{\sigma}}`$ | $`C_{\sigma_\sigma}`$ | $`C_{\sigma_\mu}`$ |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| A | 2.00 | 0.00 | 0.00 | 4.00 | 100.0% | 0.0% | 0.0% |
| B | 2.00 | 1.14 | 0.00 | 5.30 | 75.5% | 24.5% | 0.0% |
| C | 2.64 | 1.14 | 1.00 | 9.27 | 75.2% | 14.0% | 10.8% |

<img src="standard-deviation-of-standard-deviations-ko_fig/fig5.svg" width="606" style="max-width: 100%;" alt="Fig 5">

Fig 5. 전체 분산에 대한 세 성분의 상대적 기여도

### 5.5 Unequal Group Sizes

집단별 관측값 개수 $`N_i`$ 가 서로 다르면 가중치 $`w_i = N_i / \sum_{k=1}^{M} N_k`$ 를 쓴다. 가중치의 합은 1 이다.

<a id="eq-11"></a>

```math
\mu = \sum_{i=1}^{M} w_i \mu_i, \qquad \bar{\sigma}_w = \sum_{i=1}^{M} w_i \sigma_i \hspace{8em} (11)
```

<a id="eq-12"></a>

```math
\sigma_{\sigma,w}^2 = \sum_{i=1}^{M} w_i (\sigma_i - \bar{\sigma}_w)^2, \qquad \sigma_{\mu,w}^2 = \sum_{i=1}^{M} w_i (\mu_i - \mu)^2 \hspace{4em} (12)
```

세 항 분해는 같은 모양으로 성립한다.

<a id="eq-13"></a>

```math
\boxed{\sigma_{\mathrm{total}}^2 = \bar{\sigma}_w^2 + \sigma_{\sigma,w}^2 + \sigma_{\mu,w}^2} \hspace{8em} (13)
```

## 6. Normalization and RMS Relationship

### 6.1 Coefficient of Variation of Standard Deviations

평균 산포에 대한 산포 변동성의 비를 표준편차의 변동계수 (coefficient of variation, CV) 라 한다. $`\bar{\sigma} \gt 0`$ 일 때 정의된다.

<a id="eq-14"></a>

```math
\boxed{CV_\sigma = \frac{\sigma_\sigma}{\bar{\sigma}}} \hspace{8em} (14)
```

$`\sigma_\sigma`$ 는 산포 변동성의 절대 크기이고, $`CV_\sigma`$ 는 단위가 없는 상대 크기이다. 백분율로 쓸 때는 100 을 곱한다.

### 6.2 RMS of Standard Deviations

집단별 표준편차의 제곱평균제곱근 (root mean square, RMS) 은 [식 (8)](#eq-8) 의 제곱근이다.

<a id="eq-15"></a>

```math
\sigma_{\mathrm{RMS}} = \sqrt{\frac{1}{M} \sum_{i=1}^{M} \sigma_i^2} = \sqrt{\bar{\sigma}^2 + \sigma_\sigma^2} \hspace{8em} (15)
```

양변을 $`\bar{\sigma}`$ 로 나누면 RMS 와 평균의 비가 $`CV_\sigma`$ 만으로 정해진다.

<a id="eq-16"></a>

```math
\boxed{\frac{\sigma_{\mathrm{RMS}}}{\bar{\sigma}} = \sqrt{1 + CV_\sigma^2}} \hspace{8em} (16)
```

따라서 $`\sigma_{\mathrm{RMS}} \ge \bar{\sigma}`$ 이고, 등호는 모든 집단의 표준편차가 같을 때 성립한다. 평균 표준편차가 일정하면, SD of SD 가 커질수록 RMS 표준편차도 커진다.

<img src="standard-deviation-of-standard-deviations-ko_fig/fig6.svg" width="606" style="max-width: 100%;" alt="Fig 6">

Fig 6. 표준편차의 변동계수가 RMS 표준편차에 미치는 영향

## 7. Statistical Estimation

### 7.1 Intrinsic and Sampling Variability

모든 집단의 실제 표준편차가 같아도, 유한한 표본에서 구한 표준편차는 집단마다 다르다. 그래서 관측된 SD of SD 에는 두 가지가 섞여 있다.

- **Intrinsic variability**: 실제 집단 간 산포 차이
- **Sampling variability**: 표본이 유한하여 생기는 표준편차 추정량의 변동

### 7.2 Sampling Distribution of the Standard Deviation

같은 정규분포에서 독립으로 뽑은 $`N \ge 2`$ 개의 관측값 $`X_1, \ldots, X_N`$ 을 가정한다. $`\sigma`$ 는 모집단의 표준편차이고, $`S`$ 는 불편 표본분산의 제곱근이다.

<a id="eq-17"></a>

```math
S = \sqrt{\frac{1}{N - 1} \sum_{j=1}^{N} (X_j - \bar{X})^2}, \qquad \frac{(N - 1) S^2}{\sigma^2} \sim \chi_{N-1}^2 \hspace{4em} (17)
```

[식 (1)](#eq-1) 의 $`\sigma_i`$ 는 $`N`$ 으로 나누므로, 같은 데이터에서 $`S`$ 는 $`\sigma_i`$ 의 $`\sqrt{N / (N - 1)}`$ 배이다.

$`S^2`$ 은 $`\sigma^2`$ 의 불편추정량이지만 $`S`$ 는 $`\sigma`$ 의 불편추정량이 아니다. $`S`$ 의 기댓값은 상수 $`c_4(N)`$ 으로 나타낸다 [[1](#ref-1)].

<a id="eq-18"></a>

```math
E[S] = c_4(N)\, \sigma, \qquad c_4(N) = \sqrt{\frac{2}{N - 1}}\, \frac{\Gamma(N / 2)}{\Gamma((N - 1) / 2)} \hspace{4em} (18)
```

$`E[S^2] = \sigma^2`$ 이므로 $`S`$ 의 분산은 아래와 같다.

```math
\mathrm{Var}(S) = E[S^2] - E[S]^2 = \sigma^2 \left( 1 - c_4(N)^2 \right)
```

<a id="eq-19"></a>

```math
\boxed{\mathrm{SD}(S) = \sigma \sqrt{1 - c_4(N)^2}} \hspace{8em} (19)
```

$`N`$ 이 충분히 크면 아래로 근사한다.

<a id="eq-20"></a>

```math
\boxed{\mathrm{SD}(S) \approx \frac{\sigma}{\sqrt{2 (N - 1)}}} \hspace{8em} (20)
```

같은 모집단에서 표본을 되풀이해 뽑을 때, 이 값이 표준편차 추정량의 표준오차 (standard error) 이다.

### 7.3 Effect of Sample Size

Table 8. Relative sampling variability of the sample standard deviation

| $`N`$ | $`\mathrm{SD}(S) / \sigma`$, 정확식 (19) | $`\mathrm{SD}(S) / \sigma`$, 근사식 (20) |
| :---: | :---: | :---: |
| 10 | 23.22% | 23.57% |
| 25 | 14.36% | 14.43% |
| 50 | 10.08% | 10.10% |
| 100 | 7.10% | 7.11% |
| 200 | 5.01% | 5.01% |
| 500 | 3.16% | 3.17% |
| 1,000 | 2.24% | 2.24% |

<img src="standard-deviation-of-standard-deviations-ko_fig/fig7.svg" width="606" style="max-width: 100%;" alt="Fig 7">

Fig 7. 독립 정규 표본에서 표본 크기에 따른 표준편차 추정량의 상대적 변동성

표본이 커지면 표준편차 추정량의 변동성은 작아진다. 관측값 사이에 공간적 또는 시간적 상관이 있으면 독립 표본을 가정한 위 식을 그대로 쓸 수 없다.

### 7.4 Separation of Intrinsic and Sampling Variability

집단의 실제 표준편차를 확률변수 $`\Sigma`$, 그 집단의 표본에서 구한 표준편차를 $`S`$ 라 하자. $`S`$ 의 분산은 두 항으로 나뉜다.

<a id="eq-21"></a>

```math
\mathrm{Var}(S) = \mathrm{Var}(E[S \mid \Sigma]) + E[\mathrm{Var}(S \mid \Sigma)] \hspace{8em} (21)
```

집단마다 표본 크기가 같고, $`\Sigma`$ 가 주어졌을 때 관측값이 독립인 정규분포를 따르면, [식 (18)](#eq-18) 과 [식 (19)](#eq-19) 에서 $`E[S \mid \Sigma] = c_4 \Sigma`$, $`\mathrm{Var}(S \mid \Sigma) = (1 - c_4^2) \Sigma^2`$ 이다.

<a id="eq-22"></a>

```math
\boxed{\mathrm{Var}(S) = c_4^2\, \mathrm{Var}(\Sigma) + (1 - c_4^2)\, E[\Sigma^2]} \hspace{8em} (22)
```

Table 9. Two components of the observed variance of SD

| Component | Meaning |
| :---: | :---: |
| $`c_4^2\, \mathrm{Var}(\Sigma)`$ | 실제 산포 차이로 인한 변동 |
| $`(1 - c_4^2)\, E[\Sigma^2]`$ | 표본 추정오차로 인한 변동 |

> [!IMPORTANT]
> 관측된 SD of SD 전체를 실제 시스템의 물리적 변동성으로 해석해서는 안 된다.

## 8. Relationship with Other Statistical Concepts

### 8.1 Related Concepts

Table 10. Concepts related to the SD of SD

| Concept | Relationship |
| :---: | :---: |
| Hierarchical statistics | 계층적 데이터의 통계량 분석 |
| Law of total variance | 전체 분산의 계층적 분해 |
| Variance component analysis | 분산의 구성 성분 분석 |
| Heteroscedasticity | 조건이나 집단에 따른 분산 차이 |
| Dispersion modeling | 산포 자체를 모델링 |
| Sampling distribution | 표본 통계량의 분포 |
| Standard error | 추정량의 표준편차 |
| Volatility of volatility | 변동성 자체의 변동 |
| S control chart | 부분군별 표준편차의 관리 [[1](#ref-1)] |

### 8.2 Higher-Order Moments

SD of SD 를 원래 데이터의 4차 중심적률이나 첨도와 혼동하지 않아야 한다. $`X`$ 는 원래 데이터, $`\Sigma`$ 는 집단별 표준편차이다.

<a id="eq-23"></a>

```math
\mu_4 = E[(X - E[X])^4], \qquad K = \frac{\mu_4}{\sigma^4}, \qquad \sigma_\sigma = \mathrm{SD}(\Sigma) \hspace{4em} (23)
```

Table 11. SD of SD and the higher-order moments

| Statistic | Applied to | Dimension |
| :---: | :---: | :---: |
| SD | 원래 데이터 | $`U`$ |
| Fourth central moment | 원래 데이터 | $`U^4`$ |
| Kurtosis | 원래 데이터 | 무차원 |
| SD of SD | 집단별 표준편차 | $`U`$ |

SD of SD 는 원래 데이터의 고차 적률이 아니라, 집단별 표준편차의 2차 중심적률의 제곱근이다. 다만 특정 확률모형에서는 고차 적률과 관련이 나타날 수 있다.

## 9. Application to System Evaluation

### 9.1 Two-Dimensional Evaluation

시스템의 산포 특성은 $`(\bar{\sigma}, \sigma_\sigma)`$ 두 값으로 함께 평가할 수 있다.

<img src="standard-deviation-of-standard-deviations-ko_fig/fig8.svg" width="606" style="max-width: 100%;" alt="Fig 8">

Fig 8. 평균 산포와 산포의 일관성에 따른 분류. 경계값은 시스템의 목적과 규격에 맞게 정한다.

산포와 그 집단 간 변동성을 모두 줄이는 것이 목적인 시스템에서는 두 값이 모두 작을수록 바람직하다. 그러나 모든 물리적 시스템에서 산포가 작을수록 좋은 것은 아니다.

### 9.2 Variability Reduction Metrics

개선 전 (before) 과 개선 후 (after) 를 비교하는 감소율은 세 가지이다. 각 분모가 양수일 때 정의된다.

평균 산포의 감소율:

<a id="eq-24"></a>

```math
r_{\bar{\sigma}} = 1 - \frac{\bar{\sigma}_{\mathrm{after}}}{\bar{\sigma}_{\mathrm{before}}} \hspace{8em} (24)
```

SD of SD 의 감소율:

<a id="eq-25"></a>

```math
r_{\sigma_\sigma} = 1 - \frac{\sigma_{\sigma,\mathrm{after}}}{\sigma_{\sigma,\mathrm{before}}} \hspace{8em} (25)
```

표준편차들의 분산의 감소율:

<a id="eq-26"></a>

```math
r_{\sigma_\sigma^2} = 1 - \frac{\sigma_{\sigma,\mathrm{after}}^2}{\sigma_{\sigma,\mathrm{before}}^2} \hspace{8em} (26)
```

[식 (26)](#eq-26) 에서 $`\sigma_{\sigma,\mathrm{after}} / \sigma_{\sigma,\mathrm{before}} = \sqrt{1 - r_{\sigma_\sigma^2}}`$ 이므로 [식 (25)](#eq-25) 와의 관계는 아래와 같다.

<a id="eq-27"></a>

```math
\boxed{r_{\sigma_\sigma} = 1 - \sqrt{1 - r_{\sigma_\sigma^2}}} \hspace{8em} (27)
```

<img src="standard-deviation-of-standard-deviations-ko_fig/fig9.svg" width="606" style="max-width: 100%;" alt="Fig 9">

Fig 9. 표준편차들의 분산 감소율과 표준편차의 표준편차 감소율의 관계

표준편차들의 분산이 50% 줄면 SD of SD 는 29.29% 준다. 평균 산포가 29.29% 준다는 뜻은 아니다.

## 10. Conclusion

- 전체 분산은 세 항의 합이다 ([5.2](#52-three-term-variance-decomposition), [식 (9)](#eq-9)).

```math
\boxed{\sigma_{\mathrm{total}}^2 = \bar{\sigma}^2 + \sigma_\sigma^2 + \sigma_\mu^2}
```

Table 12. Interpretation of the three components

| Component | Interpretation |
| :---: | :---: |
| $`\bar{\sigma}^2`$ | Magnitude of variability (squared mean spread) |
| $`\sigma_\sigma^2`$ | Variability of variability (variance of spread) |
| $`\sigma_\mu^2`$ | Variability of means (variance of means) |

- 표준편차의 표준편차는 평균 산포 수준만으로 설명할 수 없는 집단 간 이질성을 수치로 나타낸다 ([4.1](#41-identical-mean-of-standard-deviations)).
- 실제로 쓸 때는 집단의 정의, 표본 크기, 표본 추정오차, 관측값 간 상관을 고려해야 한다 ([7.3](#73-effect-of-sample-size), [7.4](#74-separation-of-intrinsic-and-sampling-variability)).

## References

본문에서 인용한 문헌은 [1] 이고, [2]–[5] 는 추가 학습용이다.

<a id="ref-1"></a>
[1] NIST/SEMATECH. [e-Handbook of Statistical Methods, 6.3.2.1. Shewhart X-bar and R and S Control Charts](https://www.itl.nist.gov/div898/handbook/pmc/section3/pmc321.htm).

<a id="ref-2"></a>
[2] Casella, G., & Berger, R. L. *Statistical Inference*. 표본분포와 추정.

<a id="ref-3"></a>
[3] Montgomery, D. C. *Introduction to Statistical Quality Control*. 산포 분석과 S control chart.

<a id="ref-4"></a>
[4] Montgomery, D. C. *Design and Analysis of Experiments*. 분산 성분 분석.

<a id="ref-5"></a>
[5] Gelman, A., et al. *Bayesian Data Analysis*. 계층적 통계 모델.

## Appendix A. Terminology

Table A1. Terms

| English | Korean | Symbol |
| :---: | :---: | :---: |
| Mean of standard deviations | 표준편차의 평균 | $`\bar{\sigma}`$ |
| Standard deviation of standard deviations | 표준편차의 표준편차 | $`\sigma_\sigma`$ |
| Variance of standard deviations | 표준편차의 분산 | $`\sigma_\sigma^2`$ |
| Standard deviation of means | 평균의 표준편차 | $`\sigma_\mu`$ |
| Coefficient of variation of SD | 표준편차의 변동계수 | $`CV_\sigma`$ |
| RMS of SD | 표준편차의 제곱평균제곱근 | $`\sigma_{\mathrm{RMS}}`$ |
| Variability of variability | 산포의 변동성 | 개념적 표현 |

## Appendix B. Interactive Charts

Interactive charts: [https://ykim2718.github.io/Math/Standard-Deviation-of-Standard-Deviations/standard-deviation-of-standard-deviations-interactive-ko.html](https://ykim2718.github.io/Math/Standard-Deviation-of-Standard-Deviations/standard-deviation-of-standard-deviations-interactive-ko.html)

<a href="https://ykim2718.github.io/Math/Standard-Deviation-of-Standard-Deviations/standard-deviation-of-standard-deviations-interactive-ko.html"><img src="standard-deviation-of-standard-deviations-ko_fig/interactive-charts.png" width="606" style="max-width: 100%;" alt="Fig B1"></a>

Fig B1. Slider 로 값을 바꾸는 네 개의 chart. 그림을 클릭하면 열린다.

1. **평균과 표준편차의 표준편차**: $`\bar{\sigma}`$ 와 $`\sigma_\sigma`$ 를 바꾸며 다섯 집단의 표준편차와 $`CV_\sigma`$ 를 본다 ([4.2](#42-effect-of-the-sd-of-sd)).
2. **전체 분산의 세 성분**: $`\bar{\sigma}`$, $`\sigma_\sigma`$, $`\sigma_\mu`$ 를 바꾸며 각 성분이 전체 분산에서 차지하는 비율을 본다 ([5.4](#54-relative-contribution-to-total-variance)).
3. **표본 크기와 표준편차 추정량의 변동성**: $`N`$ 과 $`\sigma`$ 를 바꾸며 $`\mathrm{SD}(S)`$ 의 정확식과 근사식을 비교한다 ([7.3](#73-effect-of-sample-size)).
4. **분산 감소율과 표준편차 감소율**: 표준편차들의 분산 감소율을 바꾸며 SD of SD 의 감소율을 본다 ([9.2](#92-variability-reduction-metrics)).
