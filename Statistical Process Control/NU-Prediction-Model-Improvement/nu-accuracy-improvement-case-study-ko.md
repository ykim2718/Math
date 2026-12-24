# NU Prediction Model Improvement: Case Study of NU Accuracy Improvement
Version 217 | Created: 2026-12-19 | Updated: 2026-12-24 18:51 UTC<br>
총 413 줄 | 읽기 약 20 분 | 이해 약 1 시간 (이공계 학부 4학년 기준)

- [1. Purpose](#1-purpose)
- [2. Conclusion](#2-conclusion)
- [3. Notation](#3-notation)
- [4. Assumptions](#4-assumptions)
- [5. Dataset](#5-dataset)
- [6. NU Accuracy Factors](#6-nu-accuracy-factors)
    - [6.1 σ and μ Contributions to the NU APE](#61-sigma-and-mu-contributions-to-the-nu-ape)
    - [6.2 Bias and Over-Dispersion of σ̂](#62-bias-and-over-dispersion-of-hatsigma)
- [7. NU Accuracy Improvement Direction 🥑](#7-nu-accuracy-improvement-direction-)
- [8. NU Accuracy Target by NU Upper Bound and GMI](#8-nu-accuracy-target-by-nu-upper-bound-and-gmi)
    - [8.1 NU Upper Bound and Allowed RPE Range](#81-nu-upper-bound-and-allowed-rpe-range)
    - [8.2 GMI and Allowed RPE Range](#82-gmi-and-allowed-rpe-range)
    - [8.3 NU Accuracy Target](#83-nu-accuracy-target)
- [9. NU Accuracy Improvement Factors from the Baseline to the Proposed](#9-nu-accuracy-improvement-factors-from-the-baseline-to-the-proposed)
    - [9.1 σ and μ Contributions to R](#91-sigma-and-mu-contributions-to-r)
    - [9.2 NU Accuracy Improvement Factors](#92-nu-accuracy-improvement-factors)
- [References](#references)
- [Appendix A. Terminology](#appendix-a-terminology)
    - [A.1 Glossary](#a1-glossary)
    - [A.2 Abbreviations](#a2-abbreviations)
    - [A.3 Symbol Pronunciation](#a3-symbol-pronunciation)

## 1. Purpose

**Problem Statement**:

- NU 예측 모델의 비교와 개선에 대한 정리 [[1](#ref-1)] 를 실제 데이터에 적용한 예가 필요하다.

**Goal**:

1. NU 모델 정확도에 영향을 주는 요인을 파악한다.
2. 파악된 요인의 개선방향을 제시한다.
3. [[1](#ref-1)] 의 NU Upper Bound 와 GMI 로 NU 예측 모델의 정확도 목표치를 구한다.
    - NU Upper Bound 로 P95 NU APE 를 목표 최댓값 이내로 보장하는 RPE 의 허용 범위를 정한다.
    - GMI 로 Baseline 모델 대비 P95 개선을 보장하는 RPE 의 허용 범위를 정하고, Proposed 모델의 GMI 가 양수인지 판정한다.
4. Baseline 모델 대비 Proposed 모델의 개선요인을 비교한다.

**Non-Goal**:

- 예측 모델의 구조와 개발 방법은 다루지 않는다.

## 2. Conclusion

1. **NU 모델 정확도에 영향을 주는 요인은 주로 $\sigma$ 예측이다.** Proposed 의 P95 NU APE 1.754 %p 중 $\sigma$ 기여의 비율은 0.9765 이다 ([6.1](#61-sigma-and-mu-contributions-to-the-nu-ape)).
2. **개선방향은 $`\hat{\sigma}_i^{(p)}`$ 의 양의 편향을 줄이고 과대 산포를 완화하는 것이다.** $`\hat{\sigma}_i^{(p)}`$ 는 $`\sigma_i`$ 에 비해 평균이 1.131 배, 표준편차가 1.501 배이다 ([6.2](#62-bias-and-over-dispersion-of-hatsigma), [꼭지 7](#7-nu-accuracy-improvement-direction-)).
3. **Proposed 는 test 웨이퍼 44 장에서 Baseline 대비 유리하다.** GMI 가 1.193 %p 로 양수이다. 이 값은 Proposed 의 웨이퍼별 RPE 크기를 상한으로 두고 사후에 구한 것이며, 새 웨이퍼의 개선을 보장하지 않는다 ([8.3](#83-nu-accuracy-target)).

    Table 1. NU Upper Bound and GMI at P95

    | Model | NU Upper Bound $A$ | GMI $`I_{\mathrm{min}} = D^{(b)} - A`$ | Improvement guaranteed |
    | :--: | :--: | :--: | :--: |
    | Baseline | 2.948 %p | 0 %p | - |
    | Proposed | 1.754 %p | 1.193 %p | 예 (이 44 장) |

    - Baseline 은 Table 11 의 Case 2, Proposed 는 Case 3 의 값이다 ([8.3](#83-nu-accuracy-target)).
    - 모든 웨이퍼에 같은 상한을 둘 때 개선을 보장하는 RPE 크기의 상한은 평균 두께 0.03, 표준편차 0.6258 이다 ([8.2](#82-gmi-and-allowed-rpe-range)).
    - P95 NU APE 를 1.0 %p 이하로 보장하는 RPE 크기의 상한은 평균 두께 0.03, 표준편차 0.1925 이다 ([8.3](#83-nu-accuracy-target)).

4. **Baseline 대비 Proposed 의 개선은 대부분 $\sigma$ 예측의 개선에서 생긴다.** P95 NU APE 의 감소율 $R$ = 0.4048 중 $\sigma$ 기여는 0.9396 이다 ([9.2](#92-nu-accuracy-improvement-factors)). $R$ 의 95 % CI (−0.00723 – 0.7418) 는 0 을 포함하므로, P95 의 개선은 44 장만으로 확정할 수 없다 ([9.1](#91-sigma-and-mu-contributions-to-r)).

    Table 2. Factors of the improvement from the Baseline to the Proposed at P95

    | Factor | Baseline | Proposed | Reduction | Contribution to $R$ |
    | :--: | :--: | :--: | :--: | :--: |
    | $\sigma$ 예측 ($`\phi_\sigma^{(m)}`$) | 2.834 %p | 1.713 %p | 1.121 %p | 0.9396 |
    | $\mu$ 예측 ($`\phi_\mu^{(m)}`$) | 0.1133 %p | 0.04122 %p | 0.07212 %p | 0.06043 |
    | 합계 ($D^{(m)}$) | 2.948 %p | 1.754 %p | 1.193 %p | 1 |

## 3. Notation

Table 3. Symbols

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
| $`E_i^{(m)}`$ | NU APE (Table 4), $`E_i^{(m)} \ge 0`$ | %p |
| $`e_{\mu,i}^{(m)}`$ | 평균 두께 RPE (Table 4), $`e_{\mu,i}^{(m)} \gt -1`$ | - |
| $`e_{\sigma,i}^{(m)}`$ | 표준편차 RPE (Table 4), $`e_{\sigma,i}^{(m)} \ge -1`$ | - |
| $q$ | 분위수의 확률, $0 \le q \le 1$ | - |
| $`Q_q`$ | $q$ 분위수 연산자 | - |
| $`A_q`$ | 실측 NU 의 $q$ 분위수, $`A_q \gt 0`$ | % |
| $D^{(m)}$ | NU APE $q$ 분위수 (Table 4), $D^{(m)} \ge 0$ | %p |
| $R$ | NU APE $q$ 분위수 감소율 (Table 4), $R \le 1$ | - |
| $T$ | NU APE $q$ 분위수의 목표 최댓값, $T \ge 0$ | %p |
| $`B_\mu`$ | 모든 wafer 에서 평균 두께 RPE 크기의 상한, $`0 \le B_\mu \lt 1`$ | - |
| $`B_\sigma`$ | 모든 wafer 에서 표준편차 RPE 크기의 상한, $`B_\sigma \ge 0`$ | - |
| $`B_{\mu,i}`$ | wafer $i$ 의 평균 두께 RPE 크기의 상한, $`0 \le B_{\mu,i} \lt 1`$ | - |
| $`B_{\sigma,i}`$ | wafer $i$ 의 표준편차 RPE 크기의 상한, $`B_{\sigma,i} \ge 0`$ | - |
| $`A_i`$ | wafer $i$ 의 NU APE 상한, [[1](#ref-1)] 식 [(33)](nu-prediction-model-improvement-ko.md#eq-33), $`A_i \ge 0`$ | %p |
| $A$ | wafer 별 상한으로 구한 Proposed Model 의 NU Upper Bound, [[1](#ref-1)] 식 [(34)](nu-prediction-model-improvement-ko.md#eq-34), $A \ge 0$ | %p |
| $`I_{\mathrm{min}}`$ | GMI, $`I_{\mathrm{min}} = D^{(b)} - A`$, [[1](#ref-1)] 식 [(30)](nu-prediction-model-improvement-ko.md#eq-30), $`I_{\mathrm{min}} \le D^{(b)}`$. 양수이면 개선이 보장된다 | %p |
| $`\bar{\hat{\sigma}}^{(p)}`$ | $`\hat{\sigma}_i^{(p)}`$ 의 wafer 평균, [[1](#ref-1)] 식 [(38)](nu-prediction-model-improvement-ko.md#eq-38) | length |
| $`\kappa^{(p)}`$ | 현재 표준편차 비, [[1](#ref-1)] 식 [(39)](nu-prediction-model-improvement-ko.md#eq-39), $`\kappa^{(p)} \gt 0`$ | - |
| $\kappa$ | 목표 표준편차 비, $`0 \le \kappa \le \kappa^{(p)}`$ | - |
| $T(\kappa)$ | 표준편차 비가 $\kappa$ 일 때의 NU Upper Bound, [[1](#ref-1)] 식 [(41)](nu-prediction-model-improvement-ko.md#eq-41), $T(\kappa) \ge 0$ | %p |
| $`D_\mu^{(m)}`$, $`D_\sigma^{(m)}`$ | 평균 두께 예측만, 표준편차 예측만 틀린 경우의 NU APE $q$ 분위수, [[1](#ref-1)] 식 [(C1)](nu-prediction-model-improvement-ko.md#eq-c1), [(C2)](nu-prediction-model-improvement-ko.md#eq-c2), $`D_\mu^{(m)} \ge 0`$, $`D_\sigma^{(m)} \ge 0`$ | %p |
| $`\phi_\mu^{(m)}`$, $`\phi_\sigma^{(m)}`$ | $D^{(m)}$ 의 평균 두께, 표준편차 예측오차의 Shapley 기여, [[1](#ref-1)] 식 [(C3)](nu-prediction-model-improvement-ko.md#eq-c3), [(C4)](nu-prediction-model-improvement-ko.md#eq-c4) | %p |

- 기호, 뜻, 단위는 [[1](#ref-1)] 과 같다.
- 첨자 없는 $\mu$ 와 $\sigma$ 는 값이 아니라 평균 두께 예측과 표준편차 예측이라는 두 요인의 이름이다.
- 수식의 NU 는 비율로 계산하고, NU 와 NU 의 차이만 100 을 곱해 % 와 %p 로 적는다. 단위가 `-` 인 기호와 그 밖의 비율은 % 없이 소수로 적는다.

Table 4. Definitions

| Symbol | Definition | Reference |
| :-- | :-- | :-- |
| RPE | $`e_{\mu,i}^{(m)} = (\hat{\mu}_i^{(m)} - \mu_i)/\mu_i = \hat{\mu}_i^{(m)}/\mu_i - 1`$, $`e_{\sigma,i}^{(m)} = (\hat{\sigma}_i^{(m)} - \sigma_i)/\sigma_i = \hat{\sigma}_i^{(m)}/\sigma_i - 1`$ (무차원) | [[1](#ref-1)] 식 [(15)](nu-prediction-model-improvement-ko.md#eq-15), [(16)](nu-prediction-model-improvement-ko.md#eq-16) |
| NU APE | $`E_i^{(m)} = NU_{i,\mathrm{true}}\lvert e_{\sigma,i}^{(m)} - e_{\mu,i}^{(m)}\rvert/(1+e_{\mu,i}^{(m)}) = \lvert NU_{i,\mathrm{pred}}^{(m)} - NU_{i,\mathrm{true}}\rvert`$ | [[1](#ref-1)] 식 [(11)](nu-prediction-model-improvement-ko.md#eq-11), [(17)](nu-prediction-model-improvement-ko.md#eq-17) |
| $D^{(m)}$ | $`Q_q \left( {\lbrace E_i^{(m)} \rbrace}_{i=1}^{M} \right)`$ | [[1](#ref-1)] 식 [(12)](nu-prediction-model-improvement-ko.md#eq-12) |
| $R$ | $1 - D^{(p)}/D^{(b)}$. $R \gt 0$ 이면 개선, $R = 1$ 이면 $D^{(p)} = 0$, $D^{(b)} \gt 0$ 일 때만 정의 | [[1](#ref-1)] 식 [(14)](nu-prediction-model-improvement-ko.md#eq-14) |
| Shapley (2 요인) | 두 요인의 두 투입 순서에 대한 한계 기여의 평균: $`\phi_\sigma^{(m)} = \tfrac12[D_\sigma^{(m)} + (D^{(m)} - D_\mu^{(m)})]`$, $`\phi_\mu^{(m)} = \tfrac12[D_\mu^{(m)} + (D^{(m)} - D_\sigma^{(m)})]`$, $`\phi_\mu^{(m)} + \phi_\sigma^{(m)} = D^{(m)}`$ | [[1](#ref-1)] 식 [(C1)](nu-prediction-model-improvement-ko.md#eq-c1)–[(C5)](nu-prediction-model-improvement-ko.md#eq-c5) |

특수 기호를 읽는 법은 [Appendix A.3](#a3-symbol-pronunciation) 에 있다.

## 4. Assumptions

- 실측 $`\mu_i`$, $`\sigma_i`$ 는 웨이퍼마다 13 점 실측 두께의 평균과 표본 표준편차 (ddof = 1) 이다. 웨이퍼 44 장에 대한 표준편차 (Table 8) 도 ddof = 1 로 구한다.
- $D^{(m)}$ 은 두 모델의 $`E_i^{(m)}`$ 를 웨이퍼끼리 대응시킨 뒤 Hyndman–Fan type 7 선형보간의 $`Q_q`$ 로 구한다 (Table 4).
- Proposed 의 $`B_{\mu,i}`$, $`B_{\sigma,i}`$ 는 test 웨이퍼 44 장 각각의 RPE 크기로 둔다. 웨이퍼마다 지키는 상한 가운데 가장 작은 값이기 때문이다. 이렇게 구한 $A$ 와 $`I_{\mathrm{min}}`$ 은 이 44 장에 대한 값이며, 사후에 계산한 값이므로 새 웨이퍼의 성능을 독립적으로 보장하지 않는다 ([8.3](#83-nu-accuracy-target)).
- 값은 유효숫자 4 자리로 적고, 계산에는 반올림 전의 값을 쓴다. 그러므로 적힌 값으로 다시 계산하면 마지막 자리가 다를 수 있다.
- NU Upper Bound 와 GMI 는 $q$ = 0.95 로 구한다. [[1](#ref-1)] 의 수식은 모든 $q$ 에서 성립하지만, 정확도 목표를 꼬리에서 정하려는 것이다 ([꼭지 8](#8-nu-accuracy-target-by-nu-upper-bound-and-gmi)).
- $R$ 의 95 % CI 는 웨이퍼 44 장을 복원추출하는 paired bootstrap 으로 구하므로, 웨이퍼를 서로 독립으로 본다. 웨이퍼 사이에 의존성이 있으면 이 CI 는 좁게 나온다 ([9.1](#91-sigma-and-mu-contributions-to-r)).
- Shapley 기여 $\phi$ 는 참값을 기준으로 한 평가함수 $D^{(m)}$ 에 대한 수학적 기여이며, 그 요인만 바꾼 실제 모델의 인과 효과는 아니다 ([6.1](#61-sigma-and-mu-contributions-to-the-nu-ape)).

## 5. Dataset

Table 5. Dataset

| Item | Description |
| :-- | :-- |
| Test&nbsp;dataset | 44 웨이퍼. 실측 $`\mu_i`$, $`\sigma_i`$, NU |
| Baseline&nbsp;model | **Median baseline**. 모든 웨이퍼에 같은 상수: $`\hat{\mu}_i^{(b)}`$ = 617.1, 예측 NU = 1.412 % (train 웨이퍼 97&nbsp;장의 웨이퍼별 실측 NU 의 중앙값), $`\hat{\sigma}_i^{(b)}`$ = 1.412 % × $`\hat{\mu}_i^{(b)}`$ = 8.714 |
| Proposed&nbsp;model | 웨이퍼마다 예측한 $`\hat{\mu}_i^{(p)}`$, $`\hat{\sigma}_i^{(p)}`$, 예측 NU = $`\hat{\sigma}_i^{(p)}/\hat{\mu}_i^{(p)}`$ |
| File | [data/test_actual_and_predictions.csv](data/test_actual_and_predictions.csv) (Table 6). 계산: [src/nu_case_study_analysis.py](src/nu_case_study_analysis.py) |

Table 5 처럼 모든 웨이퍼에 같은 상수를 예측하는 모델을 Baseline 으로 삼는 것은 **constant baseline** (상수 예측 baseline) 이라 한다.

- Table 5 의 예측 NU 1.412 % 는 train 웨이퍼별 실측 NU 의 중앙값이므로, 더 구체적으로는 **median baseline** 이다.
- scikit-learn 에서는 이런 모델을 [DummyRegressor](https://scikit-learn.org/stable/modules/generated/sklearn.dummy.DummyRegressor.html) 라 부른다. 항상 train set 의 중앙값을 예측하는 것은 `strategy="median"` 이며, 용도는 실제 모델과 비교하는 "**simple baseline**" 이다. 🌳

이 문서에 필요한 데이터셋의 schema 는 아래 Table 6 이다.

Table 6. Schema of the test data set (one row per wafer, $i$ = 1, …, 44)

| Column or data set | Type | Unit | Source |
| :-- | :--: | :--: | :-- |
| `p1`–`p13` | float | length | 파일. 13 점 실측 두께 |
| `pred_p1`–`pred_p13` | float | length | 파일. 13 점 Proposed 예측 두께 |
| $`{\lbrace \hat{\mu}_i^{(b)} \rbrace}_{i=1}^{44}`$ | float | length | 상수 617.1 (Table 5) |
| $`{\lbrace NU_{i,\mathrm{pred}}^{(b)} \rbrace}_{i=1}^{44}`$ | float | % | 상수 1.412 (Table 5) |

- 이 문서의 다른 값은 모두 이 표의 값으로 계산한다. $`\mu_i`$, $`\sigma_i`$ 는 `p1`–`p13` 의 평균과 표본 표준편차이고, $`\hat{\mu}_i^{(p)}`$, $`\hat{\sigma}_i^{(p)}`$ 는 `pred_p1`–`pred_p13` 의 평균과 표본 표준편차이다. 그 밖의 정의는 Table 3, 4 에 있다.

## 6. NU Accuracy Factors

NU 모델 정확도에 영향을 주는 요인은 주로 $\sigma$ 예측이다.

- **Input**: $`\mu_i`$, $`\sigma_i`$, $`\hat{\mu}_i^{(m)}`$, $`\hat{\sigma}_i^{(m)}`$ ([꼭지 5](#5-dataset))
- **Output**: P95 $D^{(p)}$ 중 $\sigma$ 기여의 비율 0.9765, $`\hat{\sigma}_i^{(p)}`$ 의 평균 비 1.131 과 표준편차 비 1.501

### 6.1 $\sigma$ and $\mu$ Contributions to the NU APE

[[1](#ref-1)] 식 [(C1)](nu-prediction-model-improvement-ko.md#eq-c1)–[(C5)](nu-prediction-model-improvement-ko.md#eq-c5) 로 각 모델의 P95 $D^{(m)}$ 를 참값 기준의 $\sigma$ 기여 $`\phi_\sigma^{(m)}`$ 와 $\mu$ 기여 $`\phi_\mu^{(m)}`$ 로 나누면 아래 Table 7 이다.

Table 7. Split of each model's P95 $D^{(m)}$ into $\sigma$ and $\mu$ contributions (%p)

| Model | $D^{(m)}$ | $`\phi_\sigma^{(m)}`$ | $`\phi_\mu^{(m)}`$ |
| :--: | :--: | :--: | :--: |
| Baseline | 2.948 | 2.834 | 0.1133 |
| Proposed | 1.754 | 1.713 | 0.04122 |

- Proposed 의 P95 NU APE 중 $\sigma$ 기여의 비율 $`\phi_\sigma^{(p)} / D^{(p)}`$ 는 0.9765 이다.

### 6.2 Bias and Over-Dispersion of $\hat{\sigma}$

Proposed 의 $`\hat{\sigma}_i^{(p)}`$ 에는 양의 편향 (평균 비 1.131) 과 과대 산포 (표준편차 비 1.501) 가 있다.

Table 8. Dispersion of predicted and measured $`\sigma_i`$

| Quantity | $`\hat{\sigma}_i^{(p)}`$ | $`\sigma_i`$ (measured) | Ratio |
| :-- | :--: | :--: | :--: |
| 평균 | 17.95 | 15.87 | 1.131 |
| 표준편차 | 9.809 | 6.537 | 1.501 |

Table 8 은 44 장 전체에서 예측 $`\hat{\sigma}_i^{(p)}`$ 의 분포와 실측 $`\sigma_i`$ 의 분포를 비교한 것이다.

- **평균 비 1.131**: 두께의 평균이 아니라 $\sigma$ 의 평균이다. 예측 $\sigma$ 의 44 장 평균 (17.95) 이 실측 $\sigma$ 의 평균 (15.87) 의 1.131 배이다. 전체적으로 크게 예측하는 양의 편향이다.
- **표준편차 비 1.501**: 웨이퍼 44 장에서 구한 예측 표준편차의 표준편차 (9.809) 가 실측 (6.537) 의 1.501 배이다. 웨이퍼마다 $\sigma$ 를 1.501 배로 예측했다는 뜻이 아니라, 웨이퍼 사이의 차이를 실제보다 크게 예측하는 과대 산포이다.
- **표준편차의 표준편차의 물리적 의미**: 웨이퍼 안의 두께 불균일이 웨이퍼마다 얼마나 다른지를 나타낸다.
    - $`\sigma_i`$ 하나는 웨이퍼 $i$ 안에서 13 점 두께가 얼마나 불균일한지를 나타낸다.
    - $`\sigma_i`$ 44 개의 표준편차 (6.537) 가 0 에 가까우면 모든 웨이퍼의 불균일이 비슷하고, 크면 균일한 웨이퍼와 불균일한 웨이퍼가 섞여 있다. 단위는 두께와 같은 length 이다.

## 7. NU Accuracy Improvement Direction 🥑

개선방향은 $`\hat{\sigma}_i^{(p)}`$ 의 양의 편향을 줄이고 과대 산포를 완화하는 것이다.

- **Input**: 평균 비 1.131, 표준편차 비 1.501 (Table 8)
- **Output**: 개선방향, 곧 두 비를 1 에 가깝게 줄이는 것

표준편차 비를 현재 값 $`\kappa^{(p)}`$ = 1.501 에서 $\kappa$ 로 줄일 때의 NU Upper Bound $T(\kappa)$ 는 [[1](#ref-1)] 의 [6.8](nu-prediction-model-improvement-ko.md#68-nu-accuracy-improvement-) 로 구한다. 먼저 44 장의 $`\hat{\sigma}_i^{(p)}`$ 를 그 평균 $`\bar{\hat{\sigma}}^{(p)}`$ = 17.95 쪽으로 같은 비율로 좁힌 표준편차 RPE 를 식 [(40)](nu-prediction-model-improvement-ko.md#eq-40) 으로 구한다.

```math
e_{\sigma,i}(\kappa) := \frac{1}{\sigma_i} \left[ \bar{\hat{\sigma}}^{(p)} + \frac{\kappa}{\kappa^{(p)}} \left( \sigma_i \left( 1 + e_{\sigma,i}^{(p)} \right) - \bar{\hat{\sigma}}^{(p)} \right) \right] - 1 \hspace{6em} \text{[1] (40)}
```

이 RPE 의 크기를 웨이퍼별 상한으로 두면 $T(\kappa)$ 는 식 [(41)](nu-prediction-model-improvement-ko.md#eq-41) 이다.

```math
T(\kappa) := Q_q \left( {\left\lbrace NU_{i,\mathrm{true}}\, \frac{\left| e_{\sigma,i}(\kappa) \right| + \left| e_{\mu,i}^{(p)} \right|}{1 - \left| e_{\mu,i}^{(p)} \right|} \right\rbrace}_{i=1}^{M} \right) \hspace{6em} \text{[1] (41)}
```

$q$ = 0.95 에서 $\kappa$ 를 1.1 까지 줄이며 비교하면 아래 Table 9 이다. $`I_{\mathrm{min}}`$ 은 $D^{(b)} - T(\kappa)$ 이다.

Table 9. $T(\kappa)$ of the Proposed by the standard deviation ratio $\kappa$

| Standard deviation ratio $\kappa$ | $T(\kappa)$ (%p) | $`I_{\mathrm{min}}`$ (%p) |
| :--: | :--: | :--: |
| 1.501 (현재) | 1.754 | 1.193 |
| 1.4 | 1.613 | 1.335 |
| 1.3 | 1.356 | 1.591 |
| 1.25 | 1.184 | 1.764 |
| 1.2 | 1.011 | 1.937 |
| 1.1 | 0.8238 | 2.124 |

- 표준편차 비를 줄이면 $T(\kappa)$ 가 작아진다.
- 평균 비 1.131 은 그대로 둔 가정이며, 모델의 개선 방법이 아니다.

## 8. NU Accuracy Target by NU Upper Bound and GMI

정확도 목표치는 목표 최댓값 $T$ 를 보장하는 RPE 의 허용 범위와 ([§8.1](#81-nu-upper-bound-and-allowed-rpe-range)), Baseline 대비 개선을 보장하는 RPE 의 허용 범위 ([§8.2](#82-gmi-and-allowed-rpe-range)) 두 가지이다.

- **Input**:
    - $`A_q`$ = 4.36 % (test 웨이퍼 44 장의 실측 NU 의 P95)
    - $D^{(b)}$ = 2.948 %p (Table 7)
    - $T$ = 1.0 %p (목표값)
    - $`B_\mu`$ = 0.03 (목표값)
- **Intermediate value**:
    - $`B_\sigma = T\, (1 - B_\mu)/A_q - B_\mu = 1.0 \times 0.97/4.36 - 0.03 \approx`$ 0.1925 ($T$ = 1.0 %p)
    - $`B_\sigma = 2.948 \times 0.97/4.36 - 0.03 \approx`$ 0.6258 ($T = D^{(b)}$)
    - Proposed 의 $A$ = 1.754 %p
- **Output**:
    - 정확도 목표치 (Table 11)
    - Proposed 의 $`I_{\mathrm{min}}`$ = 1.193 %p

식의 유도와 해석은 [[1](#ref-1)] ([6.5](nu-prediction-model-improvement-ko.md#65-nu-upper-bound), [6.6](nu-prediction-model-improvement-ko.md#66-guaranteed-minimum-improvement-gmi), [Appendix B.3](nu-prediction-model-improvement-ko.md#b3-error-bound)) 에 있고, 여기서는 이 데이터의 값만 구한다.

### 8.1 NU Upper Bound and Allowed RPE Range

모든 웨이퍼의 평균 두께 RPE 와 표준편차 RPE 의 크기를 각각 $`B_\mu`$, $`B_\sigma`$ 이내로 맞추면, P95 $D^{(m)}$ 는 [[1](#ref-1)] 식 [(23)](nu-prediction-model-improvement-ko.md#eq-23) 의 우변인 NU Upper Bound 를 넘지 않는다.

```math
D^{(m)} \le \frac{B_\sigma + B_\mu}{1 - B_\mu}\, A_q \hspace{6em} \text{[1] (23)}
```

목표 최댓값 $T$ 를 먼저 정하면, $D^{(m)} \le T$ 를 보장하는 $`B_\sigma`$ 의 최댓값은 [[1](#ref-1)] 식 [(27)](nu-prediction-model-improvement-ko.md#eq-27) 로 구한다. $`B_\mu`$ = 0.03 일 때의 값은 아래 Table 10 이다.

Table 10. Largest $`B_\sigma`$ that guarantees P95 $D^{(m)} \le T$

| $T$ (%p) | $`B_\mu`$ | Calculation | Largest $`B_\sigma`$ |
| :--: | :--: | :--: | :--: |
| 0.5 | 0.03 | $0.5 \times 0.97 / 4.36 - 0.03$ | 0.08125 |
| 1.0 | 0.03 | $1.0 \times 0.97 / 4.36 - 0.03$ | 0.1925 |
| 1.5 | 0.03 | $1.5 \times 0.97 / 4.36 - 0.03$ | 0.3037 |
| 2.0 | 0.03 | $2.0 \times 0.97 / 4.36 - 0.03$ | 0.415 |

Calculation 열은 [[1](#ref-1)] 식 [(27)](nu-prediction-model-improvement-ko.md#eq-27) 의 우변에 $`A_q`$ = 4.36 %, $`B_\mu`$ = 0.03 과 각 행의 $T$ 를 넣은 것이다. 0.97 은 $`1 - B_\mu`$ 이다.

```math
B_\sigma \le \frac{T\, (1 - B_\mu)}{A_q} - B_\mu \hspace{6em} \text{[1] (27)}
```

### 8.2 GMI and Allowed RPE Range

웨이퍼 $i$ 의 평균 두께 RPE 와 표준편차 RPE 의 크기를 각각 $`B_{\mu,i}`$, $`B_{\sigma,i}`$ 이내로 맞추면, 웨이퍼 $i$ 의 NU APE 는 [[1](#ref-1)] 식 [(33)](nu-prediction-model-improvement-ko.md#eq-33) 의 $`A_i`$ 를 넘지 않는다. $A$ 는 $`A_i`$ 의 $q$ 분위수이고 ([[1](#ref-1)] 식 [(34)](nu-prediction-model-improvement-ko.md#eq-34)), GMI 는 $D^{(b)}$ 에서 $A$ 를 뺀 값이다 ([[1](#ref-1)] 식 [(30)](nu-prediction-model-improvement-ko.md#eq-30)).

```math
A_i := NU_{i,\mathrm{true}}\, \frac{B_{\sigma,i} + B_{\mu,i}}{1 - B_{\mu,i}} \hspace{6em} \text{[1] (33)}
```

```math
A := Q_q \left( {\lbrace A_i \rbrace}_{i=1}^{M} \right) \hspace{6em} \text{[1] (34)}
```

```math
I_{\mathrm{min}} := D^{(b)} - A \hspace{6em} \text{[1] (30)}
```

GMI 가 양수이면 웨이퍼별 두 RPE 상한을 만족하는 모델의 개선이 보장된다. 모든 웨이퍼의 상한을 $`B_\mu`$, $`B_\sigma`$ 로 같게 두면 $A$ 는 [[1](#ref-1)] 식 [(23)](nu-prediction-model-improvement-ko.md#eq-23) 의 우변이다. 그러므로 $`I_{\mathrm{min}}`$ 이 0 이 되는 $`B_\sigma`$ 는 [[1](#ref-1)] 식 [(27)](nu-prediction-model-improvement-ko.md#eq-27) 의 $T$ 에 $D^{(b)}$ 를 넣어 구한다.

- $D^{(b)}$ = 2.948 %p, $`B_\mu`$ = 0.03 이면 $`B_\sigma = 2.948 \times 0.97/4.36 - 0.03 \approx`$ 0.6258 이다. 모든 웨이퍼의 표준편차 RPE 크기가 이 값보다 작고 평균 두께 RPE 크기가 0.03 이내이면 개선이 보장된다.
- $D^{(b)}$ 는 Baseline 의 상수 예측 1.412 % (Table 5) 와 실측 NU 로 구한다. Proposed 의 예측값은 이 허용 범위에 쓰지 않는다.

### 8.3 NU Accuracy Target

정확도 목표치와 Proposed 의 GMI 는 아래 Table 11 이다.

Table 11. NU accuracy targets at P95

| Case | Target | Bound on the mean thickness RPE | Bound on the standard deviation RPE | Guaranteed<br>P95 NU APE (%p) | $`I_{\mathrm{min}}`$ (%p) |
| :--: | :-- | :--: | :--: | :--: | :--: |
| 1 | $T$ = 1.0 %p | $`B_\mu`$ = 0.03 | $`B_\sigma`$ = 0.1925 | 1.0 이하 | 1.948 |
| 2 | Baseline<br>($T$ = 2.948 %p) | $`B_\mu`$ = 0.03 | $`B_\sigma`$ = 0.6258 | 2.948 이하 | 0 |
| 3 | Proposed<br>($T$ = 1.754 %p) | $`B_{\mu,i} = \lvert e_{\mu,i}^{(p)} \rvert`$<br>(최댓값 0.02069) | $`B_{\sigma,i} = \lvert e_{\sigma,i}^{(p)} \rvert`$<br>(최댓값 0.7022) | 1.754 이하 | 1.193 |

- Case 1 은 [8.1](#81-nu-upper-bound-and-allowed-rpe-range), Case 2 는 [8.2](#82-gmi-and-allowed-rpe-range) 의 목표치이며, 모든 웨이퍼에 같은 상한을 둔다. Case 3 은 이미 만든 Proposed 의 웨이퍼별 RPE 크기를 상한으로 두고 구한 값이므로, $`I_{\mathrm{min}}`$ 은 사전 보장이 아니라 계산의 확인이다 ([[1](#ref-1)] [6.6](nu-prediction-model-improvement-ko.md#66-guaranteed-minimum-improvement-gmi)).
- Case 3 의 $`I_{\mathrm{min}}`$ 은 양수이므로, Proposed 는 test 웨이퍼 44 장에서 Baseline 대비 유리하다. 이 값은 P95 NU APE 의 실제 감소량 2.948 − 1.754 ≈ 1.193 %p (Table 7) 와 같다. P95 를 정하는 두 웨이퍼는 $`e_{\mu,i}^{(p)} \lt 0`$, $`e_{\sigma,i}^{(p)} \gt 0`$ 이어서 두 RPE 가 서로 상쇄되지 않고, $`A_i`$ 가 $`E_i^{(p)}`$ 와 같기 때문이다.
- Case 2 의 0.6258 은 44 장 모두에 허용한 상한이고, Case 3 의 0.7022 는 Proposed 의 실제 표준편차 RPE 크기의 최댓값이다. 0.6258 이 0.7022 로 커진 것이 아니다.
    - **Case 2**: 웨이퍼 1 장이 0.6258 을 넘으므로, 이 상한으로는 Proposed 의 개선을 보장할 수 없다.
    - **Case 3**: 0.7022 는 그 웨이퍼의 $`A_i`$ 에만 들어가고 $A$ 는 $`A_i`$ 의 P95 이므로, $`I_{\mathrm{min}}`$ 은 양수일 수 있다.
- Table 11 에는 표준편차 RPE 로 구한 값을 쓴다. 분산 RPE 로 구하면 ([[1](#ref-1)] 식 [(B15)](nu-prediction-model-improvement-ko.md#eq-b15)) $A$ = 3.012 %p, $`I_{\mathrm{min}}`$ = −0.0639 %p 로, 이 데이터에서는 더 보수적이다.
    - **원인**: 분산 RPE 의 크기만 상한으로 두면, 표준편차를 과대예측한 웨이퍼에도 같은 크기의 과소예측이 허용된다. 그래서 과대예측한 31 장은 모두 $`A_i`$ 가 Case 3 보다 크다.
    - **적용 범위**: 분산 RPE 로 구한 값이 언제나 더 보수적인 것은 아니다 ([[1](#ref-1)] [Appendix B.4](nu-prediction-model-improvement-ko.md#b4-gmi-comparison-variance-rpe-versus-standard-deviation-rpe)).

Baseline 과 Proposed 의 웨이퍼별 RPE 상한과 P95 NU APE 를 비교하면 아래 Table 12 이다.

Table 12. Wafer-wise RPE bounds and P95 NU APE of the Baseline and the Proposed

| Model | Largest bound on the mean thickness RPE | Largest bound on the standard deviation RPE | NU Upper Bound (%p) | P95 NU APE (%p) |
| :--: | :--: | :--: | :--: | :--: |
| Baseline | 0.09159 | 0.7893 | 3.356 | 2.948 |
| Proposed | 0.02069 | 0.7022 | 1.754 | 1.754 |

- **Baseline 대비 Proposed 의 웨이퍼별 RPE 상한이 줄어, P95 NU APE 가 작아졌다.** 단, P95 의 개선은 test 웨이퍼 44 장만으로 확정할 수 없다 ([9.1](#91-sigma-and-mu-contributions-to-r)).
- 두 모델의 NU Upper Bound 는 웨이퍼별 RPE 크기를 상한으로 두고 [[1](#ref-1)] 식 [(33)](nu-prediction-model-improvement-ko.md#eq-33), [(34)](nu-prediction-model-improvement-ko.md#eq-34) 로 구했다. Table 1 의 Baseline 값 2.948 %p 는 모든 웨이퍼에 같은 상한을 둔 Table 11 의 Case 2 의 값이어서 3.356 %p 와 다르다.
- 상한이 줄어든 웨이퍼는 44 장 중 평균 두께 37 장, 표준편차 32 장이다.
    - 나머지는 대부분 실측값이 Baseline 의 상수 (Table 5) 에 가까워, Baseline 의 RPE 크기가 이미 작은 웨이퍼이다.

## 9. NU Accuracy Improvement Factors from the Baseline to the Proposed

Baseline 대비 Proposed 의 개선은 대부분 $\sigma$ 예측의 개선에서 생긴다. P95 NU APE 는 2.948 에서 1.754 %p 로 줄었으나, 꼬리의 개선은 웨이퍼 44 장만으로 확정할 수 없다.

- **Input**: $D^{(m)}$, $`\phi_\sigma^{(m)}`$, $`\phi_\mu^{(m)}`$ (Table 7)
- **Output**: P95 $R$ = 0.4048, 개선요인 (Table 13)

### 9.1 $\sigma$ and $\mu$ Contributions to $R$

$R$ 는 [[1](#ref-1)] 식 [(C6)](nu-prediction-model-improvement-ko.md#eq-c6) 으로 $\sigma$ 항과 $\mu$ 항으로 나뉜다. $`\phi_\sigma^{(m)}`$, $`\phi_\mu^{(m)}`$ 는 Table 7 의 값이다.

```math
R = \underbrace{\frac{\phi_\sigma^{(b)} - \phi_\sigma^{(p)}}{D^{(b)}}}_{\sigma\ \text{term}} + \underbrace{\frac{\phi_\mu^{(b)} - \phi_\mu^{(p)}}{D^{(b)}}}_{\mu\ \text{term}} \hspace{10em} \text{[1] (C6)}
```

$\sigma$ 기여와 $\mu$ 기여는 각 항을 $R$ 로 나눈 값, 즉 $R$ 중 그 항의 비중으로 적는다. 두 기여의 합은 1 이며, $R \ne 0$ 일 때만 정의된다.

- P95 $R$ 는 0.4048 이고, $\sigma$ 기여는 0.9396, $\mu$ 기여는 0.06043 이다.
- P95 $R$ 의 95 % CI 는 −0.00723 – 0.7418 이다 (paired bootstrap 10,000 회). CI 가 0 을 포함하므로, P95 의 개선은 이 데이터만으로 확정할 수 없다.

### 9.2 NU Accuracy Improvement Factors

Baseline 대비 Proposed 의 개선요인은 아래 Table 13 이다. 주된 개선요인은 $\sigma$ 예측이다.

Table 13. NU accuracy improvement factors at P95

| Factor | Reduction of $D^{(m)}$ (%p) | Contribution to $R$ | Result |
| :--: | :--: | :--: | :-- |
| $\sigma$ 예측 | 1.121 | 0.9396 | 주된 개선요인 |
| $\mu$ 예측 | 0.07212 | 0.06043 | 기여가 작다 |

- 둘째 열은 Table 7 의 $`\phi_\sigma^{(b)} - \phi_\sigma^{(p)}`$ 와 $`\phi_\mu^{(b)} - \phi_\mu^{(p)}`$, 셋째 열은 [9.1](#91-sigma-and-mu-contributions-to-r) 의 값이다.

## References

<a id="ref-1"></a>[1] yRocket. [NU Prediction Model Improvement](https://github.com/ykim2718/Math/blob/main/Statistical%20Process%20Control/NU-Prediction-Model-Improvement/nu-prediction-model-improvement-ko.md). GitHub.

---

## Appendix A. Terminology

### A.1 Glossary

- **%p**: 두 백분율 (%) 의 값을 그대로 뺀 차이.
- **Baseline**: 비교의 기준이 되는 예측 모델. 모든 웨이퍼에 같은 상수 $`\hat{\mu}_i^{(b)}`$, $`\hat{\sigma}_i^{(b)}`$ 를 예측한다.
- **over-dispersion (과대 산포)**: 웨이퍼 사이에서 구한 $`\hat{\sigma}_i^{(p)}`$ 의 표준편차가 $`\sigma_i`$ 의 표준편차보다 큰 상태. 여기서는 1.501 배이다. 개별 웨이퍼의 과대예측 ($`\hat{\sigma}_i^{(p)} \gt \sigma_i`$) 이나 양의 편향 (평균 비 > 1) 과 다른 현상이다.
- **P95**: $q$ = 0.95 인 $`Q_q`$.
- **paired bootstrap**: 웨이퍼를 복원추출하되 같은 웨이퍼의 두 모델 오차를 짝지어 함께 뽑아, 통계량의 분포를 구하는 방법.
- **Proposed**: Baseline 과 비교하는 예측 모델. 웨이퍼마다 $`\hat{\mu}_i^{(p)}`$, $`\hat{\sigma}_i^{(p)}`$ 를 예측한다.
- **test set**: 모델 학습에 쓰지 않고 성능 평가에만 쓰는 데이터. 여기서는 44 웨이퍼.
- **train set**: 모델 학습에 쓰는 데이터. 여기서는 97 웨이퍼.
- **꼬리 (tail)**: 웨이퍼별 NU APE 분포의 상위 분위수 (P95) 영역.
- **편향 (bias)**: 예측값의 평균이 실측값의 평균에서 벗어난 정도. 여기서는 $`\hat{\sigma}_i^{(p)}`$ 와 $`\sigma_i`$ 의 평균 비 1.131 이다.

### A.2 Abbreviations

- **APE**: absolute prediction error (절대예측오차)
- **CI**: confidence interval
- **GMI**: Guaranteed Minimum Improvement
- **NU**: Non-Uniformity
- **RPE**: relative prediction error (상대예측오차)

### A.3 Symbol Pronunciation

- $\hat{\sigma}$: 영어로 "sigma hat", 한국어로 "시그마 햇" 이라 읽는다.
- $\bar{\sigma}$: 영어로 "sigma bar", 한국어로 "시그마 바" 라 읽는다.
- $`B_\mu`$: 영어로 "B mu", 한국어로 "비 뮤" 라 읽는다.
- $`B_\sigma`$: 영어로 "B sigma", 한국어로 "비 시그마" 라 읽는다.
- $`B_{\mu,i}`$: 영어로 "B mu sub i", 한국어로 "비 뮤 아이" 라 읽는다.
- $`B_{\sigma,i}`$: 영어로 "B sigma sub i", 한국어로 "비 시그마 아이" 라 읽는다.
- $\phi$: 영어로 "phi", 한국어로 "파이" 라 읽는다.
- $\kappa$: 영어로 "kappa", 한국어로 "카파" 라 읽는다.
- $\lvert x \rvert$: 영어로 "absolute value of x", 한국어로 "x 의 절대값" 이라 읽는다.
- $\in$: 영어로 "element of", 한국어로 "속한다" 라 읽는다.
