# NU Prediction Model Improvement: Case Study
Version 132 | Created: 2026-12-19 | Updated: 2026-12-23 22:30 UTC<br>
총 801 줄 | 읽기 약 50 분 | 이해 약 2 시간 (이공계 학부 4학년 기준)

- [1. Purpose](#1-purpose)
- [2. Summary](#2-summary)
- [3. Notation](#3-notation)
- [4. Assumptions](#4-assumptions)
- [5. Dataset](#5-dataset)
- [6. Factors of the NU Accuracy](#6-factors-of-the-nu-accuracy)
    - [6.1 RPE of μ and σ (%)](#61-rpe-of-mu-and-sigma-)
    - [6.2 σ and μ Contributions to the NU APE](#62-sigma-and-mu-contributions-to-the-nu-ape)
    - [6.3 Wafers with the Largest Variance RPE](#63-wafers-with-the-largest-variance-rpe)
    - [6.4 Evidence of σ Over-Prediction, Bias and Over-Dispersion](#64-evidence-of-sigma-over-prediction-bias-and-over-dispersion)
- [7. Improvement Direction](#7-improvement-direction)
    - [7.1 Comparison of the Methods](#71-comparison-of-the-methods)
    - [7.2 Linear Recalibration of σ](#72-linear-recalibration-of-sigma)
- [8. NU Accuracy Target by the Two Upper Bounds](#8-nu-accuracy-target-by-the-two-upper-bounds)
    - [8.1 NU Upper Bound and Allowed RPE Range](#81-nu-upper-bound-and-allowed-rpe-range)
    - [8.2 Guaranteed Minimum Improvement](#82-guaranteed-minimum-improvement)
    - [8.3 Condition Check of the Proposed Model](#83-condition-check-of-the-proposed-model)
    - [8.4 Gap between the Bound and the Actual Change](#84-gap-between-the-bound-and-the-actual-change)
    - [8.5 Bounds after the Recalibration](#85-bounds-after-the-recalibration)
- [9. Improvement from the Baseline to the Proposed](#9-improvement-from-the-baseline-to-the-proposed)
    - [9.1 D⁽ᵐ⁾ vs q (%p)](#91-dm-vs-q-p)
    - [9.2 P90 / P95 Stdev and Variance Improvement Rates](#92-p90--p95-stdev-and-variance-improvement-rates)
    - [9.3 σ and μ Contributions to R](#93-sigma-and-mu-contributions-to-r)
    - [9.4 Four-Case Calculation of the Improvement](#94-four-case-calculation-of-the-improvement)
- [References](#references)
- [Appendix A. Terminology](#appendix-a-terminology)
    - [A.1 Glossary](#a1-glossary)
    - [A.2 Abbreviations](#a2-abbreviations)
    - [A.3 Symbol Pronunciation](#a3-symbol-pronunciation)
- [Appendix B. Invariance of the Shapley Contribution under Reparameterization](#appendix-b-invariance-of-the-shapley-contribution-under-reparameterization)
- [Appendix C. Proportional Reduction Assumption](#appendix-c-proportional-reduction-assumption)
    - [C.1 Fig E2 of the Applied Note at P95](#c1-fig-e2-of-the-applied-note-at-p95)
    - [C.2 Impact of the Failed Assumption](#c2-impact-of-the-failed-assumption)
- [Appendix D. Linearity Check of the Recalibration](#appendix-d-linearity-check-of-the-recalibration)

## 1. Purpose

**Problem Statement**:

- NU 예측 모델의 비교와 개선에 대한 정리 [[1](#ref-1)] 를 실제 데이터에 적용한 예가 필요하다.

**Goal**:

1. NU 모델 정확도에 영향을 주는 요인을 파악한다.
2. 파악된 요인의 개선방향을 제시한다.
3. [[1](#ref-1)] 의 NU Upper Bound 와 Guaranteed Minimum Improvement 로, 이 데이터의 실측 NU 만으로 NU 예측 모델의 정확도 목표치를 구한다.
    - NU Upper Bound 로 P95 NU APE 를 목표 최대값 이내로 보장하는 RPE 의 허용 범위를 정한다.
    - Guaranteed Minimum Improvement 로 Baseline 모델 대비 P95 개선을 보장하는 RPE 의 허용 범위를 정하고, Proposed 모델이 이 범위를 만족하는지 판정한다.
4. Baseline 모델 대비 Proposed 모델의 개선요인을 비교한다.

**Non-Goal**:<br>
예측 모델의 구조와 개발 방법은 다루지 않는다.

## 2. Summary

1. NU 모델 정확도에 영향을 주는 요인은 주로 $\sigma$ 예측이다 ([6.2](#62-sigma-and-mu-contributions-to-the-nu-ape)).
    - P95 에서 $\sigma$ 를 참값으로 바꾸면 $D^{(p)}$ = 0.04294 %p ($R$ 98.54 %), $\mu$ 를 참값으로 바꾸면 1.715 %p ($R$ 41.82 %) 이다 ([6.2](#62-sigma-and-mu-contributions-to-the-nu-ape)).
    - Proposed 의 $`\hat{\sigma}_i^{(p)}`$ 에는 양의 편향 ($`e_{\sigma,i}^{(p)}`$ 평균 +9.643 %) 과 과대 산포 (표준편차 비 1.501) 가 있고, 둘 다 split 번호가 클수록 커져 외삽 가능성이 있다 ([6.4](#64-evidence-of-sigma-over-prediction-bias-and-over-dispersion)).
2. 개선방향은 $`\hat{\sigma}_i^{(p)}`$ 의 편향과 과대 산포를 바로잡는 것이다 ([7.2](#72-linear-recalibration-of-sigma)).
    - $\sigma$ 선형 재보정만으로 P95 $D^{(p)}$ 가 1.754 → 0.7765 %p (LOOCV, $R$ 73.66 %) 로 줄어든다 ([7.2](#72-linear-recalibration-of-sigma)).
    - 계수를 test 데이터로 추정했으므로 독립 데이터로 검증해야 한다 ([8.5](#85-bounds-after-the-recalibration)).
3. **Proposed 의 P95 개선은 보장되지 않는다.** Proposed 의 NU Upper Bound 는 4.36 %p, Guaranteed Minimum Improvement 는 −1.412 %p 로 음수이다 ([8.3](#83-condition-check-of-the-proposed-model)).

    Table 1. NU Upper Bound and Guaranteed Minimum Improvement at P95

    | Model | NU Upper Bound $A$ | Guaranteed Minimum Improvement $`I_{\mathrm{min}}`$ | Improvement guaranteed |
    | :--: | :--: | :--: | :--: |
    | Proposed | 4.36 %p | −1.412 %p | 아니오 |
    | Proposed, 재보정 뒤 (LOOCV) | 2.78 %p | +0.1674 %p | 예 |

    $`I_{\mathrm{min}} = D^{(b)} - A`$ 이고, Baseline 의 P95 NU APE $D^{(b)}$ 는 2.948 %p 이다 ([8.5](#85-bounds-after-the-recalibration)).

    - 정확도 목표치는 NU Upper Bound 와 Guaranteed Minimum Improvement 로 정한 RPE 의 허용 범위이다 ([꼭지 8](#8-nu-accuracy-target-by-the-two-upper-bounds)).
    - NU Upper Bound 로 구하면, P95 NU APE 를 1.5 %p 이하로 보장하는 표준편차 RPE 의 상한은 평균 두께 RPE 상한 3 % 에서 30.37 % 이다 ([8.1](#81-nu-upper-bound-and-allowed-rpe-range)).
    - Guaranteed Minimum Improvement 로 구하면, P95 개선을 보장하는 분산 RPE 의 상한은 평균 두께 RPE 상한 1 % 에서 89.3 % 미만이다 ([8.2](#82-guaranteed-minimum-improvement)).
    - $`B_{\sigma^2}`$ = 50 %, $`B_\mu`$ = 3 % 이면 −1.581 %p 가 $\Delta D$ 의 목표치이다. 이때 NU Upper Bound 는 2.948 − 1.581 ≈ 1.367 %p 이므로, $D^{(p)}$ 는 1.367 %p 이하가 된다 ([8.2](#82-guaranteed-minimum-improvement)).
    - Proposed 는 P95 개선을 보장하는 목표치를 만족하지 못한다. 웨이퍼 44 장 중 3 장의 분산 RPE 크기가 100 % 를 넘어 최대값이 189.7 % 이기 때문이다. 그래서 실측으로는 개선이지만 보장된 개선은 아니다 ([8.3](#83-condition-check-of-the-proposed-model)).
    - Proposed 에서 $\Delta D$ 의 상한과 실측 $\Delta D$ 의 차이 2.605 %p 가운데 55.3 % 는 모든 웨이퍼의 RPE 를 최대값으로 둔 데서, 43.82 % 는 표준편차 RPE 의 최대값 대신 분산 RPE 의 최대값으로 상한을 구한 데서 생긴다 ([8.4](#84-gap-between-the-bound-and-the-actual-change)).
    - $\sigma$ 선형 재보정 뒤에는 최대값이 86.33 % 로 줄어 Proposed 의 평균 두께 RPE 최대값 2.069 % 에서의 목표치 89.07 % 를 만족한다 ([8.5](#85-bounds-after-the-recalibration)).
4. Baseline 대비 Proposed 의 개선은 대부분 $\sigma$ 예측의 개선에서 생긴다 ([9.3](#93-sigma-and-mu-contributions-to-r)).
    - P95 NU APE 는 2.948 → 1.754 %p ($\Delta D$ = −1.193 %p, $R$ = 40.48 %) 이다. $R$ 의 95 % CI (−0.723 – 74.18 %) 는 0 을 포함한다 ([9.1](#91-dm-vs-q-p)).
    - P95 $R$ 40.48 % 는 $\sigma$ 기여 38.04 %p 와 $\mu$ 기여 2.447 %p 로 나뉜다 ([9.3](#93-sigma-and-mu-contributions-to-r)).
    - Baseline 에서 $\sigma$ 예측만 Proposed 로 바꾸면 P95 NU APE 는 1.369 %p 줄고, $\mu$ 예측만 바꾸면 0.06605 %p 늘어난다 ([9.4](#94-four-case-calculation-of-the-improvement)).

## 3. Notation

Table 2. Symbols

| Symbol | Meaning | Unit |
| :--: | :-- | :--: |
| $M$ | sample wafer 수, $M \ge 1$. 이 data 에서는 test 웨이퍼 44 장이다 | - |
| $i$ | wafer index, $1 \le i \le M$ | - |
| $m \in \lbrace b, p \rbrace$ | Baseline 또는 Proposed Model. 위첨자 $(m)$ 으로 쓴다 | - |
| $`\mu_i`$ | 실측 평균 두께, $`\mu_i \gt 0`$ | length |
| $`\hat{\mu}_i^{(m)}`$ | 예측 평균 두께, $`\hat{\mu}_i^{(m)} \gt 0`$ | length |
| $`\sigma_i`$ | 실측 두께 표준편차, $`\sigma_i \gt 0`$ | length |
| $`\hat{\sigma}_i^{(m)}`$ | 예측 두께 표준편차, $`\hat{\sigma}_i^{(m)} \ge 0`$ | length |
| $`NU_{i,\mathrm{true}}`$ | 실측 NU, $`\sigma_i / \mu_i`$, $`NU_{i,\mathrm{true}} \gt 0`$ | % |
| $`NU_{i,\mathrm{pred}}^{(m)}`$ | 예측 NU, $`\hat{\sigma}_i^{(m)} / \hat{\mu}_i^{(m)}`$, $`NU_{i,\mathrm{pred}}^{(m)} \ge 0`$ | % |
| $`E_i^{(m)}`$ | NU APE (Table 3), $`E_i^{(m)} \ge 0`$ | %p |
| $`e_{\mu,i}^{(m)}`$ | 평균 두께 RPE (Table 3), $`e_{\mu,i}^{(m)} \gt -1`$ | - |
| $`e_{\sigma,i}^{(m)}`$ | 표준편차 RPE (Table 3), $`e_{\sigma,i}^{(m)} \ge -1`$ | - |
| $`e_{\sigma^2,i}^{(m)}`$ | 분산 RPE, [[1](#ref-1)] 식 [(24)](nu-prediction-model-improvement-ko.md#eq-24), $`e_{\sigma^2,i}^{(m)} \ge -1`$ | - |
| $q$ | 분위수의 확률, $0 \le q \le 1$ | - |
| $`Q_q`$ | $q$ 분위수 연산자 | - |
| $`A_q`$ | 실측 NU 의 $q$ 분위수, $`A_q \gt 0`$ | % |
| $D^{(m)}$ | NU APE $q$ 분위수 (Table 3), $D^{(m)} \ge 0$ | %p |
| $\Delta D$ | NU APE $q$ 분위수 변화량 (Table 3), $\Delta D \ge -D^{(b)}$ | %p |
| $R$ | NU APE $q$ 분위수 감소율 (Table 3), $R \le 1$ | - |
| $T$ | NU APE $q$ 분위수의 목표 최대값, $T \ge 0$ | %p |
| $`B_\mu`$ | 모든 wafer 에서 평균 두께 RPE 크기의 상한, $`0 \le B_\mu \lt 1`$ | - |
| $`B_\sigma`$ | 모든 wafer 에서 표준편차 RPE 크기의 상한, $`B_\sigma \ge 0`$ | - |
| $`B_{\sigma^2}`$ | 모든 wafer 에서 분산 RPE 크기의 상한, $`B_{\sigma^2} \ge 0`$ | - |
| $`B_{\sigma^2,\mathrm{max}}`$ | 정해진 상한 또는 목표 최대값을 지키는 최대 $`B_{\sigma^2}`$. 이 문서에서는 [[1](#ref-1)] 식 [(37)](nu-prediction-model-improvement-ko.md#eq-37) 로 구한다 | - |
| $A$ | Proposed Model 의 NU Upper Bound, $A \ge 0$. [[1](#ref-1)] 식 [(35)](nu-prediction-model-improvement-ko.md#eq-35) 의 우변이며, 식 [(23)](nu-prediction-model-improvement-ko.md#eq-23) 의 우변을 쓸 때는 그렇게 적는다 | %p |
| $`I_{\mathrm{min}}`$ | Guaranteed Minimum Improvement, $`I_{\mathrm{min}} = D^{(b)} - A`$, [[1](#ref-1)] 식 [(30)](nu-prediction-model-improvement-ko.md#eq-30), $`I_{\mathrm{min}} \le D^{(b)}`$. 양수이면 개선이 보장된다 | %p |
| $`D_\mu^{(m)}`$, $`D_\sigma^{(m)}`$ | 평균 두께 예측만, 표준편차 예측만 틀린 경우의 NU APE $q$ 분위수, [[1](#ref-1)] 식 [(C1)](nu-prediction-model-improvement-ko.md#eq-c1), [(C2)](nu-prediction-model-improvement-ko.md#eq-c2), $`D_\mu^{(m)} \ge 0`$, $`D_\sigma^{(m)} \ge 0`$ | %p |
| $`\phi_\mu^{(m)}`$, $`\phi_\sigma^{(m)}`$ | $D^{(m)}$ 의 평균 두께, 표준편차 예측오차의 Shapley 기여, [[1](#ref-1)] 식 [(C3)](nu-prediction-model-improvement-ko.md#eq-c3), [(C4)](nu-prediction-model-improvement-ko.md#eq-c4) | %p |
| $`E_{uv,i}`$, $`D_{uv}`$ | 네 조합의 NU APE 와 그 $q$ 분위수, [[1](#ref-1)] 식 [(18)](nu-prediction-model-improvement-ko.md#eq-18), [(19)](nu-prediction-model-improvement-ko.md#eq-19). $u$ 는 평균 두께 예측, $v$ 는 표준편차 예측의 model 이며 0 은 Baseline, 1 은 Proposed 이다. $`E_{uv,i} \ge 0`$, $`D_{uv} \ge 0`$ | %p |
| $`I_\mu`$ | Between-Wafer 개선 효과 $`D_{00} - D_{10}`$, $`I_\mu \le D^{(b)}`$ | %p |
| $`I_\sigma`$ | Within-Wafer 개선 효과 $`D_{00} - D_{01}`$, $`I_\sigma \le D^{(b)}`$ | %p |
| $`I_{\mathrm{combined}}`$ | 전체 개선 효과 $`D_{00} - D_{11} = -\Delta D`$, $`I_{\mathrm{combined}} \le D^{(b)}`$ | %p |
| $`I_{\mathrm{interaction}}`$ | 상호작용 효과 $`I_{\mathrm{combined}} - I_\mu - I_\sigma`$ | %p |
| $`R_\sigma`$ | 표준편차 RPE 감소율 (모든 wafer 공통), [[1](#ref-1)] 식 [(E2)](nu-prediction-model-improvement-ko.md#eq-e2), $`0 \le R_\sigma \le 1`$ | - |
| $`R_\sigma^{\ast}`$ | $D^{(p)}$ 를 최소화하는 $`R_\sigma`$, [[1](#ref-1)] 식 [(E11)](nu-prediction-model-improvement-ko.md#eq-e11), $`0 \le R_\sigma^{\ast} \le 1`$ | - |
| $a$, $b$ † | 표준편차 선형 재보정의 절편, 기울기. 위첨자 $(b)$ 는 Baseline 이고, 기울기 $b$ 와 다르다 | length, - |
| $\gamma$ † | 비율 보정의 계수, $`\sigma_i / \hat{\sigma}_i^{(p)}`$ 의 중앙값, $\gamma \gt 0$ | - |
| $`\tilde{\sigma}_i`$, $`\widetilde{NU}_i`$ † | 재보정한 예측 두께 표준편차, 예측 NU | length, % |
| $`\beta_0`$, $`\beta_1`$ † | $`e_{\sigma,i}^{(p)}`$ 를 $`e_{\sigma,i}^{(b)}`$ 로 회귀한 절편, 기울기 | - |
| $`\varepsilon_i`$ † | 회귀 잔차 | 종속변수의 단위 |
| $n$ † | 구간 또는 split 의 웨이퍼 수, $n \ge 1$ | - |

- 기호, 뜻, 단위는 [[1](#ref-1)] 과 같다. † 는 [[1](#ref-1)] 에 없어 이 문서에서 더한 기호이다.
- 첨자 없는 $\mu$ 와 $\sigma$ 는 값이 아니라 평균 두께 예측과 표준편차 예측이라는 두 요인의 이름이다.
- 수식의 NU 와 오차는 비율로 계산하고, 표와 수치는 100 을 곱해 % 와 %p 로 적는다.

Table 3. Definitions

| Symbol | Definition | Reference |
| :-- | :-- | :-- |
| 부호 오차 (signed error) | $`\hat{\mu}_i^{(m)} - \mu_i`$, $`\hat{\sigma}_i^{(m)} - \sigma_i`$ (기준값: 실측 $`\mu_i`$, $`\sigma_i`$, 대상: 예측 $`\hat{\mu}_i^{(m)}`$, $`\hat{\sigma}_i^{(m)}`$, 단위: length). APE 는 $`\lvert\hat{\sigma}_i^{(m)} - \sigma_i\rvert`$ | [[1](#ref-1)] 식 [(15)](nu-prediction-model-improvement-ko.md#eq-15), [(16)](nu-prediction-model-improvement-ko.md#eq-16) 의 분자 |
| RPE | 부호 오차 / 기준값: $`e_{\mu,i}^{(m)} = (\hat{\mu}_i^{(m)} - \mu_i)/\mu_i = \hat{\mu}_i^{(m)}/\mu_i - 1`$, $`e_{\sigma,i}^{(m)} = (\hat{\sigma}_i^{(m)} - \sigma_i)/\sigma_i = \hat{\sigma}_i^{(m)}/\sigma_i - 1`$ (무차원) | [[1](#ref-1)] 식 [(15)](nu-prediction-model-improvement-ko.md#eq-15), [(16)](nu-prediction-model-improvement-ko.md#eq-16) |
| NU APE | $`E_i^{(m)} = NU_{i,\mathrm{true}}\lvert e_{\sigma,i}^{(m)} - e_{\mu,i}^{(m)}\rvert/(1+e_{\mu,i}^{(m)}) = \lvert NU_{i,\mathrm{pred}}^{(m)} - NU_{i,\mathrm{true}}\rvert`$ | [[1](#ref-1)] 식 [(11)](nu-prediction-model-improvement-ko.md#eq-11), [(17)](nu-prediction-model-improvement-ko.md#eq-17) |
| $D^{(m)}$ | $`Q_q \left( {\lbrace E_i^{(m)} \rbrace}_{i=1}^{M} \right)`$ (웨이퍼 대응 후 분위수, Hyndman–Fan type 7 선형보간). Table 21, 6 의 '평균' 행은 $`Q_q`$ 대신 산술평균 $`\tfrac{1}{M}\sum_i E_i^{(m)}`$ | [[1](#ref-1)] 식 [(12)](nu-prediction-model-improvement-ko.md#eq-12) |
| $\Delta D$ | $D^{(p)} - D^{(b)}$ (음수이면 개선) | [[1](#ref-1)] 식 [(13)](nu-prediction-model-improvement-ko.md#eq-13) |
| $R$ | $1 - D^{(p)}/D^{(b)}$. $R \gt 0$ 이면 개선, $R = 100$ % 이면 $D^{(p)} = 0$, $D^{(b)} \gt 0$ 일 때만 정의 | [[1](#ref-1)] 식 [(14)](nu-prediction-model-improvement-ko.md#eq-14) |
| 개선율 (일반) | $`1 - Q_q(\text{Proposed 오차})/Q_q(\text{Baseline 오차})`$ (무차원, %) | [[1](#ref-1)] 식 [(14)](nu-prediction-model-improvement-ko.md#eq-14) 의 형태 |
| Shapley (2 요인) | 두 요인의 두 투입 순서에 대한 한계 기여의 평균: $`\phi_\sigma^{(m)} = \tfrac12[D_\sigma^{(m)} + (D^{(m)} - D_\mu^{(m)})]`$, $`\phi_\mu^{(m)} = \tfrac12[D_\mu^{(m)} + (D^{(m)} - D_\sigma^{(m)})]`$, $`\phi_\mu^{(m)} + \phi_\sigma^{(m)} = D^{(m)}`$ | [[1](#ref-1)] 식 [(C1)](nu-prediction-model-improvement-ko.md#eq-c1)–[(C5)](nu-prediction-model-improvement-ko.md#eq-c5) |

특수 기호를 읽는 법은 [Appendix A.3](#a3-symbol-pronunciation) 에 있다.

## 4. Assumptions

- 실측 $`\mu_i`$, $`\sigma_i`$ 는 웨이퍼마다 13 점 실측 두께의 평균과 표본 표준편차 (ddof = 1) 이다.
- $D^{(m)}$ 은 두 모델의 $`E_i^{(m)}`$ 를 웨이퍼끼리 대응시킨 뒤 Hyndman–Fan type 7 선형보간의 $`Q_q`$ 로 구한다 (Table 3).
- Proposed 의 $`B_\mu`$, $`B_\sigma`$, $`B_{\sigma^2}`$ 는 test 웨이퍼 44 장에서 RPE 크기의 최대값으로 둔다. 모든 웨이퍼가 지키는 상한 가운데 가장 작은 값이기 때문이다. 이렇게 구한 $\Delta D$ 의 상한은 이 44 장에 대한 값이며, 새 웨이퍼의 RPE 가 이 최대값을 넘으면 성립하지 않는다 ([8.3](#83-condition-check-of-the-proposed-model)).
- 값은 유효숫자 4 자리로 적고, 계산에는 반올림 전의 값을 쓴다. 그러므로 적힌 값으로 다시 계산하면 마지막 자리가 다를 수 있다.
- NU Upper Bound 와 Guaranteed Minimum Improvement 는 $q$ = 0.95 로 구한다. [[1](#ref-1)] 의 수식은 모든 $q$ 에서 성립하지만, 정확도 목표를 꼬리에서 정하려는 것이다 ([꼭지 8](#8-nu-accuracy-target-by-the-two-upper-bounds)).
- $R$ 의 95 % CI 는 웨이퍼 44 장을 복원추출하는 paired bootstrap 으로 구하므로, 웨이퍼를 서로 독립으로 본다. 웨이퍼 사이에 lot 또는 split 단위의 의존성이 있으면 이 CI 는 좁게 나온다. 그 경우 lot 또는 split 단위로 재표본추출해야 한다 ([9.1](#91-dm-vs-q-p)).
- Shapley 기여 $\phi$ 는 참값을 기준으로 한 평가함수 $D^{(m)}$ 에 대한 수학적 기여이며, 그 요인만 바꾼 실제 모델의 인과 효과는 아니다 ([6.2](#62-sigma-and-mu-contributions-to-the-nu-ape)).
- $\sigma$ 선형 재보정은 보정 데이터의 $`\hat{\sigma}_i^{(p)}`$ 범위 (5.592–55.71) 안에서 $`E[\sigma_i \mid \hat{\sigma}_i^{(p)}] = a + b\,\hat{\sigma}_i^{(p)}`$ 를 가정하며, 이 문서의 계수는 test 44 장으로 추정했다 ([7.2](#72-linear-recalibration-of-sigma)).

## 5. Dataset

Table 4. Dataset

| Item | Description |
| :-- | :-- |
| Train | 97 웨이퍼, split 10–50, NU 만 사용 (모델 학습용) |
| Test | 44 웨이퍼, split 70 (15), 80 (22), 90 (7). 실측 $`\mu_i`$, $`\sigma_i`$, NU |
| Baseline | 모든 웨이퍼에 같은 상수: $`\hat{\mu}_i^{(b)}`$ = 617.1, 예측 NU = 1.412 % (train 웨이퍼별 실측 NU 의 중앙값), $`\hat{\sigma}_i^{(b)}`$ = 1.412 % × $`\hat{\mu}_i^{(b)}`$ = 8.714 |
| Proposed | 웨이퍼마다 예측한 $`\hat{\mu}_i^{(p)}`$, $`\hat{\sigma}_i^{(p)}`$, 예측 NU = $`\hat{\sigma}_i^{(p)}/\hat{\mu}_i^{(p)}`$ |
| 파일 | [data/test_actual_and_predictions.csv](data/test_actual_and_predictions.csv): test 44 웨이퍼의 13 점 실측 두께 `p1`–`p13` 과 Proposed 예측 두께 `pred_p1`–`pred_p13`. 웨이퍼는 split 70, 80, 90 의 차례로 있다. 표: [src/nu_case_study_analysis.py](src/nu_case_study_analysis.py). 그림: [src/nu_case_study_figures.py](src/nu_case_study_figures.py) |

## 6. Factors of the NU Accuracy

NU 모델 정확도에 영향을 주는 요인은 주로 $\sigma$ 예측이다. Proposed 에서 $\sigma$ 를 참값으로 바꾸면 P95 $D^{(p)}$ 는 1.754 에서 0.04294 %p 로 줄지만, $\mu$ 를 참값으로 바꾸면 1.715 %p 로만 줄어든다. 큰 $\sigma$ 오차는 대부분 과대예측이다.

### 6.1 RPE of $\mu$ and $\sigma$ (%)

Table 5. RPE of $\mu$ and $\sigma$ (%)

| Quantity | Baseline | Proposed |
| :-- | :--: | :--: |
| $`e_{\mu,i}^{(m)}`$ 평균 / SD | −2.616 / 3.623 | +0.3722 / 0.7778 |
| $`\lvert e_{\mu,i}^{(m)}\rvert`$ P95 | 8.433 | 1.631 |
| $`e_{\sigma,i}^{(m)}`$ 평균 / SD | −37.57 / 20.68 | +9.643 / 22.57 |
| $`\lvert e_{\sigma,i}^{(m)}\rvert`$ 평균 | 38.13 | 19.22 |
| $`\lvert e_{\mu,i}^{(m)}\rvert`$ 최대 | 9.159 | 2.069 |
| $`\lvert e_{\sigma,i}^{(m)}\rvert`$ 최대 | 78.93 | 70.22 |
| $`\lvert e_{\sigma^2,i}^{(m)}\rvert`$ 최대 | 95.56 | 189.7 |

- 평균 두께 RPE 는 평균, 산포, 최대값이 모두 크게 줄었다.
- 표준편차 RPE 는 크기의 평균이 절반으로 줄었으나 최대값은 78.93 → 70.22 % 로 8.714 %p 줄어드는 데 그쳤고, 평균은 과소예측에서 과대예측으로 바뀌었다. 분산 RPE 의 최대값은 95.56 → 189.7 % 로 커졌다.

웨이퍼마다의 $`e_{\sigma,i}^{(m)}`$ 는 아래 Fig 1 이다.

<a id="fig-1"></a>

<img src="nu-prediction-model-improvement-case-study_fig/case-study-e-sigma-by-wafer.svg" width="700" style="max-width: 100%;" alt="Fig 1">

Fig 1. $`e_{\sigma,i}^{(m)}`$ of the Baseline and the Proposed by wafer ([[1](#ref-1)] Eq. [(16)](nu-prediction-model-improvement-ko.md#eq-16))

- 웨이퍼는 Proposed 의 $`e_{\sigma,i}^{(p)}`$ 가 작은 것부터 놓았다.
- Proposed 는 44 장 중 31 장이 과대예측이다. 크기의 최대값 70.22 % 는 맨 오른쪽 웨이퍼 20260127_0023 의 값이다.
- Baseline 은 44 장 중 42 장이 과소예측이다.

### 6.2 $\sigma$ and $\mu$ Contributions to the NU APE

[[1](#ref-1)] 식 [(C1)](nu-prediction-model-improvement-ko.md#eq-c1)–[(C5)](nu-prediction-model-improvement-ko.md#eq-c5) 로 각 모델의 NU APE $q$ 분위수 $D^{(m)}$ 를 참값 기준의 $\sigma$ 기여 $`\phi_\sigma^{(m)}`$ 와 $\mu$ 기여 $`\phi_\mu^{(m)}`$ 로 나누면 아래 Table 6 이다.

Table 6. Split of each model's $D^{(m)}$ into $\sigma$ and $\mu$ contributions (%p)

| $q$ | $D^{(b)}$ | $`\phi_\sigma^{(b)}`$ | $`\phi_\mu^{(b)}`$ | $D^{(p)}$ | $`\phi_\sigma^{(p)}`$ | $`\phi_\mu^{(p)}`$ |
| :--: | :--: | :--: | :--: | :--: | :--: | :--: |
| 0.5 | 0.912 | 0.8759 | 0.03608 | 0.3594 | 0.3608 | −0.001466 |
| 0.9 | 2.582 | 2.434 | 0.1479 | 1.066 | 1.052 | 0.01327 |
| 0.95 | 2.948 | 2.834 | 0.1133 | 1.754 | 1.713 | 0.04122 |
| 0.99 | 4.108 | 3.961 | 0.1468 | 2.658 | 2.607 | 0.05073 |
| 평균 | 1.092 | 1.058 | 0.0337 | 0.505 | 0.4983 | 0.006717 |

- 두 모델 모두 NU APE $q$ 분위수의 대부분이 $`\phi_\sigma^{(m)}`$ 이다 (P95 $`\phi_\sigma^{(m)} / D^{(m)}`$: Baseline 96.16 %, Proposed 97.65 %).
- $\sigma$ 기여를 분산 기여로 부를 때의 해석은 [Appendix B](#appendix-b-invariance-of-the-shapley-contribution-under-reparameterization) 에 있다.

Proposed 의 $\mu$ 나 $\sigma$ 예측만 참값으로 바꾸면 P95 $D^{(p)}$ 는 아래 Table 7 이다.

Table 7. P95 $R$ when the $\sigma$ or $\mu$ prediction changes

| Prediction of the Proposed | P95 $D^{(p)}$ (%p) | P95 $R$ |
| :-- | :--: | :--: |
| 현재 | 1.754 | 40.48 % |
| $\mu$ 를 참값으로 | 1.715 | 41.82 % |
| $\sigma$ 를 참값으로 | 0.04294 | 98.54 % |

- P95 $R$ 는 $\mu$ 를 참값으로 바꾸면 1.34 %p, $\sigma$ 를 참값으로 바꾸면 58.06 %p 오른다.
- $\sigma$ 를 참값으로 바꿀 때 줄어드는 양 $`D^{(p)} - D_\mu^{(p)}`$ (P95 1.754 − 0.04294 = 1.711 %p) 는 Shapley 기여 $`\phi_\sigma^{(p)}`$ (1.713 %p) 와 정의가 다르다.

### 6.3 Wafers with the Largest Variance RPE

분산 RPE 의 크기가 100 % 를 넘은 세 장 모두와 $`E_i^{(p)}`$ 가 가장 큰 다섯 장 중 네 장은 $\sigma$ 를 29 % 이상 과대예측한 웨이퍼이다.

Table 8. Wafers with the largest $`\lvert e_{\sigma^2,i}^{(p)}\rvert`$ of the Proposed

| Wafer | Split | $`e_{\sigma^2,i}^{(p)}`$ (%) | $`e_{\sigma,i}^{(p)}`$ (%) | $`e_{\mu,i}^{(p)}`$ (%) | NU (%) | $`E_i^{(p)}`$ (%p) |
| :--: | :--: | :--: | :--: | :--: | :--: | :--: |
| 20260127_0023 | 90 | +189.7 | +70.22 | −0.5496 | 4.218 | 3.001 |
| 20260127_0022 | 90 | +142.7 | +55.77 | −0.844 | 3.212 | 1.834 |
| 20260127_0011 | 80 | +107.9 | +44.18 | −0.324 | 1.595 | 0.7124 |
| 20260127_0016 | 80 | +81.47 | +34.71 | −0.1184 | 6.317 | 2.203 |
| 20260127_0008 | 80 | −77.91 | −53 | +0.5065 | 2.203 | 1.173 |
| 20260127_0017 | 90 | +67.13 | +29.28 | −0.3868 | 4.373 | 1.302 |

- 위의 세 장은 분산 RPE 의 크기가 100 % 를 넘는다.
- $`E_i^{(p)}`$ 가 가장 큰 다섯 장은 이 표에서 20260127_0011 을 뺀 나머지이다. 20260127_0011 은 NU 가 1.595 % 로 낮아 분산 RPE 가 커도 $`E_i^{(p)}`$ 는 작다. RPE 항 $`\lvert e_{\sigma,i}^{(m)} - e_{\mu,i}^{(m)}\rvert/(1+e_{\mu,i}^{(m)})`$ 이 같으면 $`E_i^{(m)} \propto NU_{i,\mathrm{true}}`$ 이므로, 고 NU 웨이퍼가 꼬리를 차지하기 쉽다.
- 20260127_0008 만 과소예측이다. 이상치 판정 기준은 적용하지 않았다.

### 6.4 Evidence of $\sigma$ Over-Prediction, Bias and Over-Dispersion

$\sigma$ 의 과대예측은 $`\hat{\sigma}_i^{(p)}`$ 가 클수록 커진다. 근거는 아래 네 가지이다.

① 평균 비와 표준편차 비: 평균 비 1.131 은 양의 편향, 표준편차 비 1.501 은 과대 산포이다.

Table 9. Dispersion of predicted and measured $`\sigma_i`$

| Quantity | $`\hat{\sigma}_i^{(p)}`$ | $`\sigma_i`$ (measured) | Ratio |
| :-- | :--: | :--: | :--: |
| 평균 | 17.95 | 15.87 | 1.131 |
| 표준편차 | 9.809 | 6.537 | 1.501 |

② 회귀 기울기: $`\sigma_i = 4.605 + 0.6274\,\hat{\sigma}_i^{(p)}`$ ($R^2$ = 0.8864). 기울기가 1 보다 작으므로 $`\hat{\sigma}_i^{(p)}`$ 가 클수록 과대예측이 커진다.

③ $`\hat{\sigma}_i^{(p)}`$ 구간별 편향: $`\hat{\sigma}_i^{(p)}`$ 가 12 보다 작으면 평균적으로 과소예측, 12 이상이면 과대예측이다.

Table 10. Bias by $`\hat{\sigma}_i^{(p)}`$ range

| $`\hat{\sigma}_i^{(p)}`$ range | $n$ | Mean $`e_{\sigma,i}^{(p)}`$ | Mean $`\hat{\sigma}_i^{(p)} - \sigma_i`$ |
| :-- | :--: | :--: | :--: |
| < 12 | 13 | −10.16 % | −1.221 |
| 12–20 | 18 | +12.9 % | +1.672 |
| ≥ 20 | 13 | +24.94 % | +5.957 |

④ split 별: split 번호가 train split 10–50 에서 멀어질수록 편향과 표준편차 비가 커지고 기울기가 작아진다. 외삽이 원인이라는 것은 split 번호를 외삽 거리로 본 가설이며, 공정 변수나 feature 공간의 거리로는 확인하지 않았다.

Table 11. Bias and dispersion by split

| Split | $n$ | Over-predicted wafers | Mean $`e_{\sigma,i}^{(p)}`$ | SD ratio ($`\mathrm{SD}(\hat{\sigma}_i^{(p)})/\mathrm{SD}(\sigma_i)`$) | Slope ($`\sigma_i`$ on $`\hat{\sigma}_i^{(p)}`$) | $`E_i^{(p)}`$ P95 (%p) |
| :--: | :--: | :--: | :--: | :--: | :--: | :--: |
| 70 | 15 | 9/15 | +2.178 % | 1.24 | 0.766 | 0.6043 |
| 80 | 22 | 15/22 | +6.884 % | 1.431 | 0.6715 | 1.155 |
| 90 | 7 | 7/7 | +34.31 % | 1.775 | 0.5225 | 2.651 |
| 전체 | 44 | 31/44 | +9.643 % | 1.501 | 0.6274 | 1.754 |

## 7. Improvement Direction

개선방향은 $`\hat{\sigma}_i^{(p)}`$ 의 편향과 과대 산포를 바로잡는 것이다. $\sigma$ 선형 재보정은 P95 $D^{(p)}$ 를 1.754 에서 0.7765 %p 로 줄인다. 계수를 test 데이터로 추정했으므로 독립 데이터로 검증해야 한다.

### 7.1 Comparison of the Methods

확인한 세 방법 가운데 P95 $D^{(p)}$ 가 가장 작은 것은 $\sigma$ 선형 재보정이다.

Table 12. Improvement methods and P95 $D^{(p)}$

| Method | P95 $D^{(p)}$ (%p) | Note |
| :-- | :--: | :-- |
| 현재 Proposed | 1.754 | |
| $\sigma$ 선형 재보정 | 0.7765 | LOOCV, P99 1.124 |
| split 별 선형 재보정 | 0.8764 | LOOCV, P99 0.9361 |
| 비율 보정 $`\gamma\,\hat{\sigma}_i^{(p)}`$ | 1.375 | LOOCV, P99 1.98 |
| log–log 재보정 $`\ln\sigma_i = a + b\ln\hat{\sigma}_i^{(p)}`$ | — | 미검증 후보 |
| 꼬리 가중 / quantile loss 학습 | — | 미검증 후보. 학습 목적을 P95 평가 지표에 맞춘다 |
| $`\log\sigma_i`$ 또는 $`\log NU_{i,\mathrm{true}}`$ 타깃 | — | 미검증 후보. NU 에 비례해 커지는 오차를 줄이려는 것 |
| split 70–90 영역 train 데이터 추가 | — | 미검증 후보. 외삽을 줄이려는 것 |

### 7.2 Linear Recalibration of $\sigma$

모델 출력 $`\hat{\sigma}_i^{(p)}`$ 를 실측 $`\sigma_i`$ 에 맞추는 사후 보정 (post-hoc calibration) 이다. 모델은 다시 학습하지 않고 출력만 고친다.

Proposed 의 $`\hat{\sigma}_i^{(p)}`$ 에는 두 가지 체계적 오차가 있다 (Table 11).

1. 편향: $`\hat{\sigma}_i^{(p)}`$ 가 평균적으로 실측보다 크다 ($`e_{\sigma,i}^{(p)}`$ 평균 +9.643 %, 44 장 중 31 장 과대예측).
2. 과대 산포: 웨이퍼 사이의 $`\hat{\sigma}_i^{(p)}`$ 표준편차가 실측의 1.501 배이다. $`\sigma_i`$ 를 $`\hat{\sigma}_i^{(p)}`$ 에 회귀한 기울기가 0.6274 이므로, $`\hat{\sigma}_i^{(p)}`$ 가 1 커질 때 실측 $`\sigma_i`$ 는 평균 0.6274 만 커진다. 즉 $`\hat{\sigma}_i^{(p)}`$ 가 큰 웨이퍼일수록 실측보다 더 크게 예측한다. 📌

선형 재보정 $`\tilde{\sigma}_i = a + b\,\hat{\sigma}_i^{(p)}`$ 는 기울기 $b$ (< 1) 로 퍼짐을 줄이고 절편 $a$ 로 위치를 맞추어 두 오차를 함께 바로잡는다. 이 데이터의 $a$ = 4.605, $b$ = 0.6274 (Table 14) 에서 $`\hat{\sigma}_i^{(p)}`$ 가 $a/(1-b) \approx 12.36$ 보다 크면 줄이고 작으면 키우며, 큰 $`\hat{\sigma}_i^{(p)}`$ 일수록 많이 줄인다. 그러므로 NU APE 의 꼬리를 만드는 고 NU 웨이퍼 ([6.3](#63-wafers-with-the-largest-variance-rpe)) 의 $\sigma$ 과대예측이 주로 바로잡힌다.

Table 13. Steps of the linear recalibration

| Step | Description |
| :-- | :-- |
| 1. 보정 데이터 | 실측 $`\sigma_i`$ 와 Proposed 예측 $`\hat{\sigma}_i^{(p)}`$ 가 있는 validation set (test 와 분리) |
| 2. 계수 추정 | OLS: $`\sigma_i = a + b\,\hat{\sigma}_i^{(p)} + \varepsilon_i`$ |
| 3. 보정 적용 | $`\tilde{\sigma}_i = a + b\,\hat{\sigma}_i^{(p)}`$, $`\widetilde{NU}_i = \tilde{\sigma}_i/\hat{\mu}_i^{(p)}`$ |
| 4. 평가 | test set 에서 $`D^{(p)} = Q_q \left( {\lbrace \lvert\widetilde{NU}_i - NU_{i,\mathrm{true}}\rvert \rbrace}_{i=1}^{M} \right)`$ |

Table 14. Recalibration coefficients

| Coefficient | Role | Value |
| :-- | :-- | :-- |
| $b$ (< 1) | 과대 산포 축소 | 0.6274 (LOOCV 범위 0.6014–0.668) |
| $a$ | 편향 보정 | 4.605 (LOOCV 범위 4.043–5.006) |

보정 과정을 그리면 아래 Fig 2 이다.

<a id="fig-2"></a>

<img src="nu-prediction-model-improvement-case-study_fig/case-study-recalibration.svg" width="900" style="max-width: 100%;" alt="Fig 2">

Fig 2. Linear recalibration of $`\hat{\sigma}_i^{(p)}`$: (a) fit of the OLS line, (b) $`\hat{\sigma}_i^{(p)}`$ before and $`\tilde{\sigma}_i`$ after the recalibration

- (a) 는 Table 13 의 2단계이다. 점은 웨이퍼 44 장이고, 점선보다 오른쪽 아래에 있는 점은 과대예측이다. 초록 직선은 $a$ = 4.605, $b$ = 0.6274 인 OLS 직선이며, ◆ 는 이 직선이 점선과 만나는 12.36 이다.
- (b) 는 Table 13 의 3단계이다. 가로선은 웨이퍼마다 $`\hat{\sigma}_i^{(p)}`$ 가 $`\tilde{\sigma}_i`$ 로 옮겨 간 양이다. 12.36 보다 큰 31 장은 왼쪽으로, 작은 13 장은 오른쪽으로 옮겨진다.
- $`\hat{\sigma}_i^{(p)}`$ 가 가장 큰 웨이퍼 20260127_0016 은 55.71 에서 39.56 으로 줄어 실측 41.36 에 가까워진다.
- 평균은 17.95 에서 실측과 같은 15.87 로, 웨이퍼 사이의 표준편차는 9.809 에서 6.154 로 줄어든다. 실측의 표준편차는 6.537 이다.
- 그림은 44 장 모두로 구한 계수 (in-sample) 를 쓴다. LOOCV 에서는 웨이퍼마다 계수가 Table 14 의 범위에서 조금씩 다르다.

Table 15. P95 $D^{(p)}$ and $R$ before and after the recalibration

| Evaluation | P95 $D^{(p)}$ (%p) | P95 $R$ |
| :-- | :--: | :--: |
| 보정 전 | 1.754 | 40.48 % |
| LOOCV | 0.7765 | 73.66 % |
| in-sample | 0.7346 | 75.08 % |

이 직선이 $`\hat{\sigma}_i^{(p)}`$ 의 범위 안에서 맞는지 확인한 결과는 [Appendix D](#appendix-d-linearity-check-of-the-recalibration) 에 있다.

## 8. NU Accuracy Target by the Two Upper Bounds

정확도 목표치는 목표 최대값 $T$ 를 보장하는 RPE 의 허용 범위와, Baseline 대비 개선을 보장하는 RPE 의 허용 범위의 두 가지이다. 이 데이터에서 P95 개선을 보장하는 목표치는 평균 두께 RPE 상한 1 % 에서 분산 RPE 89.3 % 미만이고, Proposed 의 평균 두께 RPE 최대값 2.069 % 에서는 89.07 % 미만이다. Proposed 는 $\sigma$ 를 크게 과대예측한 웨이퍼 3 장 때문에 89.07 % 를 만족하지 못하지만, $\sigma$ 선형 재보정 뒤에는 만족한다. 식의 유도와 해석은 [[1](#ref-1)] ([6.5](nu-prediction-model-improvement-ko.md#65-nu-upper-bound), [6.6](nu-prediction-model-improvement-ko.md#66-guaranteed-minimum-improvement), [Appendix B.3](nu-prediction-model-improvement-ko.md#b3-error-bound)) 에 있고, 여기서는 이 데이터의 값만 구한다.

### 8.1 NU Upper Bound and Allowed RPE Range

모든 웨이퍼의 평균 두께 RPE 와 표준편차 RPE 의 크기를 각각 $`B_\mu`$, $`B_\sigma`$ 이내로 맞추면, P95 $D^{(m)}$ 는 [[1](#ref-1)] 식 [(23)](nu-prediction-model-improvement-ko.md#eq-23) 의 우변인 NU Upper Bound 를 넘지 않는다. 표준편차 RPE 대신 분산 RPE 의 크기를 $`B_{\sigma^2}`$ 이내로 맞추면, NU Upper Bound 는 식 [(35)](nu-prediction-model-improvement-ko.md#eq-35) 의 우변이다.

```math
D^{(m)} \le \frac{B_\sigma + B_\mu}{1 - B_\mu}\, A_q \hspace{6em} \text{[1] (23)}
```

```math
D^{(m)} \le A_q\, \max \left\lbrace \frac{\sqrt{1 + B_{\sigma^2}}}{1 - B_\mu} - 1,\ 1 - \frac{\sqrt{\max(1 - B_{\sigma^2},\, 0)}}{1 + B_\mu} \right\rbrace \hspace{6em} \text{[1] (35)}
```

입력은 $q$ = 0.95 의 $`A_q`$ = 4.36 % 뿐이다. 두 식은 평가 대상인 test 웨이퍼 44 장이 모두 정한 RPE 상한을 만족할 때 성립한다. 목표 최대값 $T$ 를 먼저 정하면, $D^{(m)} \le T$ 를 보장하는 $`B_\sigma`$ 의 최댓값은 [[1](#ref-1)] 식 [(27)](nu-prediction-model-improvement-ko.md#eq-27) 로 구한다. $`B_{\sigma^2,\mathrm{max}}`$ 는 식 (35) 의 우변을 $T$ 이하로 두고 $`B_{\sigma^2}`$ 에 대해 푼 식 [(37)](nu-prediction-model-improvement-ko.md#eq-37) 로 구한다. 두 값은 아래 Table 16 이다.

Table 16. Largest $`B_\sigma`$ and $`B_{\sigma^2,\mathrm{max}}`$ that guarantee P95 $D^{(m)} \le T$ ([[1](#ref-1)] Eqs. [(27)](nu-prediction-model-improvement-ko.md#eq-27), [(37)](nu-prediction-model-improvement-ko.md#eq-37))

| $T$ (%p) | $`B_\sigma`$ at $`B_\mu`$ = 1 % | $`B_\sigma`$ at 3 % | $`B_\sigma`$ at 5 % | $`B_{\sigma^2,\mathrm{max}}`$ at $`B_\mu`$ = 1 % | $`B_{\sigma^2,\mathrm{max}}`$ at 3 % | $`B_{\sigma^2,\mathrm{max}}`$ at 5 % |
| :--: | :--: | :--: | :--: | :--: | :--: | :--: |
| 3 | 67.12 % | 63.75 % | 60.37 % | 90.08 % | 89.68 % | 89.28 % |
| 2.5 | 55.77 % | 52.62 % | 49.48 % | 81.44 % | 80.7 % | 79.94 % |
| 2 | 44.42 % | 41.5 % | 38.58 % | 70.12 % | 68.92 % | 67.7 % |
| 1.5 | 33.06 % | 30.37 % | 27.69 % | 56.11 % | 54.35 % | 52.56 % |
| 1 | 21.71 % | 19.25 % | 16.79 % | 39.42 % | 37 % | 34.53 % |
| 0.5 | 10.35 % | 8.125 % | 5.895 % | 20.05 % | 16.85 % | 12.14 % |

- $T$ = 1.5 %p, $`B_\mu`$ = 3 % 이면 $`B_\sigma = 1.5 \times 0.97 / 4.36 - 0.03 \approx`$ 30.37 % 이고, $`B_{\sigma^2,\mathrm{max}} = 1 - [(1 - 1.5/4.36) \times 1.03]^2 \approx`$ 54.35 % 이다. 모든 웨이퍼의 평균 두께 RPE 와 표준편차 RPE 의 크기가 각각 3 %, 30.37 % 이내이거나, 평균 두께 RPE 와 분산 RPE 의 크기가 각각 3 %, 54.35 % 이내이면 P95 NU APE 는 1.5 %p 이하이다.
- Proposed 의 표준편차 RPE 크기의 최대값 70.22 % (Table 5) 는 표의 모든 $`B_\sigma`$ 보다 크고, 분산 RPE 크기의 최대값 189.7 % 도 표의 모든 $`B_{\sigma^2,\mathrm{max}}`$ 보다 크다. 그러므로 Proposed 는 표의 어느 $T$ 도 보장하지 못한다.

### 8.2 Guaranteed Minimum Improvement

Proposed 의 NU Upper Bound, 곧 식 (35) 의 우변을 $A$ 로 두면 $A$ 에서 $D^{(b)}$ 를 뺀 값이 $\Delta D$ 의 상한이며, P95 $\Delta D$ 는 이 값을 넘지 않는다. 이 상한의 부호를 바꾼 값이 Guaranteed Minimum Improvement $`I_{\mathrm{min}}`$ 이다 ([[1](#ref-1)] 식 [(30)](nu-prediction-model-improvement-ko.md#eq-30)). 상한이 음수이면, 즉 $A \lt D^{(b)}$ 이면 $`I_{\mathrm{min}}`$ 이 양수이므로, RPE 상한을 만족하는 모델의 개선이 보장된다. 모든 웨이퍼는 평가 대상인 test 웨이퍼 44 장이며, 미래에 생산할 웨이퍼의 개선은 보장하지 않는다. 식 (35) 에는 $`B_{\sigma^2}`$ 를 바로 넣으므로, $`B_\sigma`$ 로 바꾸는 식 [(26)](nu-prediction-model-improvement-ko.md#eq-26) 을 거치는 식 [(33)](nu-prediction-model-improvement-ko.md#eq-33) 보다 상한이 작거나 같다.

```math
\Delta D \le \underbrace{A_q\, \max \left\lbrace \frac{\sqrt{1 + B_{\sigma^2}}}{1 - B_\mu} - 1,\ 1 - \frac{\sqrt{\max(1 - B_{\sigma^2},\, 0)}}{1 + B_\mu} \right\rbrace}_{A} - D^{(b)} = -I_{\mathrm{min}}
```

입력은 [8.1](#81-nu-upper-bound-and-allowed-rpe-range) 의 $`A_q`$ = 4.36 % 와 P95 $D^{(b)}$ = 2.948 %p 이다.

- Baseline 은 모든 웨이퍼의 NU 를 train 웨이퍼별 실측 NU 의 중앙값인 1.412 % 로 예측한다 (Table 4). 그러므로 $D^{(b)}$ 는 test 웨이퍼 44 장의 $`\lvert 1.412 - NU_{i,\mathrm{true}}\rvert`$ 에서 P95 이며, 2.948 %p 이다.
- 1.412 % 도 실측 NU 에서 나온 값이므로, 정확도 목표치는 실측 NU 만으로 정해진다. Proposed 의 예측값은 쓰지 않으므로, 모델을 개발하기 전에 목표치를 정할 수 있다.

Table 17. Upper bound $`-I_{\mathrm{min}}`$ on $\Delta D$ at P95 (%p) by $`B_{\sigma^2}`$ and $`B_\mu`$ ([[1](#ref-1)] Eq. [(35)](nu-prediction-model-improvement-ko.md#eq-35) minus $D^{(b)}$)

| $`B_{\sigma^2}`$ | Under-prediction limit of $`e_{\sigma,i}^{(m)}`$ | Over-prediction limit of $`e_{\sigma,i}^{(m)}`$ | $`B_\mu`$ = 0 % | 1 % | 2 % | 3 % | 4 % | 5 % |
| :--: | :--: | :--: | :--: | :--: | :--: | :--: | :--: | :--: |
| 10 % | −5.132 % | +4.881 % | **−2.724** | **−2.683** | **−2.642** † | **−2.593** † | **−2.544** † | **−2.494** † |
| 20 % | −10.56 % | +9.545 % | **−2.487** | **−2.449** | **−2.411** | **−2.374** | **−2.333** † | **−2.28** † |
| 30 % | −16.33 % | +14.02 % | **−2.236** | **−2.199** | **−2.164** | **−2.129** | **−2.095** | **−2.062** |
| 40 % | −22.54 % | +18.32 % | **−1.965** | **−1.932** | **−1.899** | **−1.867** | **−1.835** | **−1.804** |
| 50 % | −29.29 % | +22.47 % | **−1.671** | **−1.64** | **−1.61** | **−1.581** | **−1.552** | **−1.524** |
| 60 % | −36.75 % | +26.49 % | **−1.345** | **−1.318** | **−1.291** | **−1.265** | **−1.239** | **−1.214** |
| 70 % | −45.23 % | +30.38 % | **−0.9759** | **−0.9522** | **−0.9291** | **−0.9063** | **−0.884** | **−0.8622** |
| 80 % | −55.28 % | +34.16 % | **−0.5377** | **−0.5184** | **−0.4995** | **−0.4809** | **−0.4627** | **−0.4449** |
| 90 % | −68.38 % | +37.84 % | +0.03336 | +0.04701 | +0.0604 | +0.07352 | +0.08639 | +0.09901 |
| 100 % | −100 % | +41.42 % | +1.412 | +1.412 | +1.412 | +1.412 | +1.412 | +1.412 |

- $`B_\mu`$ 와 $`B_{\sigma^2}`$ 는 모든 웨이퍼가 지켜야 하는 RPE 크기의 상한이다.
    - 평균 두께 RPE 는 $`e_{\mu,i}^{(m)} = (\hat{\mu}_i^{(m)} - \mu_i)/\mu_i`$ 이다 (Table 3). $`e_{\mu,i}^{(m)}`$ 는 웨이퍼마다 하나씩 있고 부호가 있으며, $`B_\mu`$ 는 그 크기 $`\lvert e_{\mu,i}^{(m)}\rvert`$ 의 상한이다. 모든 웨이퍼에서 $`\lvert e_{\mu,i}^{(m)}\rvert \le B_\mu`$ 이고, 범위는 $`0 \le B_\mu \lt 1`$ 이다. $`B_\mu`$ = 1 % 이면 모든 웨이퍼에서 예측 평균 두께가 실측값의 ±1 % 안에 있다.
    - $`B_{\sigma^2}`$ 는 분산 RPE 크기의 상한이다. 모든 웨이퍼에서 $`\lvert e_{\sigma^2,i}^{(m)}\rvert \le B_{\sigma^2}`$ 이고, 범위는 $`B_{\sigma^2} \ge 0`$ 이다. $`B_{\sigma^2}`$ = 80 % 이면 모든 웨이퍼에서 예측 분산이 실측값의 ±80 % 안에 있다.
- 둘째 열과 셋째 열은 분산 RPE 의 크기가 $`B_{\sigma^2}`$ 이내일 때 $`e_{\sigma,i}^{(m)}`$ 의 과소예측 한계 $`\sqrt{1 - B_{\sigma^2}} - 1`$ 과 과대예측 한계 $`\sqrt{1 + B_{\sigma^2}} - 1`$ 이다 ([[1](#ref-1)] 식 [(25)](nu-prediction-model-improvement-ko.md#eq-25)). $`B_{\sigma^2}`$ = 90 % 이면 모든 웨이퍼의 $`e_{\sigma,i}^{(m)}`$ 는 −68.38 % 와 +37.84 % 사이에 있다.
- † 는 식 (35) 의 $\max$ 안에서 과대예측의 값 $`\sqrt{1 + B_{\sigma^2}}/(1 - B_\mu) - 1`$ 이 더 큰 칸이다. † 가 없는 칸에서는 과소예측의 값 $`1 - \sqrt{1 - B_{\sigma^2}}/(1 + B_\mu)`$ 이 상한을 정한다.
    - $`B_\mu`$ 가 커지면 과대예측의 값이 과소예측의 값보다 빨리 커진다. 그래서 $`B_{\sigma^2}`$ = 10 % 에서는 $`B_\mu`$ = 2 % 부터, 20 % 에서는 4 % 부터 과대예측의 값이 상한을 정한다.
    - $`B_{\sigma^2}`$ = 100 % 이면 과소예측의 값은 $`B_\mu`$ 와 관계없이 1 이다. 그러므로 상한은 모든 열에서 $`A_q - D^{(b)}`$ = 4.36 − 2.948 = 1.412 %p 이다.
    - † 는 실제 웨이퍼의 예측 방향이 아니라 $\max$ 안의 두 값 가운데 큰 쪽을 표시한다.
- 각 칸의 $`B_{\sigma^2}`$ 와 $`B_\mu`$ 가 정확도 목표치이고, 칸의 값은 모든 웨이퍼가 그 목표치를 지킬 때 보장되는 $\Delta D$ 의 상한이다. $`B_{\sigma^2}`$ = 50 %, $`B_\mu`$ = 3 % 이면 −1.581 %p 가 $\Delta D$ 의 목표치이다. 이때 $A$ 는 2.948 − 1.581 ≈ 1.367 %p 이므로, $D^{(p)}$ 는 1.367 %p 이하가 된다. 🌳
- 상한이 0 이 되는 $`B_{\sigma^2}`$ 는 식 (37) 의 $T$ 에 $D^{(b)}$ 를 넣은 $`B_{\sigma^2,\mathrm{max}}`$ 이며, $`B_\mu`$ = 0, 1, 2, 3, 4, 5 % 에서 각각 89.51, 89.3, 89.09, 88.87, 88.65, 88.43 % 이다. 모든 웨이퍼의 분산 RPE 크기를 이 값보다 작게 맞추면 상한이 음수이므로 개선이 보장된다. 이 값이 개선을 보장하는 가장 느슨한 정확도 목표치이다.
- 상한이 0 이라는 것은 $\Delta D$ = 0 이 아니라 $\Delta D \le 0$ 이라는 뜻이다. $`B_\mu`$ = 0 % 일 때 $`B_{\sigma^2}`$ = 89.51 % 를 식 (35) 에 넣고 $D^{(b)}$ 를 빼면 $(1 - \sqrt{1 - 0.8951}) \times 4.36 - 2.948 \approx 0$ %p 이다.
- $`B_\mu`$ 를 0 % 에서 5 % 로 늘려도 상한이 0 이 되는 $`B_{\sigma^2,\mathrm{max}}`$ 는 1.075 %p 만 낮아진다. 개선의 보장은 주로 분산 RPE 의 최대값으로 정해진다.

### 8.3 Condition Check of the Proposed Model

Proposed 의 NU Upper Bound $A$ 는 4.36 %p 로 $D^{(b)}$ = 2.948 %p 보다 크다. Guaranteed Minimum Improvement $`I_{\mathrm{min}}`$ 이 −1.412 %p 로 음수이므로, 개선이 보장되지 않는다.

Table 18. Conditions of the Guaranteed Minimum Improvement for the Proposed

| Condition | Value of the Proposed | Satisfied |
| :-- | :-- | :--: |
| $`0 \le B_\mu \lt 1`$ | $`B_\mu = \max_i \lvert e_{\mu,i}^{(p)}\rvert`$ = 2.069 % | 예 |
| $`B_{\sigma^2} \ge 0`$ | $`B_{\sigma^2} = \max_i \lvert e_{\sigma^2,i}^{(p)}\rvert`$ = 189.7 % | 예 |
| $`I_{\mathrm{min}} \gt 0`$ | −1.412 %p | 아니오 |

- $`B_{\sigma^2}`$ = 189.7 % 와 $`B_\mu`$ = 2.069 % 를 [[1](#ref-1)] 식 [(35)](nu-prediction-model-improvement-ko.md#eq-35) 에 넣으면 과대예측의 값은 $`\sqrt{1 + 1.897}/(1 - 0.02069) - 1 \approx`$ 0.7381 이고, 과소예측의 값은 $`B_{\sigma^2}`$ 가 100 % 를 넘으므로 1 이다. $A$ 는 큰 쪽인 1 에 $`A_q`$ 를 곱한 4.36 %p 이고, 여기서 $D^{(b)}$ 를 빼면 $\Delta D$ 의 상한은 4.36 − 2.948 = 1.412 %p 이다. 부호를 바꾼 $`I_{\mathrm{min}}`$ 은 −1.412 %p 이다.
- 실측 $D^{(p)}$ 는 1.754 %p 로 $A$ = 4.36 %p 보다 작으므로, 식 (35) 가 성립한다.
- $`B_{\sigma^2}`$ 가 100 % 이상이면 과소예측의 값이 1 이므로, $`B_\mu`$ 와 관계없이 상한은 1.412 %p 이상이다.
- 분산 RPE 의 크기가 100 % 를 넘은 웨이퍼는 3 장이다. $`e_{\sigma^2,i}^{(m)} \ge -1`$ 이므로 과소예측으로는 100 % 를 넘을 수 없고, $\sigma$ 를 41.42 % ($`\sqrt{2} - 1`$) 보다 크게 과대예측한 웨이퍼만 100 % 를 넘는다.
- $`B_\mu`$ = 2.069 % 에서 상한이 0 이 되는 $`B_{\sigma^2,\mathrm{max}}`$ 는 89.07 % 이다. 44 장 중 41 장은 이미 이 값보다 작으므로, 나머지 3 장이 개선의 보장을 막는다.

상한과 실측 $\Delta D$ 를 함께 그리면 아래 Fig 3 이다.

<a id="fig-3"></a>

<img src="nu-prediction-model-improvement-case-study_fig/case-study-bound-vs-b-variance.svg" width="700" style="max-width: 100%;" alt="Fig 3">

Fig 3. Upper bound on $\Delta D$ over $`B_{\sigma^2}`$ and actual $\Delta D$ of the Proposed before and after the recalibration

- 곡선은 $`B_\mu`$ = 2.069 % 에서 구한 $\Delta D$ 의 상한이다. $`B_{\sigma^2}`$ 가 100 % 이상이고 과대예측의 값이 1 이하인 구간에서는 상한이 1.412 %p 로 일정하다. 이 구간은 $`(2 \times 0.9793)^2 - 1 \approx`$ 283.6 % 까지이다.
- 파란 ■ 는 Proposed 의 상한 +1.412 %p, 주황 ■ 는 실측 $\Delta D$ = −1.193 %p 이다. 실측으로는 개선이지만 상한이 양수이므로 이를 보장할 수 없다.
- ◆ 는 $\sigma$ 선형 재보정 뒤의 Proposed 로, 상한이 0 이 되는 점보다 왼쪽에 있다 ([8.5](#85-bounds-after-the-recalibration)).

### 8.4 Gap between the Bound and the Actual Change

Proposed 에서 $\Delta D$ 의 상한 +1.412 %p 는 실측 $\Delta D$ = −1.193 %p 보다 2.605 %p 크다. 이 차이를 [[1](#ref-1)] [Appendix E.6](nu-prediction-model-improvement-ko.md#e6-numerical-check-of-the-guaranteed-minimum-improvement) 의 방법으로 나누고, 표준편차 RPE 의 최대값을 쓴 식 (23) 에서 분산 RPE 의 최대값을 쓴 식 (35) 로 바꾸는 단계를 더하면 아래 Table 19 이다.

Table 19. Gap between the upper bound on $\Delta D$ and the actual $\Delta D$ of the Proposed by replacement step (%p)

| Step | Equation of [[1](#ref-1)] | Increase |
| :-- | :--: | :--: |
| Sign cancellation | [(B4)](nu-prediction-model-improvement-ko.md#eq-b4) | 0 |
| Denominator | [(B5)](nu-prediction-model-improvement-ko.md#eq-b5) | 0.02285 |
| Maximum over wafers | [(B7)](nu-prediction-model-improvement-ko.md#eq-b7) | 1.441 |
| Use of $`B_{\sigma^2}`$ instead of $`B_\sigma`$ | [(35)](nu-prediction-model-improvement-ko.md#eq-35) | 1.142 |
| Gap | | 2.605 |

- 차이의 55.3 % 는 모든 웨이퍼의 RPE 를 최대값으로 두고, 여기에 실측 NU 의 P95 를 곱한 데서 생긴다 (Maximum over wafers, 1.441 / 2.605). 표준편차 RPE 의 최대값 70.22 % 는 웨이퍼 1 장의 값이며, 크기의 평균은 19.22 % 이다 (Table 5).
- 차이의 43.82 % 는 표준편차 RPE 의 최대값 대신 분산 RPE 의 최대값으로 상한을 구한 데서 생긴다 (1.142 / 2.605). 분산 RPE 의 크기만으로는 과대예측과 과소예측을 구분할 수 없어, 식 (35) 는 $`e_{\sigma,i}^{(p)}`$ = −100 % 의 과소예측까지 허용한다. 실제로 가장 큰 과소예측은 웨이퍼 20260127_0008 의 −53 % 이다.
- $`B_\sigma`$ = 70.22 % 를 [[1](#ref-1)] 식 [(23)](nu-prediction-model-improvement-ko.md#eq-23) 에 바로 넣으면 $A$ 는 3.218 %p 이고, $D^{(b)}$ 를 빼도 상한은 +0.2703 %p 로 양수이다. 그러므로 표준편차 RPE 의 최대값을 써도 개선이 보장되지 않는다.
- 두 RPE 의 상쇄를 무시해서 커진 값은 0 %p 이다. P95 를 정하는 고 NU 웨이퍼에서는 표준편차 RPE 와 평균 두께 RPE 의 부호가 서로 달라 (Table 8) 상쇄가 일어나지 않는다.
- 그러므로 상한을 낮추려면 평균 성능이 아니라 오차가 가장 큰 웨이퍼의 표준편차 RPE 를 줄여야 한다.

### 8.5 Bounds after the Recalibration

$\sigma$ 선형 재보정 (LOOCV) 뒤에는 $A$ 가 2.78 %p 로 $D^{(b)}$ = 2.948 %p 보다 작다. $`I_{\mathrm{min}}`$ 이 +0.1674 %p 로 양수이므로, 이 44 장에서는 개선이 보장된다.

Table 20. NU Upper Bound $A$ and Guaranteed Minimum Improvement $`I_{\mathrm{min}}`$ of the Proposed before and after the recalibration (P95)

| Quantity | Before | After (LOOCV) |
| :-- | :--: | :--: |
| $`B_\mu`$ | 2.069 % | 2.069 % |
| $`\max_i \lvert e_{\sigma,i}^{(p)}\rvert`$ | 70.22 % | 39.03 % |
| $`\max_i \lvert e_{\sigma^2,i}^{(p)}\rvert`$ | 189.7 % | 86.33 % |
| 분산 RPE 크기가 100 % 를 넘은 웨이퍼 | 3 장 | 0 장 |
| $A$, 식 (35) | 4.36 %p | 2.78 %p |
| $`I_{\mathrm{min}} = D^{(b)} - A`$, 식 (30) | −1.412 %p | +0.1674 %p |
| $`\max_i \lvert e_{\sigma,i}^{(p)}\rvert`$ 를 $`B_\sigma`$ 로 바로 쓴 $A$, 식 (23) | 3.218 %p | 1.829 %p |
| 식 (23) 의 $A$ 에서 $D^{(b)}$ 를 뺀 $\Delta D$ 의 상한, 식 (33) | +0.2703 %p | −1.118 %p |
| 실측 $D^{(p)}$ | 1.754 %p | 0.7765 %p |
| 실측 $\Delta D$ | −1.193 %p | −2.171 %p |

- 분산 RPE 의 최대값 86.33 % 는 상한이 0 이 되는 89.07 % 보다 2.745 %p 만 작다. 최대값이 2.745 %p 넘게 커지면 상한은 양수가 된다.
- 재보정 뒤 식 (35) 와 식 (23) 의 $A$ 가 0.9508 %p 다른 이유는 분산 RPE 의 크기만으로는 예측 방향을 알 수 없기 때문이다. 최대값 86.33 % 는 $\sigma$ 를 36.5 % 과대예측한 웨이퍼 (20260127_0011) 의 값이지만, 식 (35) 는 같은 크기의 음의 분산 RPE 도 허용하므로 과소예측의 값 $`1 - \sqrt{1 - 0.8633}/1.021 \approx`$ 0.6377 이 상한을 정한다. 실제 표준편차 RPE 크기의 최대값은 39.03 % 이다.
- 그러므로 표준편차 RPE 의 최대값을 알고 있으면 이를 식 (23) 의 $`B_\sigma`$ 로 바로 쓰고, 분산 RPE 의 사양만 있으면 식 (35) 에 $`B_{\sigma^2}`$ 를 바로 넣는다.
- 재보정 뒤 RPE 크기의 최대값은 $\mu$ 2.069 %, $\sigma$ 39.03 % 이므로, $T$ = 2 %p 를 보장하는 $`B_\mu`$ = 3 %, $`B_\sigma`$ = 41.5 % (Table 16) 를 만족한다. 이 44 장에서 P95 NU APE 는 2 %p 이하로 보장된다.
- 새 웨이퍼에서 개선을 보장하려면 test 와 분리한 validation set 으로 계수를 추정하고 (Table 13), 독립 데이터에서도 분산 RPE 의 최대값이 89.07 % 보다 작은지 확인해야 한다. 보정 데이터의 $`\hat{\sigma}_i^{(p)}`$ 범위 밖에서는 이 직선이 맞는지 확인되지 않았다.

## 9. Improvement from the Baseline to the Proposed

Baseline 대비 Proposed 의 개선은 대부분 $\sigma$ 예측의 개선에서 생긴다. P95 NU APE 는 2.948 에서 1.754 %p 로 줄었으나, 꼬리의 개선은 웨이퍼 44 장만으로 확정할 수 없다.

### 9.1 $D^{(m)}$ vs $q$ (%p)

Table 21. $D^{(m)}$ by $q$ (%p) and the 95 % CI of $R$ (paired bootstrap)

| $q$ | $D^{(b)}$ | $D^{(p)}$ | $\Delta D$ | $R$ | $R$ 95 % CI |
| :--: | :--: | :--: | :--: | :--: | :--: |
| 0.5 | 0.912 | 0.3594 | −0.5526 | 60.6 % | 38.84 – 78.18 % |
| 0.75 | 1.374 | 0.5412 | −0.8324 | 60.6 % | 42.44 – 72.29 % |
| 0.9 | 2.582 | 1.066 | −1.516 | 58.73 % | 19.74 – 75.85 % |
| 0.95 | 2.948 | 1.754 | −1.193 | 40.48 % | −0.723 – 74.18 % |
| 0.99 | 4.108 | 2.658 | −1.45 | 35.3 % | −2.663 – 59.15 % |
| 평균 | 1.092 | 0.505 | −0.5865 | 53.73 % | 38.92 – 65.79 % |

- CI 는 웨이퍼 44 장을 복원추출하여 두 모델의 $`E_i^{(m)}`$ 를 짝지어 다시 계산한 $R$ 의 2.5 % 분위수와 97.5 % 분위수이다 (10,000 회).
- 44 웨이퍼에서 P90, P95, P99 는 각각 상위 약 4.4, 2.2, 0.44 장으로 정해지므로 소수 웨이퍼에 민감하다. P95 와 P99 의 CI 는 0 을 포함하므로, 꼬리의 개선은 이 데이터만으로 확정할 수 없다. P99 는 보조 지표로 본다.

두 모델의 $D^{(m)}$ 를 $q$ 에 대해 그리면 아래 Fig 4 이다.

<a id="fig-4"></a>

![D^(m) vs q](nu-prediction-model-improvement-case-study_fig/case-study-d-vs-q.svg)

Fig 4. $D^{(m)}$ vs $q$ ([[1](#ref-1)] Eq. [(12)](nu-prediction-model-improvement-ko.md#eq-12))

- 점은 $q$ = 0.95 의 $D^{(b)}$, $D^{(p)}$ 이다.
- $q$ 를 0.01 에서 1 까지 0.01 간격으로 보면, 0.01–0.04 를 제외한 모든 $q$ 에서 $D^{(p)}$ 가 $D^{(b)}$ 보다 작다.

### 9.2 P90 / P95 Stdev and Variance Improvement Rates

Table 22. P90 and P95 improvement rates of stdev and variance errors

<table>
<thead>
<tr><th align="left">Error type</th><th align="left">Error (unit)</th><th align="center">q</th><th align="center">Baseline</th><th align="center">Proposed</th><th align="center">Improvement rate</th></tr>
</thead>
<tbody>
<tr><td rowspan="2">stdev RPE</td><td rowspan="2">|e<sub>σ,i</sub><sup>(m)</sup>| (%)</td><td align="center">P90</td><td align="center">63.32</td><td align="center">37.9</td><td align="center">40.14 %</td></tr>
<tr><td align="center">P95</td><td align="center">69.19</td><td align="center">51.68</td><td align="center">25.32 %</td></tr>
<tr><td rowspan="2">stdev APE</td><td rowspan="2">|σ̂<sub>i</sub><sup>(m)</sup> − σ<sub>i</sub>| (length)</td><td align="center">P90</td><td align="center">15.05</td><td align="center">6.798</td><td align="center">54.83 %</td></tr>
<tr><td align="center">P95</td><td align="center">19.58</td><td align="center">10.21</td><td align="center">47.84 %</td></tr>
<tr><td rowspan="2">variance RPE</td><td rowspan="2">|e<sub>σ²,i</sub><sup>(m)</sup>| (%)</td><td align="center">P90</td><td align="center">86.54</td><td align="center">74.67</td><td align="center">13.71 %</td></tr>
<tr><td align="center">P95</td><td align="center">90.51</td><td align="center">103.9</td><td align="center">−14.83 %</td></tr>
<tr><td rowspan="2">variance APE</td><td rowspan="2">|(σ̂<sub>i</sub><sup>(m)</sup>)² − σ<sub>i</sub>²| (length²)</td><td align="center">P90</td><td align="center">488.9</td><td align="center">244.7</td><td align="center">49.94 %</td></tr>
<tr><td align="center">P95</td><td align="center">724.5</td><td align="center">537.5</td><td align="center">25.82 %</td></tr>
</tbody>
</table>

- P95 에서 표준편차 RPE 는 25.32 % 줄었지만 분산 RPE 는 14.83 % 늘었다. 분산 RPE $`(1 + e_{\sigma,i}^{(m)})^2 - 1`$ 은 같은 크기의 과소예측보다 과대예측에서 크기가 크고, Proposed 의 큰 오차는 과대예측이기 때문이다.
- Baseline 의 $\sigma$ 오차가 모든 웨이퍼에서 같은 비율로 줄어든다는 가정이 이 데이터에서 성립하지 않는 것은 [Appendix C](#appendix-c-proportional-reduction-assumption) 에 있다.

### 9.3 $\sigma$ and $\mu$ Contributions to $R$

$R$ 는 [[1](#ref-1)] 식 [(C6)](nu-prediction-model-improvement-ko.md#eq-c6) 으로 두 모델의 $\sigma$ 기여의 차이와 $\mu$ 기여의 차이로 나뉜다. 각 모델의 기여는 Table 6 의 값이다.

```math
R = \underbrace{\frac{\phi_\sigma^{(b)} - \phi_\sigma^{(p)}}{D^{(b)}}}_{\sigma\ \text{contribution}} + \underbrace{\frac{\phi_\mu^{(b)} - \phi_\mu^{(p)}}{D^{(b)}}}_{\mu\ \text{contribution}} \hspace{10em} \text{[1] (C6)}
```

두 기여의 합이 $R$ 이므로 기여는 %p 로 쓴다.

Table 23. Split of $R$ into $\sigma$ and $\mu$ contributions

| $q$ | $\sigma$ contribution (%p) | $\mu$ contribution (%p) | $R$ |
| :--: | :--: | :--: | :--: |
| 0.5 | 56.48 | 4.116 | 60.6 % |
| 0.9 | 53.52 | 5.213 | 58.73 % |
| 0.95 | 38.04 | 2.447 | 40.48 % |
| 0.99 | 32.96 | 2.338 | 35.3 % |
| 평균 | 51.26 | 2.472 | 53.73 % |

- $R$ 의 대부분은 $\sigma$ 기여이다. $\sigma$ 기여는 꼬리로 갈수록 줄어든다 (P50 56.48, P90 53.52, P95 38.04, P99 32.96 %p). P95 에서 $R$ 중 $\sigma$ 의 비중은 93.96 % 이다. 꼬리를 차지하는 고 NU 웨이퍼에서 $\sigma$ 를 더 크게 과대예측하기 때문이다. $`e_{\sigma,i}^{(p)}`$ 평균은 실측 NU 상위 11 장에서 +25.59 %, 나머지 33 장에서 +4.328 % 이다.
- $\mu$ 기여는 Table 23 의 $q$ 에서 모두 양수이지만 작다 (2.338–5.213 %p). $`\lvert e_{\mu,i}^{(m)}\rvert`$ P95 는 8.433 → 1.631 % 로 크게 줄었으나 (Table 5), 두 모델 모두 $`\phi_\mu^{(m)}`$ 가 작기 때문이다 (Table 6).

### 9.4 Four-Case Calculation of the Improvement

두 모델의 평균 두께 RPE 와 표준편차 RPE 를 섞은 네 조합으로 P95 개선을 나누면, 개선은 모두 $\sigma$ 예측의 효과이고 $\mu$ 예측의 효과는 음수이다. 계산은 [[1](#ref-1)] [꼭지 7](nu-prediction-model-improvement-ko.md#7-worked-example) 의 차례를 따르며, 웨이퍼 44 장과 $q$ = 0.95 를 쓴다.

Table 24. Wafers that determine $`D_{00}`$ and $`D_{11}`$

| Wafer | NU (%) | $`e_{\mu,i}^{(b)}`$ (%) | $`e_{\sigma,i}^{(b)}`$ (%) | $`e_{\mu,i}^{(p)}`$ (%) | $`e_{\sigma,i}^{(p)}`$ (%) |
| :--: | :--: | :--: | :--: | :--: | :--: |
| 20260127_0017 | 4.373 | −5.061 | −69.34 | −0.3868 | +29.28 |
| 20260123_0007 | 4.286 | −3.927 | −68.35 | +0.6997 | +9.764 |
| 20260127_0022 | 3.212 | +4.865 | −53.9 | −0.844 | +55.77 |

[[1](#ref-1)] 식 [(18)](nu-prediction-model-improvement-ko.md#eq-18) 로 네 조합의 NU APE 를 구하면 아래 Table 25 이다. 마지막 행은 44 장으로 구한 식 [(19)](nu-prediction-model-improvement-ko.md#eq-19) 의 $`D_{uv}`$ 이다.

Table 25. NU APEs of the four cases (%p)

| Wafer | $`E_{00,i}`$ | $`E_{10,i}`$ | $`E_{01,i}`$ | $`E_{11,i}`$ |
| :--: | :--: | :--: | :--: | :--: |
| 20260127_0017 | 2.961 | 3.027 | 1.582 | 1.302 |
| 20260123_0007 | 2.874 | 2.939 | 0.6108 | 0.3858 |
| 20260127_0022 | 1.8 | 1.719 | 1.559 | 1.834 |
| $`D_{uv}`$ (44 장) | 2.948 | 3.014 | 1.578 | 1.754 |

- 첨자의 첫 자리는 $\mu$ 예측, 둘째 자리는 $\sigma$ 예측의 모델이며, 0 은 Baseline, 1 은 Proposed 이다. $`D_{00} = D^{(b)}`$, $`D_{11} = D^{(p)}`$ 이다.
- 44 장의 P95 에 해당하는 순위는 $(44 - 1) \times 0.95 + 1 = 41.85$ 이므로, 정렬한 41 번째 값과 42 번째 값 사이를 0.85 로 보간한다. $`D_{00} = 2.874 + 0.85 \times (2.961 - 2.874) = 2.948`$ %p 이다.

Table 25 의 마지막 행으로 [[1](#ref-1)] Table 5 의 개선 효과를 구하면 아래 Table 26 이다.

Table 26. Model improvement at P95 (%p except $R$)

| Quantity | Value | Quantity | Value |
| :--: | :--: | :--: | :--: |
| $D^{(b)}$ | 2.948 | $`I_\mu`$ | −0.06605 |
| $D^{(p)}$ | 1.754 | $`I_\sigma`$ | 1.369 |
| $\Delta D$ | −1.193 | $`I_{\mathrm{combined}}`$ | 1.193 |
| $R$ (%) | 40.48 | $`I_{\mathrm{interaction}}`$ | −0.11 |

- $\sigma$ 예측만 Proposed 로 바꾸면 P95 NU APE 는 1.369 %p 줄고, $\mu$ 예측만 바꾸면 0.06605 %p 늘어난다.
- $`I_\mu`$ 가 음수인 것은 Baseline 에서 두 RPE 가 일부 상쇄되기 때문이다. 웨이퍼 20260127_0017 의 $`\lvert e_{\sigma,i}^{(b)} - e_{\mu,i}^{(b)}\rvert`$ 는 64.28 % 이고, $\mu$ 예측만 바꾼 $`\lvert e_{\sigma,i}^{(b)} - e_{\mu,i}^{(p)}\rvert`$ 는 68.96 % 로 더 크다.
- [9.3](#93-sigma-and-mu-contributions-to-r) 의 $\mu$ 기여 +2.447 %p 와 $`I_\mu`$ 의 부호가 다른 것은 기준이 다르기 때문이다. $\mu$ 기여는 참값을, $`I_\mu`$ 는 Baseline 을 기준으로 한다.

목표 $T$ = 2 %p 를 보장하는 RPE 상한은 Table 16 에서 $`B_\mu`$ = 3 %, $`B_\sigma`$ = 41.5 % 이다. 세 모델을 이 상한과 견주면 아래 Table 27 이다.

Table 27. Error bound check ($T$ = 2 %p, $`B_\mu`$ = 3 %, $`B_\sigma`$ = 41.5 %)

| Model | Max $`\lvert e_{\mu,i}^{(m)}\rvert`$ | Max $`\lvert e_{\sigma,i}^{(m)}\rvert`$ | Within both bounds | P95 NU APE (%p) |
| :--: | :--: | :--: | :--: | :--: |
| Baseline | 9.159 % | 78.93 % | 아니오 | 2.948 |
| Proposed | 2.069 % | 70.22 % | 아니오 | 1.754 |
| Proposed, 재보정 뒤 (LOOCV) | 2.069 % | 39.03 % | 예 | 0.7765 |

- Proposed 의 실측 $D^{(p)}$ 는 2 %p 보다 작지만 표준편차 RPE 가 $`B_\sigma`$ 를 넘으므로 보장된 값은 아니다. 재보정 뒤에는 두 상한 안에 있어 2 %p 이하가 보장된다.

## References

<a id="ref-1"></a>[1] yRocket. [NU Prediction Model Improvement](https://github.com/ykim2718/Math/blob/main/Statistical%20Process%20Control/NU-Prediction-Model-Improvement/nu-prediction-model-improvement-ko.md). GitHub.

---

## Appendix A. Terminology

### A.1 Glossary

- **%p**: 두 백분율 (%) 의 값을 그대로 뺀 차이.
- **Baseline**: 비교의 기준이 되는 예측 모델. 모든 웨이퍼에 같은 상수 $`\hat{\mu}_i^{(b)}`$, $`\hat{\sigma}_i^{(b)}`$ 를 예측한다.
- **in-sample**: 계수를 추정한 데이터로 그대로 평가한 결과. 실제 성능보다 낙관적이다.
- **LOOCV**: 웨이퍼 하나를 빼고 나머지로 계수를 추정한 다음 뺀 웨이퍼를 예측하기를 모든 웨이퍼에 대해 반복하는 검증.
- **OLS**: 잔차 제곱합을 최소로 하는 선형 회귀.
- **over-dispersion (과대 산포)**: 예측값의 웨이퍼 사이 퍼짐이 실측값보다 큰 상태, $`\mathrm{SD}(\hat{\sigma}_i^{(p)}) \gt \mathrm{SD}(\sigma_i)`$. 여기서는 1.501 배이다. 개별 웨이퍼의 과대예측 ($`\hat{\sigma}_i^{(p)} \gt \sigma_i`$) 이나 양의 편향 ($`e_{\sigma,i}^{(p)}`$ 평균 > 0) 과 다른 현상이다.
- **P90, P95, P99**: $q$ = 0.9, 0.95, 0.99 인 $`Q_q`$.
- **paired bootstrap**: 웨이퍼를 복원추출하되 같은 웨이퍼의 두 모델 오차를 짝지어 함께 뽑아, 통계량의 분포를 구하는 방법.
- **Proposed**: Baseline 과 비교하는 예측 모델. 웨이퍼마다 $`\hat{\mu}_i^{(p)}`$, $`\hat{\sigma}_i^{(p)}`$ 를 예측한다.
- **quantile loss**: 특정 분위수를 맞추도록 과대·과소 오차에 다른 가중을 주는 학습 손실 함수.
- **split**: 공정 조건을 달리하여 나눈 웨이퍼 군. 번호 (10–90) 로 구분한다.
- **test set**: 모델 학습에 쓰지 않고 성능 평가에만 쓰는 데이터. 여기서는 split 70–90 의 44 웨이퍼.
- **train set**: 모델 학습에 쓰는 데이터. 여기서는 split 10–50 의 97 웨이퍼.
- **validation set**: 학습 후 보정 계수 등을 정하는 데 쓰는, test set 과 분리된 데이터.
- **과대예측, 과소예측**: 예측값이 실측값보다 큰 경우, 작은 경우.
- **꼬리 (tail)**: 웨이퍼별 NU APE 분포의 상위 분위수 (P95, P99) 영역.
- **등가 $`R_\sigma`$**: [[1](#ref-1)] 의 Fig E2 곡선에서 실측 Proposed 의 $D^{(p)}$ 를 주는 $`R_\sigma`$.
- **비례 가정**: Proposed 의 표준편차 RPE 가 모든 웨이퍼에서 Baseline 오차의 $`(1-R_\sigma)`$ 배라는 [[1](#ref-1)] 식 [(E3)](nu-prediction-model-improvement-ko.md#eq-e3) 의 가정.
- **사후 보정 (post-hoc calibration)**: 모델을 바꾸지 않고 출력값만 실측에 맞게 변환하는 보정.
- **선형 재보정**: 실측 $`\sigma_i`$ 를 예측 $`\hat{\sigma}_i^{(p)}`$ 에 OLS 로 회귀한 직선으로 $`\hat{\sigma}_i^{(p)}`$ 를 바꾸는 사후 보정.
- **외삽 (extrapolation)**: 학습 데이터의 범위 (split 10–50) 밖 조건 (split 70–90) 에서 예측하는 것.
- **이분산 (heteroscedasticity)**: 회귀 잔차의 분산이 설명변수의 값에 따라 달라지는 성질.
- **편향 (bias)**: 오차의 평균이 0 에서 벗어난 정도. 여기서는 $`e_{\sigma,i}^{(p)}`$ 의 평균.

### A.2 Abbreviations

- **APE**: absolute prediction error (절대예측오차)
- **CI**: confidence interval
- **LOOCV**: leave-one-out cross-validation
- **NU**: Non-Uniformity
- **OLS**: ordinary least squares
- **RPE**: relative prediction error (상대예측오차)
- **SD**: standard deviation

### A.3 Symbol Pronunciation

- $\hat{\sigma}$: 영어로 "sigma hat", 한국어로 "시그마 햇" 이라 읽는다.
- $\tilde{\sigma}$: 영어로 "sigma tilde", 한국어로 "시그마 틸드" 라 읽는다.
- $`R_\sigma^{\ast}`$: 영어로 "R sigma star", 한국어로 "알 시그마 스타" 라 읽는다.
- $`B_\mu`$: 영어로 "B mu", 한국어로 "비 뮤" 라 읽는다.
- $`B_\sigma`$: 영어로 "B sigma", 한국어로 "비 시그마" 라 읽는다.
- $`B_{\sigma^2}`$: 영어로 "B sigma squared", 한국어로 "비 시그마 제곱" 이라 읽는다.
- $\Delta D$: 영어로 "delta D", 한국어로 "델타 디" 라 읽는다.
- $\gamma$: 영어로 "gamma", 한국어로 "감마" 라 읽는다.
- $\phi$: 영어로 "phi", 한국어로 "파이" 라 읽는다.
- $\sum$: 영어로 "sum", 한국어로 "시그마" 라 읽는다.
- $\lvert x \rvert$: 영어로 "absolute value of x", 한국어로 "x 의 절대값" 이라 읽는다.
- $\in$: 영어로 "element of", 한국어로 "속한다" 라 읽는다.
- $\propto$: 영어로 "proportional to", 한국어로 "비례한다" 라 읽는다.
- $`E[\sigma_i \mid \hat{\sigma}_i^{(p)}]`$: 영어로 "expected value of sigma given sigma hat", 한국어로 "시그마 햇이 주어질 때 시그마의 기댓값" 이라 읽는다.

## Appendix B. Invariance of the Shapley Contribution under Reparameterization

분산 $`V_i = \sigma_i^2`$, $`\hat{V}_i^{(m)} = (\hat{\sigma}_i^{(m)})^2`$ 로 쓰면 NU APE 는 아래이다.

```math
E_i^{(m)} = \left\lvert \frac{\sqrt{\hat{V}_i^{(m)}}}{\hat{\mu}_i^{(m)}} - \frac{\sqrt{V_i}}{\mu_i} \right\rvert \hspace{6em} \text{(B1)}
```

$`\sigma_i \gt 0`$ 에서 $`\sigma_i`$ 와 $`V_i`$ 는 일대일 대응하므로, 같은 NU 평가함수와 같은 요인 교체 조건 (예측값과 참값, [[1](#ref-1)] 식 [(C1)](nu-prediction-model-improvement-ko.md#eq-c1)–[(C5)](nu-prediction-model-improvement-ko.md#eq-c5)) 에서 각 조합의 NU APE $q$ 분위수가 같다. 따라서 아래 식이 성립한다.

```math
\phi_V^{(m)} = \phi_\sigma^{(m)} \hspace{6em} \text{(B2)}
```

Table B1. Three relations of $`\sigma_i`$ and $`V_i`$

| Quantity | Relation |
| :-- | :-- |
| 값 자체 | $`V_i = \sigma_i^2`$ |
| RPE | $`e_{\sigma^2,i}^{(m)} = (1+e_{\sigma,i}^{(m)})^2 - 1 = 2e_{\sigma,i}^{(m)} + (e_{\sigma,i}^{(m)})^2`$ |
| NU APE 에 대한 Shapley 기여 | $`\phi_V^{(m)} = \phi_\sigma^{(m)}`$ |

- 앞의 둘은 비선형 관계이고, 셋째는 같은 평가함수에서 요인을 다시 매개변수화한 것이므로 값이 같다.
- (B2) 는 NU APE 에 대한 기여가 같다는 뜻이며, $`\sigma_i`$ 와 $`V_i`$ 의 예측오차나 그 감소율이 같다는 뜻은 아니다 (Table 22: P95 RPE 개선율 $\sigma$ 25.32 %, 분산 −14.83 %).
- 요인의 교체 방식이나 Shapley 기준 상태를 바꾸면 기여가 달라질 수 있다.

## Appendix C. Proportional Reduction Assumption

Baseline 의 $\sigma$ 오차가 모든 웨이퍼에서 같은 비율로 줄어든다는 [[1](#ref-1)] 식 [(E3)](nu-prediction-model-improvement-ko.md#eq-e3) 의 가정은 이 데이터에서 성립하지 않는다 ($`e_{\sigma,i}^{(b)}`$ 와 $`e_{\sigma,i}^{(p)}`$ 의 상관 −0.376). 그러므로 이 가정으로 구한 등가 $`R_\sigma`$ 와 $`R_\sigma^{\ast}`$ 는 개선 목표로 쓰지 않는다.

### C.1 Fig E2 of the Applied Note at P95

Table C1. Fig E2 values at P95

| Quantity | Value |
| :-- | :-- |
| $D^{(b)}$ | 2.948 %p |
| $`D^{(p)}(R_\sigma = 100\,\%)`$ | 0.2957 %p |
| $`R_\sigma^{\ast}`$ [(E11)](nu-prediction-model-improvement-ko.md#eq-e11) | 91.7 %, $D^{(p)}$ = 0.1455 %p |
| 실측 Proposed 의 등가 $`R_\sigma`$ | 40 % ($D^{(p)}$ = 1.754) |
| 실측 $\sigma$ 개선율 (P95, RPE) | 25.32 % |

이 값들을 $`R_\sigma`$ 에 대해 그리면 아래 Fig C1 이다.

<a id="fig-c1"></a>

![P95 D^(p) vs R_sigma](nu-prediction-model-improvement-case-study_fig/case-study-d-vs-r-sigma.svg)

Fig C1. P95 $`D^{(p)}(R_\sigma)`$ from the measured Baseline errors with Eqs. (E1) and (E3) of [[1](#ref-1)]

- 곡선은 Baseline 실측 오차에 [[1](#ref-1)] 식 [(E1)](nu-prediction-model-improvement-ko.md#eq-e1), [(E3)](nu-prediction-model-improvement-ko.md#eq-e3) 를 적용한 값이다. ◆ 는 실측 $D^{(p)}$ 의 등가 $`R_\sigma`$, ● 는 식 [(E11)](nu-prediction-model-improvement-ko.md#eq-e11) 의 $`R_\sigma^{\ast}`$ 이다.
- 등가 $`R_\sigma`$ 는 실측 $D^{(p)}$ 에서 역산한 값이므로, Proposed 의 개선 원인을 보이는 독립 근거가 아니다 ([C.2](#c2-impact-of-the-failed-assumption)).

### C.2 Impact of the Failed Assumption

식 [(E3)](nu-prediction-model-improvement-ko.md#eq-e3) [[1](#ref-1)] $`e_{\sigma,i}^{(p)} = (1-R_\sigma)\,e_{\sigma,i}^{(b)}`$ 는 모든 웨이퍼에서 Proposed 의 $\sigma$ 오차가 Baseline 오차와 같은 부호로, 같은 비율 $`(1-R_\sigma)`$ 만큼 축소된다고 가정한다.

Table C2. Measured departures from Eq. [(E1)](nu-prediction-model-improvement-ko.md#eq-e1) and [(E3)](nu-prediction-model-improvement-ko.md#eq-e3)

| Measurement | Value |
| :-- | :-- |
| corr($`e_{\sigma,i}^{(b)}`$, $`e_{\sigma,i}^{(p)}`$) | −0.376 (가정: +1) |
| $`e_{\sigma,i}^{(m)}`$ 평균 (편향) | Baseline −37.57 %, Proposed +9.643 % (부호 반전) |
| 식 [(E1)](nu-prediction-model-improvement-ko.md#eq-e1) $`e_{\mu,i}^{(p)} = e_{\mu,i}^{(b)}`$ | 불성립 ($`\lvert e_{\mu,i}^{(m)}\rvert`$ P95: 8.433 vs 1.631 %) |

Table C3. Impact of the failed proportional assumption

| Impact | Description |
| :-- | :-- |
| $`R_\sigma`$ 의 비유일성 | 웨이퍼별 비 $`e_{\sigma,i}^{(p)}/e_{\sigma,i}^{(b)}`$ 가 일정하지 않고 부호도 바뀌어, 단일 $`R_\sigma`$ 로 Proposed 를 표현할 수 없다. |
| Fig E2 곡선의 의미 축소 | $`D^{(p)}(R_\sigma)`$ 곡선은 "Baseline 오차를 비례 축소한 가상 모델" 의 성능이며, 실제 Proposed 는 곡선 위에 있지 않다. |
| 등가 $`R_\sigma`$ ≠ 실측 개선율 | 곡선에서 $D^{(p)}$ = 1.754 를 주는 $`R_\sigma`$ = 40 % 이나, 실측 $\sigma$ 개선율은 P95 25.32 % (RPE), 47.84 % (APE) 로 서로 다르다. |
| $`R_\sigma^{\ast}`$ [(E11)](nu-prediction-model-improvement-ko.md#eq-e11) 해석 불가 | 91.7 % 는 비례 축소 시의 최적점일 뿐, 실제 모델 개선 목표치로 사용할 수 없다. |
| 분산 환산 불가 | 분산 RPE 는 $`e_{\sigma^2,i}^{(m)} = 2e_{\sigma,i}^{(m)} + (e_{\sigma,i}^{(m)})^2`$ 이므로, 비례 가정 아래에서도 분산 RPE 의 감소율은 웨이퍼마다 다르고 $`1-(1-R_\sigma)^2`$ 가 아니다. |
| 편향과 과대 산포 누락 | 식 [(E3)](nu-prediction-model-improvement-ko.md#eq-e3) 는 Proposed 의 편향 (+9.643 %) 과 과대 산포 (표준편차 비 1.501) 를 표현하지 못한다 ([6.4](#64-evidence-of-sigma-over-prediction-bias-and-over-dispersion)). |

그러므로 Proposed 는 실측 $`e_{\sigma,i}^{(m)}`$ 의 분위수 비 ([9.2](#92-p90--p95-stdev-and-variance-improvement-rates)) 와 Shapley 분해 ([9.3](#93-sigma-and-mu-contributions-to-r)) 로 평가한다. 편향, 축소, 잔차를 나누려면 $`e_{\sigma,i}^{(p)} = \beta_0 + \beta_1 e_{\sigma,i}^{(b)} + \varepsilon_i`$ 으로 회귀한다.

## Appendix D. Linearity Check of the Recalibration

선형 재보정의 가정 $`E[\sigma_i \mid \hat{\sigma}_i^{(p)}] = a + b\,\hat{\sigma}_i^{(p)}`$ ([꼭지 4](#4-assumptions)) 를 test 44 장으로 확인한 결과는 아래 Table D1 이다.

Table D1. Linearity check of the recalibration

| Check | Result | Judgment |
| :-- | :-- | :-- |
| 2차항 추가 OLS: $`\sigma_i = a + b\,\hat{\sigma}_i^{(p)} + c\,(\hat{\sigma}_i^{(p)})^2 + \varepsilon_i`$ | $c$ 의 t = 0.4316, $R^2$ 0.8864 → 0.8869 | 2차항 불필요 |
| LOOCV P95 / P99 $D^{(p)}$ (%p) | 1차 0.7765 / 1.124, 2차 0.86 / 1.179 | 1차의 오차가 더 작음 |
| $`\hat{\sigma}_i^{(p)}`$ 사분위 구간별 잔차 평균 | 5.592–11.52: +0.0541, 11.82–15.23: −0.3843, 15.72–21.64: −0.1346, 21.89–55.71: +0.4648 | $`\hat{\sigma}_i^{(p)}`$ 에 따라 한 방향으로 커지거나 작아지지 않음 |
| 잔차의 절대값과 $`\hat{\sigma}_i^{(p)}`$ 의 상관 | 0.3091 | 이분산 가능성 |
| split 별 기울기 (Table 11) | 0.766 / 0.6715 / 0.5225 | split 간 기울기 차이 |

- 이 범위에서 1차식에서 벗어난 증거는 없으나, 이분산 가능성과 split 간 기울기 차이로 하나의 직선이 모든 웨이퍼에 맞지 않을 수 있다 (split 별 보정, Table 12).
- 상위 사분위 (21.89–55.71) 는 웨이퍼 11 장이 넓은 범위에 흩어져 있어, 높은 $`\hat{\sigma}_i^{(p)}`$ 쪽의 직선 추정이 불안정하다. $`\hat{\sigma}_i^{(p)}`$ 가 가장 큰 1 장 (55.71) 을 빼면 기울기 $b$ 는 0.6274 에서 0.6014 로 바뀐다.
