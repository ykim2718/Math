# NU Prediction Model Improvement: Case Study
Version 192 | Created: 2026-12-19 | Updated: 2026-12-24 07:39 UTC<br>
총 355 줄 | 읽기 약 20 분 | 이해 약 1 시간 (이공계 학부 4학년 기준)

- [1. Purpose](#1-purpose)
- [2. Conclusion](#2-conclusion)
- [3. Notation](#3-notation)
- [4. Assumptions](#4-assumptions)
- [5. Dataset](#5-dataset)
- [6. NU Accuracy Factors](#6-nu-accuracy-factors)
    - [6.1 σ and μ Contributions to the NU APE](#61-sigma-and-mu-contributions-to-the-nu-ape)
    - [6.2 Bias and Over-Dispersion of σ̂](#62-bias-and-over-dispersion-of-hatsigma)
- [7. NU Accuracy Improvement Direction](#7-nu-accuracy-improvement-direction)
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
3. [[1](#ref-1)] 의 NU Upper Bound 와 GMI 로, 이 데이터의 실측 NU 만으로 NU 예측 모델의 정확도 목표치를 구한다.
    - NU Upper Bound 로 P95 NU APE 를 목표 최댓값 이내로 보장하는 RPE 의 허용 범위를 정한다.
    - GMI 로 Baseline 모델 대비 P95 개선을 보장하는 RPE 의 허용 범위를 정하고, Proposed 모델이 이 범위를 만족하는지 판정한다.
4. Baseline 모델 대비 Proposed 모델의 개선요인을 비교한다.

**Non-Goal**:

- 예측 모델의 구조와 개발 방법은 다루지 않는다.

## 2. Conclusion

1. **NU 모델 정확도에 영향을 주는 요인은 주로 $\sigma$ 예측이다.** Proposed 의 P95 NU APE 1.754 %p 중 $\sigma$ 기여의 비율은 0.9765 이다 ([6.1](#61-sigma-and-mu-contributions-to-the-nu-ape)).
2. **개선방향은 $`\hat{\sigma}_i^{(p)}`$ 의 양의 편향을 줄이고 과대 산포를 완화하는 것이다.** $`\hat{\sigma}_i^{(p)}`$ 는 $`\sigma_i`$ 에 비해 평균이 1.131 배, 표준편차가 1.501 배이다 ([6.2](#62-bias-and-over-dispersion-of-hatsigma), [꼭지 7](#7-nu-accuracy-improvement-direction)).
3. **Proposed 의 P95 개선은 보장되지 않는다.** 모든 웨이퍼의 RPE 크기가 평균 두께 0.03, 분산 0.8887 이내여야 개선이 보장되지만, Proposed 는 웨이퍼 3 장이 분산의 범위를 넘는다 ([8.3](#83-nu-accuracy-target)).

    Table 1. NU Upper Bound and GMI at P95

    | Model | NU Upper Bound $A$ | GMI $`I_{\mathrm{min}} = D^{(b)} - A`$ | Improvement guaranteed |
    | :--: | :--: | :--: | :--: |
    | Baseline | 2.948 %p | 0 %p | - |
    | Proposed (Case 3) | 4.36 %p | −1.412 %p | 아니오 |
    | Proposed (Case 4) | 3.218 %p | −0.2703 %p | 아니오 |

    - Baseline 은 Table 10 의 Case 2 의 값이고, Proposed 는 분산 RPE 최댓값으로 구한 Case 3 과 표준편차 RPE 최댓값으로 구한 Case 4 의 값이다 ([8.3](#83-nu-accuracy-target)).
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
| $`e_{\sigma^2,i}^{(m)}`$ | 분산 RPE, [[1](#ref-1)] 식 [(24)](nu-prediction-model-improvement-ko.md#eq-24), $`e_{\sigma^2,i}^{(m)} \ge -1`$ | - |
| $q$ | 분위수의 확률, $0 \le q \le 1$ | - |
| $`Q_q`$ | $q$ 분위수 연산자 | - |
| $`A_q`$ | 실측 NU 의 $q$ 분위수, $`A_q \gt 0`$ | % |
| $D^{(m)}$ | NU APE $q$ 분위수 (Table 4), $D^{(m)} \ge 0$ | %p |
| $R$ | NU APE $q$ 분위수 감소율 (Table 4), $R \le 1$ | - |
| $T$ | NU APE $q$ 분위수의 목표 최댓값, $T \ge 0$ | %p |
| $`B_\mu`$ | 모든 wafer 에서 평균 두께 RPE 크기의 상한, $`0 \le B_\mu \lt 1`$ | - |
| $`B_\sigma`$ | 모든 wafer 에서 표준편차 RPE 크기의 상한, $`B_\sigma \ge 0`$ | - |
| $`B_{\sigma^2}`$ | 모든 wafer 에서 분산 RPE 크기의 상한, $`B_{\sigma^2} \ge 0`$ | - |
| $`B_{\sigma^2,\mathrm{max}}`$ | 정해진 상한 또는 목표 최댓값을 지키는 최대 $`B_{\sigma^2}`$. 이 문서에서는 [[1](#ref-1)] 식 [(37)](nu-prediction-model-improvement-ko.md#eq-37) 로 구한다 | - |
| $A$ | Proposed Model 의 NU Upper Bound, $A \ge 0$. [[1](#ref-1)] 식 [(35)](nu-prediction-model-improvement-ko.md#eq-35) 의 우변이며, 식 [(23)](nu-prediction-model-improvement-ko.md#eq-23) 의 우변을 쓸 때는 그렇게 적는다 | %p |
| $`I_{\mathrm{min}}`$ | GMI, $`I_{\mathrm{min}} = D^{(b)} - A`$, [[1](#ref-1)] 식 [(30)](nu-prediction-model-improvement-ko.md#eq-30), $`I_{\mathrm{min}} \le D^{(b)}`$. 양수이면 개선이 보장된다 | %p |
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
- Proposed 의 $`B_\mu`$, $`B_{\sigma^2}`$ 는 test 웨이퍼 44 장에서 RPE 크기의 최댓값으로 둔다. 모든 웨이퍼가 지키는 상한 가운데 가장 작은 값이기 때문이다. 이렇게 구한 $A$ 와 $`I_{\mathrm{min}}`$ 은 이 44 장에 대한 값이며, 사후에 계산한 값이므로 새 웨이퍼의 성능을 독립적으로 보장하지 않는다 ([8.3](#83-nu-accuracy-target)).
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

## 7. NU Accuracy Improvement Direction

개선방향은 $`\hat{\sigma}_i^{(p)}`$ 의 양의 편향을 줄이고 과대 산포를 완화하는 것이다.

- **Input**: 평균 비 1.131, 표준편차 비 1.501 (Table 8)
- **Output**: 개선방향, 곧 두 비를 1 에 가깝게 줄이는 것

## 8. NU Accuracy Target by NU Upper Bound and GMI

정확도 목표치는 목표 최댓값 $T$ 를 보장하는 RPE 의 허용 범위와 ([§8.1](#81-nu-upper-bound-and-allowed-rpe-range)), Baseline 대비 개선을 보장하는 RPE 의 허용 범위의 ([§8.2](#82-gmi-and-allowed-rpe-range)) 두 가지이다.

- **Input**:
    - $`A_q`$ = 4.36 % (test 웨이퍼 44 장의 실측 NU 의 P95)
    - $D^{(b)}$ = 2.948 %p (Table 7)
    - $T$ = 1.0 %p (목표값)
    - $`B_\mu`$ = 0.03 (목표값)
- **Intermediate value**:
    - $`B_{\sigma^2,\mathrm{max}} = 1 - [(1 - 2.948/4.36) \times 1.03]^2 \approx`$ 0.8887
    - $`B_\sigma = T\, (1 - B_\mu)/A_q - B_\mu = 1.0 \times 0.97/4.36 - 0.03 \approx`$ 0.1925 ($T$ = 1.0 %p)
    - Proposed 의 RPE 최댓값:
        - 평균 두께 0.02069 = $`\max_i \lvert \hat{\mu}_i^{(p)}/\mu_i - 1 \rvert`$
        - 분산 1.897 = $`\max_i \lvert (\hat{\sigma}_i^{(p)}/\sigma_i)^2 - 1 \rvert`$
- **Output**:
    - 정확도 목표치 (Table 10)
    - Proposed 의 $`I_{\mathrm{min}}`$ = −1.412 %p (개선이 보장되지 않는다)

식의 유도와 해석은 [[1](#ref-1)] ([6.5](nu-prediction-model-improvement-ko.md#65-nu-upper-bound), [6.6](nu-prediction-model-improvement-ko.md#66-gmi), [Appendix B.3](nu-prediction-model-improvement-ko.md#b3-error-bound)) 에 있고, 여기서는 이 데이터의 값만 구한다.

### 8.1 NU Upper Bound and Allowed RPE Range

모든 웨이퍼의 평균 두께 RPE 와 표준편차 RPE 의 크기를 각각 $`B_\mu`$, $`B_\sigma`$ 이내로 맞추면, P95 $D^{(m)}$ 는 [[1](#ref-1)] 식 [(23)](nu-prediction-model-improvement-ko.md#eq-23) 의 우변인 NU Upper Bound 를 넘지 않는다.

```math
D^{(m)} \le \frac{B_\sigma + B_\mu}{1 - B_\mu}\, A_q \hspace{6em} \text{[1] (23)}
```

목표 최댓값 $T$ 를 먼저 정하면, $D^{(m)} \le T$ 를 보장하는 $`B_\sigma`$ 의 최댓값은 [[1](#ref-1)] 식 [(27)](nu-prediction-model-improvement-ko.md#eq-27) 로 구한다. $`B_\mu`$ = 0.03 일 때의 값은 아래 Table 9 이다.

Table 9. Largest $`B_\sigma`$ that guarantees P95 $D^{(m)} \le T$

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

표준편차 RPE 대신 분산 RPE 의 크기를 $`B_{\sigma^2}`$ 이내로 맞추면, NU Upper Bound 는 [[1](#ref-1)] 식 [(35)](nu-prediction-model-improvement-ko.md#eq-35) 의 우변이다.

```math
D^{(m)} \le A_q\, \max \left\lbrace \frac{\sqrt{1 + B_{\sigma^2}}}{1 - B_\mu} - 1,\ 1 - \frac{\sqrt{\max(1 - B_{\sigma^2},\, 0)}}{1 + B_\mu} \right\rbrace \hspace{6em} \text{[1] (35)}
```

이 우변이 $D^{(b)}$ 보다 작으면 RPE 상한을 만족하는 모델의 개선이 보장된다. 우변을 $D^{(b)}$ 와 같게 하는 $`B_{\sigma^2}`$ 를 Break-Even Variance RPE Bound 라 부르며, [[1](#ref-1)] 식 [(37)](nu-prediction-model-improvement-ko.md#eq-37) 의 $T$ 에 $D^{(b)}$ 를 넣은 $`B_{\sigma^2,\mathrm{max}}`$ 이다.

- $D^{(b)}$ = 2.948 %p, $`B_\mu`$ = 0.03 이면 $`B_{\sigma^2,\mathrm{max}} = 1 - [(1 - 2.948/4.36) \times 1.03]^2 \approx`$ 0.8887 이다. 모든 웨이퍼의 분산 RPE 크기가 이 값보다 작으면 개선이 보장된다.
- $D^{(b)}$ 는 Baseline 의 상수 예측 1.412 % (Table 5) 와 실측 NU 로 구한다. Proposed 의 예측값은 쓰지 않으므로, 목표치는 실측 NU 만으로 정해진다.

### 8.3 NU Accuracy Target

정확도 목표치는 아래 Table 10 이다.

Table 10. NU accuracy targets at P95

| Case | Target | Basis | $`B_\mu`$ | $`B_\sigma`$ | $`B_{\sigma^2}`$ | Guaranteed<br>P95 NU APE (%p) | $`I_{\mathrm{min}}`$ (%p) |
| :--: | :-- | :--: | :--: | :--: | :--: | :--: | :--: |
| 1 | $T$ = 1.0 %p | NU Upper Bound | 0.03 | 0.1925 | - | 1.0 이하 | 1.948 |
| 2 | Baseline ($T$ = 2.948 %p) | NU GMI | 0.03 | - | 0.8887 | 2.948 이하 | 0 |
| 3 | Proposed | NU GMI | 0.02069 | - | 1.897 | 4.36 이하 | −1.412 |
| 4 | Proposed | NU GMI | 0.02069 | 0.7022 | - | 3.218 이하 | −0.2703 |

- Case 1 은 [8.1](#81-nu-upper-bound-and-allowed-rpe-range), Case 2 는 [8.2](#82-gmi-and-allowed-rpe-range) 의 값이다. Case 3 은 목표치가 아니라, Proposed 의 RPE 크기의 최댓값으로 구한 값이다.
- Proposed 의 RPE 크기의 최댓값은 평균 두께 0.02069, 분산 1.897 이다. 44 장 중 3 장의 분산 RPE 크기가 0.8887 을 넘으므로, Proposed 는 Case 2 의 목표치를 만족하지 못한다.
- Case 3 은 $`I_{\mathrm{min}} \lt 0`$ 이므로, 보장되는 P95 NU APE (4.36 %p 이하) 가 Case 2 의 Baseline (2.948 %p 이하) 보다 나쁘다. 즉 Proposed 의 개선은 보장되지 않는다. 다만 이 데이터에서 P95 NU APE 는 Baseline 2.948 에서 Proposed 1.754 %p 로 줄었다 (Table 7).
- Table 7 에서 Baseline 대비 Proposed 의 P95 NU APE 가 줄었는데도 Case 3 의 $`I_{\mathrm{min}}`$ 이 음수인 것은, 두 값의 계산에 쓰는 RPE 가 다르기 때문이다. 📌
    - **P95 NU APE**: 웨이퍼 44 장 각각의 예측오차로 구한다. 감소량은 2.948 − 1.754 ≈ 1.193 %p 이다 (Table 2).
    - **$`I_{\mathrm{min}}`$**: 44 장 모두에 RPE 크기의 최댓값을 적용한 상한 $A$ = 4.36 %p 로 구한다. 41 장의 분산 RPE 크기는 0.8887 이내이지만, 나머지 3 장 중 가장 큰 1.897 이 $A$ 를 정하므로 $A$ 는 1.754 %p 보다 크다.
    - **두 값의 관계**: $`I_{\mathrm{min}}`$ 은 감소량의 하한이다 ([[1](#ref-1)] 식 [(31)](nu-prediction-model-improvement-ko.md#eq-31)). 감소량 1.193 %p 는 하한 −1.412 %p 보다 크므로 두 값은 모순이 아니다.
    - **Case 2 의 0**: Baseline 의 RPE 로 구한 값이 아니라, $A$ 를 $D^{(b)}$ = 2.948 %p 와 같게 둔 기준값이다. 그러므로 Case 3 의 음수는 정확도가 나빠졌다는 뜻이 아니라, 개선을 보장할 수 없다는 뜻이다.
- Case 4 는 Case 3 의 분산 RPE 최댓값 1.897 대신 표준편차 RPE 최댓값 0.7022 = $`\max_i \lvert \hat{\sigma}_i^{(p)}/\sigma_i - 1 \rvert`$ 를 쓰고, 상한 $A$ 를 [[1](#ref-1)] 식 [(23)](nu-prediction-model-improvement-ko.md#eq-23) 으로 구한 값이다.
    - $A = (0.7022 + 0.02069)/(1 - 0.02069) \times 4.36 \approx$ 3.218 %p 이고, $`I_{\mathrm{min}}`$ = 2.948 − 3.218 ≈ −0.2703 %p 이다.
    - Case 3 보다 $A$ 가 작지만 $`I_{\mathrm{min}} \lt 0`$ 이므로, Proposed 의 개선은 여전히 보장되지 않는다.

## 9. NU Accuracy Improvement Factors from the Baseline to the Proposed

Baseline 대비 Proposed 의 개선은 대부분 $\sigma$ 예측의 개선에서 생긴다. P95 NU APE 는 2.948 에서 1.754 %p 로 줄었으나, 꼬리의 개선은 웨이퍼 44 장만으로 확정할 수 없다.

- **Input**: $D^{(m)}$, $`\phi_\sigma^{(m)}`$, $`\phi_\mu^{(m)}`$ (Table 7)
- **Output**: P95 $R$ = 0.4048, 개선요인 (Table 11)

### 9.1 $\sigma$ and $\mu$ Contributions to $R$

$R$ 는 [[1](#ref-1)] 식 [(C6)](nu-prediction-model-improvement-ko.md#eq-c6) 으로 $\sigma$ 항과 $\mu$ 항으로 나뉜다. $`\phi_\sigma^{(m)}`$, $`\phi_\mu^{(m)}`$ 는 Table 7 의 값이다.

```math
R = \underbrace{\frac{\phi_\sigma^{(b)} - \phi_\sigma^{(p)}}{D^{(b)}}}_{\sigma\ \text{term}} + \underbrace{\frac{\phi_\mu^{(b)} - \phi_\mu^{(p)}}{D^{(b)}}}_{\mu\ \text{term}} \hspace{10em} \text{[1] (C6)}
```

$\sigma$ 기여와 $\mu$ 기여는 각 항을 $R$ 로 나눈 값, 즉 $R$ 중 그 항의 비중으로 적는다. 두 기여의 합은 1 이며, $R \ne 0$ 일 때만 정의된다.

- P95 $R$ 는 0.4048 이고, $\sigma$ 기여는 0.9396, $\mu$ 기여는 0.06043 이다.
- P95 $R$ 의 95 % CI 는 −0.00723 – 0.7418 이다 (paired bootstrap 10,000 회). CI 가 0 을 포함하므로, P95 의 개선은 이 데이터만으로 확정할 수 없다.

### 9.2 NU Accuracy Improvement Factors

Baseline 대비 Proposed 의 개선요인은 아래 Table 11 이다. 주된 개선요인은 $\sigma$ 예측이다.

Table 11. NU accuracy improvement factors at P95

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
- **Break-Even Variance RPE Bound**: $`I_{\mathrm{min}}`$ 이 0 이 되는 $`B_{\sigma^2}`$. [[1](#ref-1)] 식 [(37)](nu-prediction-model-improvement-ko.md#eq-37) 의 $T$ 에 $D^{(b)}$ 를 넣은 $`B_{\sigma^2,\mathrm{max}}`$ 이다.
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
- $`B_\mu`$: 영어로 "B mu", 한국어로 "비 뮤" 라 읽는다.
- $`B_\sigma`$: 영어로 "B sigma", 한국어로 "비 시그마" 라 읽는다.
- $`B_{\sigma^2}`$: 영어로 "B sigma squared", 한국어로 "비 시그마 제곱" 이라 읽는다.
- $\phi$: 영어로 "phi", 한국어로 "파이" 라 읽는다.
- $\lvert x \rvert$: 영어로 "absolute value of x", 한국어로 "x 의 절대값" 이라 읽는다.
- $\in$: 영어로 "element of", 한국어로 "속한다" 라 읽는다.
