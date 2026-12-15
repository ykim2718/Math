# F1-Score from Recall, False Positive Rate and Anomaly Ratio
Version 7 | Created: 2026-12-14 | Updated: 2026-12-15 02:36 UTC

- [1. Purpose](#1-purpose)
- [2. Summary](#2-summary)
- [3. Notations and Assumptions](#3-notations-and-assumptions)
- [4. Definitions](#4-definitions)
- [5. Practical Interpretation](#5-practical-interpretation)
    - [5.1 Recall-FPR Form](#51-recall-fpr-form)
    - [5.2 Precision Form](#52-precision-form)
- [6. Worked Example](#6-worked-example)
    - [6.1 F1-Score from Recall, FPR and Anomaly Ratio](#61-f1-score-from-recall-fpr-and-anomaly-ratio)
    - [6.2 Anomaly Ratio Needed for an F1-Score Target](#62-anomaly-ratio-needed-for-an-f1-score-target)
- [7. Application](#7-application)
    - [7.1 F1-Score Target for FDC](#71-f1-score-target-for-fdc)
    - [7.2 Conditions Where Equation (7) Fails](#72-conditions-where-equation-7-fails)
- [Appendix A. Terminology](#appendix-a-terminology)
- [Appendix B. Derivation](#appendix-b-derivation)
    - [B.1 F1-Score in Recall, FPR and Anomaly Ratio](#b1-f1-score-in-recall-fpr-and-anomaly-ratio)
    - [B.2 Minimum Anomaly Ratio for an F1-Score Target](#b2-minimum-anomaly-ratio-for-an-f1-score-target)
    - [B.3 F1-Score in Normal-to-Anomaly Ratio](#b3-f1-score-in-normal-to-anomaly-ratio)
    - [B.4 Maximum FPR for an F1-Score Target](#b4-maximum-fpr-for-an-f1-score-target)
- [Appendix C. Confusion Matrix](#appendix-c-confusion-matrix)

## 1. Purpose

**Problem Statement**:

- 같은 Recall 과 FPR 을 가진 anomaly detection model 도 평가 데이터에 따라 F1-score 가 달라진다.

**Goal**:

1. Recall, FPR, anomaly ratio 세 값으로 F1-score 를 구한다.
2. Recall 과 FPR 을 고정했을 때 anomaly ratio 에 따라 F1-score 가 얼마나 달라지는지 보인다.
3. F1-score 목표값을 이루는 데 필요한 최소 anomaly ratio 를 구한다.

**Non-Goal**:

- Recall 과 FPR 을 정하는 threshold 의 선택 방법은 다루지 않는다.
- PR-AUC, ROC-AUC 같은 다른 평가 지표와의 비교는 다루지 않는다.

## 2. Summary

1. F1-score 는 Recall $R$, FPR $f$, anomaly ratio $p$ 의 함수 $2R / (1 + R + f(1-p)/p)$ 로 구한다.
2. $f$ 가 0 보다 크면 F1-score 는 $p$ 가 커질수록 커지며, $p$ 가 0 에 가까우면 0 에 가깝고 $p$ 가 1 에 가까우면 $U(R) = 2R/(1+R)$ 에 가깝다.
    - Anomaly ratio 는 평가 데이터를 고를 때 정해지는 값이므로, 같은 model 의 F1-score 가 평가 데이터마다 달라진다.
3. F1-score 목표값 $\tau$ 가 $U(R)$ 보다 작으면 $\tau$ 는 $p$ 가 $f / (f + 2R/\tau - 1 - R)$ 이상일 때 이루어지며, $f \gt 0$ 이고 $\tau$ 가 $U(R)$ 이상이면 어떤 $p$ 로도 이루어지지 않는다.

## 3. Notations and Assumptions

Table 1. Symbols

| Symbol          | Meaning                                                              | Shape  | Assumption                         |
| :-------------: | :------------------------------------------------------------------: | :----: | :--------------------------------: |
| $\mathrm{TP}$   | 실제로 abnormal 인 데이터를 abnormal 로 판정한 개수 (true positive)  | scalar | $\mathrm{TP} \ge 0$                |
| $\mathrm{FN}$   | 실제로 abnormal 인 데이터를 normal 로 판정한 개수 (false negative)   | scalar | $\mathrm{FN} \ge 0$                |
| $\mathrm{FP}$   | 실제로 normal 인 데이터를 abnormal 로 판정한 개수 (false positive)   | scalar | $\mathrm{FP} \ge 0$                |
| $\mathrm{TN}$   | 실제로 normal 인 데이터를 normal 로 판정한 개수 (true negative)      | scalar | $\mathrm{TN} \ge 0$                |
| $N$             | 평가 데이터의 전체 개수                                              | scalar | $N \gt 0$                          |
| $R$             | 실제로 abnormal 인 데이터 가운데 abnormal 로 판정한 비율 (Recall)    | scalar | $0 \le R \le 1$                    |
| $f$             | 실제로 normal 인 데이터 가운데 abnormal 로 판정한 비율 (FPR)         | scalar | $0 \le f \le 1$                    |
| $p$             | 평가 데이터 가운데 실제로 abnormal 인 데이터의 비율 (anomaly ratio)  | scalar | $0 \lt p \lt 1$                    |
| $P$ | abnormal 로 판정한 데이터 가운데 실제로 abnormal 인 비율 (precision) | scalar | $0 \le P \le 1$        |
| $\tau$          | 사람이 정한 F1-score 목표값                                          | scalar | $0 \lt \tau \lt 1$                 |
| $p_{\min}$      | $p$ 가 이 값 이상이면 F1-score 가 $\tau$ 이상이 되는 anomaly ratio   | scalar | $f \gt 0$ 이고 $\tau \lt U(R)$ |
| $U(R)$          | $f$ 와 무관한 F1-score 의 상한 $2R/(1+R)$                            | scalar | $0 \le U(R) \le 1$                 |
| $q$             | normal 데이터 개수를 abnormal 데이터 개수로 나눈 비 (normal-to-anomaly ratio) | scalar | $q \gt 0$              |
| $f_{\max}$      | $p$ 가 주어졌을 때 F1-score 가 $\tau$ 이상이 되는 FPR 의 최댓값      | scalar | $0 \lt \tau \le U(R)$              |

- 특수 기호를 읽는 법은 [Appendix A](#appendix-a-terminology) 에 있다.

이 문서의 식은 아래 가정에서 성립한다.

- 평가 데이터에는 abnormal 데이터와 normal 데이터가 모두 있다 ($0 \lt p \lt 1$).
- $R$ 과 $f$ 는 $p$ 와 무관하다. 이 가정은 평가 데이터마다 $p$ 만 다르고, abnormal 데이터의 구성과 normal 데이터의 구성은 같을 때 성립한다.

## 4. Definitions

> **Definition: F1-score**<br>
> F1-score $F_1$ 은 precision $P$ 과 Recall $R$ 의 조화평균이다.
> ```math
> F_1 := \frac{2 \, P \, R}{P + R} \hspace{19em} (1)
> ```

> **Definition: Confusion matrix ratios**<br>
> 아래 식은 Table 1 의 $N$, $R$, $f$, $p$, $P$ 을 confusion matrix 의 네 개수 $\mathrm{TP}$, $\mathrm{FN}$, $\mathrm{FP}$, $\mathrm{TN}$ 으로 계산한다.
> ```math
> N := \mathrm{TP} + \mathrm{FN} + \mathrm{FP} + \mathrm{TN} \hspace{19em} (2)
> ```
> ```math
> R := \frac{\mathrm{TP}}{\mathrm{TP} + \mathrm{FN}} \hspace{19em} (3)
> ```
> ```math
> f := \frac{\mathrm{FP}}{\mathrm{FP} + \mathrm{TN}} \hspace{19em} (4)
> ```
> ```math
> p := \frac{\mathrm{TP} + \mathrm{FN}}{N} \hspace{19em} (5)
> ```
> ```math
> P := \frac{\mathrm{TP}}{\mathrm{TP} + \mathrm{FP}} \hspace{19em} (6)
> ```

네 개수 $\mathrm{TP}$, $\mathrm{FN}$, $\mathrm{FP}$, $\mathrm{TN}$ 의 배치는 [Appendix C](#appendix-c-confusion-matrix) 에 있다.

## 5. Practical Interpretation

F1-score 는 $R$, $f$, $p$ 세 값만으로 정해지며, $P$ 없이 쓰는 꼴과 $P$ 을 거쳐 쓰는 꼴이 있다.

### 5.1 Recall-FPR Form

식 (1) 에 식 (2) 부터 식 (6) 을 넣으면 $P$ 없이 $R$, $f$, $p$ 로 쓴 F1-score 는 아래이다. 유도는 [B.1](#b1-f1-score-in-recall-fpr-and-anomaly-ratio) 에 있다.

```math
F_1(R, f, p) = \frac{2R}{1 + R + f(1-p)/p} \hspace{19em} (7)
```

- $f \gt 0$ 이면 식 (7) 의 분모에서 $f(1-p)/p$ 가 $p$ 가 커질수록 작아지므로, F1-score 는 $p$ 가 커질수록 커진다.
- $f \gt 0$ 이면 $p$ 가 0 에 가까울 때 $f(1-p)/p$ 가 한없이 커져 F1-score 는 0 에 가깝다.
- $p$ 가 1 에 가까우면 $f(1-p)/p$ 가 0 에 가까워 F1-score 는 $U(R)$ 에 가깝다. 이 값은 $f$ 와 무관한 F1-score 의 상한이다.
- $f = 0$ 이면 F1-score 는 $p$ 와 무관하게 $U(R)$ 이다.

$R$ 을 x 축, $f$ 를 y 축에 두고 $p$ 마다 식 (7) 의 F1-score 를 색으로 그리면 아래 Fig 1 이다.

<img src="f1-score-ko_fig/f1-score-heatmap.svg" width="800" style="max-width: 100%;" alt="Fig 1">

Fig 1. F1-score over recall and false positive rate for four anomaly ratios

- 네 panel 모두 x 축의 $R$ 은 50% 에서 100%, y 축의 $f$ 는 0% 에서 5% 이다.
- 흰 점선은 F1-score 가 0.2, 0.4, 0.6, 0.8, 0.9, 0.95 인 등고선이다.
- (a) $p = 0.1\%$: F1-score 가 0.2 를 넘는 영역은 $f$ 가 1% 미만인 띠뿐이다.
- (b) $p = 1\%$: $R = 95\%$, $f = 1\%$ 의 점에서 F1-score 는 0.646 이다.
- (c) $p = 10\%$: 같은 점에서 F1-score 는 0.931 이다.
- (d) $p = 50\%$: 같은 점에서 F1-score 는 0.969 이며, 등고선이 세로에 가까워 F1-score 가 주로 $R$ 에 따라 정해진다.
- Fig 1 은 같은 folder 의 [src/f1_score_heatmap_figure.py](src/f1_score_heatmap_figure.py) 로 그린다. `python3 src/f1_score_heatmap_figure.py --output-folder f1-score-ko_fig` 로 실행하며, numpy 와 matplotlib 이 필요하다.
- $p$, $R$, $f$ 를 slider 로 바꾸며 F1-score 와 precision 을 보는 interactive heatmap 은 [f1-score.html](f1-score.html) 이며, GitHub Pages 의 [https://ykim2718.github.io/Math/F1-Score/f1-score.html](https://ykim2718.github.io/Math/F1-Score/f1-score.html) 로 연다.

### 5.2 Precision Form

식 (1) 의 $P$ 을 $R$, $f$, $p$ 로 쓰면 아래이다.

```math
P = \frac{Rp}{Rp + f(1-p)} \hspace{19em} (8)
```

- 분자 $Rp$ 는 전체 데이터 가운데 $\mathrm{TP}$ 의 비율이고, 분모의 $f(1-p)$ 는 전체 데이터 가운데 $\mathrm{FP}$ 의 비율이다.
- $p$ 가 $f/(f+R)$ 보다 작으면 $f(1-p) \gt Rp$ 이어서 $\mathrm{FP}$ 의 개수가 $\mathrm{TP}$ 의 개수보다 크고, $P$ 이 0.5 보다 작다.
- $f \gt 0$ 이면 $p$ 가 작을수록 $P$ 이 낮아지고 식 (1) 의 F1-score 도 낮아진다.

## 6. Worked Example

반도체 공정 Run $N = 10{,}000$ 개를 평가하고, model 의 Recall 이 $R = 95\%$, FPR 이 $f = 1\%$ 라 하자.

### 6.1 F1-Score from Recall, FPR and Anomaly Ratio

이 절은 Goal 1 을 계산하고 Goal 2 를 보인다. Anomaly ratio 만 바꾼 네 평가 데이터에서 confusion matrix 의 네 개수는 아래 Table 2 이다.

Table 2. Confusion matrix counts for N = 10,000 Runs at R = 95% and f = 1%

| $p$  | Abnormal Runs | Normal Runs | $\mathrm{TP}$ | $\mathrm{FN}$ | $\mathrm{FP}$ | $\mathrm{TN}$ |
| :--: | :-----------: | :---------: | :-----------: | :-----------: | :-----------: | :-----------: |
| 0.1% | 10            | 9,990       | 9.5           | 0.5           | 99.9          | 9,890.1       |
| 1%   | 100           | 9,900       | 95            | 5             | 99            | 9,801         |
| 10%  | 1,000         | 9,000       | 950           | 50            | 90            | 8,910         |
| 50%  | 5,000         | 5,000       | 4,750         | 250           | 50            | 4,950         |

- Abnormal Runs 는 식 (5) 의 $pN$ 이다. $\mathrm{TP}$ 와 $\mathrm{FP}$ 는 [B.1](#b1-f1-score-in-recall-fpr-and-anomaly-ratio) 의 Table 4 로 구한 기댓값이어서 정수가 아닐 수 있다.
- $p$ 가 0.1% 이면 $\mathrm{FP}$ 99.9 개가 $\mathrm{TP}$ 9.5 개의 10 배를 넘는다.

Table 2 의 개수로 식 (6) 과 식 (1) 을 계산한 값과, 개수 없이 식 (7) 로 계산한 값은 아래 Table 3 이다.

Table 3. Precision and F1-score at R = 95% and f = 1%

| $p$  | $P$ by (6) | $F_1$ by (1) | $F_1$ by (7) |
| :--: | :--------------------: | :----------: | :----------: |
| 0.1% | 8.68%                  | 0.159        | 0.159        |
| 1%   | 48.97%                 | 0.646        | 0.646        |
| 10%  | 91.35%                 | 0.931        | 0.931        |
| 50%  | 98.96%                 | 0.969        | 0.969        |

- 두 계산의 F1-score 는 네 $p$ 에서 모두 같다 (Goal 1).
- $R$ 과 $f$ 가 같아도 F1-score 는 $p$ 가 0.1% 일 때 0.159, 50% 일 때 0.969 로 6 배 넘게 다르다 (Goal 2).
- 네 값 모두 상한 $U(R) = 1.9/1.95 = 0.97436$ 보다 작다.

### 6.2 Anomaly Ratio Needed for an F1-Score Target

이 절은 Goal 3 을 계산한다. 목표값 $\tau$ 가 $U(R)$ 보다 작으면, 식 (7) 이 $\tau$ 이상이 되는 anomaly ratio 의 범위는 $p \ge p_{\min}$ 이고, $p_{\min}$ 은 아래이다. 유도는 [B.2](#b2-minimum-anomaly-ratio-for-an-f1-score-target) 에 있다.

```math
p_{\min} = \frac{f}{f + 2R/\tau - 1 - R} \hspace{19em} (9)
```

F1-score 목표값을 $\tau = 0.95$ 로 두면 아래이다.

- $R = 0.95$, $f = 0.01$ 이면 $2R/\tau - 1 - R = 2 - 1.95 = 0.05$ 이고 $p_{\min} = 0.01 / 0.06 = 0.1667$ 이다. 평가 데이터의 16.7% 이상이 abnormal 데이터여야 F1-score 0.95 를 이룬다.
- $f$ 를 0.001 로 낮추면 $p_{\min} = 0.001 / 0.051 = 0.0196$ 으로, 2.0% 이상이면 된다.
- $R = 0.95$ 이면 상한은 $U(R) = 1.9/1.95 = 0.974358974\ldots$ 이다. $f \gt 0$ 인 model 은 $\tau \ge U(R)$ 이면 Summary 3 대로 어떤 $p$ 로도 목표를 이루지 못하고, $\tau = 0.974$ 처럼 상한보다 작으면 충분히 높은 $p$ 에서 이룬다.

## 7. Application

### 7.1 F1-Score Target for FDC

FDC (fault detection and classification) model 의 정량 개발 목표로 F1-score 를 정할 때는 평가 데이터의 anomaly ratio 를 함께 정한다.

- 식 (7) 에서 F1-score 는 $p$ 에 따라 달라진다. 그래서 $p$ 를 정하지 않은 목표 "F1-score 0.95 이상" 은 같은 model 이 평가 데이터에 따라 넘기도 하고 못 미치기도 한다.
- [꼭지 6.1](#61-f1-score-from-recall-fpr-and-anomaly-ratio) 의 model 은 $p$ 가 50% 이면 0.969 로 목표를 넘고, $p$ 가 1% 이면 0.646 으로 목표에 못 미친다.
- 평가 데이터에서 구한 F1-score 는 평가 데이터의 $p$ 에서 성립하는 값이다. 공정에서 abnormal Run 의 비율을 알면, 평가 데이터에서 구한 $R$ 과 $f$ 를 그 비율을 $p$ 로 삼아 식 (7) 에 넣어 공정의 F1-score 를 구한다.
- 목표값 $\tau$ 를 정했으면 식 (9) 로 그 목표가 이루어지는 $p$ 의 범위를 먼저 확인한다.

### 7.2 Conditions Where Equation (7) Fails

식 (7) 은 [꼭지 3](#3-notations-and-assumptions) 의 가정 $0 \lt p \lt 1$ 이 깨지면 성립하지 않는다.

- $p = 0$ 이면 식 (3) 의 분모 $\mathrm{TP} + \mathrm{FN} = pN$ 이 0 이어서 $R$ 이 정의되지 않는다.
- $p = 1$ 이면 식 (4) 의 분모 $\mathrm{FP} + \mathrm{TN} = (1-p)N$ 이 0 이어서 $f$ 가 정의되지 않는다.

$R = 0$ 이면 $\mathrm{TP} = 0$ 이어서 식 (1) 의 조화평균을 거치는 유도는 성립하지 않는다. $\mathrm{FP} \gt 0$ 이면 분모 $P + R$ 이 0 이고, $\mathrm{FP} = 0$ 이면 식 (6) 의 $P$ 이 정의되지 않는다. 그러나 식 (7) 자체는 성립한다. $0 \lt p \lt 1$ 이면 [B.1](#b1-f1-score-in-recall-fpr-and-anomaly-ratio) 의 식 (10) 첫 줄의 분모가 양수이므로 아래이다.

```math
F_1(0, f, p) = 0
```

---

## Appendix A. Terminology

- **anomaly ratio**: Table 1 의 $p$. Prevalence, positive class ratio 라고도 한다.
- **confusion matrix**: 실제 class 와 판정한 class 의 조합마다 데이터 개수를 센 표. 두 class 이면 $\mathrm{TP}$, $\mathrm{FN}$, $\mathrm{FP}$, $\mathrm{TN}$ 네 칸이다.
- **FDC (fault detection and classification)**: 공정 장비의 sensor 데이터로 abnormal Run 을 찾아내고 그 종류를 가리는 일.
- **FPR (false positive rate)**: Table 1 의 $f$.
- **GitHub Pages**: GitHub 저장소의 HTML 파일을 web page 로 여는 GitHub 의 hosting 기능.
- **PR-AUC (area under the precision-recall curve)**: threshold 를 바꾸며 얻은 ($R$, $P$) 점을 이은 곡선 아래의 면적.
- **ROC-AUC (area under the receiver operating characteristic curve)**: threshold 를 바꾸며 얻은 ($f$, $R$) 점을 이은 곡선 아래의 면적.
- **Run**: 반도체 공정에서 장비가 wafer 한 장 또는 한 묶음을 처리하는 한 번의 작업.
- **조화평균 (harmonic mean)**: 두 양수 $a$, $b$ 에 대해 $2ab/(a+b)$ 로 구하는 평균. 두 값 가운데 작은 값에 가깝다.

특수 기호는 아래처럼 읽는다.

- $:=$: 영어로 "is defined as", 한국어로 "로 정의한다" 라 읽는다.
- $p_{\min}$: 영어로 "p min", 한국어로 "p 최소" 라 읽는다.
- $\iff$: 영어로 "if and only if", 한국어로 "필요충분조건" 또는 "동치" 라 읽는다.

## Appendix B. Derivation

### B.1 F1-Score in Recall, FPR and Anomaly Ratio

식 (2) 부터 식 (5) 에서 confusion matrix 의 네 개수는 $R$, $f$, $p$, $N$ 으로 아래 Table 4 이다.

Table 4. Confusion matrix parameterized by R, f, p and N

|                 | Predicted abnormal                 | Predicted normal                        |
| :-------------: | :--------------------------------: | :-------------------------------------: |
| Actual abnormal | $\mathrm{TP} = RpN$                | $\mathrm{FN} = (1-R)pN$                 |
| Actual normal   | $\mathrm{FP} = f(1-p)N$            | $\mathrm{TN} = (1-f)(1-p)N$             |

Table 4 의 $\mathrm{TP}$ 와 $\mathrm{FP}$ 를 식 (6) 에 넣으면 식 (8) 이다. 아래 식 (10) 의 첫 줄은 $\mathrm{TP} \gt 0$ 일 때 식 (1) 에 식 (3) 과 식 (6) 을 넣은 꼴이며, $0 \lt p \lt 1$ 이면 분모 $2\,\mathrm{TP} + \mathrm{FP} + \mathrm{FN} = (1+R)pN + f(1-p)N \ge pN \gt 0$ 이어서 $R = 0$ 에서도 정의된다. F1-score 를 이 첫 줄로 정의하고 Table 4 를 넣으면 식 (7) 은 $0 \le R \le 1$ 에서 성립한다.

```math
\begin{aligned}
F_1 &= \frac{2\,\mathrm{TP}}{2\,\mathrm{TP} + \mathrm{FP} + \mathrm{FN}} \\
    &= \frac{2RpN}{2RpN + f(1-p)N + (1-R)pN} \\
    &= \frac{2Rp}{(1+R)p + f(1-p)} \\
    &= \frac{2R}{1 + R + f(1-p)/p}
\end{aligned} \hspace{19em} (10)
```

### B.2 Minimum Anomaly Ratio for an F1-Score Target

F1-score 의 상한을 아래로 정의한다.

```math
U(R) := \frac{2R}{1+R} \hspace{19em} (11)
```

$f \gt 0$, $0 \lt \tau \lt U(R)$ 에서 아래가 성립한다.

```math
\begin{aligned}
F_1 \ge \tau &\iff 1 + R + \frac{f(1-p)}{p} \le \frac{2R}{\tau} \\
             &\iff f(1-p) \le p \left( \frac{2R}{\tau} - 1 - R \right) \\
             &\iff p \ge \frac{f}{f + 2R/\tau - 1 - R}
\end{aligned} \hspace{19em} (12)
```

따라서 식 (9) 가 성립한다.

```math
p_{\min} = \frac{f}{f + 2R/\tau - 1 - R} \hspace{19em} (9)
```

$f \gt 0$ 이고 $\tau \ge U(R)$ 이면 식 (12) 를 만족하는 $p$ 가 없다. $f = 0$ 이면 목표는 $\tau \le U(R)$ 일 때 모든 $p$ 에서 이루어진다.

### B.3 F1-Score in Normal-to-Anomaly Ratio

Normal-to-anomaly ratio $q$ 를 아래로 정의한다.

```math
q := \frac{1-p}{p} \hspace{19em} (13)
```

식 (7) 과 식 (8) 은 아래가 된다.

```math
F_1 = \frac{2R}{1 + R + fq} \hspace{19em} (14)
```

```math
P = \frac{R}{R + fq} \hspace{19em} (15)
```

식 (14) 는 두 요인의 곱으로 나뉜다.

```math
F_1 = \underbrace{\frac{2R}{1+R}}_{\text{Recall-limited upper bound}} \cdot \underbrace{\frac{1}{1 + \frac{fq}{1+R}}}_{\text{False-positive penalty}} \hspace{19em} (16)
```

Table 5. Factors of the F1-score

| Factor | Meaning |
| :----: | :-----: |
| $U(R) = 2R/(1+R)$ | Recall 이 정하는 최대 성능 |
| $1/(1 + fq/(1+R))$ | False positive 와 class imbalance 에 의한 성능 저하 |

### B.4 Maximum FPR for an F1-Score Target

FDC 개발에서 anomaly ratio 는 개발자가 정하는 값이 아니므로, 주어진 $p$ 에서 허용되는 최대 FPR 을 구한다. 식 (12) 의 둘째 줄을 $f$ 에 대해 풀면 아래이다.

```math
f_{\max} = \frac{p}{1-p} \left( \frac{2R}{\tau} - 1 - R \right) \hspace{19em} (17)
```

단 $0 \lt p \lt 1$, $0 \lt \tau \le U(R)$ 이며, 실제 FPR 의 상한은 1 이다.

$R = 95\%$, $\tau = 0.95$ 이면 아래 Table 6 이다.

Table 6. Maximum FPR at R = 95% and τ = 0.95

| Anomaly ratio $p$ | $f_{\max}$ |
| :---------------: | :--------: |
| 0.01%             | 0.000500%  |
| 0.1%              | 0.005005%  |
| 1%                | 0.050505%  |
| 10%               | 0.555556%  |
| 50%               | 5.000000%  |

식 (17) 은 FDC 의 정량적 algorithm 개발 목표를 정하는 데 쓴다.

## Appendix C. Confusion Matrix

실제 class 와 판정한 class 로 나눈 네 개수 $\mathrm{TP}$, $\mathrm{FN}$, $\mathrm{FP}$, $\mathrm{TN}$ 을 표로 그리면 아래 Fig 2 이다.

<img src="f1-score-ko_fig/confusion-matrix.svg" width="700" style="max-width: 100%;" alt="Fig 2">

Fig 2. Confusion matrix of TP, FN, FP and TN

- 행은 실제 class, 열은 판정한 class 이다.
- 첫 행 $\mathrm{TP} + \mathrm{FN}$ 은 abnormal 데이터의 개수 $pN$ 이고, 식 (3) 의 $R$ 은 이 행에서 $\mathrm{TP}$ 의 비율이다.
- 둘째 행 $\mathrm{FP} + \mathrm{TN}$ 은 normal 데이터의 개수 $(1-p)N$ 이고, 식 (4) 의 $f$ 는 이 행에서 $\mathrm{FP}$ 의 비율이다.
- 첫 열 $\mathrm{TP} + \mathrm{FP}$ 는 abnormal 로 판정한 데이터의 개수이고, 식 (6) 의 $P$ 은 이 열에서 $\mathrm{TP}$ 의 비율이다.
- Fig 2 는 같은 folder 의 [src/confusion_matrix_figure.py](src/confusion_matrix_figure.py) 로 그린다. `python3 src/confusion_matrix_figure.py --output-folder f1-score-ko_fig` 로 실행하며, matplotlib 이 필요하다.

$\mathrm{TP}$, $\mathrm{TN}$, $\mathrm{FP}$, $\mathrm{FN}$ 은 두 글자로 이루어지며, 각 글자는 아래 규칙을 따른다.

- **첫째 글자 (T/F)**: 예측의 정확성. True (맞음), False (틀림).
- **둘째 글자 (P/N)**: model 의 예측 결과. Positive (양성), Negative (음성).

실제 class 를 $y$, 예측 class 를 $\hat{y}$ 라 하면 아래이다.

```math
\underbrace{\begin{cases} T & y = \hat{y} \\ f & y \ne \hat{y} \end{cases}}_{\text{Prediction correctness}}
\qquad
\underbrace{\begin{cases} P & \hat{y} = 1 \\ N & \hat{y} = 0 \end{cases}}_{\text{Predicted class}} \hspace{19em} (18)
```

둘째 글자 (P/N) 는 실제 class 가 아니라 예측 class 를 나타낸다.

FDC 에서 Positive 를 anomaly, Negative 를 normal 로 정의하면 아래 Table 7 이다.

Table 7. Confusion matrix symbols in FDC

| Symbol | Name | Actual | Predicted | FDC meaning |
| :----: | :--: | :----: | :-------: | :---------: |
| $\mathrm{TP}$ | True Positive  | Anomaly | Anomaly | Correct detection |
| $\mathrm{TN}$ | True Negative  | Normal  | Normal  | Correct rejection |
| $\mathrm{FP}$ | False Positive | Normal  | Anomaly | False alarm |
| $\mathrm{FN}$ | False Negative | Anomaly | Normal  | Missed detection |

- 참고: Google for Developers, [Classification: Accuracy, recall, precision, and related metrics](https://developers.google.com/machine-learning/crash-course/classification/accuracy-precision-recall), Machine Learning Crash Course.
