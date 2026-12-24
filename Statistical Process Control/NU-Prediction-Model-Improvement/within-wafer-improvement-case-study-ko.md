# NU Prediction Model Improvement: Case Study of Within-Wafer Improvement
Version 270 | Created: 2026-12-24 | Updated: 2026-12-24 19:28 UTC<br>
총 291 줄 | 읽기 약 20 분 | 이해 약 1.5 시간 (이공계 학부 4학년 기준)

- [1. Purpose](#1-purpose)
- [2. Conclusion](#2-conclusion)
- [3. Notation](#3-notation)
- [4. Assumptions](#4-assumptions)
- [5. Standard Deviation Prediction Error Reduction](#5-standard-deviation-prediction-error-reduction)
- [6. NU APE as a Function of the Reduction Rate](#6-nu-ape-as-a-function-of-the-reduction-rate)
- [7. Reduction Rate Minimizing the NU APE Quantile](#7-reduction-rate-minimizing-the-nu-ape-quantile)
- [8. NU Upper Bound at the Target Standard Deviation Ratio](#8-nu-upper-bound-at-the-target-standard-deviation-ratio)
- [9. Worked Example](#9-worked-example)
    - [9.1 NU APE Quantile over the Reduction Rate](#91-nu-ape-quantile-over-the-reduction-rate)
    - [9.2 Minimizing Reduction Rate](#92-minimizing-reduction-rate)
    - [9.3 NU Upper Bound](#93-nu-upper-bound)
- [References](#references)
- [Appendix A. Terminology](#appendix-a-terminology)
    - [A.1 Glossary](#a1-glossary)
    - [A.2 Abbreviations](#a2-abbreviations)
    - [A.3 Symbol Pronunciation](#a3-symbol-pronunciation)

## 1. Purpose

**Problem Statement**:

- NU 예측 model 에서 Within-Wafer 예측 성능만 개선할 때, 표준편차 RPE 를 더 줄이면 NU APE $q$ 분위수도 늘 줄어드는지 알 수 없다.

**Goal**:

1. Within-Wafer 예측 성능만 개선되는 가상 시나리오에서, 표준편차 RPE 를 더 줄이면 NU APE $q$ 분위수도 늘 줄어드는지 가린다.
2. 같은 시나리오에서, NU APE $q$ 분위수를 가장 작게 하는 표준편차 RPE 의 감소율을 정한다.
3. NU Accuracy Improvement 를 위해 목표 표준편차 비에 따른 NU Upper Bound 를 구한다.

**Non-Goal**:

- 평균 두께의 예측 개선.
- NU 예측 개선의 판정과 요인 분해. 이 내용은 NU Prediction Model Improvement [[1](#ref-1)] 에 있다.
- 실제 model 의 검증.

## 2. Conclusion

1. 표준편차 RPE 를 더 줄인다고 NU APE $q$ 분위수가 늘 줄지는 않는다 ([꼭지 7](#7-reduction-rate-minimizing-the-nu-ape-quantile)).
    - 가정한 분포의 data 에서 NU APE 95 % 분위수는 감소율 91.6 % 에서 0.2322 %p 이고, 감소율 100 % 에서는 0.2529 %p 로 더 크다 ([Fig 1](#fig-1)).
2. NU APE $q$ 분위수를 가장 작게 하는 감소율은 $q$ 에 따라 다를 수 있으며, 격자 탐색으로 근사한다 ([식 (8)](#eq-8)).
    - 가정한 분포의 data 에서 NU APE 95 % 분위수를 가장 작게 하는 감소율은 91.6 % 이다 ([Fig 1](#fig-1)).
3. 목표 표준편차 비에 따른 NU Upper Bound 는 $T(\kappa)$ 이며, 표준편차 비를 줄인다고 늘 줄지는 않는다 ([식 (11)](#eq-11)).
    - 가정한 분포의 data 에서 감소율이 91.6 % 인 Proposed Model 의 NU Upper Bound 는 현재 표준편차 비 0.9919 에서 0.2898 %p 로 가장 작고, 표준편차 비를 0.8 과 0.6 으로 줄이면 0.415 %p 와 0.5652 %p 로 커진다 ([Table 2](#table-2)).

## 3. Notation

Table 1. Symbols

| Symbol                       | Meaning                                                                             |
| :--------------------------: | :---------------------------------------------------------------------------------: |
| $M$                          | sample wafer 수                                                                     |
| $i$                          | wafer index, $1 \le i \le M$                                                        |
| $m \in \lbrace b, p \rbrace$ | Baseline 또는 Proposed Model                                                        |
| $NU_{i,\mathrm{true}}$       | wafer $i$ 의 실측 NU, $NU_{i,\mathrm{true}} \gt 0$                                  |
| $e_{\mu,i}^{(m)}$            | wafer $i$ 의 평균 두께 RPE, $e_{\mu,i}^{(m)} \gt -1$                                |
| $e_{\sigma,i}^{(m)}$         | wafer $i$ 의 표준편차 RPE, $e_{\sigma,i}^{(m)} \ge -1$                              |
| $e_{\mu,i}$                  | wafer $i$ 의 평균 두께 RPE (두 model 공통)                                          |
| $E_i^{(m)}$                  | wafer $i$ 의 NU APE                                                                 |
| $Q_q$                        | $q$ 분위수 연산자, $0 \le q \le 1$, 선형 보간 (Hyndman–Fan type 7 [[2](#ref-2)])    |
| $D^{(m)}$                    | NU APE $q$ 분위수                                                                   |
| $R_\sigma$                   | 표준편차 RPE 감소율 (모든 wafer 공통)                                               |
| $k_i$                        | wafer $i$ 의 오차 비율 $e_{\mu,i} / e_{\sigma,i}^{(b)}$, $e_{\sigma,i}^{(b)} \ne 0$ |
| $R_{\sigma,i}^{\ast}$        | wafer $i$ 의 NU APE 를 최소화하는 $R_\sigma$                                        |
| $R_{\sigma,q}^{\ast}$        | $D^{(p)}$ 를 최소화하는 $R_\sigma$                                                  |
| $m_\mu$                      | Baseline Model 의 $e_{\mu,i}$ 분포의 평균                                           |
| $s_\mu$                      | Baseline Model 의 $e_{\mu,i}$ 분포의 표준편차                                       |
| $m_\sigma$                   | Baseline Model 의 $e_{\sigma,i}^{(b)}$ 분포의 평균                                  |
| $s_\sigma$                   | Baseline Model 의 $e_{\sigma,i}^{(b)}$ 분포의 표준편차                              |
| $\sigma_i$                   | wafer $i$ 의 실측 두께 표준편차, $\sigma_i \gt 0$                                   |
| $\bar{\sigma}$               | $\sigma_i$ 의 wafer 평균                                                            |
| $`\hat{\sigma}_i^{(p)}`$     | wafer $i$ 의 예측 두께 표준편차 $`\sigma_i ( 1 + e_{\sigma,i}^{(p)} )`$             |
| $`\bar{\hat{\sigma}}^{(p)}`$ | $`\hat{\sigma}_i^{(p)}`$ 의 wafer 평균                                              |
| $\kappa^{(p)}$               | 현재 표준편차 비, $\kappa^{(p)} \gt 0$                                              |
| $\kappa$                     | 목표 표준편차 비, $0 \le \kappa \le \kappa^{(p)}$                                   |
| $e_{\sigma,i}(\kappa)$       | 표준편차 비가 $\kappa$ 일 때 wafer $i$ 의 표준편차 RPE                              |
| $T(\kappa)$                  | 표준편차 비가 $\kappa$ 일 때의 NU Upper Bound, $T(\kappa) \ge 0$                    |

수식의 NU 와 오차는 비율로 계산하고, 그림과 수치는 100 을 곱해 % 와 %p 로 적는다. 특수 기호를 읽는 법은 [Appendix A.3](#a3-symbol-pronunciation) 에 있다.

## 4. Assumptions

- 평균 두께 RPE 가 고정된 개선 시나리오를 가정한다.

<a id="eq-1"></a>

```math
e_{\mu,i}^{(p)} = e_{\mu,i}^{(b)} = e_{\mu,i} \hspace{19em} (1)
```

- 모든 wafer 에 같은 $R_\sigma$ 를 쓰는 가상 시나리오이며, 실제 model 에서 성립한다는 보장은 없다.
- 표준편차 RPE 는 반대 부호로 전환되지 않는다 ($0 \le R_\sigma \le 1$).
- 모든 wafer 의 실측 평균 두께는 같다. 그러면 $\sigma_i$ 는 $NU_{i,\mathrm{true}}$ 에 비례하므로, 실측 두께 없이 실측 NU 로 표준편차 비와 NU Upper Bound 를 계산할 수 있다.
- 표준편차 비를 줄일 때 모든 wafer 의 $`\hat{\sigma}_i^{(p)}`$ 는 그 평균 쪽으로 같은 비율 $`\kappa / \kappa^{(p)}`$ 로 좁아지고, 그 평균과 평균 두께 RPE 는 바뀌지 않는다. 이 가상 조건은 [[1](#ref-1)] 의 6.8 에서 가져온 것이며, model 의 개선 방법이 아니다.

## 5. Standard Deviation Prediction Error Reduction

$e_{\sigma,i}^{(b)} \ne 0$ 인 wafer 에서 $R_\sigma$ 는 아래 감소율이다.

<a id="eq-2"></a>

```math
R_\sigma := 1 - \frac{\left| e_{\sigma,i}^{(p)} \right|}{\left| e_{\sigma,i}^{(b)} \right|} \hspace{19em} (2)
```

표준편차 RPE 의 부호는 바뀌지 않으므로 ([꼭지 4](#4-assumptions)), 식 (2) 를 $e_{\sigma,i}^{(p)}$ 에 대해 풀면 아래이다. $e_{\sigma,i}^{(b)} = 0$ 인 wafer 에도 이 식을 써서 개선 시나리오를 정한다.

<a id="eq-3"></a>

```math
e_{\sigma,i}^{(p)} = (1 - R_\sigma)\, e_{\sigma,i}^{(b)}, \quad R_\sigma \in [0, 1] \hspace{19em} (3)
```

## 6. NU APE as a Function of the Reduction Rate

NU APE 는 두 RPE 로 식 (4) 처럼 적힌다. 유도는 [[1](#ref-1)] 의 Appendix B.1 에 있다.

<a id="eq-4"></a>

```math
E_i^{(m)} = NU_{i,\mathrm{true}} \left| \frac{e_{\sigma,i}^{(m)} - e_{\mu,i}^{(m)}}{1 + e_{\mu,i}^{(m)}} \right| \hspace{19em} (4)
```

식 (4) 에 식 (1) 과 식 (3) 을 넣으면 wafer $i$ 의 NU APE 는 $R_\sigma$ 의 함수이다.

<a id="eq-5"></a>

```math
E_i(R_\sigma) = NU_{i,\mathrm{true}} \left| \frac{(1 - R_\sigma)\, e_{\sigma,i}^{(b)} - e_{\mu,i}}{1 + e_{\mu,i}} \right| \hspace{19em} (5)
```

$E_i^{(b)} = E_i(0)$, $E_i^{(p)} = E_i(R_\sigma)$ 이며, $e_{\sigma,i}^{(b)} = 0$ 인 wafer 도 포함한다. $D^{(b)}$ 와 $D^{(p)}$ 는 두 값을 식 (6) 에 넣어 구한다.

<a id="eq-6"></a>

```math
D^{(m)} := Q_q \left( {\lbrace E_i^{(m)} \rbrace}_{i=1}^{M} \right) \hspace{19em} (6)
```

## 7. Reduction Rate Minimizing the NU APE Quantile

**표준편차 RPE 를 더 줄인다고 NU APE $q$ 분위수가 늘 줄지는 않는다.** 식 (5) 에서 $k_i \gt 0$ 인 wafer 의 NU APE 는 $R_\sigma$ 가 $\max(0, 1 - k_i)$ 를 넘으면 커지기 때문이다. $R_\sigma$ 의 범위가 $[0, 1]$ 이므로, $e_{\sigma,i}^{(b)} \ne 0$ 인 wafer $i$ 의 NU APE 를 최소화하는 $R_\sigma$ 는 아래이다.

<a id="eq-7"></a>

```math
R_{\sigma,i}^{\ast} := \min\left( 1, \max(0, 1 - k_i) \right) \hspace{19em} (7)
```

NU APE 의 최솟값이 0 인 것은 $1 - k_i \in [0, 1]$ 인 wafer 뿐이다. 그러므로 $D^{(p)}$ 는 0 에 이르지 않을 수 있고, $q$ 가 바뀌면 $Q_q$ 를 정하는 wafer 가 바뀌어 최소점도 달라질 수 있다. 일반적인 단일 닫힌 식을 쓰기 어려우므로, 최소점은 아래로 정의하고 $R_\sigma$ 의 격자 탐색으로 근사한다.

<a id="eq-8"></a>

```math
R_{\sigma,q}^{\ast} := \underset{0 \le R_\sigma \le 1}{\mathrm{arg\,min}}\; D^{(p)} \hspace{19em} (8)
```

## 8. NU Upper Bound at the Target Standard Deviation Ratio

**Proposed Model 의 표준편차 비를 $\kappa$ 로 줄일 때의 NU Upper Bound 는 식 (11) 의 $T(\kappa)$ 이다.** 계산은 [[1](#ref-1)] 의 6.8, 식 (39) 부터 식 (41) 까지를 따른다. 표준편차 비는 $M$ 개 wafer 에서 구한 $`\hat{\sigma}_i^{(p)}`$ 의 표준편차를 $\sigma_i$ 의 표준편차로 나눈 값이고, 현재 값은 아래이다. 식 (9) 의 분자와 분모가 0 이 아니도록, $\sigma_i$ 와 $`\hat{\sigma}_i^{(p)}`$ 는 각각 모든 wafer 에서 같지는 않다고 둔다.

<a id="eq-9"></a>

```math
\kappa^{(p)} := \sqrt{\frac{\sum_{i=1}^{M} \left( \hat{\sigma}_i^{(p)} - \bar{\hat{\sigma}}^{(p)} \right)^2}{\sum_{i=1}^{M} \left( \sigma_i - \bar{\sigma} \right)^2}} \hspace{19em} (9)
```

$`\hat{\sigma}_i^{(p)}`$ 를 그 평균 쪽으로 $`\kappa / \kappa^{(p)}`$ 배로 좁히면, 표준편차 RPE 는 아래이다.

<a id="eq-10"></a>

```math
e_{\sigma,i}(\kappa) := \frac{1}{\sigma_i} \left[ \bar{\hat{\sigma}}^{(p)} + \frac{\kappa}{\kappa^{(p)}} \left( \hat{\sigma}_i^{(p)} - \bar{\hat{\sigma}}^{(p)} \right) \right] - 1 \hspace{19em} (10)
```

$T(\kappa)$ 는 wafer 별 NU APE 상한의 $q$ 분위수이다. 이 상한은 식 (4) 의 분자에 삼각부등식을, 분모에 $`1 + e_{\mu,i} \ge 1 - \lvert e_{\mu,i} \rvert`$ 를 써서 얻으며, $`\lvert e_{\mu,i} \rvert \lt 1`$ 일 때 정의한다.

<a id="eq-11"></a>

```math
T(\kappa) := Q_q \left( {\left\lbrace NU_{i,\mathrm{true}}\, \frac{\left| e_{\sigma,i}(\kappa) \right| + \left| e_{\mu,i} \right|}{1 - \left| e_{\mu,i} \right|} \right\rbrace}_{i=1}^{M} \right) \hspace{19em} (11)
```

GMI 는 $D^{(b)} - T(\kappa)$ 이다. $\kappa$ 를 줄인다고 $T(\kappa)$ 가 늘 줄지는 않는다. $\sigma_i$ 가 $`\bar{\hat{\sigma}}^{(p)}`$ 와 다른 wafer 에서는, $`\hat{\sigma}_i^{(p)}`$ 를 평균 쪽으로 좁히면 표준편차 RPE 의 크기가 커질 수 있기 때문이다.

## 9. Worked Example

가정한 분포의 data 로 구한 Goal 1, 2, 3 의 답은 차례로 [9.1](#91-nu-ape-quantile-over-the-reduction-rate), [9.2](#92-minimizing-reduction-rate), [9.3](#93-nu-upper-bound) 에 있다. 세 계산에 함께 쓰는 test dataset 은 아래이며, $q = 0.95$ 이다.

- Test dataset 은 wafer $i = 1, \dots, M$ ($M = 100$) 이며, 실측 NU 는 2 % 에서 4 % 까지의 균등분포에서 뽑는다. 난수의 seed 는 1 이다.
- Baseline Model 의 RPE 는 $e_{\mu,i} \sim N(m_\mu, s_\mu^2)$, $e_{\sigma,i}^{(b)} \sim N(m_\sigma, s_\sigma^2)$ 에서 뽑는다. $m_\mu$ 는 -3 %, $s_\mu$ 는 3 %, $m_\sigma$ 는 -10 %, $s_\sigma$ 는 10 % 이다.
- 정규분포는 예시를 위한 가정이며 실측 근거는 없다. 예측 평균 두께와 예측 표준편차가 양수가 되도록 -1 이하인 RPE 는 다시 뽑으며, 이 test dataset 에는 다시 뽑은 값이 없다.
- Proposed Model 의 RPE 는 식 (1) 과 식 (3) 으로 구하므로, 아래 결과는 실제 model 의 검증이 아니라 가정한 개선 시나리오의 계산 결과이다.
- Fig 1, Fig 2 와 Table 2 는 같은 folder 의 [src/within_wafer_improvement_case_study_figure.py](src/within_wafer_improvement_case_study_figure.py) 로 계산한다. `python3 src/within_wafer_improvement_case_study_figure.py --output-folder within-wafer-improvement-case-study_fig` 로 실행하며, numpy 와 matplotlib 이 필요하다.

### 9.1 NU APE Quantile over the Reduction Rate

감소율을 91.6 % 에서 100 % 로 늘리면 $D^{(p)}$ 는 0.2322 %p 에서 0.2529 %p 로 커진다. $D^{(p)}$ 를 $R_\sigma$ 에 대해 그리면 아래 Fig 1 이다.

<a id="fig-1"></a>

<img src="within-wafer-improvement-case-study_fig/within-wafer-improvement.svg" width="700" style="max-width: 100%;" alt="Fig 1">

Fig 1. $q$ quantile of the NU APEs of the Proposed Model over the reduction rate $R_\sigma$

Interactive chart 는 [within-wafer-improvement-case-study](https://ykim2718.github.io/Math/Statistical%20Process%20Control/NU-Prediction-Model-Improvement/within-wafer-improvement-case-study.html) 이며, $q$, $M$, 오차 분포, $R_\sigma$ 를 slider 로 바꾸며 $D^{(p)}$ 를 본다. 이 chart 는 자체 난수 표본을 쓰므로 같은 설정에서도 값이 Fig 1 과 다르다.

### 9.2 Minimizing Reduction Rate

$D^{(p)}$ 를 가장 작게 하는 감소율 $R_{\sigma,q}^{\ast}$ 는 91.6 % 이다. 식 (8) 을 $R_\sigma$ 의 0.1 % 간격으로 탐색한 근사값이며, Fig 1 에서 화살표 끝이 닿는 점이다.

### 9.3 NU Upper Bound

$T(\kappa)$ 는 현재 표준편차 비 0.9919 에서 0.2898 %p 로 가장 작고, 0.8 에서는 0.415 %p, 0.6 에서는 0.5652 %p 로 커진다. [9.2](#92-minimizing-reduction-rate) 에서 구한 감소율 91.6 % 의 Proposed Model 에서 표준편차 비를 바꾸며 식 (11) 을 계산하면 아래 Table 2 이다.

<a id="table-2"></a>

Table 2. $T(\kappa)$ and GMI at $R_\sigma = 91.6$ % ($D^{(b)} = 0.7919$ %p)

| $\kappa$         | $T(\kappa)$ (%p) | GMI (%p) |
| :--------------: | :--------------: | :------: |
| 0.9919 (current) | 0.2898           | 0.5021   |
| 0.8              | 0.415            | 0.3769   |
| 0.6              | 0.5652           | 0.2267   |

- 현재 표준편차 비는 식 (9) 로 구한 $`\kappa^{(p)}`$ 이다. 1 보다 작으므로 줄일 과대 산포 (over-dispersion) 가 없다.
- $\kappa$ 를 줄여도 실측 표준편차 $\sigma_i$ 는 그대로이고 예측 표준편차 $`\hat{\sigma}_i^{(p)}`$ 만 바뀐다. $\kappa \lt 1$ 은 wafer 사이에서 예측 표준편차가 실측 표준편차보다 덜 퍼져 있다는 뜻이며, 예측이 개선되었다는 뜻이 아니다.
- $\kappa$ 를 0 부터 $`\kappa^{(p)}`$ 까지 0.001 간격으로 계산해도 $T(\kappa)$ 는 $`\kappa^{(p)}`$ 에서 가장 작다.

표준편차 비를 줄일 때 $T(\kappa)$ 는 커지고 GMI 는 작아지는 이유는 아래 순서이다.

1. 현재 $`\hat{\sigma}_i^{(p)}`$ 는 이미 $\sigma_i$ 에 가깝다. 표준편차 RPE 의 크기는 가장 큰 wafer 에서도 0.02904 이다.
2. 표준편차 비를 줄이면 $`\hat{\sigma}_i^{(p)}`$ 는 $\sigma_i$ 가 아니라 $`\bar{\hat{\sigma}}^{(p)}`$ 쪽으로 옮겨진다. 그래서 실측 NU 가 가장 큰 wafer 의 예측은 더 작아지고, 가장 작은 wafer 의 예측은 더 커진다.
3. 그 결과 표준편차 RPE 의 크기는 100 개 wafer 가운데 $\kappa = 0.8$ 에서 80 개, $\kappa = 0.6$ 에서 88 개가 현재보다 커진다. 그 크기의 wafer 평균은 현재 0.01089, $\kappa = 0.8$ 에서 0.0348, $\kappa = 0.6$ 에서 0.06942 이다.
4. 식 (11) 에서 $`\lvert e_{\mu,i} \rvert`$ 는 그대로이고 $`\lvert e_{\sigma,i}(\kappa) \rvert`$ 만 바뀐다. 이 크기가 커진 wafer 의 NU APE 상한이 커져, 그 95 % 분위수인 $T(\kappa)$ 가 현재보다 $\kappa = 0.8$ 에서 0.1252 %p, $\kappa = 0.6$ 에서 0.2754 %p 커진다.
5. $D^{(b)}$ 는 $\kappa$ 와 무관하므로, GMI 는 $T(\kappa)$ 가 커진 만큼 작아진다.

**예측이 양끝단에서 더 나빠지는 이유는, 표준편차 비를 줄일 때 예측이 옮겨지는 폭이 예측 표준편차의 wafer 평균 $`\bar{\hat{\sigma}}^{(p)}`$ 에서 먼 wafer 일수록 크기 때문이다.** 양끝단은 실측 NU 가 가장 작은 쪽과 가장 큰 쪽이다. $\kappa$ 를 현재 0.9919 에서 0.8 과 0.6 으로 줄인 결과는 아래 Fig 2 이다.

<a id="fig-2"></a>

<img src="within-wafer-improvement-case-study_fig/standard-deviation-ratio-shift.svg" width="900" style="max-width: 100%;" alt="Fig 2">

Fig 2. Move of the predicted standard deviations toward their mean and the resulting RPE sizes at $R_\sigma = 91.6$ %

- (a) 회색 세로선은 예측이 현재 값에서 $\kappa = 0.6$ 의 값까지 옮겨지는 폭이다. 식 (10) 은 모든 wafer 의 $`\hat{\sigma}_i^{(p)}`$ 와 평균의 차이에 같은 비율 $`\kappa / \kappa^{(p)}`$ 를 곱하므로, 폭은 그 차이의 19.34 % ($\kappa = 0.8$) 와 39.51 % ($\kappa = 0.6$) 이고 평균에서 멀수록 크다.
- (b) $\kappa = 0.8$ 과 $\kappa = 0.6$ 에서 표준편차 RPE 의 크기는 가운데보다 양끝단에서 크다. 실측 NU 가 가장 작은 wafer 에서 각각 0.0889 와 0.1891 로 가장 크다.

## References

<a id="ref-1"></a>
[1] yRocket. [NU Prediction Model Improvement](https://github.com/ykim2718/Math/blob/main/Statistical%20Process%20Control/NU-Prediction-Model-Improvement/nu-prediction-model-improvement.md) ([Korean](https://github.com/ykim2718/Math/blob/main/Statistical%20Process%20Control/NU-Prediction-Model-Improvement/nu-prediction-model-improvement-ko.md)). GitHub.<br>
<a id="ref-2"></a>
[2] Hyndman, R. J., & Fan, Y. (1996). [Sample Quantiles in Statistical Packages](https://doi.org/10.1080/00031305.1996.10473566). *The American Statistician*, 50(4), 361–365.

---

## Appendix A. Terminology

### A.1 Glossary

- **%p**: 두 백분율 (%) 의 값을 그대로 뺀 차이.
- **APE**: 예측값에서 실측값을 뺀 값의 절대값.
- **Baseline Model**: 비교의 기준으로 고정한 예측 model.
- **GMI**: $D^{(b)} - T(\kappa)$. 식 (11) 에 쓴 RPE 의 크기를 넘지 않는 Proposed Model 이 보장하는 NU APE $q$ 분위수 감소량의 하한.
- **NU**: 한 wafer 의 두께 표준편차를 평균 두께로 나눈 값. 백분율로 적을 때는 100 을 곱한다.
- **NU Upper Bound**: NU APE $q$ 분위수의 상한. 이 문서에서는 식 (11) 의 $T(\kappa)$ 이다.
- **over-dispersion**: 과대 산포. 표준편차 비가 1 보다 큰 상태.
- **Proposed Model**: Baseline Model 과 비교하는 예측 model.
- **RPE**: 예측값에서 실측값을 뺀 차이를 실측값으로 나눈 값.
- **Within-Wafer**: 한 wafer 안의 변동. 측정 위치에 따라 달라지는 공간 변동 성분.

### A.2 Abbreviations

- **APE**: absolute prediction error (절대예측오차)
- **GMI**: Guaranteed Minimum Improvement (보장 최소 개선량)
- **NU**: Non-Uniformity
- **RPE**: relative prediction error (상대예측오차)

### A.3 Symbol Pronunciation

- $R_{\sigma,q}^{\ast}$: 영어로 "R sigma q star", 한국어로 "알 시그마 큐 스타" 라 읽는다.
- $\kappa$: 영어로 "kappa", 한국어로 "카파" 라 읽는다.
- $\bar{\sigma}$: 영어로 "sigma bar", 한국어로 "시그마 바" 라 읽는다.
- $\in$: 영어로 "element of", 한국어로 "속한다" 라 읽는다.
- $\sim$: 영어로 "is distributed as", 한국어로 "분포를 따른다" 라 읽는다.
- $:=$: 영어로 "is defined as", 한국어로 "로 정의한다" 라 읽는다.
