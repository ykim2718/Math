# Variance Reduction and Percentile NU Prediction Error
Version 4 | Created: 2026-12-17 | Updated: 2026-12-17 07:34 UTC

- [1. Purpose](#1-purpose)
- [2. Summary](#2-summary)
- [3. Notation](#3-notation)
    - [3.1. Non-Uniformity](#31-non-uniformity)
    - [3.2. Prediction Error](#32-prediction-error)
    - [3.3. Percentile Absolute Prediction Error](#33-percentile-absolute-prediction-error)
- [4. Predicted Thickness Variance Reduction](#4-predicted-thickness-variance-reduction)
    - [4.1. Variance Reduction Ratio](#41-variance-reduction-ratio)
    - [4.2. NU Prediction Error](#42-nu-prediction-error)
    - [4.3. Percentile Absolute Prediction Error](#43-percentile-absolute-prediction-error)
    - [4.4. Implications](#44-implications)
- [5. NU Prediction Error Variance Reduction](#5-nu-prediction-error-variance-reduction)
    - [5.1. Variance Reduction Ratio](#51-variance-reduction-ratio)
    - [5.2. Proportional Error Reduction](#52-proportional-error-reduction)
    - [5.3. Percentile Error Reduction](#53-percentile-error-reduction)
    - [5.4. Quantitative Relationship](#54-quantitative-relationship)
- [6. Applicability and Limitations](#6-applicability-and-limitations)
- [7. Conclusion](#7-conclusion)
- [Appendix A. Terminology](#appendix-a-terminology)
- [Appendix B. Derivation](#appendix-b-derivation)

## 1. Purpose

**Problem Statement**:

- Baseline Model 대비 Improved Model 의 분산 감소율 (Variance Reduction Ratio, VRR) 이 NU 절대예측오차의 $q$th Percentile ($P_q$) 을 얼마나 줄이는지 정해져 있지 않다.

**Goal**:

1. VRR 과 $P_q$ 절대예측오차 사이의 수학적 관계를 정립한다. $q$ 는 P90, P95, P99 등 임의의 Percentile 수준이다.
2. 분산 감소 대상을 아래 두 가지로 나누어 각각의 관계를 구한다.
    - Predicted Thickness Variance: 웨이퍼 내 예측 두께의 분산
    - NU Prediction Error Variance: 웨이퍼 간 NU 예측오차의 분산

**Non-Goal**:

- VRR 의 정의와 APC 지표로서의 선정 근거는 다루지 않으며, [APC Performance Metrics](../APC%20Performance%20Metrics/apc-performance-metrics-ko.md) 를 따른다.
- Uniformity index 의 정의와 해석은 다루지 않으며, [The Wafer Uniformity Index](../Uniformity/wafer-uniformity-index-ko.md) 를 따른다.
- Percentile 수준 $q$ 의 선정 근거는 다루지 않는다.

## 2. Summary

1. 예측 두께의 분산 감소는 NU 예측오차 감소를 보장하지 않는다.
    - Baseline Model 이 NU 를 과소예측하는 웨이퍼에서는 분산 감소가 절대예측오차를 키운다.
    - Baseline $P_q$ 와 VRR 만으로 Improved Model 의 $P_q$ 를 정할 수 없다.
2. NU 예측오차가 모든 웨이퍼에서 같은 비율로 축소되면, $P_q$ 감소율은 $q$ 에 관계없이 $r_{P_q} = 1 - \sqrt{1 - r}$ 이다.
    - Variance 50% 감소는 $P_q$ 29.29% 감소, Variance 75% 감소는 $P_q$ 50.00% 감소와 같다.
    - 감소율은 $q$ 에 관계없이 같지만, 감소량 $\Delta E^q$ 는 $E^q_{\mathrm{base}}$ 에 비례하므로 $q$ 마다 다르다.
    - 이 관계는 비례 축소를 가정한 조건부 관계이며, 실제 성능은 N 개 웨이퍼의 $P_q$ 를 직접 계산하여 검증한다.

## 3. Notation

Table 1. Symbols

| Symbol                              | Meaning                                     |
| :---------------------------------: | :-----------------------------------------: |
| $N$                                 | 웨이퍼 개수                                 |
| $\mu$                               | 웨이퍼 내 평균 두께                         |
| $\sigma$                            | 웨이퍼 내 두께 표준편차                     |
| $\sigma_{\mathrm{pred,base}}$       | Baseline Model 웨이퍼 내 예측 두께 표준편차 |
| $\sigma_{\mathrm{pred,model}}$      | Improved Model 웨이퍼 내 예측 두께 표준편차 |
| $NU_{\mathrm{true}}$                | 실측 NU                                     |
| $NU_{\mathrm{pred,base}}$           | Baseline Model 예측 NU                      |
| $NU_{\mathrm{pred,model}}$          | Improved Model 예측 NU                      |
| $e_{\mathrm{base}}$                 | Baseline Model NU 예측오차                  |
| $e_{\mathrm{model}}$                | Improved Model NU 예측오차                  |
| $q$                                 | Percentile 수준 (P90 이면 90, P95 이면 95)  |
| $P_q(\cdot)$                        | $q$th Percentile                            |
| $E^q_{\mathrm{base}}$               | Baseline Model $P_q$ 절대예측오차           |
| $E^q_{\mathrm{model}}$              | Improved Model $P_q$ 절대예측오차           |
| $\Delta E^q$                        | $P_q$ 절대예측오차 변화량                   |
| $r$                                 | Variance Reduction Ratio                    |
| $r_{P_q}$                           | $P_q$ 절대예측오차 감소율                   |

### 3.1. Non-Uniformity

```math
NU = \frac{\sigma}{\mu} \times 100\% \hspace{19em} (1)
```

### 3.2. Prediction Error

```math
e_{\mathrm{base}} = NU_{\mathrm{pred,base}} - NU_{\mathrm{true}} \hspace{19em} (2)
```

```math
e_{\mathrm{model}} = NU_{\mathrm{pred,model}} - NU_{\mathrm{true}} \hspace{19em} (3)
```

$e > 0$ 은 과대예측, $e < 0$ 은 과소예측이다.

### 3.3. Percentile Absolute Prediction Error

N 개 웨이퍼의 절대예측오차에 대한 $q$th Percentile 로 정의한다.

```math
E^q_{\mathrm{base}} = P_q\left( \left| e_{\mathrm{base}} \right| \right) \hspace{19em} (4)
```

```math
E^q_{\mathrm{model}} = P_q\left( \left| e_{\mathrm{model}} \right| \right) \hspace{19em} (5)
```

## 4. Predicted Thickness Variance Reduction

### 4.1. Variance Reduction Ratio

분산 감소 대상을 개별 웨이퍼의 예측 두께 분산으로 정의한다.

```math
r = 1 - \frac{\sigma^2_{\mathrm{pred,model}}}{\sigma^2_{\mathrm{pred,base}}} \hspace{19em} (6)
```

### 4.2. NU Prediction Error

Baseline Model 과 Improved Model 의 예측 평균 두께가 같다고 가정하면, 식 (1), (6) 에서 아래를 얻는다.

```math
NU_{\mathrm{pred,model}} = \sqrt{1 - r}\, NU_{\mathrm{pred,base}} \hspace{19em} (7)
```

식 (2), (3), (7) 에서 (유도는 [Appendix B](#appendix-b-derivation)),

```math
e_{\mathrm{model}} = \sqrt{1 - r}\, e_{\mathrm{base}} + \left( \sqrt{1 - r} - 1 \right) NU_{\mathrm{true}} \hspace{19em} (8)
```

예측오차 변화량은 아래이다.

```math
e_{\mathrm{model}} - e_{\mathrm{base}} = \left( \sqrt{1 - r} - 1 \right) \left( e_{\mathrm{base}} + NU_{\mathrm{true}} \right) \hspace{19em} (9)
```

### 4.3. Percentile Absolute Prediction Error

식 (8) 을 개별 웨이퍼에 적용한 뒤 N 개 웨이퍼에 대한 $P_q$ 를 계산한다.

```math
E^q_{\mathrm{model}} = P_q\left( \left| \sqrt{1 - r}\, e_{\mathrm{base}} + \left( \sqrt{1 - r} - 1 \right) NU_{\mathrm{true}} \right| \right) \hspace{19em} (10)
```

### 4.4. Implications

- 예측 두께의 분산 감소가 NU 예측오차 감소를 보장하지 않는다.
- Baseline Model 이 NU 를 과소예측하는 경우 ($e_{\mathrm{base}} < 0$), 예측 두께의 분산 감소는 절대예측오차를 증가시킨다.
- Baseline $P_q$ 와 VRR 만으로 Improved Model 의 $P_q$ 를 결정할 수 없다.
- 개별 웨이퍼의 실측 NU, 예측오차, 분산 감소율이 필요하다.

## 5. NU Prediction Error Variance Reduction

### 5.1. Variance Reduction Ratio

분산 감소 대상을 N 개 웨이퍼의 NU 예측오차 분산으로 정의한다.

```math
r = 1 - \frac{\mathrm{Var}(e_{\mathrm{model}})}{\mathrm{Var}(e_{\mathrm{base}})} \hspace{19em} (11)
```

표준편차의 관계는 아래이다.

```math
\sigma_{e,\mathrm{model}} = \sqrt{1 - r}\, \sigma_{e,\mathrm{base}} \hspace{19em} (12)
```

### 5.2. Proportional Error Reduction

모든 웨이퍼의 NU 예측오차가 같은 비율로 축소된다고 가정한다.

```math
e_{\mathrm{model}} = \sqrt{1 - r}\, e_{\mathrm{base}} \hspace{19em} (13)
```

Percentile 의 양의 스케일 변환 특성은 모든 $q$ 에 같이 적용되므로 (유도는 [Appendix B](#appendix-b-derivation)),

```math
E^q_{\mathrm{model}} = \sqrt{1 - r}\, E^q_{\mathrm{base}} \hspace{19em} (14)
```

### 5.3. Percentile Error Reduction

$P_q$ 절대예측오차 변화량은 아래이다.

```math
\Delta E^q = E^q_{\mathrm{model}} - E^q_{\mathrm{base}} = E^q_{\mathrm{base}} \left( \sqrt{1 - r} - 1 \right) \hspace{19em} (15)
```

$P_q$ 절대예측오차 감소율은 아래이다.

```math
r_{P_q} = 1 - \frac{E^q_{\mathrm{model}}}{E^q_{\mathrm{base}}} = 1 - \sqrt{1 - r} \hspace{19em} (16)
```

### 5.4. Quantitative Relationship

식 (12), (16) 에서 표준편차 감소율과 $P_q$ 감소율은 같고, $q$ 에 관계없다.

Table 2. Percentile reduction for a given variance reduction

| Variance 감소율 | 표준편차 감소율 | P90 감소율 | P95 감소율 | P99 감소율 | Model $P_q$ / Baseline $P_q$ |
| :-------------: | :-------------: | :--------: | :--------: | :--------: | :--------------------------: |
| 10%             | 5.13%           | 5.13%      | 5.13%      | 5.13%      | 0.9487                       |
| 20%             | 10.56%          | 10.56%     | 10.56%     | 10.56%     | 0.8944                       |
| 30%             | 16.33%          | 16.33%     | 16.33%     | 16.33%     | 0.8367                       |
| 40%             | 22.54%          | 22.54%     | 22.54%     | 22.54%     | 0.7746                       |
| **50%**         | **29.29%**      | **29.29%** | **29.29%** | **29.29%** | **0.7071**                   |
| 60%             | 36.75%          | 36.75%     | 36.75%     | 36.75%     | 0.6325                       |
| 70%             | 45.23%          | 45.23%     | 45.23%     | 45.23%     | 0.5477                       |
| 75%             | 50.00%          | 50.00%     | 50.00%     | 50.00%     | 0.5000                       |
| 80%             | 55.28%          | 55.28%     | 55.28%     | 55.28%     | 0.4472                       |
| 90%             | 68.38%          | 68.38%     | 68.38%     | 68.38%     | 0.3162                       |

계산 예: $q = 95$, $r = 52\%$, $E^{95}_{\mathrm{base}} = 2.620\%p$ 이면 식 (14)–(16) 에서 아래 Table 3 이다.

Table 3. Worked example for P95

| Item                        | Value     |
| :-------------------------: | :-------: |
| Baseline P95                | 2.620%p   |
| Model P95                   | 1.815%p   |
| P95 Error Reduction         | 0.805%p   |
| P95 Error Reduction Ratio   | 30.72%    |

감소율 30.72% 는 P90, P99 에서도 같지만, 감소량은 식 (15) 에 따라 각 $q$ 의 $E^q_{\mathrm{base}}$ 에 비례한다.

식 (14), (16) 을 그리면 아래 Fig 1 이다.

<img src="variance-reduction-percentile-error-ko_fig/variance-reduction-percentile-error.svg" width="800" style="max-width: 100%;" alt="Fig 1">

Fig 1. Percentile absolute prediction error under proportional error reduction

- (a) 회색 점선은 개선이 없는 경우 ($y = x$) 이고, 실선은 $r = 25\%$, $50\%$, $75\%$ 에서 식 (14) 의 기울기 $\sqrt{1 - r}$ 인 직선이다.
- (a) 검은 점선과 두 점은 Table 3 의 계산 예 ($r = 52\%$, $E^{95}_{\mathrm{base}} = 2.620\%p$) 이며, 빨간 세로선이 감소량 $0.805\%p$ 이다.
- (b) 식 (16) 의 $r_{P_q}$ 는 $r$ 보다 항상 작고, $r = 50\%$ 에서 29.29%, $r = 75\%$ 에서 50.00% 이다.
- Fig 1 은 같은 folder 의 [src/variance_reduction_percentile_figure.py](src/variance_reduction_percentile_figure.py) 로 그린다. `python3 src/variance_reduction_percentile_figure.py --output-folder variance-reduction-percentile-error-ko_fig` 로 실행하며, numpy 와 matplotlib 이 필요하다.
- P95 ($q = 95$) 기준으로 $r$, $E^{95}_{\mathrm{base}}$ 를 바꾸며 $E^{95}_{\mathrm{model}}$ 과 감소량, 감소율을 보는 interactive chart 는 [variance-reduction-percentile-error.html](variance-reduction-percentile-error.html) 이며, GitHub Pages 의 [https://ykim2718.github.io/Math/SPC/Variance-Reduction-Percentile-Error/variance-reduction-percentile-error.html](https://ykim2718.github.io/Math/SPC/Variance-Reduction-Percentile-Error/variance-reduction-percentile-error.html) 로 연다.

## 6. Applicability and Limitations

Table 4. Comparison of the two variance reduction targets

| 구분                                        | Predicted Thickness Variance Reduction | NU Prediction Error Variance Reduction |
| :-----------------------------------------: | :------------------------------------: | :------------------------------------: |
| 분산 감소 대상                              | 웨이퍼 내 예측 두께                    | 웨이퍼 간 NU 예측오차                  |
| 목적                                        | 예측 두께 산포 감소                    | NU 예측오차 산포 감소                  |
| $P_q$ 감소 보장                             | 불가능                                 | 비례 축소 조건에서 가능                |
| 개별 웨이퍼 실측 NU 필요                    | 필요                                   | 비례 축소 조건에서 불필요              |
| Baseline $P_q$ 와 VRR 만으로 Model $P_q$ 산출 | 불가능                                 | 비례 축소 조건에서 가능                |
| $q$ 별 감소율                               | $q$ 마다 다를 수 있음                  | 비례 축소 조건에서 $q$ 에 무관         |

분산 감소율만으로는 예측오차 분포의 Bias, Skewness, Tail 특성의 변화를 설명할 수 없다. 따라서 비례 축소 조건이 성립하지 않으면 $P_q$ 감소율을 일반적으로 결정할 수 없고, 실제 모델에서는 P90, P95, P99 의 감소율도 서로 다를 수 있다.

## 7. Conclusion

NU 예측오차가 비례적으로 축소되는 경우, VRR 과 $P_q$ 절대예측오차 감소율의 관계는 $q$ 에 관계없이 식 (16) 이다.

```math
r_{P_q} = 1 - \sqrt{1 - r} \hspace{19em} (17)
```

반대로 목표 $P_q$ 감소율에 필요한 VRR 은 아래이다.

```math
r = 1 - \left( 1 - r_{P_q} \right)^2 \hspace{19em} (18)
```

- Variance 50% 감소 → $P_q$ 절대예측오차 29.29% 감소
- Variance 75% 감소 → $P_q$ 절대예측오차 50.00% 감소

이는 NU 예측오차의 비례 축소를 가정한 조건부 관계이며, 실제 모델 성능은 N 개 웨이퍼의 $P_q$ 절대예측오차를 직접 계산하여 검증한다.

---

## Appendix A. Terminology

- **NU**: Non-Uniformity. 웨이퍼 내 두께 표준편차를 평균 두께로 나눈 값.
- **$P_q$**: $q$th Percentile. P90, P95, P99 는 각각 $q = 90, 95, 99$.
- **VRR**: Variance Reduction Ratio. Baseline 대비 분산 감소율.
- **%p**: Percentage point. NU (%) 의 절대 차이 단위.

## Appendix B. Derivation

**식 (7)**. 예측 평균 두께 $\mu_{\mathrm{pred}}$ 가 두 모델에서 같으면, 식 (1), (6) 에서

```math
\frac{NU_{\mathrm{pred,model}}}{NU_{\mathrm{pred,base}}} = \frac{\sigma_{\mathrm{pred,model}}}{\sigma_{\mathrm{pred,base}}} = \sqrt{1 - r}
```

**식 (8)**. 식 (2) 에서 $NU_{\mathrm{pred,base}} = e_{\mathrm{base}} + NU_{\mathrm{true}}$ 이므로, 식 (3), (7) 에서

```math
e_{\mathrm{model}} = \sqrt{1 - r} \left( e_{\mathrm{base}} + NU_{\mathrm{true}} \right) - NU_{\mathrm{true}} = \sqrt{1 - r}\, e_{\mathrm{base}} + \left( \sqrt{1 - r} - 1 \right) NU_{\mathrm{true}}
```

**식 (14)**. $c = \sqrt{1 - r} \geq 0$ 이면 $\left| c\, e \right| = c \left| e \right|$ 이고, 양의 상수배는 순서를 보존하므로 모든 $q$ 에 대해 $P_q(c \left| e \right|) = c\, P_q(\left| e \right|)$ 이다.

**식 (18)**. 식 (17) 에서 $\sqrt{1 - r} = 1 - r_{P_q}$ 의 양변을 제곱한다.
