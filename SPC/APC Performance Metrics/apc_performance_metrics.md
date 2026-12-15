# APC Performance Metrics
Version 3 | Created: 2026-12-14 | Updated: 2026-12-15 00:07 UTC

- [1. Scope](#1-scope)
- [2. Selection Criteria](#2-selection-criteria)
- [3. Process Capability Indices](#3-process-capability-indices)
- [4. Candidate Metrics](#4-candidate-metrics)
  - [4.1. Target RMSE Reduction](#41-target-rmse-reduction)
  - [4.2. Normalized Target RMSE](#42-normalized-target-rmse)
  - [4.3. Control Efficiency](#43-control-efficiency)
  - [4.4. Harris Index](#44-harris-index)
  - [4.5. Standard Deviation Reduction](#45-standard-deviation-reduction)
  - [4.6. Variance Reduction Rate](#46-variance-reduction-rate)
- [5. Comparison](#5-comparison)
- [6. VRR, SDR and Cp](#6-vrr-sdr-and-cp)
- [7. Proposed Metric and Targets](#7-proposed-metric-and-targets)
- [8. Open Issues](#8-open-issues)
- [References](#references)
- [Appendix A. Terminology](#appendix-a-terminology)

> APC 의 성능을 하나의 정량지표로 평가하기 위해 검토한 후보 지표와, 그 가운데 Variance Reduction
> Rate (VRR) 를 고른 근거를 정리한 기록.

## 1. Scope

APC (Advanced Process Control) 의 성능은 두 가지 관점에서 평가한다.

- **Centering**: 공정 평균을 목표값에 일치시킨다.
- **Variation reduction**: 공정 산포를 줄인다.

이 문서는 공정능력 지수에서 출발해 APC 전용 후보 지표 여섯 개를 정의하고, 선정 조건에 비추어
비교한 뒤, 최종 지표와 목표값을 제안한다. 공정능력 지수 자체의 정의와 해석은
[Process Capability Indices](../Process-Capability-Index/process-capability-index-ko.md) 를 따른다.

## 2. Selection Criteria

이상적인 APC 정량지표는 다음 네 조건을 만족해야 한다.

Table 1. Selection criteria for an APC metric

| No. | Criterion |
| :---: | :--- |
| C1 | Baseline 공정 상태에 독립적일 것 |
| C2 | APC 알고리즘의 기여도를 표현할 것 |
| C3 | 학계 및 산업계에서 사용되는 근거가 있을 것 |
| C4 | 정량적인 목표 설정과 검증이 용이할 것 |

## 3. Process Capability Indices

규격 중심과 목표값 $T$ 가 같고, 규격 반폭을 $D = (USL - LSL)/2$ 로 정의한다. 공정은 평균 $\mu$,
표준편차 $\sigma$ 를 가진다.

$$k = \frac{\left| \mu - T \right|}{D} \hspace{19em} (1)$$

$$C_p = \frac{D}{3\sigma} \hspace{19em} (2)$$

$$C_{pk} = (1 - k) C_p \hspace{19em} (3)$$

$$C_{pm} = \frac{1}{\sqrt{9k^2 + 1/C_p^2}} \hspace{19em} (4)$$

Table 2. Process capability indices

| Index | Name | Evaluates | Direction |
| :---: | :---: | :---: | :---: |
| $k$ | Centering error | 평균의 목표값 이탈 | 감소 ↓ |
| $C_p$ | Process capability index | 공정 산포 | 증가 ↑ |
| $C_{pk}$ | Process capability index | 중심 이탈과 산포 | 증가 ↑ |
| $C_{pm}$ | Taguchi capability index | 목표값 기준 종합 오차 | 증가 ↑ |

이 지표들은 Baseline 에 독립적이다 (C1). 그러나 APC 알고리즘 자체의 기여도를 직접 표현하지 못한다
(C2).

## 4. Candidate Metrics

이하에서 아래첨자 $0$ 또는 Baseline 은 APC 적용 전, APC 는 적용 후를 뜻한다.

### 4.1. Target RMSE Reduction

중심 이탈과 산포의 개선을 함께 평가한다.

$$RMSE_T = \sqrt{(\mu - T)^2 + \sigma^2} \hspace{19em} (5)$$

$$\eta_{\mathrm{APC}} = 1 - \frac{RMSE_{\mathrm{APC}}}{RMSE_{\mathrm{Baseline}}} \hspace{19em} (6)$$

$k$ 와 $C_p$ 로 쓰면 다음과 같다.

$$\eta_{\mathrm{APC}} = 1 - \sqrt{\frac{k^2 + 1/(9C_p^2)}{k_0^2 + 1/(9C_{p0}^2)}} \hspace{19em} (7)$$

**한계**: Baseline 상태에 따라 같은 개선율을 달성하는 난이도가 달라진다.

### 4.2. Normalized Target RMSE

$$NRMSE_T = \frac{RMSE_T}{D} = \sqrt{k^2 + \frac{1}{9C_p^2}} \hspace{19em} (8)$$

Baseline 에 독립적인 절대 성능지표이다. 그러나 $k$ 와 $C_p$ 를 직접 쓰는 것보다 물리적 해석이
어렵고, 알고리즘의 기여도를 표현하지 못한다. 또한 식 (4) 와 식 (8) 에서 $C_{pm}$ 과 수학적으로 같은
정보를 준다.

$$C_{pm} = \frac{1}{3\,NRMSE_T} \hspace{19em} (9)$$

### 4.3. Control Efficiency

이론적으로 달성 가능한 최적 제어 성능을 기준으로 평가한다.

$$\eta_{\mathrm{ctrl}} = \frac{MSE_{\mathrm{optimal}}}{MSE_{\mathrm{APC}}} \hspace{19em} (10)$$

Baseline 에 독립적이며, 알고리즘이 최적 제어 성능에 얼마나 다가갔는지를 평가한다.

**한계**: 이론적으로 달성 가능한 최소 MSE 를 객관적으로 산출하기 어렵다. 알고리즘의 인과적 기여도를
직접 증명하는 지표도 아니다.

### 4.4. Harris Index

Minimum Variance Control (MVC) 에 기반한 제어 성능 평가 지표이다 [[1](#ref-1)].

$$\eta_{\mathrm{Harris}} = \frac{\sigma_{\min}^2}{\sigma_{\mathrm{APC}}^2} \hspace{19em} (11)$$

Baseline 에 독립적이며, 이론적 최소분산 대비 제어 성능을 평가한다.

**한계**: 달성 가능한 최소분산 $\sigma_{\min}^2$ 의 추정이 필요하다.

### 4.5. Standard Deviation Reduction

$$SDR = 1 - \frac{\sigma_{\mathrm{APC}}}{\sigma_0} \hspace{19em} (12)$$

표준편차 감소율을 직접 평가한다. 직관적이지만 Baseline 에 의존한다.

### 4.6. Variance Reduction Rate

$$VRR = 1 - \frac{\sigma_{\mathrm{APC}}^2}{\sigma_0^2} \hspace{19em} (13)$$

같은 규격에서 $C_p$ 로 쓰면 다음과 같다.

$$VRR = 1 - \left( \frac{C_{p0}}{C_{p,\mathrm{APC}}} \right)^2 \hspace{19em} (14)$$

분산 감소율을 평가하며, 통계적 분산 분해와 최소분산제어 이론에 연결하기 쉽다
[[2](#ref-2)], [[3](#ref-3)], [[4](#ref-4)].

**한계**: Baseline 에 의존한다.

## 5. Comparison

Table 3. Comparison of candidate metrics

| Metric | Centering | Spread | Baseline independence (C1) | APC improvement (C2) | Established (C3) |
| :---: | :---: | :---: | :---: | :---: | :---: |
| $k$ | O | — | O | — | O |
| $C_p$ | — | O | O | — | O |
| $C_{pk}$ | O | O | O | — | O |
| $C_{pm}$ | O | O | O | — | O |
| Target RMSE Reduction | O | O | — | O | 자체 제안 |
| Target NRMSE | O | O | O | — | 자체 제안 |
| Control Efficiency | O | O | O | △ | 자체 제안 |
| Harris Index | — | O | O | △ | O |
| SDR | — | O | — | O | O |
| **VRR** | — | O | — | O | O |

APC improvement 는 같은 공정 조건에서 APC 적용 전후를 비교하는 것을 전제로 한다. △ 는 이론적 제어
한계 대비 성능을 뜻한다.

## 6. VRR, SDR and Cp

식 (12), (13), (14) 에서 세 지표는 서로 환산된다.

$$VRR = 1 - (1 - SDR)^2 \hspace{19em} (15)$$

$$SDR = 1 - \sqrt{1 - VRR} \hspace{19em} (16)$$

$$\frac{C_{p,\mathrm{APC}}}{C_{p0}} = \frac{1}{\sqrt{1 - VRR}} \hspace{19em} (17)$$

Table 4. SDR and Cp increase for a given VRR

| VRR | SDR | $C_p$ increase |
| :---: | :---: | :---: |
| 20% | 10.56% | 11.80% |
| 30% | 16.33% | 19.52% |
| 40% | 22.54% | 29.10% |
| **50%** | **29.29%** | **41.42%** |
| 60% | 36.75% | 58.11% |
| 70% | 45.23% | 82.57% |
| 80% | 55.28% | 123.61% |

## 7. Proposed Metric and Targets

산포 개선을 APC 의 핵심 성능으로 한정하면 VRR 을 지표로 제안한다.

$$VRR \geq 50\% \hspace{19em} (18)$$

식 (16), (17) 에 따라 이는 표준편차 29.29% 이상 감소, $C_p$ 41.42% 이상 증가와 같다.

Table 5. Proposed targets by module

| Module | Metric | Target |
| :---: | :---: | :---: |
| VM | $R^2$ | ≥ 0.90 |
| FDC | Recall | ≥ 95% |
| FDC | FPR | ≤ 1% |
| APC | VRR | ≥ 50% |

VRR ≥ 50% 는 이번 논의에서 도출한 자체 제안 목표이며, 공식 산업 표준이나 확정된 목표값은 아니다.

## 8. Open Issues

VRR 은 학술적 근거, 물리적 해석, 측정 용이성, 알고리즘 적용 전후의 개선 효과라는 면에서 적합하다.
그러나 처음 선정 조건이었던 **Baseline 독립성 (C1) 과 APC 알고리즘의 기여도 (C2) 를 동시에 만족하지는
못한다.** 따라서 현재는 평가 목적에 따라 지표를 나누어 쓴다.

Table 6. Recommended metric by purpose

| Purpose | Metric |
| :---: | :---: |
| APC 산포 개선 효과 | **VRR** |
| APC 적용 후 절대 공정능력 | $C_p$ |
| 이론적 제어 한계 대비 성능 | Harris Index |
| 평균과 산포의 독립적 평가 | $k$, $C_p$ |

VRR 은 학술적 활용 근거가 있는 지표이지만, 반도체 APC 의 SEMI 공식 표준지표로 확인된 것은 아니다.

## References

아래 문헌은 논의 과정에서 인용된 것을 옮긴 것이며, 원문을 다시 확인하지 않았다.

<a id="ref-1"></a>
[1] Harris, T. J. (1989). Assessment of Control Loop Performance. *Canadian Journal of Chemical
Engineering*, 67(5), 856–861.<br>
<a id="ref-2"></a>
[2] (2004). [Run-to-run control and performance monitoring of overlay in semiconductor manufacturing](https://doi.org/10.1016/S0967-0661(03)00154-0).
반도체 R2R 제어와 분산 감소 평가.<br>
<a id="ref-3"></a>
[3] University of Luxembourg (2023). [PhD Thesis](https://orbilu.uni.lu/bitstream/10993/55149/1/PhD_Thesis_Hazem.pdf).
VRR 정의.<br>
<a id="ref-4"></a>
[4] (2024). [Kalman filtering to reduce measurement noise of sample entropy](https://doi.org/10.1371/journal.pone.0305872).
*PLOS ONE*. VRR 정의와 활용.

---

## Appendix A. Terminology

- **APC**: Advanced Process Control. 계측값을 받아 다음 run 의 공정 조건을 보정하는 제어.
- **Baseline**: APC 적용 전의 공정 상태.
- **FDC**: Fault Detection and Classification.
- **FPR**: False Positive Rate.
- **MVC**: Minimum Variance Control. 출력 분산을 이론적 최소로 만드는 제어.
- **R2R**: Run-to-run control.
- **VM**: Virtual Metrology.
