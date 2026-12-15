# APC Performance Metrics
Version 5 | Created: 2026-12-14 | Updated: 2026-12-15 00:12 UTC

- [1. Purpose](#1-purpose)
- [2. Summary](#2-summary)
- [3. Notation](#3-notation)
- [4. Taxonomy and its Hierarchy](#4-taxonomy-and-its-hierarchy)
    - [4.1. Comparison](#41-comparison)
- [5. Candidate Metrics](#5-candidate-metrics)
    - [5.1. Process Capability Indices](#51-process-capability-indices)
    - [5.2. Normalized Target RMSE](#52-normalized-target-rmse)
    - [5.3. Target RMSE Reduction](#53-target-rmse-reduction)
    - [5.4. Standard Deviation Reduction](#54-standard-deviation-reduction)
    - [5.5. Variance Reduction Rate](#55-variance-reduction-rate)
    - [5.6. Control Efficiency](#56-control-efficiency)
    - [5.7. Harris Index](#57-harris-index)
- [6. Application](#6-application)
- [7. Further Work](#7-further-work)
- [References](#references)
- [Appendix A. Terminology](#appendix-a-terminology)
- [Appendix B. Derivation](#appendix-b-derivation)

## 1. Purpose

**Problem Statement**:

- APC (Advanced Process Control) 의 성능을 하나의 정량지표로 평가할 기준이 정해져 있지 않다.

**Goal**:

1. 후보 지표를 선정 조건에 비추어 견주고, APC 의 산포 개선을 평가할 지표 하나를 고른다.
2. 고른 지표의 목표값을 정하고, 그 값을 표준편차 감소율과 $C_p$ 증가율로 환산한다.

**Non-Goal**:

- 공정능력 지수의 정의와 해석은 다루지 않으며, [Process Capability Indices](../Process-Capability-Index/process-capability-index-ko.md) 를 따른다.
- VM 과 FDC 지표의 선정 근거는 다루지 않는다.
- APC 알고리즘의 설계는 다루지 않는다.

## 2. Summary

1. APC 산포 개선 효과의 지표로 Variance Reduction Rate (VRR) 를 고른다.
    - VRR 은 APC 알고리즘의 기여도 (C2) 와 학술적 근거 (C3) 를 갖지만, Baseline 독립성 (C1) 은 갖지 않는다.
    - 후보 가운데 C1 과 C2 를 함께 만족하는 지표는 없으므로, 평가 목적에 따라 지표를 나누어 쓴다.
2. VRR 의 목표값은 50% 이상이며, 이는 표준편차 29.29% 이상 감소, $C_p$ 41.42% 이상 증가와 같다.
    - 이 목표값은 이 문서의 자체 제안이며, 공식 산업 표준이나 확정된 목표값은 아니다.

## 3. Notation

규격 중심과 목표값 $T$ 가 같다고 가정한다. 아래첨자 $0$ 또는 Baseline 은 APC 적용 전, APC 는 적용 후를 뜻한다.

Table 1. Symbols

| Symbol                         | Meaning                                       |
| :----------------------------: | :-------------------------------------------: |
| $T$                            | 목표값                                        |
| $USL$, $LSL$                   | 규격 상한, 규격 하한                          |
| $D$                            | 규격 반폭, $D = (USL - LSL)/2$                |
| $\mu$                          | 공정 평균                                     |
| $\sigma$                       | 공정 표준편차                                 |
| $\sigma_0$                     | APC 적용 전 공정 표준편차                     |
| $\sigma_{\mathrm{APC}}$        | APC 적용 후 공정 표준편차                     |
| $\sigma_{\min}^2$              | Minimum Variance Control 로 얻는 최소분산     |
| $MSE_{\mathrm{APC}}$           | APC 적용 후 목표값 기준 평균제곱오차          |
| $MSE_{\mathrm{optimal}}$       | 이론적으로 달성 가능한 최소 평균제곱오차      |

## 4. Taxonomy and its Hierarchy

후보 지표 열 개는 식의 분모가 무엇인가에 따라 규격 기준, Baseline 기준, 이론적 한계 기준의 세 범주로 나뉜다. 열 개 지표의 식은 규격 반폭 $D$, APC 적용 전의 값, 이론적 최소값 가운데 하나만 분모로 가지므로, 세 범주는 겹치지 않고 열 개 지표를 모두 덮는다. 분모가 선정 조건 가운데 Baseline 독립성 (C1) 과 APC 알고리즘의 기여도 (C2) 의 만족 여부를 정한다. 이 분류는 이 문서의 자체 제안이며, 문헌 근거는 없다.

후보 지표의 두 축은 아래 Fig 1 이다.

```text
APC metric candidates
├── Evaluated property
│   ├── Centering           : k
│   ├── Spread              : Cp, SDR, VRR, Harris Index
│   └── Centering + Spread  : Cpk, Cpm, Target NRMSE,
│                             Target RMSE Reduction, Control Efficiency
└── Reference (denominator)
    ├── Specification       : spec half-width D
    ├── Baseline            : value before APC
    └── Theoretical limit   : minimum MSE or minimum variance
```

<a id="fig-1"></a>
Fig 1. Two axes of the APC metric candidates

Evaluated property 축은 지표가 평균의 목표값 이탈과 공정 산포 가운데 무엇을 보는지를, Reference 축은 식의 분모를 나타낸다.

세 범주의 계층은 아래 Fig 2 이다.

```text
Specification-referenced       k, Cp, Cpk, Cpm, Target NRMSE
  gives : C1 (baseline independence)
  lacks : C2 (APC contribution)
      |
      |  divide by the Baseline instead of D
      v
Baseline-referenced            Target RMSE Reduction, SDR, VRR
  gives : C2
  lacks : C1
      |
      |  divide by a theoretical limit instead of the Baseline
      v
Theoretical-limit-referenced   Control Efficiency, Harris Index
  gives : C1, partial C2
  needs : estimate of minimum MSE or minimum variance
```

<a id="fig-2"></a>
Fig 2. Hierarchy of the reference categories

한 단계 내려갈 때마다 분모가 바뀌고, 그에 따라 만족하는 선정 조건이 바뀐다. 분모를 Baseline 으로 바꾸면 C2 를 얻고 C1 을 잃는다. 분모를 이론적 한계로 바꾸면 C1 을 되찾지만 C2 는 이론적 제어 한계 대비 성능으로 약해지고, 최소 MSE 나 최소분산의 추정이 필요해진다.

이상적인 APC 정량지표가 만족해야 할 조건은 아래 네 가지이다.

Table 2. Selection criteria for an APC metric

| No. | Criterion                                      |
| :-: | :--------------------------------------------: |
| C1  | Baseline 공정 상태에 독립적일 것               |
| C2  | APC 알고리즘의 기여도를 표현할 것              |
| C3  | 학계 및 산업계에서 사용되는 근거가 있을 것     |
| C4  | 정량적인 목표 설정과 검증이 용이할 것          |

### 4.1. Comparison

후보 지표를 두 축과 선정 조건에 비추어 견주면 아래 Table 3 이다.

Table 3. Comparison of candidate metrics

| Metric                | Reference         | Centering | Spread | C1  | C2  | C3        |
| :-------------------: | :---------------: | :-------: | :----: | :-: | :-: | :-------: |
| $k$                   | Specification     | O         | —      | O   | —   | O         |
| $C_p$                 | Specification     | —         | O      | O   | —   | O         |
| $C_{pk}$              | Specification     | O         | O      | O   | —   | O         |
| $C_{pm}$              | Specification     | O         | O      | O   | —   | O         |
| Target NRMSE          | Specification     | O         | O      | O   | —   | 자체 제안 |
| Target RMSE Reduction | Baseline          | O         | O      | —   | O   | 자체 제안 |
| SDR                   | Baseline          | —         | O      | —   | O   | O         |
| **VRR**               | Baseline          | —         | O      | —   | O   | O         |
| Control Efficiency    | Theoretical limit | O         | O      | O   | △   | 자체 제안 |
| Harris Index          | Theoretical limit | —         | O      | O   | △   | O         |

C2 는 같은 공정 조건에서 APC 적용 전후를 비교하는 것을 전제로 한다. △ 는 이론적 제어 한계 대비 성능을 뜻한다. C1 과 C2 를 함께 O 로 갖는 행은 없다. Baseline 기준 지표 가운데 VRR 은 C3 을 갖고, 통계적 분산 분해와 최소분산제어 이론에 연결하기 쉬우므로 APC 산포 개선의 지표로 고른다.

## 5. Candidate Metrics

### 5.1. Process Capability Indices

#### What

공정 평균의 목표값 이탈과 공정 산포를 규격 반폭 $D$ 에 대해 평가한다.

#### How

```math
k = \frac{\left| \mu - T \right|}{D} \hspace{19em} (1)
```

```math
C_p = \frac{D}{3\sigma} \hspace{19em} (2)
```

```math
C_{pk} = (1 - k) C_p \hspace{19em} (3)
```

```math
C_{pm} = \frac{1}{\sqrt{9k^2 + 1/C_p^2}} \hspace{19em} (4)
```

Table 4. Process capability indices

| Index    | Name                     | Evaluates             | Direction |
| :------: | :----------------------: | :-------------------: | :-------: |
| $k$      | Centering error          | 평균의 목표값 이탈    | 감소 ↓    |
| $C_p$    | Process capability index | 공정 산포             | 증가 ↑    |
| $C_{pk}$ | Process capability index | 중심 이탈과 산포      | 증가 ↑    |
| $C_{pm}$ | Taguchi capability index | 목표값 기준 종합 오차 | 증가 ↑    |

#### Interpretation

네 지수는 Baseline 에 독립적이다 (C1). 그러나 APC 알고리즘 자체의 기여도를 직접 표현하지 못한다 (C2).

### 5.2. Normalized Target RMSE

#### What

목표값 기준 RMSE 를 규격 반폭 $D$ 로 나누어, 중심 이탈과 산포를 함께 평가하는 절대 성능지표이다.

#### How

```math
RMSE_T = \sqrt{(\mu - T)^2 + \sigma^2} \hspace{19em} (5)
```

```math
NRMSE_T = \frac{RMSE_T}{D} = \sqrt{k^2 + \frac{1}{9C_p^2}} \hspace{19em} (6)
```

식 (4) 와 식 (6) 에서 $C_{pm}$ 과의 관계를 얻는다 (유도는 [Appendix B](#appendix-b-derivation)).

```math
C_{pm} = \frac{1}{3\,NRMSE_T} \hspace{19em} (7)
```

#### Interpretation

Baseline 에 독립적이다 (C1). 그러나 $k$ 와 $C_p$ 를 직접 쓰는 것보다 물리적 해석이 어렵고, 알고리즘의 기여도를 표현하지 못한다 (C2). 식 (7) 에 따라 $C_{pm}$ 과 수학적으로 같은 정보를 준다.

### 5.3. Target RMSE Reduction

#### What

APC 적용 전후 $RMSE_T$ 의 감소율로, 중심 이탈과 산포의 개선을 함께 평가한다.

#### How

```math
\eta_{\mathrm{APC}} = 1 - \frac{RMSE_{\mathrm{APC}}}{RMSE_{\mathrm{Baseline}}} \hspace{19em} (8)
```

$k$ 와 $C_p$ 로 쓰면 아래이다 (유도는 [Appendix B](#appendix-b-derivation)).

```math
\eta_{\mathrm{APC}} = 1 - \sqrt{\frac{k^2 + 1/(9C_p^2)}{k_0^2 + 1/(9C_{p0}^2)}} \hspace{19em} (9)
```

#### Interpretation

APC 의 기여도를 표현한다 (C2). 그러나 Baseline 상태에 따라 같은 개선율을 달성하는 난이도가 달라진다 (C1).

### 5.4. Standard Deviation Reduction

#### What

APC 적용 전후 표준편차의 감소율을 평가한다.

#### How

```math
SDR = 1 - \frac{\sigma_{\mathrm{APC}}}{\sigma_0} \hspace{19em} (10)
```

#### Interpretation

직관적이고 APC 의 기여도를 표현하지만 (C2), Baseline 에 의존한다 (C1).

### 5.5. Variance Reduction Rate

#### What

APC 적용 전후 분산의 감소율을 평가하며, 통계적 분산 분해와 최소분산제어 이론에 연결하기 쉽다 [[1](#ref-1)], [[2](#ref-2)], [[3](#ref-3)].

#### How

```math
VRR = 1 - \frac{\sigma_{\mathrm{APC}}^2}{\sigma_0^2} \hspace{19em} (11)
```

같은 규격에서 $C_p$ 로 쓰면 아래이다 (유도는 [Appendix B](#appendix-b-derivation)).

```math
VRR = 1 - \left( \frac{C_{p0}}{C_{p,\mathrm{APC}}} \right)^2 \hspace{19em} (12)
```

#### Interpretation

APC 의 기여도를 표현하고 (C2) 학술적 활용 근거가 있지만 (C3), Baseline 에 의존한다 (C1).

### 5.6. Control Efficiency

#### What

이론적으로 달성 가능한 최적 제어 성능을 기준으로, 알고리즘이 그 성능에 얼마나 다가갔는지를 평가한다.

#### How

```math
\eta_{\mathrm{ctrl}} = \frac{MSE_{\mathrm{optimal}}}{MSE_{\mathrm{APC}}} \hspace{19em} (13)
```

#### Interpretation

Baseline 에 독립적이다 (C1). 그러나 이론적으로 달성 가능한 최소 MSE 를 객관적으로 산출하기 어렵고, 알고리즘의 인과적 기여도를 직접 증명하는 지표도 아니다.

### 5.7. Harris Index

#### What

Minimum Variance Control (MVC) 에 기반한 제어 성능 평가 지표로, 이론적 최소분산 대비 제어 성능을 평가한다 [[4](#ref-4)].

#### How

```math
\eta_{\mathrm{Harris}} = \frac{\sigma_{\min}^2}{\sigma_{\mathrm{APC}}^2} \hspace{19em} (14)
```

#### Interpretation

Baseline 에 독립적이다 (C1). 그러나 달성 가능한 최소분산 $\sigma_{\min}^2$ 의 추정이 필요하다.

## 6. Application

산포 개선을 APC 의 핵심 성능으로 한정하면 VRR 을 지표로 쓰고, 목표값을 50% 이상으로 둔다.

```math
VRR \geq 50\% \hspace{19em} (15)
```

VRR, SDR, $C_p$ 는 식 (10), (11), (12) 에서 서로 환산된다 (유도는 [Appendix B](#appendix-b-derivation)).

```math
VRR = 1 - (1 - SDR)^2 \hspace{19em} (16)
```

```math
SDR = 1 - \sqrt{1 - VRR} \hspace{19em} (17)
```

```math
\frac{C_{p,\mathrm{APC}}}{C_{p0}} = \frac{1}{\sqrt{1 - VRR}} \hspace{19em} (18)
```

Table 5. SDR and Cp increase for a given VRR

| VRR     | SDR        | $C_p$ increase |
| :-----: | :--------: | :------------: |
| 20%     | 10.56%     | 11.80%         |
| 30%     | 16.33%     | 19.52%         |
| 40%     | 22.54%     | 29.10%         |
| **50%** | **29.29%** | **41.42%**     |
| 60%     | 36.75%     | 58.11%         |
| 70%     | 45.23%     | 82.57%         |
| 80%     | 55.28%     | 123.61%        |

식 (17), (18) 에 따라 식 (15) 의 목표는 표준편차 29.29% 이상 감소, $C_p$ 41.42% 이상 증가와 같다.

APC 의 목표값을 VM, FDC 의 목표값과 함께 두면 아래 Table 6 이다.

Table 6. Proposed targets by module

| Module | Metric | Target |
| :----: | :----: | :----: |
| VM     | $R^2$  | ≥ 0.90 |
| FDC    | Recall | ≥ 95%  |
| FDC    | FPR    | ≤ 1%   |
| APC    | VRR    | ≥ 50%  |

VRR ≥ 50% 는 이 문서의 자체 제안 목표이며, 공식 산업 표준이나 확정된 목표값은 아니다.

VRR 은 C1 과 C2 를 동시에 만족하지 못하므로, 평가 목적에 따라 지표를 나누어 쓴다.

Table 7. Recommended metric by purpose

| Purpose                     | Metric       |
| :-------------------------: | :----------: |
| APC 산포 개선 효과          | **VRR**      |
| APC 적용 후 절대 공정능력   | $C_p$        |
| 이론적 제어 한계 대비 성능  | Harris Index |
| 평균과 산포의 독립적 평가   | $k$, $C_p$   |

VRR 은 학술적 활용 근거가 있는 지표이지만, 반도체 APC 의 SEMI 공식 표준지표로 확인된 것은 아니다.

## 7. Further Work

- **무엇을 하는가**: C1 과 C2 를 함께 만족하는 APC 정량지표를 찾는다. Table 3 에서 그에 가장 가까운 것은 C1 과 △ 의 C2 를 갖는 Control Efficiency 와 Harris Index 이다.
- **왜 지금인가**: VRR 을 목표로 정했지만, VRR 은 Baseline 에 의존하므로 Baseline 이 다른 공정끼리 APC 성능을 같은 값으로 견줄 수 없다.
- **무엇이 필요한가**: 식 (13) 의 $MSE_{\mathrm{optimal}}$ 과 식 (14) 의 $\sigma_{\min}^2$ 을 공정 data 로 추정하는 방법.

## References

아래 문헌은 논의 과정에서 인용된 것을 옮긴 것이며, 원문을 다시 확인하지 않았다.

<a id="ref-1"></a>
[1] (2004). [Run-to-run control and performance monitoring of overlay in semiconductor manufacturing](https://doi.org/10.1016/S0967-0661(03)00154-0).
반도체 R2R 제어와 분산 감소 평가.<br>
<a id="ref-2"></a>
[2] University of Luxembourg (2023). [PhD Thesis](https://orbilu.uni.lu/bitstream/10993/55149/1/PhD_Thesis_Hazem.pdf).
VRR 정의.<br>
<a id="ref-3"></a>
[3] (2024). [Kalman filtering to reduce measurement noise of sample entropy](https://doi.org/10.1371/journal.pone.0305872).
*PLOS ONE*. VRR 정의와 활용.<br>
<a id="ref-4"></a>
[4] Harris, T. J. (1989). Assessment of Control Loop Performance. *Canadian Journal of Chemical
Engineering*, 67(5), 856–861.

---

## Appendix A. Terminology

- **APC**: Advanced Process Control. 계측값을 받아 다음 run 의 공정 조건을 보정하는 제어.
- **Baseline**: APC 적용 전의 공정 상태.
- **FDC**: Fault Detection and Classification.
- **FPR**: False Positive Rate.
- **MSE**: Mean Squared Error. 목표값 기준 평균제곱오차로, $RMSE_T$ 의 제곱.
- **MVC**: Minimum Variance Control. 출력 분산을 이론적 최소로 만드는 제어.
- **R2R**: Run-to-run control.
- **RMSE**: Root Mean Squared Error.
- **SEMI**: Semiconductor Equipment and Materials International. 반도체 장비와 재료의 산업 표준을 정하는 단체.
- **VM**: Virtual Metrology.

## Appendix B. Derivation

**식 (6)**: 식 (1) 에서 $\left| \mu - T \right| = kD$, 식 (2) 에서 $\sigma = D/(3C_p)$ 이다. 두 값을 식 (5) 에 넣으면 $RMSE_T = D\sqrt{k^2 + 1/(9C_p^2)}$ 이고, 양변을 $D$ 로 나누면 식 (6) 이다.

**식 (7)**: 식 (4) 의 분모에서 3 을 묶으면 $\sqrt{9k^2 + 1/C_p^2} = 3\sqrt{k^2 + 1/(9C_p^2)}$ 이다. 식 (6) 에 따라 이 값은 $3\,NRMSE_T$ 이므로 식 (7) 이다.

**식 (9)**: APC 적용 전후의 $D$ 가 같으므로, 식 (8) 의 비에 식 (6) 의 $RMSE_T = D \cdot NRMSE_T$ 를 넣으면 $D$ 가 약분되어 식 (9) 이다.

**식 (12)**: 식 (2) 에서 $\sigma = D/(3C_p)$ 이고 APC 적용 전후의 $D$ 가 같으므로, $\sigma_{\mathrm{APC}}^2/\sigma_0^2 = (C_{p0}/C_{p,\mathrm{APC}})^2$ 이다. 이를 식 (11) 에 넣으면 식 (12) 이다.

**식 (16)**: 식 (10) 에서 $\sigma_{\mathrm{APC}}/\sigma_0 = 1 - SDR$ 이다. 양변을 제곱해 식 (11) 에 넣으면 식 (16) 이다.

**식 (17)**: 식 (16) 을 $SDR$ 에 대해 풀면 $1 - SDR = \sqrt{1 - VRR}$ 이므로 식 (17) 이다.

**식 (18)**: 식 (12) 에서 $(C_{p0}/C_{p,\mathrm{APC}})^2 = 1 - VRR$ 이다. 양변의 제곱근을 취해 역수를 잡으면 식 (18) 이다.
