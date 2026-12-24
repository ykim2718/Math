# NU Prediction Model Improvement: Case Study of Within-Wafer Improvement
Version 265 | Created: 2026-12-24 | Updated: 2026-12-24 18:58 UTC<br>
총 217 줄 | 읽기 약 10 분 | 이해 약 1 시간 (이공계 학부 4학년 기준)

- [1. Purpose](#1-purpose)
- [2. Conclusion](#2-conclusion)
- [3. Notation](#3-notation)
- [4. Assumptions](#4-assumptions)
- [5. Standard Deviation Prediction Error Reduction](#5-standard-deviation-prediction-error-reduction)
- [6. NU APE as a Function of the Reduction Rate](#6-nu-ape-as-a-function-of-the-reduction-rate)
- [7. Reduction Rate Minimizing the NU APE Quantile](#7-reduction-rate-minimizing-the-nu-ape-quantile)
- [8. Worked Example](#8-worked-example)
- [References](#references)
- [Appendix A. Terminology](#appendix-a-terminology)
    - [A.1 Glossary](#a1-glossary)
    - [A.2 Abbreviations](#a2-abbreviations)
    - [A.3 Symbol Pronunciation](#a3-symbol-pronunciation)

## 1. Purpose

**Problem Statement**:

- NU 예측 model 에서 Within-Wafer 예측 성능만 개선할 때, 표준편차 RPE 를 줄인 만큼 NU APE $q$ 분위수도 줄어드는지 알 수 없다.

**Goal**:

1. Within-Wafer 예측 성능만 개선되는 가상 시나리오에서, 표준편차 RPE 를 더 줄이면 NU APE $q$ 분위수도 늘 줄어드는지 가린다.
2. 같은 시나리오에서, NU APE $q$ 분위수를 가장 작게 하는 표준편차 RPE 의 감소율을 정한다.

**Non-Goal**:

- 평균 두께의 예측 개선.
- NU 예측 개선의 판정, 요인 분해와 상한. 이 내용은 NU Prediction Model Improvement [[1](#ref-1)] 에 있다.
- 실제 model 의 검증.

## 2. Conclusion

1. 표준편차 RPE 를 더 줄인다고 NU APE $q$ 분위수가 늘 줄지는 않는다 ([꼭지 7](#7-reduction-rate-minimizing-the-nu-ape-quantile)).
    - 가정한 분포의 data 에서 NU APE 95 % 분위수는 감소율 91.6 % 에서 0.2322 %p 이고, 감소율 100 % 에서는 0.2529 %p 로 더 크다 ([Fig 1](#fig-1)).
2. NU APE $q$ 분위수를 가장 작게 하는 감소율은 $q$ 에 따라 다를 수 있으며, 격자 탐색으로 근사한다 ([식 (8)](#eq-8)).
    - 가정한 분포의 data 에서 NU APE 95 % 분위수를 가장 작게 하는 감소율은 91.6 % 이다 ([Fig 1](#fig-1)).

결론에 쓴 input 과 output 의 값은 아래 Table 1 이고, 계산은 [꼭지 8](#8-worked-example) 에 있다.

Table 1. Input and output values of the conclusions

| Input                  | Value     | Output                                        | Value     |
| :--------------------: | :-------: | :-------------------------------------------: | :-------: |
| $q$                    | 0.95      | $D^{(b)}$                                     | 0.7919 %p |
| $M$                    | 100       | $R_{\sigma,q}^{\ast}$                         | 91.6 %    |
| $NU_{i,\mathrm{true}}$ | U[2, 4] % | $D^{(p)}$ at $R_\sigma = R_{\sigma,q}^{\ast}$ | 0.2322 %p |
| $m_\mu$                | -3 %      | $D^{(p)}$ at $R_\sigma = 100$ %               | 0.2529 %p |
| $s_\mu$                | 3 %       | -                                             | -         |
| $m_\sigma$             | -10 %     | -                                             | -         |
| $s_\sigma$             | 10 %      | -                                             | -         |

## 3. Notation

Table 2. Symbols

| Symbol                       | Meaning                                                                            |
| :--------------------------: | :--------------------------------------------------------------------------------: |
| $M$                          | sample wafer 수                                                                    |
| $i$                          | wafer index, $1 \le i \le M$                                                       |
| $m \in \lbrace b, p \rbrace$ | Baseline 또는 Proposed Model                                                       |
| $NU_{i,\mathrm{true}}$       | wafer $i$ 의 실측 NU, $NU_{i,\mathrm{true}} \gt 0$                                 |
| $e_{\mu,i}^{(m)}$            | wafer $i$ 의 평균 두께 RPE, $e_{\mu,i}^{(m)} \gt -1$                               |
| $e_{\sigma,i}^{(m)}$         | wafer $i$ 의 표준편차 RPE, $e_{\sigma,i}^{(m)} \ge -1$                             |
| $e_{\mu,i}$                  | wafer $i$ 의 평균 두께 RPE (두 model 공통)                                         |
| $E_i^{(m)}$                  | wafer $i$ 의 NU APE                                                                |
| $Q_q$                        | $q$ 분위수 연산자, $0 \le q \le 1$, 선형 보간 (Hyndman–Fan type 7 [[2](#ref-2)])   |
| $D^{(m)}$                    | NU APE $q$ 분위수                                                                  |
| $R$                          | NU APE $q$ 분위수 감소율 $1 - D^{(p)} / D^{(b)}$                                   |
| $R_\sigma$                   | 표준편차 RPE 감소율 (모든 wafer 공통)                                              |
| $k_i$                        | wafer $i$ 의 오차 비율 $e_{\mu,i} / e_{\sigma,i}^{(b)}$                            |
| $R_{\sigma,i}^{\ast}$        | wafer $i$ 의 NU APE 를 최소화하는 $R_\sigma$                                       |
| $R_{\sigma,q}^{\ast}$        | wafer 별 $k_i$ 에서 $D^{(p)}$ 를 최소화하는 $R_\sigma$                             |
| $m_\mu$                      | Baseline Model 의 $e_{\mu,i}$ 분포의 평균                                          |
| $s_\mu$                      | Baseline Model 의 $e_{\mu,i}$ 분포의 표준편차                                      |
| $m_\sigma$                   | Baseline Model 의 $e_{\sigma,i}^{(b)}$ 분포의 평균                                 |
| $s_\sigma$                   | Baseline Model 의 $e_{\sigma,i}^{(b)}$ 분포의 표준편차                             |

수식의 NU 와 오차는 비율로 계산하고, 그림과 수치는 100 을 곱해 % 와 %p 로 적는다. 특수 기호를 읽는 법은 [Appendix A.3](#a3-symbol-pronunciation) 에 있다.

## 4. Assumptions

- 평균 두께 RPE 가 고정된 개선 시나리오를 가정한다.

<a id="eq-1"></a>

```math
e_{\mu,i}^{(p)} = e_{\mu,i}^{(b)} = e_{\mu,i} \hspace{19em} (1)
```

- 모든 wafer 에 같은 $R_\sigma$ 를 쓰는 가상 시나리오이며, 실제 model 에서 성립한다는 보장은 없다.
- 표준편차 RPE 는 반대 부호로 전환되지 않는다 ($0 \le R_\sigma \le 1$).
- $D^{(b)} \gt 0$ 이다. $k_i$ 는 $e_{\sigma,i}^{(b)} \ne 0$ 일 때 정의한다.
- 표준편차의 예측 개선이 Within-Wafer 공간 변동 성분 전체의 예측 개선을 보장하지는 않는다.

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

$R_\sigma = 0$ 이면 $e_{\sigma,i}^{(p)} = e_{\sigma,i}^{(b)}$ 이고 식 (1) 에 의해 평균 두께 RPE 도 같으므로, Proposed Model 과 Baseline Model 의 wafer 별 평균 두께, 표준편차, NU 예측값이 같다. 위치별 두께 profile 까지 같지는 않다.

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

Wafer 마다 감소율이 다르면 식 (5) 에 wafer 별 감소율을 넣어 $Q_q$ 를 구한다.

## 7. Reduction Rate Minimizing the NU APE Quantile

**표준편차 RPE 를 더 줄인다고 NU APE $q$ 분위수가 늘 줄지는 않는다.** $k_i$ 가 wafer 마다 다르면 최소점도 wafer 마다 다를 수 있기 때문이다. $R_\sigma$ 의 범위가 $[0, 1]$ 이므로, 식 (5) 에서 $e_{\sigma,i}^{(b)} \ne 0$ 인 wafer $i$ 의 오차를 최소화하는 $R_\sigma$ 는 아래이다.

<a id="eq-7"></a>

```math
R_{\sigma,i}^{\ast} := \min\left( 1, \max(0, 1 - k_i) \right) \hspace{19em} (7)
```

최소 오차가 0 인 것은 $1 - k_i \in [0, 1]$ 인 wafer 뿐이다. 그러므로 $D^{(p)}$ 는 0 에 이르지 않을 수 있고, $R$ 는 일반적으로 $R_\sigma$ 와 일치하지 않으며, $q$ 가 바뀌면 $Q_q$ 를 정하는 wafer 가 바뀌어 $R$ 와 최소점도 달라질 수 있다. 일반적인 단일 닫힌 식을 쓰기 어려우므로, 최소점은 아래로 정의하고 $R_\sigma$ 의 격자 탐색으로 근사한다.

<a id="eq-8"></a>

```math
R_{\sigma,q}^{\ast} = \underset{0 \le R_\sigma \le 1}{\mathrm{arg\,min}}\; D^{(p)} \hspace{19em} (8)
```

## 8. Worked Example

이 계산 예의 목적은 [꼭지 1](#1-purpose) 의 두 Goal 에 대한 답을 가정한 분포의 data 로 보이는 것이다. 가정한 분포로 만든 test dataset 에서 $D^{(p)}$ 를 $R_\sigma$ 에 대해 그리면 아래 Fig 1 이다.

<a id="fig-1"></a>

<img src="within-wafer-improvement-case-study_fig/within-wafer-improvement.svg" width="700" style="max-width: 100%;" alt="Fig 1">

Fig 1. $q$ quantile of the NU APEs of the Proposed Model over the reduction rate $R_\sigma$

- 점선은 $D^{(b)}$ 이고, 화살표 끝이 닿는 점은 식 (8) 의 $R_{\sigma,q}^{\ast}$ 근사값에서 Proposed Model 의 최소점이다.
- $q = 0.95$ 에서 $R_{\sigma,q}^{\ast}$ 는 91.6 % 이다. $D^{(p)}$ 는 $R_\sigma = 0$ 에서 0.7919 %p, 91.6 % 에서 0.2322 %p, 100 % 에서 0.2529 %p 이다.
- Test dataset 은 wafer $i = 1, \dots, M$ ($M = 100$) 이며, 실측 NU 는 2 % 에서 4 % 까지의 균등분포 (seed 1) 에서 뽑는다.
- Baseline Model 의 RPE 는 $e_{\mu,i} \sim N(m_\mu, s_\mu^2)$, $e_{\sigma,i}^{(b)} \sim N(m_\sigma, s_\sigma^2)$ 에서 뽑는다. $X_i \sim$ 분포 는 wafer 마다 다른 값을 같은 분포에서 뽑는다는 표기이다.
- 정규분포는 예시를 위한 가정이며 실측 근거는 없다. 정규분포에서는 -1 이하의 값도 나올 수 있으므로, -1 이하인 RPE 는 -1 보다 큰 값이 나올 때까지 다시 뽑는다. 이 조건은 예측 평균 두께와 예측 표준편차를 양수로 유지한다.
- Proposed Model 의 RPE 는 식 (1) 과 식 (3) 으로 구하므로, Fig 1 은 실제 model 의 검증이 아니라 가정한 개선 시나리오의 계산 결과이다.
- Fig 1 은 같은 folder 의 [src/within_wafer_improvement_case_study_figure.py](src/within_wafer_improvement_case_study_figure.py) 로 계산한다. `python3 src/within_wafer_improvement_case_study_figure.py --output-folder within-wafer-improvement-case-study_fig` 로 실행하며, numpy 와 matplotlib 이 필요하다. $R_{\sigma,q}^{\ast}$ 는 $R_\sigma$ 를 0.1 % 간격으로 탐색한 근사값이다.
- $q$, $M$, 오차 분포, $R_\sigma$ 를 slider 로 바꾸며 $D^{(p)}$ 를 보는 interactive chart 는 [within-wafer-improvement-case-study](https://ykim2718.github.io/Math/Statistical%20Process%20Control/NU-Prediction-Model-Improvement/within-wafer-improvement-case-study.html) 이다. 이 chart 는 자체 난수 표본을 쓰므로 같은 설정에서도 값이 Fig 1 과 다르다.

## References

<a id="ref-1"></a>
[1] yRocket. [NU Prediction Model Improvement](https://github.com/ykim2718/Math/blob/main/Statistical%20Process%20Control/NU-Prediction-Model-Improvement/nu-prediction-model-improvement.md) ([Korean](https://github.com/ykim2718/Math/blob/main/Statistical%20Process%20Control/NU-Prediction-Model-Improvement/nu-prediction-model-improvement-ko.md)). GitHub.<br>
<a id="ref-2"></a>
[2] Hyndman, R. J., & Fan, Y. (1996). [Sample Quantiles in Statistical Packages](https://doi.org/10.1080/00031305.1996.10473566). *The American Statistician*, 50(4), 361–365.

---

## Appendix A. Terminology

### A.1 Glossary

- **%p**: 두 백분율 (%) 의 값을 그대로 뺀 차이.
- **APE**: 예측값과 실측값의 차이의 절대값.
- **Baseline Model**: 비교의 기준으로 고정한 예측 model.
- **NU**: 한 wafer 의 두께 표준편차를 평균 두께로 나눈 값. 백분율로 적을 때는 100 을 곱한다.
- **Proposed Model**: Baseline Model 과 비교하는 예측 model.
- **RPE**: 예측값에서 실측값을 뺀 차이를 실측값으로 나눈 값.
- **Within-Wafer**: 한 wafer 안의 변동. 측정 위치에 따라 달라지는 공간 변동 성분.

### A.2 Abbreviations

- **APE**: absolute prediction error (절대예측오차)
- **NU**: Non-Uniformity
- **RPE**: relative prediction error (상대예측오차)

### A.3 Symbol Pronunciation

- $R_{\sigma,q}^{\ast}$: 영어로 "R sigma q star", 한국어로 "알 시그마 큐 스타" 라 읽는다.
- $\in$: 영어로 "element of", 한국어로 "속한다" 라 읽는다.
- $\sim$: 영어로 "is distributed as", 한국어로 "분포를 따른다" 라 읽는다.
- $:=$: 영어로 "is defined as", 한국어로 "로 정의한다" 라 읽는다.
