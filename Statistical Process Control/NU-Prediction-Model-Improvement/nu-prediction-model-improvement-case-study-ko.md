# NU Prediction Model Improvement: Case Study

Version 35 | Created: 2026-12-19 | Updated: 2026-12-20 12:50 CST

## 1. Purpose

**Problem Statement**:<br>
NU 예측 모델의 비교와 개선에 대한 정리가 되어 있으나 [[1]](#references), 이를 적용한 예가 없다.

**Goal**:

1. NU 모델 정확도에 영향을 주는 요인을 파악한다.
2. 파악된 요인의 개선방향을 제시한다.
3. Baseline model 대비 개선요인을 비교한다.

**Non-Goal**:

- 모델을 특정하고 개발 방법의 실체를 제시하지 않는다.

## 2. Summary

1. Proposed 는 test 44 웨이퍼 전 $q$ 에서 Baseline 보다 $D_{\mathrm{NU}}$ 가 낮다. P95: 2.615 → 1.754 %p ($R$ 32.9 %), P90: 2.249 → 1.065 %p (52.6 %).
2. 개선 요인은 $\sigma$ 예측이다. Shapley 분해로 $\Delta D$ 의 약 97 % (평균 기준) 가 $\sigma$ 기여, $\mu$ 기여는 ≈ 0 (P95 에서는 +0.129 %p 악화).
3. $\mu$ 오차 자체는 크게 줄었으나 ($\lvert e_\mu\rvert$ P95 8.44 → 1.62 %) NU 오차에는 거의 영향이 없다. $\sigma$ 를 참값으로 바꾸면 P95 $D^{(p)}$ = 0.043, $\mu$ 를 참값으로 바꾸면 1.716 %p.
4. 꼬리 (P95) 개선이 작은 원인은 고 NU 웨이퍼 (특히 split 90) 에서의 $\sigma$ 과대예측 (over-dispersion, 외삽) 이다 (증거: 7.2).
5. $\sigma$ 선형 재보정만으로 P95 $D^{(p)}$ 1.754 → 0.777 %p (LOOCV, Baseline 대비 $R$ 70.3 %) 가능 (방법: 8.1).
6. 식 (E3) [[1]](#references) 의 비례 가정 $e^{(p)}_\sigma = (1-R_\sigma)e^{(b)}_\sigma$ 은 이 데이터에서 성립하지 않는다 ($e_\sigma$ 상관 −0.38). Fig E2 의 등가 $R_\sigma$ (32.9 %) 는 실측 $\sigma$ 개선율 (P95 16.6 %) 과 다르다 (영향: 6.5).
7. $R$ 의 대부분은 $\sigma$ 개선의 기여이다 (P95: $\sigma$ 기여 37.8 %, $\mu$ 기여 −4.9 %, $R$ 32.9 %). $\sigma$ 를 참값으로 두면 P95 $R$ 는 98.4 % 이다 (근거: 9).

## 3. Notations

Table 1. Symbols

| Symbol | Meaning | Unit |
| :--: | :-- | :--: |
| $i$ | test 웨이퍼 index, $1 \le i \le 44$ | - |
| $(b)$, $(p)$ | 위첨자. Baseline, Proposed model 의 값 | - |
| $\mu$, $\mu_i$ | 실측 평균 두께 | 두께 |
| $\hat\mu$, $\hat\mu_i$ | 예측 평균 두께 | 두께 |
| $\sigma$, $\sigma_i$ | 실측 두께 표준편차 | 두께 |
| $\hat\sigma$, $\hat\sigma_i$ | 예측 두께 표준편차 | 두께 |
| $NU$, $NU_{i,\mathrm{true}}$ | 실측 NU, $\sigma_i/\mu_i$ | % |
| $NU_{\mathrm{pred}}$ | 예측 NU, $\hat\sigma_i/\hat\mu_i$ | % |
| BNU, PNU | Baseline, Proposed 의 예측 NU | % |
| EBNU, EPNU | Baseline, Proposed 의 NU 오차, $\lvert BNU - NU\rvert$, $\lvert PNU - NU\rvert$ | %p |
| $e_\mu$, $e_\sigma$ | 평균 두께, 두께 표준편차의 상대오차 | - |
| $E_i$ | 웨이퍼 $i$ 의 NU 오차 | %p |
| $q$ | percentile 의 확률, $0 \le q \le 1$ | - |
| $Q_q$ | $q$ percentile | - |
| $D_{\mathrm{NU}}$, $D^{(b)}$, $D^{(p)}$ | NU 오차의 $q$ percentile (대표 NU 오차) | %p |
| $\Delta D$ | $D^{(p)} - D^{(b)}$ | %p |
| $D_{uv}$ | [[1]](#references) 식 (20) 의 요인 조합 $uv$ (Table 4 의 Case 00, 10, 01, 11) 의 대표 NU 오차 | %p |
| $R$ | 대표 NU 오차 감소율, $1 - D^{(p)}/D^{(b)}$ | % |
| $I_\mu$, $I_\sigma$, $I_{\mathrm{interaction}}$, $I_{\mathrm{combined}}$ | [[1]](#references) Table 5 의 Between-Wafer, Within-Wafer, 교호, 전체 개선 효과 | %p |
| $\phi_\mu$, $\phi_\sigma$ | [[1]](#references) 식 (C1), (C2) 의 $\Delta D$ 의 $\mu$, $\sigma$ Shapley 기여 | %p |
| $\mu^*$, $\sigma^*$ | 평균 두께, 두께 표준편차의 참값 (실측) | 두께 |
| $D(\mu^a, \sigma^c)$ | $\mu$ 를 $a$, $\sigma$ 를 $c$ ($a, c \in \lbrace *, b, p\rbrace$) 에서 취한 대표 NU 오차 | %p |
| $\phi^{(m)}_\mu$, $\phi^{(m)}_\sigma$ | 모델 $m$ 의 $D^{(m)}$ 를 참값 기준으로 나눈 $\mu$, $\sigma$ Shapley 기여 | %p |
| $R_\sigma$ | [[1]](#references) 식 (E2) 의 표준편차 상대오차 감소율 | % |
| $R^*_\sigma$ | [[1]](#references) 식 (E11) 의 $D^{(p)}$ 최소화 $R_\sigma$ | % |
| $\beta_0$, $\beta_1$, $\varepsilon$ | $e^{(p)}_\sigma$ 를 $e^{(b)}_\sigma$ 로 회귀한 절편, 기울기, 잔차 | - |
| $a$, $b$ | $\sigma$ 선형 재보정의 절편, 기울기 | 두께, - |
| $\tilde\sigma_i$, $\widetilde{NU}_i$ | 재보정한 예측 두께 표준편차, 예측 NU | 두께, % |
| $k$ | 비율 보정 $k\hat\sigma$ 의 계수 | - |
| $n$ | 구간 또는 split 의 웨이퍼 수 | - |

## 4. Definitions

Table 2. Definitions

| 기호 | 식 | 참조 |
| :-- | :-- | :-- |
| 절대오차 | $\hat\mu - \mu$, $\hat\sigma - \sigma$ (기준값: 실측 $\mu$, $\sigma$, 대상: 예측 $\hat\mu$, $\hat\sigma$, 단위: 두께) | [[1]](#references) 식 (16), (17) 의 분자 |
| 상대오차 | 절대오차 / 기준값: $e_\mu = (\hat\mu - \mu)/\mu = \hat\mu/\mu - 1$, $e_\sigma = (\hat\sigma - \sigma)/\sigma = \hat\sigma/\sigma - 1$ (무차원) | [[1]](#references) 식 (16), (17) |
| NU 오차 | $E_i = NU_{i,\mathrm{true}}\lvert e_\sigma - e_\mu\rvert/(1+e_\mu) = \lvert NU_{\mathrm{pred}} - NU_{\mathrm{true}}\rvert$ | [[1]](#references) 식 (11), (18) |
| $D_{\mathrm{NU}}$ | $Q_q\{E_i\}$ (웨이퍼 대응 후 percentile) | [[1]](#references) 식 (13) |
| $\Delta D$, $R$ | $\Delta D = D^{(p)} - D^{(b)}$, $R = 1 - D^{(p)}/D^{(b)}$ | [[1]](#references) 식 (14), (15) |
| 개선율 (일반) | $1 - Q_q(\text{Proposed 오차})/Q_q(\text{Baseline 오차})$ (무차원, %) | [[1]](#references) 식 (15) 의 형태 |
| Shapley (2 요인) | $\phi_\mu = \tfrac12[(D_{10}-D_{00}) + (D_{11}-D_{01})]$, $\phi_\sigma = \tfrac12[(D_{01}-D_{00}) + (D_{11}-D_{10})]$, $\phi_\mu + \phi_\sigma = \Delta D$ | [[1]](#references) 식 (C1)–(C3) |

## 5. Dataset

Table 3. Dataset

| 구분 | 내용 |
| :-- | :-- |
| Train | 97 웨이퍼, split 10–50, NU 만 사용 (모델 학습용) |
| Test | 44 웨이퍼, split 70 (15), 80 (22), 90 (7). 실측 $\mu$, $\sigma$, NU |
| Baseline (BMP) | 전 웨이퍼 상수 $\hat\mu$ = 617.13, $\hat\sigma$ = 10.77, BNU = 1.745 % |
| Proposed (PMP) | 웨이퍼별 $\hat\mu$, $\hat\sigma$, PNU = $\hat\sigma/\hat\mu$ |
| 오차 | EBNU = $\lvert BNU - NU\rvert$, EPNU = $\lvert PNU - NU\rvert$ (%p) |
| 파일 | [data/test_actual_and_predictions.csv](data/test_actual_and_predictions.csv): test 44 웨이퍼의 13 점 실측 두께 `y_p1`–`y_p13` 과 Proposed 예측 두께 `pred_p1`–`pred_p13`. $\mu$, $\sigma$ 는 13 점의 평균, 표본 표준편차 (ddof = 1). `y_ave`, `pred_ave_M8` 은 분석에 쓰지 않는다. 분석 script 는 [src/nu_case_study_analysis.py](src/nu_case_study_analysis.py) |

## 6. Results

### 6.1 $D_{\mathrm{NU}}$ vs $q$ and Shapley Decomposition [[1]](#references) (%p)

Table 4. $D_{\mathrm{NU}}$ and Shapley decomposition by $q$ (%p)

| $q$ | $D^{(b)}$ | $D^{(p)}$ | $\Delta D$ | $R$ | $\phi_\mu$ | $\phi_\sigma$ |
| :--: | :--: | :--: | :--: | :--: | :--: | :--: |
| 0.50 | 0.579 | 0.359 | −0.220 | 38.0 % | −0.008 | −0.213 |
| 0.75 | 1.041 | 0.541 | −0.500 | 48.0 % | | |
| 0.90 | 2.249 | 1.065 | −1.184 | 52.6 % | −0.104 | −1.079 |
| 0.95 | 2.615 | 1.754 | −0.860 | 32.9 % | +0.129 | −0.989 |
| 0.99 | 3.775 | 2.658 | −1.117 | 29.6 % | +0.088 | −1.205 |
| 평균 | 0.856 | 0.505 | −0.351 | 41.0 % | −0.009 | −0.342 |

### 6.2 Relative Errors of $\mu$ and $\sigma$ (%)

Table 5. Relative errors of $\mu$ and $\sigma$ (%)

| 항목 | Baseline | Proposed |
| :-- | :--: | :--: |
| $e_\mu$ 평균 / sd | −2.62 / 3.62 | +0.37 / 0.78 |
| $\lvert e_\mu\rvert$ P95 | 8.44 | 1.62 |
| $e_\sigma$ 평균 / sd | −22.85 / 25.56 | +9.65 / 22.57 |
| $\lvert e_\sigma\rvert$ 평균 | 29.3 | 19.2 |

### 6.3 P90 / P95 Stdev and Variance Improvement Rates

Table 6. P90 and P95 improvement rates of stdev and variance errors

| 기준 | 오차 (단위) | $q$ | Baseline | Proposed | 개선율 |
| :-- | :-- | :--: | :--: | :--: | :--: |
| stdev 상대 | $\lvert\hat\sigma/\sigma-1\rvert$ (%) | P90 | 54.67 | 37.92 | 30.6 % |
| | | P95 | 61.93 | 51.65 | 16.6 % |
| stdev 절대 | $\lvert\hat\sigma-\sigma\rvert$ (두께) | P90 | 12.99 | 6.80 | 47.7 % |
| | | P95 | 17.52 | 10.21 | 41.7 % |
| variance 상대 | $\lvert\hat\sigma^2/\sigma^2-1\rvert$ (%) | P90 | 83.25 | 74.67 | 10.3 % |
| | | P95 | 85.71 | 103.83 | −21.1 % |
| variance 절대 | $\lvert\hat\sigma^2-\sigma^2\rvert$ (두께²) | P90 | 448.81 | 244.61 | 45.5 % |
| | | P95 | 684.45 | 537.74 | 21.4 % |

### 6.4 Fig E2 [[1]](#references) (P95, Measured Baseline Errors with Eq. (E1) and (E3))

Table 7. Fig E2 values at P95

| 항목 | 값 |
| :-- | :-- |
| $D^{(b)}$ | 2.615 %p |
| $D^{(p)}(R_\sigma = 100\,\%)$ | 0.296 %p |
| $R^*_\sigma$ (E11) | 89.7 %, $D^{(p)}$ = 0.143 %p |
| 실측 Proposed 의 등가 $R_\sigma$ | 32.9 % ($D^{(p)}$ = 1.754) |
| 실측 $\sigma$ 개선율 (P95, 상대) | 16.6 % |

### 6.5 Impact When the Proportional Assumption of Eq. (E3) Fails

식 (E3) [[1]](#references) $`e^{(p)}_{\sigma,i} = (1-R_\sigma)\,e^{(b)}_{\sigma,i}`$ 는 모든 웨이퍼에서 Proposed 의 $\sigma$ 오차가 Baseline 오차와 같은 부호로, 같은 비율 $(1-R_\sigma)$ 만큼 축소된다고 가정한다.

Table 8. Measured departures from Eq. (E1) and (E3)

| 실측 | 값 |
| :-- | :-- |
| corr($`e^{(b)}_\sigma`$, $`e^{(p)}_\sigma`$) | −0.38 (가정: +1) |
| $e_\sigma$ 평균 (편향) | Baseline −22.85 %, Proposed +9.65 % (부호 반전) |
| 식 (E1) $`e^{(p)}_\mu = e^{(b)}_\mu`$ | 불성립 ($\lvert e_\mu\rvert$ P95: 8.44 vs 1.62 %) |

Table 9. Impact of the failed proportional assumption

| 영향 | 내용 |
| :-- | :-- |
| $R_\sigma$ 의 비유일성 | 웨이퍼별 비 $e^{(p)}_{\sigma,i}/e^{(b)}_{\sigma,i}$ 가 일정하지 않고 부호도 바뀌어, 단일 $R_\sigma$ 로 Proposed 를 표현할 수 없다. |
| Fig E2 곡선의 의미 축소 | $D^{(p)}(R_\sigma)$ 곡선은 "Baseline 오차를 비례 축소한 가상 모델" 의 성능이며, 실제 Proposed 는 곡선 위에 있지 않다. |
| 등가 $R_\sigma$ ≠ 실측 개선율 | 곡선에서 $D^{(p)}$ = 1.754 를 주는 $R_\sigma$ = 32.9 % 이나, 실측 $\sigma$ 개선율은 P95 16.6 % (상대), 41.7 % (절대) 로 서로 다르다. |
| $R^*_\sigma$ (E11) 해석 불가 | 89.7 % 는 비례 축소 시의 최적점일 뿐, 실제 모델 개선 목표치로 사용할 수 없다. |
| variance 환산 무효 | $1-(1-R_\sigma)^2$ 환산은 비례 가정에 의존하므로 사용 불가. 실측 variance 오차로 직접 계산해야 한다 (6.3). |
| 편향 성분 누락 | 부호 반전된 편향 (+9.65 %) 이 꼬리 악화의 주원인인데, 식 (E3) 는 편향을 표현하지 못한다. |
| 대안 | 실측 $e_\sigma$ 의 percentile 비로 직접 평가 (6.3), Shapley 분해 (6.1), 또는 일반화 모형 $e^{(p)}_\sigma = \beta_0 + \beta_1 e^{(b)}_\sigma + \varepsilon$ 로 편향·축소·잔차를 분리. |

## 7. Causes of the Small Tail Improvement

### 7.1 Summary

Table 10. Causes of the small tail improvement

| 원인 | 근거 |
| :-- | :-- |
| 오차 증폭 | $E \propto NU_{\mathrm{true}}$ → 고 NU 웨이퍼가 꼬리 점유 |
| 고 $\sigma$ 과대예측 (over-dispersion) | 7.2 ①–③ |
| 외삽 | 7.2 ④ |
| 이상치 | 20260127_0008: $e^{(p)}_\sigma$ = −53.0 % |

EPNU 상위 웨이퍼: 20260127_0023 (split 90, EPNU 3.001, $e_\sigma$ +70.2 %), 20260127_0016 (80, 2.203, +34.7 %), 20260127_0022 (90, 1.834, +55.8 %), 20260127_0017 (90, 1.302, +29.3 %), 20260127_0008 (80, 1.173, −53.0 %).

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

| $\hat\sigma^{(p)}$ 구간 | n | $e^{(p)}_\sigma$ 평균 | $\hat\sigma - \sigma$ 평균 |
| :-- | :--: | :--: | :--: |
| < 12 | 13 | −10.2 % | −1.22 |
| 12–20 | 18 | +12.9 % | +1.67 |
| ≥ 20 | 13 | +24.9 % | +5.96 |

④ split 별 (외삽 거리): train split 10–50 에서 멀어질수록 편향·산포 비 증가, 기울기 감소.

Table 13. Bias and dispersion by split

| split | n | 과대예측 웨이퍼 | $e^{(p)}_\sigma$ 평균 | sd 비 ($\hat\sigma/\sigma$) | 기울기 ($\sigma$ on $\hat\sigma$) | EPNU P95 (%p) |
| :--: | :--: | :--: | :--: | :--: | :--: | :--: |
| 70 | 15 | 9/15 | +2.2 % | 1.24 | 0.77 | 0.605 |
| 80 | 22 | 15/22 | +6.9 % | 1.43 | 0.67 | 1.155 |
| 90 | 7 | 7/7 | +34.3 % | 1.78 | 0.52 | 2.651 |
| 전체 | 44 | 31/44 | +9.65 % | 1.50 | 0.63 | 1.754 |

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

모델 출력 $\hat\sigma$ 를 실측 $\sigma$ 에 맞추는 사후 보정 (post-hoc calibration). 모델 자체는 변경하지 않는다.

Table 15. Steps of the linear recalibration

| 단계 | 내용 |
| :-- | :-- |
| 1. 보정 데이터 | 실측 $\sigma_i$ 와 Proposed 예측 $\hat\sigma_i$ 가 있는 validation set (test 와 분리) |
| 2. 계수 추정 | OLS: $\sigma_i = a + b\,\hat\sigma_i + \varepsilon_i$ |
| 3. 보정 적용 | $\tilde\sigma_i = a + b\,\hat\sigma_i$, $\widetilde{NU}_i = \tilde\sigma_i/\hat\mu_i$ |
| 4. 평가 | test set 에서 $D_{\mathrm{NU}} = Q_q\{\lvert\widetilde{NU}_i - NU_i\rvert\}$ |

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

Table 18. Cautions for the recalibration

| 주의 | 내용 |
| :-- | :-- |
| 데이터 누설 | 위 수치는 test 44 장으로 계수를 추정했다. 실제 적용 시 별도 validation set 필요. |
| 외삽 | 보정 데이터의 $\hat\sigma$ 범위 밖에서는 선형 보정의 신뢰성 저하. |
| 변형 | split 별 보정 (split 마다 $a, b$), log–log 보정 $\ln\sigma = a + b\ln\hat\sigma$. |

## 9. Effect of $\sigma$ Improvement on $R$

Table 2 의 Shapley 기여 $\phi_\mu$, $\phi_\sigma$ 는 [[1]](#references) 식 (C1), (C2) 이며, 그 합은 [[1]](#references) 식 (C3) 으로 $\Delta D$ 이다. $R = -\Delta D / D^{(b)}$ 이므로, $R$ 는 [[1]](#references) 식 (C4) 로 $\sigma$ 개선의 기여와 $\mu$ 개선의 기여로 나뉜다.

```math
R = \underbrace{-\frac{\phi_\sigma}{D^{(b)}}}_{\sigma\ \text{contribution}} + \underbrace{-\frac{\phi_\mu}{D^{(b)}}}_{\mu\ \text{contribution}} \hspace{10em} \text{[1] (C4)}
```

- 각 기여는 그 요인의 Shapley 기여를 Baseline 의 대표 NU 오차 $D^{(b)}$ 로 나눈 값이며, $\phi \lt 0$ (오차 감소) 이면 양의 기여이다.
- Table 19 의 $\sigma$ 기여, $\mu$ 기여 열은 식 (C4) 의 두 항이고, 두 열의 합이 $R$ 열이다.

Table 19. Split of $R$ into $\sigma$ and $\mu$ contributions

| $q$ | $D^{(b)}$ (%p) | $\phi_\sigma$ (%p) | $\phi_\mu$ (%p) | $\sigma$ 기여 | $\mu$ 기여 | $R$ |
| :--: | :--: | :--: | :--: | :--: | :--: | :--: |
| 0.50 | 0.579 | −0.213 | −0.008 | 36.8 % | 1.4 % | 38.0 % |
| 0.90 | 2.249 | −1.079 | −0.104 | 48.0 % | 4.6 % | 52.6 % |
| 0.95 | 2.615 | −0.989 | +0.129 | 37.8 % | −4.9 % | 32.9 % |
| 0.99 | 3.775 | −1.205 | +0.088 | 31.9 % | −2.3 % | 29.6 % |
| 평균 | 0.856 | −0.342 | −0.009 | 40.0 % | 1.1 % | 41.0 % |

- $q$ = 0.50 의 두 기여 합 (38.2 %) 과 $R$ (38.0 %) 의 차는 Table 4 의 $\phi$ 반올림 때문이다.

Table 20. P95 $R$ when the $\sigma$ or $\mu$ prediction changes

| Proposed 의 예측 | P95 $D^{(p)}$ (%p) | P95 $R$ |
| :-- | :--: | :--: |
| 현재 | 1.754 | 32.9 % |
| $\mu$ 를 참값으로 | 1.716 | 34.4 % |
| $\sigma$ 를 참값으로 | 0.043 | 98.4 % |
| $\sigma$ 선형 재보정 (LOOCV, 8.1) | 0.777 | 70.3 % |

- $R$ 의 대부분은 $\sigma$ 기여이다. P95, P99 에서는 $\mu$ 기여가 음수여서 $R$ 가 $\sigma$ 기여보다 작다.
- $\sigma$ 기여는 P90 에서 가장 크고 (48.0 %) 꼬리로 갈수록 줄어든다 (P95 37.8 %, P99 31.9 %). 꼬리를 차지하는 고 NU 웨이퍼에서 $\sigma$ 를 과대예측하기 때문이다 (7.2).
- P95 에서 $\mu$ 를 참값으로 바꾸어도 $R$ 는 1.5 %p 오르지만, $\sigma$ 를 참값으로 바꾸면 98.4 % 가 된다. 남은 NU 오차는 거의 모두 $\sigma$ 예측오차이며, $\sigma$ 선형 재보정만으로 P95 $R$ 를 70.3 % 까지 올릴 수 있다.

Table 19 는 Baseline 에서 Proposed 로의 변화 $\Delta D$ 의 분해이다. 각 모델에 남은 오차 $D^{(m)}$ 를 나누려면 [[1]](#references) 식 (C1), (C2) 의 기준점을 참값 ($\mu^*$, $\sigma^*$, $D = 0$) 으로 바꾼다. $D(\mu^a, \sigma^c)$ 는 $\mu$ 를 $a$ 에서, $\sigma$ 를 $c$ 에서 취한 대표 NU 오차이다.

```math
\begin{aligned}
\phi^{(m)}_\sigma &= \tfrac12\left[ D(\mu^*, \sigma^m) + D^{(m)} - D(\mu^m, \sigma^*) \right] \\
\phi^{(m)}_\mu &= \tfrac12\left[ D(\mu^m, \sigma^*) + D^{(m)} - D(\mu^*, \sigma^m) \right] \\
\phi^{(m)}_\mu + \phi^{(m)}_\sigma &= D^{(m)}
\end{aligned}
```

Table 21. Split of each model's error $D^{(m)}$ into $\mu$ and $\sigma$ contributions against the true values (%p)

| $q$ | 모델 | $D^{(m)}$ | $D(\mu^*, \sigma^m)$ | $D(\mu^m, \sigma^*)$ | $\phi^{(m)}_\mu$ | $\phi^{(m)}_\sigma$ | $\sigma$ 비중 |
| :--: | :-- | :--: | :--: | :--: | :--: | :--: | :--: |
| 0.50 | Baseline | 0.579 | 0.573 | 0.068 | 0.037 | 0.542 | 93.6 % |
| 0.50 | Proposed | 0.359 | 0.376 | 0.014 | −0.001 | 0.361 | 100.4 % |
| 0.90 | Baseline | 2.249 | 2.186 | 0.245 | 0.154 | 2.095 | 93.2 % |
| 0.90 | Proposed | 1.066 | 1.070 | 0.031 | 0.013 | 1.052 | 98.8 % |
| 0.95 | Baseline | 2.615 | 2.700 | 0.296 | 0.105 | 2.509 | 96.0 % |
| 0.95 | Proposed | 1.754 | 1.715 | 0.043 | 0.041 | 1.713 | 97.7 % |
| 0.99 | Baseline | 3.775 | 3.857 | 0.360 | 0.139 | 3.636 | 96.3 % |
| 0.99 | Proposed | 2.658 | 2.631 | 0.075 | 0.051 | 2.607 | 98.1 % |
| 평균 | Baseline | 0.856 | 0.888 | 0.104 | 0.036 | 0.820 | 95.8 % |
| 평균 | Proposed | 0.505 | 0.509 | 0.017 | 0.007 | 0.498 | 98.7 % |

Table 22. $\sigma$ improvement effect: against the true values vs between the models (%p)

| $q$ | $\phi^{(b)}_\sigma$ | $\phi^{(p)}_\sigma$ | $\phi^{(b)}_\sigma - \phi^{(p)}_\sigma$ | $\div D^{(b)}$ | $-\phi_\sigma$ (Table 19) | $\div D^{(b)}$ |
| :--: | :--: | :--: | :--: | :--: | :--: | :--: |
| 0.50 | 0.542 | 0.361 | 0.181 | 31.3 % | 0.213 | 36.8 % |
| 0.90 | 2.095 | 1.052 | 1.043 | 46.4 % | 1.079 | 48.0 % |
| 0.95 | 2.509 | 1.713 | 0.796 | 30.5 % | 0.989 | 37.8 % |
| 0.99 | 3.636 | 2.607 | 1.029 | 27.2 % | 1.205 | 31.9 % |
| 평균 | 0.820 | 0.498 | 0.322 | 37.6 % | 0.342 | 40.0 % |

- 두 모델 모두 남은 오차의 93–100 % 가 $\sigma$ 예측오차이다. Proposed 의 $\sigma$ 비중이 더 큰 것은 $\mu$ 오차가 줄었기 때문이다 ($\lvert e_\mu\rvert$ P95: 8.44 → 1.62 %, Table 5).
- $\sigma$ 탓 오차 $\phi^{(m)}_\sigma$ 는 모든 $q$ 에서 줄었다 (P95: 2.509 → 1.713 %p). 이 감소가 참값 기준의 $\sigma$ 개선 효과이며, $D^{(b)}$ 대비 P90 에서 가장 크고 (46.4 %) P99 에서 가장 작다 (27.2 %). Table 19 의 $\sigma$ 기여와 같은 경향이다.
- 참값 기준 효과 $\phi^{(b)}_\sigma - \phi^{(p)}_\sigma$ 는 Table 19 의 $-\phi_\sigma$ 보다 작다 (P95: 0.796 vs 0.989 %p). Table 19 는 Baseline → Proposed 경로에서, Table 21 은 참값 → 각 모델 경로에서 교호 효과를 반씩 나누므로 두 값은 같지 않다.
- Proposed 의 $\phi^{(p)}_\sigma$ (P95 1.713 %p, $D^{(p)}$ 의 97.7 %) 가 남은 개선 여지이며, Table 20 에서 $\sigma$ 를 참값으로 두면 $D^{(p)}$ 가 0.043 %p 로 줄어드는 것과 맞는다.

## References

1. NU Prediction Model Improvement: [https://github.com/ykim2718/Math/blob/main/Statistical%20Process%20Control/NU-Prediction-Model-Improvement/nu-prediction-model-improvement-ko.md](https://github.com/ykim2718/Math/blob/main/Statistical%20Process%20Control/NU-Prediction-Model-Improvement/nu-prediction-model-improvement-ko.md)

## Appendix A. Terminology

- **$Q_q$**: $q$ percentile. 44 개 값을 오름차순으로 놓았을 때 아래에서 비율 $q$ 에 해당하는 값.
- **%p**: percentage point. 두 백분율 (%) 의 값을 그대로 뺀 차이.
- **Baseline (BMP)**: 비교의 기준이 되는 예측 model. 모든 웨이퍼에 같은 상수 $\hat\mu$, $\hat\sigma$ 를 예측한다.
- **in-sample**: 계수를 추정한 데이터로 그대로 평가한 결과. 실제 성능보다 낙관적이다.
- **LOOCV**: leave-one-out cross-validation. 웨이퍼 하나를 빼고 나머지로 계수를 추정한 다음 뺀 웨이퍼를 예측하기를 모든 웨이퍼에 대해 반복하는 검증.
- **NU**: Non-Uniformity. 한 웨이퍼의 두께 표준편차를 평균 두께로 나눈 값, $\sigma/\mu$.
- **OLS**: ordinary least squares. 잔차 제곱합을 최소로 하는 선형 회귀.
- **over-dispersion**: 예측값의 퍼짐이 실측값의 퍼짐보다 큰 상태. 여기서는 $\hat\sigma^{(p)}$ 의 표준편차가 실측 $\sigma$ 의 1.50 배이다.
- **P90, P95, P99**: $q$ = 0.90, 0.95, 0.99 인 $Q_q$.
- **Proposed (PMP)**: Baseline 과 비교하는 예측 model. 웨이퍼마다 $\hat\mu$, $\hat\sigma$ 를 예측한다.
- **quantile loss**: 특정 percentile 을 맞추도록 과대·과소 오차에 다른 가중을 주는 학습 손실 함수.
- **Shapley 분해**: 여러 요인이 함께 만든 변화를 모든 투입 순서에 대한 한계 기여의 평균으로 요인별로 나누는 방법. 이 문서는 [[1]](#references) Appendix C 의 식 (C1)–(C4) 를 쓴다.
- **split**: 공정 조건을 달리하여 나눈 웨이퍼 군. 번호 (10–90) 로 구분한다.
- **test set**: model 학습에 쓰지 않고 성능 평가에만 쓰는 데이터. 여기서는 split 70–90 의 44 웨이퍼.
- **train set**: model 학습에 쓰는 데이터. 여기서는 split 10–50 의 97 웨이퍼.
- **validation set**: 학습 후 보정 계수 등을 정하는 데 쓰는, test set 과 분리된 데이터.
- **과대예측, 과소예측**: 예측값이 실측값보다 큰 경우, 작은 경우.
- **꼬리 (tail)**: 웨이퍼별 NU 오차 분포의 상위 percentile (P95, P99) 영역.
- **데이터 누설 (data leakage)**: 평가에 쓸 데이터가 model 이나 보정 계수의 추정에 들어가 성능이 낙관적으로 나오는 현상.
- **등가 $R_\sigma$**: [[1]](#references) 의 Fig E2 곡선에서 실측 Proposed 의 $D^{(p)}$ 를 주는 $R_\sigma$.
- **비례 가정**: Proposed 의 $\sigma$ 상대오차가 모든 웨이퍼에서 Baseline 오차의 $(1-R_\sigma)$ 배라는 [[1]](#references) 식 (E3) 의 가정.
- **사후 보정 (post-hoc calibration)**: model 을 바꾸지 않고 출력값만 실측에 맞게 변환하는 보정.
- **선형 재보정**: 실측 $\sigma$ 를 예측 $\hat\sigma$ 에 OLS 로 회귀한 직선으로 $\hat\sigma$ 를 바꾸는 사후 보정.
- **외삽 (extrapolation)**: 학습 데이터의 범위 (split 10–50) 밖 조건 (split 70–90) 에서 예측하는 것.
- **이상치 (outlier)**: 다른 웨이퍼와 동떨어진 오차를 보이는 웨이퍼.
- **편향 (bias)**: 오차의 평균이 0 에서 벗어난 정도. 여기서는 $e_\sigma$ 의 평균.
