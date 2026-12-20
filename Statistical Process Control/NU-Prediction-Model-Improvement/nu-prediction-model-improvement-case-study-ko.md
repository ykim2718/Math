# NU Prediction Model Improvement: Case Study

Version 59 | Created: 2026-12-19 | Updated: 2026-12-20 22:00 CST

## 1. Purpose

**Problem Statement**:<br>
NU 예측 모델의 비교와 개선에 대한 정리가 되어 있으나 [[1]](#references), 이를 적용한 예가 없다.

**Goal**:

1. NU 모델 정확도에 영향을 주는 요인을 파악한다.
2. 파악된 요인의 개선방향을 제시한다.
3. Baseline model 대비 Proposed model의 개선요인을 비교한다.

**Non-Goal**:

- 모델을 특정하고 개발 방법의 실체를 제시하지 않는다.

## 2. Summary

1. test 44 웨이퍼 전 $q$ 에서 Proposed 의 $D^{(p)}$ 가 Baseline 의 $D^{(b)}$ 보다 낮다. P95: 2.615 → 1.754 %p ($R$ 32.9 %), P90: 2.249 → 1.066 %p (52.6 %).
2. 개선 요인은 $\sigma$ 예측이다. 각 모델의 대표 NU 오차를 참값 기준 Shapley 분해로 나누면, 평균 기준 $R$ 41.0 % 중 $\sigma$ 기여가 37.6 %, $\mu$ 기여가 3.4 % 이다 (근거: 9).
3. $\mu$ 오차 자체는 크게 줄었으나 ($`\lvert e_\mu\rvert`$ P95 8.43 → 1.63 %) NU 오차에는 거의 영향이 없다. $\sigma$ 를 참값으로 바꾸면 P95 $D^{(p)}$ = 0.043, $\mu$ 를 참값으로 바꾸면 1.715 %p.
4. 꼬리 (P95) 개선이 작은 원인은 고 NU 웨이퍼 (특히 split 90) 에서의 $\sigma$ 과대예측 (over-dispersion, 외삽) 이다 (증거: 7.2).
5. $\sigma$ 선형 재보정만으로 P95 $D^{(p)}$ 1.754 → 0.777 %p (LOOCV, $R$ 70.3 %) 가능 (방법: 8.1).
6. 식 [(E3)](nu-prediction-model-improvement-ko.md#eq-e3) [[1]](#references) 의 비례 가정 $`e^{(p)}_\sigma = (1-R_\sigma)e^{(b)}_\sigma`$ 은 이 데이터에서 성립하지 않는다 ($`e_\sigma`$ 상관 −0.38). Fig E2 의 등가 $`R_\sigma`$ (32.9 %) 는 실측 $\sigma$ 개선율 (P95 16.6 %) 과 다르다 (영향: 6.5).
7. $R$ 의 대부분은 $\sigma$ 개선의 기여이다 (P95: $\sigma$ 기여 30.5 %, $\mu$ 기여 2.4 %, $R$ 32.9 %). $\sigma$ 를 참값으로 두면 P95 $R$ 는 98.4 % 이다 (근거: 9).

## 3. Notations

Table 1. Symbols

| Symbol | Meaning | Unit |
| :--: | :-- | :--: |
| $i$ | test 웨이퍼 index, $1 \le i \le 44$ | - |
| $m$ | model 첨자, $m \in \lbrace b, p\rbrace$. 위첨자 $(m)$ 으로 쓴다 (예: $D^{(m)}$) | - |
| $(b)$, $(p)$ | 위첨자. Baseline, Proposed model 의 값 | - |
| $\mu$, $`\mu_i`$ | 실측 평균 두께 | 두께 |
| $\hat\mu$, $`\hat\mu_i`$ | 예측 평균 두께 | 두께 |
| $\sigma$, $`\sigma_i`$ | 실측 두께 표준편차 | 두께 |
| $\hat\sigma$, $`\hat\sigma_i`$ | 예측 두께 표준편차 | 두께 |
| $NU$, $`NU_{i,\mathrm{true}}`$ | 실측 NU, $`\sigma_i/\mu_i`$ | % |
| $`NU_{\mathrm{pred}}`$ | 예측 NU, $`\hat\sigma_i/\hat\mu_i`$ | % |
| BNU, PNU | Baseline, Proposed 의 예측 NU | % |
| EBNU, EPNU | Baseline, Proposed 의 NU 오차, $\lvert BNU - NU\rvert$, $\lvert PNU - NU\rvert$ | %p |
| $`e_\mu`$, $`e_\sigma`$ | 평균 두께, 두께 표준편차의 상대오차 | - |
| $`E_i`$ | 웨이퍼 $i$ 의 NU 오차 | %p |
| $q$ | percentile 의 확률, $0 \le q \le 1$ | - |
| $`Q_q`$ | $q$ percentile | - |
| $D^{(m)}$, $D^{(b)}$, $D^{(p)}$ | model $m$ 의 NU 오차의 $q$ percentile (대표 NU 오차) | %p |
| $\Delta D$ | $D^{(p)} - D^{(b)}$ | %p |
| $R$ | 대표 NU 오차 감소율 (Table 2) | % |
| $`D_\mu^{(m)}`$, $`D_\sigma^{(m)}`$ | [[1]](#references) 식 [(C1)](nu-prediction-model-improvement-ko.md#eq-c1), [(C2)](nu-prediction-model-improvement-ko.md#eq-c2) 의 모델 $m$ 의 $\mu$ 만, $\sigma$ 만 틀린 경우의 대표 NU 오차 | %p |
| $`\phi_\mu^{(m)}`$, $`\phi_\sigma^{(m)}`$ | [[1]](#references) 식 [(C3)](nu-prediction-model-improvement-ko.md#eq-c3), [(C4)](nu-prediction-model-improvement-ko.md#eq-c4) 의 모델 $m$ 의 $D^{(m)}$ 의 $\mu$, $\sigma$ Shapley 기여 | %p |
| $`R_\sigma`$ | [[1]](#references) 식 [(E2)](nu-prediction-model-improvement-ko.md#eq-e2) 의 표준편차 상대오차 감소율 | % |
| $`R^{\ast}_\sigma`$ | [[1]](#references) 식 [(E11)](nu-prediction-model-improvement-ko.md#eq-e11) 의 $D^{(p)}$ 최소화 $`R_\sigma`$ | % |
| $`\beta_0`$, $`\beta_1`$, $\varepsilon$ | $`e^{(p)}_\sigma`$ 를 $`e^{(b)}_\sigma`$ 로 회귀한 절편, 기울기, 잔차 | - |
| $a$, $b$ | $\sigma$ 선형 재보정의 절편, 기울기 | 두께, - |
| $`\tilde\sigma_i`$, $`\widetilde{NU}_i`$ | 재보정한 예측 두께 표준편차, 예측 NU | 두께, % |
| $k$ | 비율 보정 $k\hat\sigma$ 의 계수 | - |
| $n$ | 구간 또는 split 의 웨이퍼 수 | - |

## 4. Definitions

Table 2. Definitions

| 기호 | 식 | 참조 |
| :-- | :-- | :-- |
| 절대오차 | $\hat\mu - \mu$, $\hat\sigma - \sigma$ (기준값: 실측 $\mu$, $\sigma$, 대상: 예측 $\hat\mu$, $\hat\sigma$, 단위: 두께) | [[1]](#references) 식 [(16)](nu-prediction-model-improvement-ko.md#eq-16), [(17)](nu-prediction-model-improvement-ko.md#eq-17) 의 분자 |
| 상대오차 | 절대오차 / 기준값: $`e_\mu = (\hat\mu - \mu)/\mu = \hat\mu/\mu - 1`$, $`e_\sigma = (\hat\sigma - \sigma)/\sigma = \hat\sigma/\sigma - 1`$ (무차원) | [[1]](#references) 식 [(16)](nu-prediction-model-improvement-ko.md#eq-16), [(17)](nu-prediction-model-improvement-ko.md#eq-17) |
| NU 오차 | $`E_i = NU_{i,\mathrm{true}}\lvert e_\sigma - e_\mu\rvert/(1+e_\mu) = \lvert NU_{\mathrm{pred}} - NU_{\mathrm{true}}\rvert`$ | [[1]](#references) 식 [(11)](nu-prediction-model-improvement-ko.md#eq-11), [(18)](nu-prediction-model-improvement-ko.md#eq-18) |
| $D^{(m)}$ | $`Q_q\{E_i^{(m)}\}`$ (웨이퍼 대응 후 percentile) | [[1]](#references) 식 [(13)](nu-prediction-model-improvement-ko.md#eq-13) |
| $\Delta D$ | $D^{(p)} - D^{(b)}$ (대표 NU 오차 변화량, 음수이면 개선) | [[1]](#references) 식 [(14)](nu-prediction-model-improvement-ko.md#eq-14) |
| $R$ | $1 - D^{(p)}/D^{(b)}$. Baseline 대비 Proposed 의 대표 NU 오차 감소율. $R \gt 0$ 이면 개선, $R = 100$ % 이면 $D^{(p)} = 0$, $D^{(b)} \gt 0$ 일 때만 정의 | [[1]](#references) 식 [(15)](nu-prediction-model-improvement-ko.md#eq-15) |
| 개선율 (일반) | $`1 - Q_q(\text{Proposed 오차})/Q_q(\text{Baseline 오차})`$ (무차원, %) | [[1]](#references) 식 [(15)](nu-prediction-model-improvement-ko.md#eq-15) 의 형태 |
| Shapley (2 요인) | $`\phi_\sigma^{(m)} = \tfrac12[D_\sigma^{(m)} + (D^{(m)} - D_\mu^{(m)})]`$, $`\phi_\mu^{(m)} = \tfrac12[D_\mu^{(m)} + (D^{(m)} - D_\sigma^{(m)})]`$, $`\phi_\mu^{(m)} + \phi_\sigma^{(m)} = D^{(m)}`$ | [[1]](#references) 식 [(C1)](nu-prediction-model-improvement-ko.md#eq-c1)–[(C5)](nu-prediction-model-improvement-ko.md#eq-c5) |

## 5. Dataset

Table 3. Dataset

| 구분 | 내용 |
| :-- | :-- |
| Train | 97 웨이퍼, split 10–50, NU 만 사용 (모델 학습용) |
| Test | 44 웨이퍼, split 70 (15), 80 (22), 90 (7). 실측 $\mu$, $\sigma$, NU |
| Baseline (BMP) | 전 웨이퍼 상수 $\hat\mu$ = 617.13, $\hat\sigma$ = 10.77, BNU = 1.745 % |
| Proposed (PMP) | 웨이퍼별 $\hat\mu$, $\hat\sigma$, PNU = $\hat\sigma/\hat\mu$ |
| 오차 | EBNU = $\lvert BNU - NU\rvert$, EPNU = $\lvert PNU - NU\rvert$ (%p) |
| 파일 | [data/test_actual_and_predictions.csv](data/test_actual_and_predictions.csv): test 44 웨이퍼의 13 점 실측 두께 `p1`–`p13` 과 Proposed 예측 두께 `pred_p1`–`pred_p13`. $\mu$, $\sigma$ 는 13 점의 평균, 표본 표준편차 (ddof = 1). 분석 script 는 [src/nu_case_study_analysis.py](src/nu_case_study_analysis.py). 그림: [src/nu_case_study_figures.py](src/nu_case_study_figures.py) |

## 6. Results

### 6.1 $D^{(m)}$ vs $q$ (%p)

Table 4. $D^{(m)}$ by $q$ (%p)

| $q$ | $D^{(b)}$ | $D^{(p)}$ | $\Delta D$ | $R$ |
| :--: | :--: | :--: | :--: | :--: |
| 0.50 | 0.579 | 0.359 | −0.219 | 37.9 % |
| 0.75 | 1.041 | 0.541 | −0.499 | 48.0 % |
| 0.90 | 2.249 | 1.066 | −1.183 | 52.6 % |
| 0.95 | 2.615 | 1.754 | −0.860 | 32.9 % |
| 0.99 | 3.775 | 2.658 | −1.117 | 29.6 % |
| 평균 | 0.856 | 0.505 | −0.351 | 41.0 % |

<a id="fig-1"></a>

![D^(m) vs q](nu-prediction-model-improvement-case-study_fig/case-study-d-vs-q.svg)

Fig 1. $D^{(m)}$ vs $q$ ([[1]](#references) 식 [(13)](nu-prediction-model-improvement-ko.md#eq-13)). 점은 $q$ = 0.95 의 $D^{(b)}$, $D^{(p)}$.

### 6.2 Relative Errors of $\mu$ and $\sigma$ (%)

Table 5. Relative errors of $\mu$ and $\sigma$ (%)

| 항목 | Baseline | Proposed |
| :-- | :--: | :--: |
| $`e_\mu`$ 평균 / sd | −2.62 / 3.62 | +0.37 / 0.78 |
| $`\lvert e_\mu\rvert`$ P95 | 8.43 | 1.63 |
| $`e_\sigma`$ 평균 / sd | −22.85 / 25.56 | +9.64 / 22.57 |
| $`\lvert e_\sigma\rvert`$ 평균 | 29.3 | 19.2 |

### 6.3 P90 / P95 Stdev and Variance Improvement Rates

Table 6. P90 and P95 improvement rates of stdev and variance errors

<table>
<thead>
<tr><th align="left">기준</th><th align="left">오차 (단위)</th><th align="center">q</th><th align="center">Baseline</th><th align="center">Proposed</th><th align="center">개선율</th></tr>
</thead>
<tbody>
<tr><td rowspan="2">stdev 상대</td><td rowspan="2">|σ̂/σ − 1| (%)</td><td align="center">P90</td><td align="center">54.67</td><td align="center">37.92</td><td align="center">30.6 %</td></tr>
<tr><td align="center">P95</td><td align="center">61.93</td><td align="center">51.65</td><td align="center">16.6 %</td></tr>
<tr><td rowspan="2">stdev 절대</td><td rowspan="2">|σ̂ − σ| (두께)</td><td align="center">P90</td><td align="center">12.99</td><td align="center">6.80</td><td align="center">47.7 %</td></tr>
<tr><td align="center">P95</td><td align="center">17.52</td><td align="center">10.21</td><td align="center">41.7 %</td></tr>
<tr><td rowspan="2">variance 상대</td><td rowspan="2">|σ̂²/σ² − 1| (%)</td><td align="center">P90</td><td align="center">83.25</td><td align="center">74.67</td><td align="center">10.3 %</td></tr>
<tr><td align="center">P95</td><td align="center">85.71</td><td align="center">103.83</td><td align="center">−21.1 %</td></tr>
<tr><td rowspan="2">variance 절대</td><td rowspan="2">|σ̂² − σ²| (두께²)</td><td align="center">P90</td><td align="center">448.81</td><td align="center">244.61</td><td align="center">45.5 %</td></tr>
<tr><td align="center">P95</td><td align="center">684.45</td><td align="center">537.74</td><td align="center">21.4 %</td></tr>
</tbody>
</table>

### 6.4 Fig E2 [[1]](#references) (P95, Measured Baseline Errors with Eq. [(E1)](nu-prediction-model-improvement-ko.md#eq-e1) and [(E3)](nu-prediction-model-improvement-ko.md#eq-e3))

Table 7. Fig E2 values at P95

| 항목 | 값 |
| :-- | :-- |
| $D^{(b)}$ | 2.615 %p |
| $`D^{(p)}(R_\sigma = 100\,\%)`$ | 0.296 %p |
| $`R^{\ast}_\sigma`$ [(E11)](nu-prediction-model-improvement-ko.md#eq-e11) | 89.7 %, $D^{(p)}$ = 0.142 %p |
| 실측 Proposed 의 등가 $`R_\sigma`$ | 32.9 % ($D^{(p)}$ = 1.754) |
| 실측 $\sigma$ 개선율 (P95, 상대) | 16.6 % |

<a id="fig-2"></a>

![P95 D^(p) vs R_sigma](nu-prediction-model-improvement-case-study_fig/case-study-d-vs-r-sigma.svg)

Fig 2. P95 $`D^{(p)}(R_\sigma)`$. Baseline 실측 오차에 [[1]](#references) 식 [(E1)](nu-prediction-model-improvement-ko.md#eq-e1), [(E3)](nu-prediction-model-improvement-ko.md#eq-e3) 를 적용한 곡선, 실측 $D^{(p)}$ 의 등가 $`R_\sigma`$ (◆), 식 [(E11)](nu-prediction-model-improvement-ko.md#eq-e11) 의 $`R^{\ast}_\sigma`$ (●).

### 6.5 Impact When the Proportional Assumption of Eq. [(E3)](nu-prediction-model-improvement-ko.md#eq-e3) Fails

식 [(E3)](nu-prediction-model-improvement-ko.md#eq-e3) [[1]](#references) $`e^{(p)}_{\sigma,i} = (1-R_\sigma)\,e^{(b)}_{\sigma,i}`$ 는 모든 웨이퍼에서 Proposed 의 $\sigma$ 오차가 Baseline 오차와 같은 부호로, 같은 비율 $`(1-R_\sigma)`$ 만큼 축소된다고 가정한다.

Table 8. Measured departures from Eq. [(E1)](nu-prediction-model-improvement-ko.md#eq-e1) and [(E3)](nu-prediction-model-improvement-ko.md#eq-e3)

| 실측 | 값 |
| :-- | :-- |
| corr($`e^{(b)}_\sigma`$, $`e^{(p)}_\sigma`$) | −0.38 (가정: +1) |
| $`e_\sigma`$ 평균 (편향) | Baseline −22.85 %, Proposed +9.64 % (부호 반전) |
| 식 [(E1)](nu-prediction-model-improvement-ko.md#eq-e1) $`e^{(p)}_\mu = e^{(b)}_\mu`$ | 불성립 ($`\lvert e_\mu\rvert`$ P95: 8.43 vs 1.63 %) |

Table 9. Impact of the failed proportional assumption

| 영향 | 내용 |
| :-- | :-- |
| $`R_\sigma`$ 의 비유일성 | 웨이퍼별 비 $`e^{(p)}_{\sigma,i}/e^{(b)}_{\sigma,i}`$ 가 일정하지 않고 부호도 바뀌어, 단일 $`R_\sigma`$ 로 Proposed 를 표현할 수 없다. |
| Fig E2 곡선의 의미 축소 | $`D^{(p)}(R_\sigma)`$ 곡선은 "Baseline 오차를 비례 축소한 가상 모델" 의 성능이며, 실제 Proposed 는 곡선 위에 있지 않다. |
| 등가 $`R_\sigma`$ ≠ 실측 개선율 | 곡선에서 $D^{(p)}$ = 1.754 를 주는 $`R_\sigma`$ = 32.9 % 이나, 실측 $\sigma$ 개선율은 P95 16.6 % (상대), 41.7 % (절대) 로 서로 다르다. |
| $`R^{\ast}_\sigma`$ [(E11)](nu-prediction-model-improvement-ko.md#eq-e11) 해석 불가 | 89.7 % 는 비례 축소 시의 최적점일 뿐, 실제 모델 개선 목표치로 사용할 수 없다. |
| variance 환산 무효 | $`1-(1-R_\sigma)^2`$ 환산은 비례 가정에 의존하므로 사용 불가. 실측 variance 오차로 직접 계산해야 한다 (6.3). |
| 편향 성분 누락 | 부호 반전된 편향 (+9.64 %) 이 꼬리 악화의 주원인인데, 식 [(E3)](nu-prediction-model-improvement-ko.md#eq-e3) 는 편향을 표현하지 못한다. |
| 대안 | 실측 $`e_\sigma`$ 의 percentile 비로 직접 평가 (6.3), Shapley 분해 (9), 또는 일반화 모형 $`e^{(p)}_\sigma = \beta_0 + \beta_1 e^{(b)}_\sigma + \varepsilon`$ 로 편향·축소·잔차를 분리. |

## 7. Causes of the Small Tail Improvement

### 7.1 Summary

Table 10. Causes of the small tail improvement

| 원인 | 근거 |
| :-- | :-- |
| 오차 증폭 | $`E \propto NU_{\mathrm{true}}`$ → 고 NU 웨이퍼가 꼬리 점유 |
| 고 $\sigma$ 과대예측 (over-dispersion) | 7.2 ①–③ |
| 외삽 | 7.2 ④ |
| 이상치 | 20260127_0008: $`e^{(p)}_\sigma`$ = −53.0 % |

EPNU 상위 웨이퍼: 20260127_0023 (split 90, EPNU 3.001, $`e_\sigma`$ +70.2 %), 20260127_0016 (80, 2.203, +34.7 %), 20260127_0022 (90, 1.834, +55.8 %), 20260127_0017 (90, 1.302, +29.3 %), 20260127_0008 (80, 1.173, −53.0 %).

### 7.2 Evidence of $\sigma$ Over-Prediction (Over-Dispersion, Extrapolation)

① 산포 비: 예측 $\sigma$ 의 퍼짐이 실측보다 크다.

Table 11. Dispersion of predicted and measured $\sigma$

| 항목 | $\hat\sigma^{(p)}$ | $\sigma$ (실측) | 비 |
| :-- | :--: | :--: | :--: |
| 평균 | 17.95 | 15.87 | 1.13 |
| 표준편차 | 9.81 | 6.54 | 1.50 |

② 회귀 기울기: $\sigma = 4.60 + 0.627\,\hat\sigma^{(p)}$ ($R^2$ = 0.886). 기울기 < 1 → $\hat\sigma$ 가 클수록 과대예측 폭 증가.

③ $\hat\sigma^{(p)}$ 구간별 편향: 작은 $\sigma$ 는 과소, 큰 $\sigma$ 는 과대예측.

Table 12. Bias by $\hat\sigma^{(p)}$ range

| $\hat\sigma^{(p)}$ 구간 | n | $`e^{(p)}_\sigma`$ 평균 | $\hat\sigma - \sigma$ 평균 |
| :-- | :--: | :--: | :--: |
| < 12 | 13 | −10.2 % | −1.22 |
| 12–20 | 18 | +12.9 % | +1.67 |
| ≥ 20 | 13 | +24.9 % | +5.96 |

④ split 별 (외삽 거리): train split 10–50 에서 멀어질수록 편향·산포 비 증가, 기울기 감소.

Table 13. Bias and dispersion by split

| split | n | 과대예측 웨이퍼 | $`e^{(p)}_\sigma`$ 평균 | sd 비 ($\hat\sigma/\sigma$) | 기울기 ($\sigma$ on $\hat\sigma$) | EPNU P95 (%p) |
| :--: | :--: | :--: | :--: | :--: | :--: | :--: |
| 70 | 15 | 9/15 | +2.2 % | 1.24 | 0.77 | 0.605 |
| 80 | 22 | 15/22 | +6.9 % | 1.43 | 0.67 | 1.155 |
| 90 | 7 | 7/7 | +34.3 % | 1.78 | 0.52 | 2.651 |
| 전체 | 44 | 31/44 | +9.64 % | 1.50 | 0.63 | 1.754 |

## 8. Improvement Methods

Table 14. Improvement methods and P95 $D^{(p)}$

| 방법 | P95 $D^{(p)}$ (%p) | 비고 |
| :-- | :--: | :-- |
| 현재 Proposed | 1.754 | |
| $\sigma$ 선형 재보정 | 0.777 | LOOCV, P99 1.124 |
| split 별 선형 재보정 | 0.876 | LOOCV, P99 0.936 |
| 비율 보정 $k\hat\sigma$ | 1.374 | LOOCV |
| 꼬리 가중 / quantile loss 학습 | — | 학습 목적과 P95 평가 지표 정합 |
| $\log\sigma$ 또는 $\log NU$ 타깃 | — | NU 비례 오차 증폭 억제 |
| split 70–90 영역 train 데이터 추가 | — | 외삽 제거 |

### 8.1 Linear Recalibration of $\sigma$

모델 출력 $\hat\sigma$ 를 실측 $\sigma$ 에 맞추는 사후 보정 (post-hoc calibration) 이다. 모델은 다시 학습하지 않고 출력만 고친다.

Proposed 의 $\hat\sigma$ 에는 두 가지 체계적 오차가 있다 (Table 13).

1. 편향: $\hat\sigma$ 가 평균적으로 실측보다 크다 ($`e^{(p)}_\sigma`$ 평균 +9.64 %, 44 장 중 31 장 과대예측).
2. 과대 분산: 웨이퍼 사이의 $\hat\sigma$ 퍼짐이 실측의 1.50 배이다. $\sigma$ 를 $\hat\sigma$ 에 회귀한 기울기가 0.63 이므로, $\hat\sigma$ 가 1 커질 때 실측 $\sigma$ 는 평균 0.63 만 커진다. 즉 $\hat\sigma$ 가 큰 웨이퍼일수록 실측보다 더 크게 예측한다. 📌

선형 재보정 $\tilde\sigma = a + b\,\hat\sigma$ 는 기울기 $b$ (< 1) 로 퍼짐을 줄이고 절편 $a$ 로 위치를 맞추어 두 오차를 함께 바로잡는다. 이 데이터의 $a$ = 4.60, $b$ = 0.627 (Table 16) 에서 $\hat\sigma$ 가 $a/(1-b) \approx 12.3$ 보다 크면 줄이고 작으면 키우며, 큰 $\hat\sigma$ 일수록 많이 줄인다. 그러므로 NU 오차의 꼬리를 만드는 고 NU 웨이퍼 (7.2) 의 $\sigma$ 과대예측이 주로 바로잡힌다.

Table 15. Steps of the linear recalibration

| 단계 | 내용 |
| :-- | :-- |
| 1. 보정 데이터 | 실측 $`\sigma_i`$ 와 Proposed 예측 $`\hat\sigma_i`$ 가 있는 validation set (test 와 분리) |
| 2. 계수 추정 | OLS: $`\sigma_i = a + b\,\hat\sigma_i + \varepsilon_i`$ |
| 3. 보정 적용 | $`\tilde\sigma_i = a + b\,\hat\sigma_i`$, $`\widetilde{NU}_i = \tilde\sigma_i/\hat\mu_i`$ |
| 4. 평가 | test set 에서 $`D^{(p)} = Q_q\{\lvert\widetilde{NU}_i - NU_i\rvert\}`$ |

Table 16. Recalibration coefficients

| 계수 | 의미 | 이 데이터 값 |
| :-- | :-- | :-- |
| $b$ (< 1) | over-dispersion 축소 | 0.627 (LOOCV 범위 0.601–0.668) |
| $a$ | 편향 보정 | 4.60 (LOOCV 범위 4.04–5.01) |

Table 17. P95 $D^{(p)}$ before and after the recalibration

| 평가 | P95 $D^{(p)}$ (%p) |
| :-- | :--: |
| 보정 전 | 1.754 |
| LOOCV (1 웨이퍼 제외 43 장으로 $a, b$ 추정 후 제외 웨이퍼 예측, 44 회 반복) | 0.777 |
| in-sample (44 장 전체로 추정·평가, 낙관치) | 0.735 |

선형 재보정은 보정 데이터의 $\hat\sigma$ 범위 (5.6–55.7) 안에서 $E[\sigma \mid \hat\sigma] = a + b\,\hat\sigma$ 를 가정한다. 같은 데이터로 이 가정을 확인한 결과는 아래이다.

Table 18. Linearity check of the recalibration

| 검토 | 결과 | 판단 |
| :-- | :-- | :-- |
| 2차항 추가 OLS: $`\sigma_i = a + b\,\hat\sigma_i + c\,\hat\sigma_i^2 + \varepsilon_i`$ | $c$ 의 t = 0.43, $R^2$ 0.886 → 0.887 | 2차항 불필요 |
| LOOCV P95 / P99 $D^{(p)}$ (%p) | 1차 0.777 / 1.124, 2차 0.860 / 1.179 | 1차가 우수 |
| $\hat\sigma$ 사분위 구간별 잔차 평균 | 5.6–11.5: +0.05, 11.8–15.2: −0.38, 15.7–21.6: −0.13, 21.9–55.7: +0.46 | 단조 곡률 없음 |
| $\lvert$잔차$\rvert$ 와 $\hat\sigma$ 의 상관 | 0.31 | 이분산 |
| split 별 기울기 (Table 13) | 0.77 / 0.67 / 0.52 | split 간 기울기 차이 |

- 이 범위에서 1차식에서 벗어난 증거는 없으나, 이분산과 split 간 기울기 차이로 하나의 직선이 모든 웨이퍼에 맞지는 않는다 (split 별 보정, Table 14).
- 상위 사분위 (21.9–55.7) 는 범위가 넓고 웨이퍼가 적어, 높은 $\hat\sigma$ 쪽의 직선 추정이 불안정하다.

Table 19. Cautions for the recalibration

| 주의 | 내용 |
| :-- | :-- |
| 데이터 누설 | 위 수치는 test 44 장으로 계수를 추정했다. 실제 적용 시 별도 validation set 필요. |
| 외삽 | 보정 데이터의 $\hat\sigma$ 범위 밖에서는 선형 보정의 신뢰성 저하. |
| 변형 | split 별 보정 (split 마다 $a, b$), log–log 보정 $\ln\sigma = a + b\ln\hat\sigma$. |

## 9. Effect of $\sigma$ Improvement on $R$

[[1]](#references) 식 [(C1)](nu-prediction-model-improvement-ko.md#eq-c1)–[(C5)](nu-prediction-model-improvement-ko.md#eq-c5) 로 각 모델의 대표 NU 오차 $D^{(m)}$ 를 참값 기준의 $\sigma$ 기여 $`\phi_\sigma^{(m)}`$ 와 $\mu$ 기여 $`\phi_\mu^{(m)}`$ 로 나누면, $R$ 는 [[1]](#references) 식 [(C6)](nu-prediction-model-improvement-ko.md#eq-c6) 으로 두 모델의 기여 차이로 나뉜다.

```math
R = \underbrace{\frac{\phi_\sigma^{(b)} - \phi_\sigma^{(p)}}{D^{(b)}}}_{\sigma\ \text{contribution}} + \underbrace{\frac{\phi_\mu^{(b)} - \phi_\mu^{(p)}}{D^{(b)}}}_{\mu\ \text{contribution}} \hspace{10em} \text{[1] (C6)}
```

- $\sigma$ 기여는 $`\phi_\sigma^{(b)} - \phi_\sigma^{(p)}`$ 를 $D^{(b)}$ 로 나눈 값이며, $\mu$ 기여는 $`\phi_\mu^{(b)} - \phi_\mu^{(p)}`$ 를 $D^{(b)}$ 로 나눈 값이다. 두 기여의 합이 $R$ 이다.

Table 20. Split of each model's error and of $R$ into $\sigma$ and $\mu$ contributions

| $q$ | $D^{(b)}$ (%p) | $`\phi_\sigma^{(b)}`$ (%p) | $`\phi_\mu^{(b)}`$ (%p) | $D^{(p)}$ (%p) | $`\phi_\sigma^{(p)}`$ (%p) | $`\phi_\mu^{(p)}`$ (%p) | $\sigma$ 기여 | $\mu$ 기여 | $R$ |
| :--: | :--: | :--: | :--: | :--: | :--: | :--: | :--: | :--: | :--: |
| 0.50 | 0.579 | 0.542 | 0.037 | 0.359 | 0.361 | −0.001 | 31.3 % | 6.7 % | 37.9 % |
| 0.90 | 2.249 | 2.095 | 0.154 | 1.066 | 1.052 | 0.013 | 46.4 % | 6.3 % | 52.6 % |
| 0.95 | 2.615 | 2.509 | 0.105 | 1.754 | 1.713 | 0.041 | 30.5 % | 2.4 % | 32.9 % |
| 0.99 | 3.775 | 3.636 | 0.139 | 2.658 | 2.607 | 0.051 | 27.2 % | 2.3 % | 29.6 % |
| 평균 | 0.856 | 0.820 | 0.036 | 0.505 | 0.498 | 0.007 | 37.6 % | 3.4 % | 41.0 % |

- 두 모델 모두 대표 NU 오차의 대부분이 $`\phi_\sigma^{(m)}`$ 이다 (P95 $`\phi_\sigma^{(m)} / D^{(m)}`$: Baseline 96.0 %, Proposed 97.7 %).
- $R$ 의 대부분은 $\sigma$ 기여이다. $\sigma$ 기여는 P90 에서 가장 크고 (46.4 %) 꼬리로 갈수록 줄어든다 (P95 30.5 %, P99 27.2 %). 꼬리를 차지하는 고 NU 웨이퍼에서 $\sigma$ 를 과대예측하기 때문이다 (7.2).
- $\mu$ 기여는 모든 $q$ 에서 양수이지만 작다 (2.3–6.7 %). $`\lvert e_\mu\rvert`$ P95 는 8.43 → 1.63 % 로 크게 줄었으나 (Table 5), 두 모델 모두 $`\phi_\mu^{(m)}`$ 가 작기 때문이다.
- $\sigma$ 기여를 variance 기여로 부를 때의 해석은 [Appendix B](#appendix-b-sigma-contribution-and-variance-contribution) 에 있다.

Table 21. P95 $R$ when the $\sigma$ or $\mu$ prediction changes

| Proposed 의 예측 | P95 $D^{(p)}$ (%p) | P95 $R$ |
| :-- | :--: | :--: |
| 현재 | 1.754 | 32.9 % |
| $\mu$ 를 참값으로 | 1.715 | 34.4 % |
| $\sigma$ 를 참값으로 | 0.043 | 98.4 % |
| $\sigma$ 선형 재보정 (LOOCV, 8.1) | 0.777 | 70.3 % |

- Proposed 의 $`\phi_\sigma^{(p)}`$ (P95 1.713 %p) 가 남은 개선 여지이다. P95 에서 $\mu$ 를 참값으로 바꾸어도 $R$ 는 1.5 %p 오르지만, $\sigma$ 를 참값으로 바꾸면 98.4 % 가 된다. $\sigma$ 선형 재보정만으로 P95 $R$ 를 70.3 % 까지 올릴 수 있다.

## References

1. NU Prediction Model Improvement: [https://github.com/ykim2718/Math/blob/main/Statistical%20Process%20Control/NU-Prediction-Model-Improvement/nu-prediction-model-improvement-ko.md](https://github.com/ykim2718/Math/blob/main/Statistical%20Process%20Control/NU-Prediction-Model-Improvement/nu-prediction-model-improvement-ko.md)

## Appendix A. Terminology

- **$`Q_q`$**: $q$ percentile. 44 개 값을 오름차순으로 놓았을 때 아래에서 비율 $q$ 에 해당하는 값.
- **%p**: percentage point. 두 백분율 (%) 의 값을 그대로 뺀 차이.
- **Baseline (BMP)**: 비교의 기준이 되는 예측 model. 모든 웨이퍼에 같은 상수 $\hat\mu$, $\hat\sigma$ 를 예측한다.
- **in-sample**: 계수를 추정한 데이터로 그대로 평가한 결과. 실제 성능보다 낙관적이다.
- **LOOCV**: leave-one-out cross-validation. 웨이퍼 하나를 빼고 나머지로 계수를 추정한 다음 뺀 웨이퍼를 예측하기를 모든 웨이퍼에 대해 반복하는 검증.
- **NU**: Non-Uniformity. 한 웨이퍼의 두께 표준편차를 평균 두께로 나눈 값, $\sigma/\mu$.
- **OLS**: ordinary least squares. 잔차 제곱합을 최소로 하는 선형 회귀.
- **over-dispersion**: 예측값의 퍼짐이 실측값의 퍼짐보다 큰 상태. 여기서는 $\hat\sigma^{(p)}$ 의 표준편차가 실측 $\sigma$ 의 1.50 배이다.
- **P90, P95, P99**: $q$ = 0.90, 0.95, 0.99 인 $`Q_q`$.
- **Proposed (PMP)**: Baseline 과 비교하는 예측 model. 웨이퍼마다 $\hat\mu$, $\hat\sigma$ 를 예측한다.
- **quantile loss**: 특정 percentile 을 맞추도록 과대·과소 오차에 다른 가중을 주는 학습 손실 함수.
- **Shapley 분해**: 여러 요인이 함께 만든 변화를 모든 투입 순서에 대한 한계 기여의 평균으로 요인별로 나누는 방법. 이 문서는 [[1]](#references) Appendix C 의 식 [(C1)](nu-prediction-model-improvement-ko.md#eq-c1)–[(C6)](nu-prediction-model-improvement-ko.md#eq-c6) 를 쓴다.
- **split**: 공정 조건을 달리하여 나눈 웨이퍼 군. 번호 (10–90) 로 구분한다.
- **test set**: model 학습에 쓰지 않고 성능 평가에만 쓰는 데이터. 여기서는 split 70–90 의 44 웨이퍼.
- **train set**: model 학습에 쓰는 데이터. 여기서는 split 10–50 의 97 웨이퍼.
- **validation set**: 학습 후 보정 계수 등을 정하는 데 쓰는, test set 과 분리된 데이터.
- **과대예측, 과소예측**: 예측값이 실측값보다 큰 경우, 작은 경우.
- **꼬리 (tail)**: 웨이퍼별 NU 오차 분포의 상위 percentile (P95, P99) 영역.
- **데이터 누설 (data leakage)**: 평가에 쓸 데이터가 model 이나 보정 계수의 추정에 들어가 성능이 낙관적으로 나오는 현상.
- **등가 $`R_\sigma`$**: [[1]](#references) 의 Fig E2 곡선에서 실측 Proposed 의 $D^{(p)}$ 를 주는 $`R_\sigma`$.
- **비례 가정**: Proposed 의 $\sigma$ 상대오차가 모든 웨이퍼에서 Baseline 오차의 $`(1-R_\sigma)`$ 배라는 [[1]](#references) 식 [(E3)](nu-prediction-model-improvement-ko.md#eq-e3) 의 가정.
- **사후 보정 (post-hoc calibration)**: model 을 바꾸지 않고 출력값만 실측에 맞게 변환하는 보정.
- **선형 재보정**: 실측 $\sigma$ 를 예측 $\hat\sigma$ 에 OLS 로 회귀한 직선으로 $\hat\sigma$ 를 바꾸는 사후 보정.
- **외삽 (extrapolation)**: 학습 데이터의 범위 (split 10–50) 밖 조건 (split 70–90) 에서 예측하는 것.
- **이분산 (heteroscedasticity)**: 회귀 잔차의 분산이 설명변수의 값에 따라 달라지는 성질.
- **이상치 (outlier)**: 다른 웨이퍼와 동떨어진 오차를 보이는 웨이퍼.
- **편향 (bias)**: 오차의 평균이 0 에서 벗어난 정도. 여기서는 $`e_\sigma`$ 의 평균.

## Appendix B. Sigma Contribution and Variance Contribution

Table 20 의 $\sigma$ 기여를 variance 기여로 불러도 값을 $\sigma^2$ 로 바꾸거나 제곱할 필요는 없다. 수치는 그대로이고 이름만 달라진다.

Table B1. Why the $\sigma$ contribution equals the variance contribution

| 근거 | 내용 |
| :-- | :-- |
| 분해 방식 | 기여는 요인 하나를 예측값과 참값 두 상태로 바꾸는 2 요인 Shapley 로 구한다 ([[1]](#references) 식 [(C1)](nu-prediction-model-improvement-ko.md#eq-c1)–[(C5)](nu-prediction-model-improvement-ko.md#eq-c5)). |
| 같은 조작 | $\sigma \gt 0$ 이므로 $\hat\sigma \to \sigma$ 와 $\hat\sigma^2 \to \sigma^2$ 는 같은 조작이다. 따라서 $`D_\mu^{(m)}`$, $`D_\sigma^{(m)}`$, $\phi^{(m)}$ 가 같다. |
| 상대오차 | $`e_{\sigma^2} = (1+e_\sigma)^2 - 1`$ 로 매개변수만 바뀌고 두 끝점 ($`e_\sigma^{(m)}`$ 과 0) 은 같다. Shapley 는 끝점의 값만 쓴다. |
| 제곱하면 | $`\phi_\sigma`$ 를 제곱하면 식 [(C5)](nu-prediction-model-improvement-ko.md#eq-c5) 의 $`\phi_\mu^{(m)} + \phi_\sigma^{(m)} = D^{(m)}`$ 가 성립하지 않고, 단위도 %p² 가 된다. |
| 값이 달라지는 경우 | NU 오차 자체를 분산으로 다시 정의할 때 (예: $\lvert\hat\sigma^2/\hat\mu - \sigma^2/\mu\rvert$) 뿐이며, 이는 식 [(11)](nu-prediction-model-improvement-ko.md#eq-11), [(13)](nu-prediction-model-improvement-ko.md#eq-13) 과 다른 지표이다. |

## Appendix C. Baseline-Independent NU Target of the Proposed Model

이 부록의 결과는 [Fig 2](#fig-2) 의 $`R^{\ast}_\sigma`$ (89.7 %) 보다 작은 $`R_\sigma`$, 즉 $\sigma$ 오차를 줄일수록 $D^{(p)}$ 가 줄어드는 영역의 결과이다 (목표 $T$ = 1.0–0.3 %p 에 필요한 $`r_\sigma`$ 43.6–84.1 %, Table C1). $`R^{\ast}_\sigma`$ 와의 차이는 [C.4](#c4-comparison-with-the-optimal-reduction-rate) 에 있다.

[[1]](#references) 의 $`R_\sigma`$ 는 Baseline 의 $`e_\sigma^{(b)}`$ 를 기준으로 한 감소율이다 (식 [(E2)](nu-prediction-model-improvement-ko.md#eq-e2), [(E3)](nu-prediction-model-improvement-ko.md#eq-e3)). Baseline 없이 Proposed 의 NU 목표 $T$ (%p) 를 정하려면 기준을 Proposed 자신의 오차 (C.1) 나 절대 오차 상한 (C.2) 으로 둔다. 수치는 $q$ = 0.95 이다.

### C.1 Self-Referenced Reduction Rate

$\mu$ 예측은 그대로 두고 $`e_{\sigma,i}^{(p)}`$ 를 모든 웨이퍼에서 같은 비율 $`r_\sigma`$ 만큼 줄이면 ([[1]](#references) 식 [(11)](nu-prediction-model-improvement-ko.md#eq-11), [(13)](nu-prediction-model-improvement-ko.md#eq-13)),

```math
D^{(p)}(r_\sigma) = Q_q\left\lbrace NU_{i,\mathrm{true}} \frac{\lvert (1-r_\sigma)\, e_{\sigma,i}^{(p)} - e_{\mu,i}^{(p)} \rvert}{1 + e_{\mu,i}^{(p)}} \right\rbrace \hspace{6em} \text{(T1)}
```

목표 $T$ 에 필요한 $`r_\sigma`$ 는 $`D^{(p)}(r_\sigma) \le T`$ 인 가장 작은 $`r_\sigma`$ 이다.

Table C1. P95 $D^{(p)}$ by the self-referenced reduction rate $`r_\sigma`$ and the $`r_\sigma`$ required for the target $T$

| $`r_\sigma`$ | $D^{(p)}$ | 비고 |
| :--: | :--: | :-- |
| 0 % | 1.754 %p | 현재 |
| 25 % | 1.322 %p | |
| 43.6 % | 1.0 %p | $T$ = 1.0 %p 에 필요한 $`r_\sigma`$ |
| 50 % | 0.890 %p | |
| 72.6 % | 0.5 %p | $T$ = 0.5 %p 에 필요한 $`r_\sigma`$ |
| 75 % | 0.458 %p | |
| 84.1 % | 0.3 %p | $T$ = 0.3 %p 에 필요한 $`r_\sigma`$ |
| 90 % | 0.199 %p | |
| 100 % | 0.043 %p | $\mu$ 예측오차만 남음 |

- $`D^{(p)}(r_\sigma)`$ 는 $`r_\sigma`$ 에 거의 선형이다. $`r_\sigma`$ = 100 % 의 0.043 %p 는 $\mu$ 예측오차만 남은 값이다 (Table 21 의 $\sigma$ 참값).
- 기준이 현재 Proposed 이므로, 같은 $T$ 라도 모델이 바뀌면 필요한 $`r_\sigma`$ 도 바뀐다.

### C.2 Absolute Error Bound

모든 웨이퍼에서 $`\lvert e_{\sigma,i}\rvert \le \varepsilon_\sigma`$, $`\lvert e_{\mu,i}\rvert \le \varepsilon_\mu`$ 이면 $`E_i \le NU_{i,\mathrm{true}}(\varepsilon_\sigma + \varepsilon_\mu)/(1-\varepsilon_\mu)`$ 이고, $`Q_q`$ 는 단조이므로

```math
D^{(p)} \le \frac{\varepsilon_\sigma + \varepsilon_\mu}{1-\varepsilon_\mu}\, Q_q\lbrace NU_{i,\mathrm{true}}\rbrace \hspace{6em} \text{(T2)}
```

이다. 따라서 $D^{(p)} \le T$ 를 보장하는 $\sigma$ 예측 정확도 사양과, 같은 사양을 분산 상대오차 $`e_{\sigma^2} = (1+e_\sigma)^2 - 1`$ 로 쓴 값은

```math
\varepsilon_\sigma = \frac{T\,(1-\varepsilon_\mu)}{Q_q\lbrace NU_{i,\mathrm{true}}\rbrace} - \varepsilon_\mu, \qquad \varepsilon_{\sigma^2} = 2\varepsilon_\sigma - \varepsilon_\sigma^2 \hspace{6em} \text{(T3)}
```

이다. $`\lvert e_{\sigma^2}\rvert \le \varepsilon_{\sigma^2}`$ 이면 $`\lvert e_\sigma\rvert \le 1 - \sqrt{1-\varepsilon_{\sigma^2}} = \varepsilon_\sigma`$ 이다.

Table C2. Error bounds on every wafer that guarantee P95 $D^{(p)} \le T$ ($`\varepsilon_\mu`$ = 현재 $`\lvert e_\mu^{(p)}\rvert`$ 최대 2.07 %, $`Q_{0.95}\lbrace NU_{i,\mathrm{true}}\rbrace`$ = 4.36 %)

| $T$ (%p) | $`\varepsilon_\sigma`$ | $`\varepsilon_{\sigma^2}`$ |
| :--: | :--: | :--: |
| 1.0 | 20.4 % | 36.6 % |
| 0.5 | 9.2 % | 17.5 % |
| 0.3 | 4.7 % | 9.1 % |

- 현재 Proposed 의 $`\lvert e_\sigma^{(p)}\rvert`$ 는 P95 51.7 %, 최대 70.2 % 이다.
- (T2) 는 모든 웨이퍼에 대한 충분조건이므로 보수적이다. 실제 $D^{(p)}$ 는 상한보다 작다.
- C.1 은 현재 모델에서 줄일 비율을, C.2 는 NU 사양 $T$ 에서 $\mu$, $\sigma$ 예측 정확도 사양을 정할 때 쓴다.

### C.3 Current and Target Levels

Table C3. Current and target levels of the Proposed model (P95)

| 항목 | 현재 | $T$ = 1.0 %p | $T$ = 0.5 %p | $T$ = 0.3 %p |
| :-- | :--: | :--: | :--: | :--: |
| $D^{(p)}$ | 1.754 %p | 1.0 %p | 0.5 %p | 0.3 %p |
| $`r_\sigma`$ (C.1, Table C1) | 0 % | 43.6 % | 72.6 % | 84.1 % |
| $`\lvert e_\sigma^{(p)}\rvert`$ 상한 $`\varepsilon_\sigma`$ (C.2, Table C2) | 최대 70.2 % (P95 51.7 %) | 20.4 % | 9.2 % | 4.7 % |
| $`\lvert e_{\sigma^2}^{(p)}\rvert`$ 상한 $`\varepsilon_{\sigma^2}`$ (C.2, Table C2) | 최대 189.7 % | 36.6 % | 17.5 % | 9.1 % |
| $`\lvert e_\mu^{(p)}\rvert`$ 상한 $`\varepsilon_\mu`$ | 최대 2.07 % | 2.07 % | 2.07 % | 2.07 % |

### C.4 Comparison with the Optimal Reduction Rate

Table C4. $`R^{\ast}_\sigma`$ of [[1]](#references) and $`r_\sigma`$ of C.1

| 항목 | $`R^{\ast}_\sigma`$ ([[1]](#references) 식 [(E11)](nu-prediction-model-improvement-ko.md#eq-e11), 6.4절) | $`r_\sigma`$ (C.1) |
| :-- | :-- | :-- |
| 기준 | Baseline 오차: $`e_\sigma \to (1-R_\sigma)e_\sigma^{(b)}`$, $`e_\mu = e_\mu^{(b)}`$ | Proposed 자신의 오차: $`e_\sigma \to (1-r_\sigma)e_\sigma^{(p)}`$, $`e_\mu = e_\mu^{(p)}`$ |
| 목적 | $D^{(p)}$ 를 최소로 하는 감소율을 찾음 | 목표 $T$ 에 도달하는 최소 감소율을 찾음 |
| 곡선 모양 | 89.7 % 에서 최소이고, 그 뒤 다시 커짐 (0.142 → 0.296 %p) | 거의 단조 감소. 최소는 $`r_\sigma`$ ≈ 99.7 % (0.042 %p) 로 100 % (0.043 %p) 와 같은 수준 |
| 내부에 최소가 생기는 이유 | Baseline 의 $`e_\mu^{(b)}`$ 가 커서, $`e_\sigma`$ 가 $`e_\mu`$ 를 일부 상쇄할 때 $`\lvert e_\sigma - e_\mu\rvert`$ 가 가장 작아짐 | $`\lvert e_\mu^{(p)}\rvert`$ 가 작아 (최대 2.07 %) 상쇄 효과가 거의 없음 |

- $`R^{\ast}_\sigma`$ 를 넘어서 오차를 더 줄이면 $D^{(p)}$ 가 오히려 커지는 현상은 Baseline 의 $\mu$ 오차와 상쇄되는 데서 생긴다. 실제로 $\sigma$ 예측이 좋아지면 대표 NU 오차는 Proposed 기준 곡선 (Table C1) 처럼 계속 줄어든다 ([[1]](#references) 식 [(E11)](nu-prediction-model-improvement-ko.md#eq-e11) 아래).
