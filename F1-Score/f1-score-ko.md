# F1-Score from Recall, False Positive Rate and Anomaly Ratio
Version 2 | Created: 2026-12-14 | Updated: 2026-12-14 14:12 UTC

- [1. Purpose](#1-purpose)
- [2. Summary](#2-summary)
- [3. Notations and Assumptions](#3-notations-and-assumptions)
- [4. Definitions](#4-definitions)
- [5. Practical Interpretation](#5-practical-interpretation)
    - [5.1 Precision Form](#51-precision-form)
    - [5.2 Recall-FPR Form](#52-recall-fpr-form)
- [6. Worked Example](#6-worked-example)
    - [6.1 F1-Score from Recall, FPR and Anomaly Ratio](#61-f1-score-from-recall-fpr-and-anomaly-ratio)
    - [6.2 Anomaly Ratio Needed for an F1-Score Target](#62-anomaly-ratio-needed-for-an-f1-score-target)
- [7. Application](#7-application)
    - [7.1 F1-Score Target for FDC](#71-f1-score-target-for-fdc)
    - [7.2 Interactive Heatmap on GitHub Pages](#72-interactive-heatmap-on-github-pages)
- [Appendix A. Terminology](#appendix-a-terminology)
- [Appendix B. Derivation](#appendix-b-derivation)
    - [B.1 F1-Score in Recall, FPR and Anomaly Ratio](#b1-f1-score-in-recall-fpr-and-anomaly-ratio)
    - [B.2 Minimum Anomaly Ratio for an F1-Score Target](#b2-minimum-anomaly-ratio-for-an-f1-score-target)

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

1. F1-score 는 Recall $R$, FPR $F$, anomaly ratio $p$ 의 함수 $2Rp / ((1+R-F)p + F)$ 로 구한다.
2. $R$ 과 $F$ 가 0 보다 크면 F1-score 는 $p$ 가 커질수록 커지며, $p$ 가 0 에 가까우면 0 에 가깝고 $p$ 가 1 에 가까우면 $2R/(1+R)$ 에 가깝다.
    - Anomaly ratio 는 평가 데이터의 구성 특성이므로, 같은 model 의 F1-score 가 평가 데이터마다 달라진다.
3. F1-score 목표값 $\tau$ 는 $p$ 가 $\tau F / (2R - \tau(1+R) + \tau F)$ 이상일 때 이루어지며, $F \gt 0$ 이고 $\tau$ 가 $2R/(1+R)$ 이상이면 어떤 $p$ 로도 이루어지지 않는다.

## 3. Notations and Assumptions

Table 1. Symbols

| Symbol          | Meaning                                                              | Shape  | Assumption                  |
| :-------------: | :------------------------------------------------------------------: | :----: | :-------------------------: |
| $\mathrm{TP}$   | 실제로 abnormal 인 데이터를 abnormal 로 판정한 개수 (true positive)  | scalar | $\mathrm{TP} \ge 0$         |
| $\mathrm{FN}$   | 실제로 abnormal 인 데이터를 normal 로 판정한 개수 (false negative)   | scalar | $\mathrm{FN} \ge 0$         |
| $\mathrm{FP}$   | 실제로 normal 인 데이터를 abnormal 로 판정한 개수 (false positive)   | scalar | $\mathrm{FP} \ge 0$         |
| $\mathrm{TN}$   | 실제로 normal 인 데이터를 normal 로 판정한 개수 (true negative)      | scalar | $\mathrm{TN} \ge 0$         |
| $N$             | 평가 데이터의 전체 개수                                              | scalar | $N \gt 0$                   |
| $R$             | 실제로 abnormal 인 데이터 가운데 abnormal 로 판정한 비율 (Recall)    | scalar | $0 \le R \le 1$             |
| $F$             | 실제로 normal 인 데이터 가운데 abnormal 로 판정한 비율 (FPR)         | scalar | $0 \le F \le 1$             |
| $p$             | 평가 데이터 가운데 실제로 abnormal 인 데이터의 비율 (anomaly ratio)  | scalar | $0 \lt p \lt 1$             |
| $\mathrm{Prec}$ | abnormal 로 판정한 데이터 가운데 실제로 abnormal 인 비율 (precision) | scalar | $0 \le \mathrm{Prec} \le 1$ |
| $\tau$          | 사람이 정한 F1-score 목표값                                          | scalar | $0 \lt \tau \lt 1$          |
| $p_{\min}$      | F1-score 가 $\tau$ 이상이 되는 가장 작은 anomaly ratio               | scalar | $R$, $F$, $\tau$ 로 정해짐  |

- 이 문서의 기호에는 hat 이 붙은 것이 없다.
- 특수 기호를 읽는 법은 [Appendix A](#appendix-a-terminology) 에 있다.

이 문서의 식은 아래 가정에서 성립한다.

- 평가 데이터에는 abnormal 데이터와 normal 데이터가 모두 있다 ($0 \lt p \lt 1$).
- $R$ 과 $F$ 가 동시에 0 이 아니다. 둘 다 0 이면 abnormal 로 판정한 데이터가 없어 $\mathrm{Prec}$ 과 F1-score 의 분모가 0 이 된다.
- $R$ 과 $F$ 는 평가 데이터의 anomaly ratio 와 무관하다. $R$ 은 abnormal 데이터 안에서, $F$ 는 normal 데이터 안에서만 센 비율이기 때문이다.

## 4. Definitions

> **Definition: F1-score**<br>
> F1-score $F_1$ 은 precision $\mathrm{Prec}$ 과 Recall $R$ 의 조화평균이다.
> ```math
> F_1 := \frac{2 \, \mathrm{Prec} \, R}{\mathrm{Prec} + R} \hspace{19em} (1)
> ```

> **Definition: Confusion matrix ratios**<br>
> 아래 식은 Table 1 의 $N$, $R$, $F$, $p$, $\mathrm{Prec}$ 을 confusion matrix 의 네 개수 $\mathrm{TP}$, $\mathrm{FN}$, $\mathrm{FP}$, $\mathrm{TN}$ 으로 계산한다.
> ```math
> N := \mathrm{TP} + \mathrm{FN} + \mathrm{FP} + \mathrm{TN} \hspace{19em} (2)
> ```
> ```math
> R := \frac{\mathrm{TP}}{\mathrm{TP} + \mathrm{FN}} \hspace{19em} (3)
> ```
> ```math
> F := \frac{\mathrm{FP}}{\mathrm{FP} + \mathrm{TN}} \hspace{19em} (4)
> ```
> ```math
> p := \frac{\mathrm{TP} + \mathrm{FN}}{N} \hspace{19em} (5)
> ```
> ```math
> \mathrm{Prec} := \frac{\mathrm{TP}}{\mathrm{TP} + \mathrm{FP}} \hspace{19em} (6)
> ```

식 (3) 의 분모는 abnormal 데이터의 개수 $pN$ 이고, 식 (4) 의 분모는 normal 데이터의 개수 $(1-p)N$ 이다.

## 5. Practical Interpretation

F1-score 는 $R$, $F$, $p$ 세 값만으로 정해지며, 식 (1) 에 식 (2) 부터 식 (6) 을 넣으면 아래이다.

```math
F_1(R, F, p) = \frac{2Rp}{(1+R-F)p + F} \hspace{19em} (7)
```

유도는 [B.1](#b1-f1-score-in-recall-fpr-and-anomaly-ratio) 에 있다.

### 5.1 Precision Form

식 (1) 은 F1-score 를 $\mathrm{Prec}$ 과 $R$ 으로 적는다. $\mathrm{Prec}$ 은 $R$, $F$, $p$ 로 아래이다.

```math
\mathrm{Prec} = \frac{Rp}{Rp + F(1-p)} \hspace{19em} (8)
```

- 분자 $Rp$ 는 전체 데이터 가운데 $\mathrm{TP}$ 의 비율이고, 분모의 $F(1-p)$ 는 전체 데이터 가운데 $\mathrm{FP}$ 의 비율이다.
- $p$ 가 작으면 normal 데이터가 많아, 같은 $F$ 에서도 $\mathrm{FP}$ 의 개수가 $\mathrm{TP}$ 의 개수보다 커진다. 그래서 $\mathrm{Prec}$ 이 낮아지고 식 (1) 의 F1-score 도 낮아진다.

### 5.2 Recall-FPR Form

식 (7) 은 F1-score 를 $\mathrm{Prec}$ 없이 $R$, $F$, $p$ 로 직접 적는다. $p$ 에 대한 성질은 아래이다.

- $R \gt 0$ 이고 $F \gt 0$ 이면 F1-score 는 $p$ 가 커질수록 커진다. $p$ 에 대한 미분이 $2RF / ((1+R-F)p + F)^2 \gt 0$ 이기 때문이다.
- $F \gt 0$ 이면 $p$ 가 0 에 가까울 때 F1-score 는 0 에 가깝다.
- $p$ 가 1 에 가까우면 F1-score 는 $2R/(1+R)$ 에 가깝다. 이 값은 $F$ 와 무관한 F1-score 의 상한이다.
- $F = 0$ 이면 F1-score 는 $p$ 와 무관하게 $2R/(1+R)$ 이다.
- $R = 0$ 이면 F1-score 는 $p$ 와 무관하게 0 이다.

$R$ 을 x 축, $F$ 를 y 축에 두고 $p$ 마다 식 (7) 의 F1-score 를 색으로 그리면 아래 Fig 1 이다.

<img src="f1-score-ko_fig/f1-score-heatmap.svg" width="800" style="max-width: 100%;" alt="Fig 1">

Fig 1. F1-score over recall and false positive rate for four anomaly ratios

- (a) $p = 0.1\%$: F1-score 가 0.2 를 넘는 영역은 $F$ 가 1% 미만인 띠뿐이다.
- (b) $p = 1\%$: $R = 95\%$, $F = 1\%$ 의 점에서 F1-score 는 0.646 이다.
- (c) $p = 10\%$: 같은 점에서 F1-score 는 0.931 이다.
- (d) $p = 50\%$: 같은 점에서 F1-score 는 0.969 이며, 등고선이 세로에 가까워 F1-score 가 주로 $R$ 에 따라 정해진다.
- 흰 점선은 F1-score 가 0.2, 0.4, 0.6, 0.8, 0.9, 0.95 인 등고선이다.

## 6. Worked Example

반도체 공정 Run $N = 10{,}000$ 개를 평가하고, model 의 Recall 이 $R = 95\%$, FPR 이 $F = 1\%$ 라 하자.

### 6.1 F1-Score from Recall, FPR and Anomaly Ratio

이 절은 Goal 1 과 Goal 2 를 계산한다. Anomaly ratio 만 바꾼 네 평가 데이터에서 confusion matrix 의 네 개수는 아래 Table 2 이다.

Table 2. Confusion matrix counts for N = 10,000 runs at R = 95 % and F = 1 %

| $p$   | Normal runs | Anomaly runs | $\mathrm{TP}$ | $\mathrm{FN}$ | $\mathrm{FP}$ | $\mathrm{TN}$ |
| :---: | :---------: | :----------: | :-----------: | :-----------: | :-----------: | :-----------: |
| 0.1 % | 9,990       | 10           | 9.5           | 0.5           | 99.9          | 9,890.1       |
| 1 %   | 9,900       | 100          | 95            | 5             | 99            | 9,801         |
| 10 %  | 9,000       | 1,000        | 950           | 50            | 90            | 8,910         |
| 50 %  | 5,000       | 5,000        | 4,750         | 250           | 50            | 4,950         |

- Anomaly runs 는 $pN$, normal runs 는 $(1-p)N$ 이다.
- $\mathrm{TP}$ 는 $R \cdot pN$, $\mathrm{FP}$ 는 $F \cdot (1-p)N$ 이며, 기댓값이므로 정수가 아닐 수 있다.
- $p$ 가 0.1% 이면 $\mathrm{FP}$ 99.9 개가 $\mathrm{TP}$ 9.5 개의 10 배를 넘는다.

Table 2 의 개수로 식 (6) 과 식 (1) 을 계산한 값과, 개수 없이 식 (7) 로 계산한 값은 아래 Table 3 이다.

Table 3. Precision and F1-score at R = 95 % and F = 1 %

| $p$   | $\mathrm{Prec}$ by (6) | $F_1$ by (1) | $F_1$ by (7) |
| :---: | :--------------------: | :----------: | :----------: |
| 0.1 % | 8.68 %                 | 0.159        | 0.159        |
| 1 %   | 48.97 %                | 0.646        | 0.646        |
| 10 %  | 91.35 %                | 0.931        | 0.931        |
| 50 %  | 98.96 %                | 0.969        | 0.969        |

- 두 계산의 F1-score 는 네 $p$ 에서 모두 같다 (Goal 1).
- $R$ 과 $F$ 가 같아도 F1-score 는 $p$ 가 0.1% 일 때 0.159, 50% 일 때 0.969 로 6 배 넘게 다르다 (Goal 2).
- 네 값 모두 상한 $2R/(1+R) = 1.9/1.95 = 0.974$ 보다 작다.

### 6.2 Anomaly Ratio Needed for an F1-Score Target

이 절은 Goal 3 을 계산한다. F1-score 목표값을 $\tau = 0.95$ 로 두면, 식 (7) 이 $\tau$ 이상이 되는 최소 anomaly ratio 는 아래이다. 유도는 [B.2](#b2-minimum-anomaly-ratio-for-an-f1-score-target) 에 있다.

```math
p_{\min} = \frac{\tau F}{2R - \tau(1+R) + \tau F} \hspace{19em} (9)
```

- $R = 0.95$, $F = 0.01$ 이면 $p_{\min} = 0.0095 / 0.057 = 0.1667$ 이다. 평가 데이터의 16.7% 이상이 abnormal 데이터여야 F1-score 0.95 를 이룬다.
- $F$ 를 0.001 로 낮추면 $p_{\min} = 0.00095 / 0.04845 = 0.0196$ 으로, 2.0% 이상이면 된다.
- $\tau$ 가 상한 $2R/(1+R) = 0.974$ 이상이면 $p_{\min}$ 이 1 이상이 되어, $R = 0.95$ 인 model 은 어떤 평가 데이터에서도 그 목표를 이루지 못한다.

## 7. Application

### 7.1 F1-Score Target for FDC

FDC (fault detection and classification) model 의 정량 개발 목표로 F1-score 를 정할 때는 평가 데이터의 anomaly ratio 를 함께 정한다.

- 식 (7) 에서 F1-score 는 $p$ 에 따라 달라지므로, $p$ 를 정하지 않은 "F1-score 0.95 이상" 으로는 같은 model 도 평가 데이터에 따라 목표를 넘기도 하고 못 미치기도 한다. 꼭지 6.1 의 model 은 $p$ 가 50% 인 평가 데이터에서 0.969 로 목표를 넘고, $p$ 가 1% 인 평가 데이터에서 0.646 으로 목표에 못 미친다.
- 평가 데이터의 $p$ 가 실제 공정의 $p$ 와 다르면, 평가 데이터에서 구한 F1-score 는 실제 공정의 F1-score 가 아니다. 실제 공정의 $p$ 를 알면, 평가 데이터에서 구한 $R$ 과 $F$ 를 그 $p$ 와 함께 식 (7) 에 넣어 실제 공정의 F1-score 를 구한다.
- 목표값 $\tau$ 를 정했으면 식 (9) 로 그 목표가 이루어지는 $p$ 의 범위를 먼저 확인한다.

식 (7) 은 아래 조건에서 깨진다.

- $p = 0$ 이면 abnormal 데이터가 없어 식 (3) 의 $R$ 이 정의되지 않는다.
- $p = 1$ 이면 normal 데이터가 없어 식 (4) 의 $F$ 가 정의되지 않는다.
- $R = 0$ 이고 $F = 0$ 이면 abnormal 로 판정한 데이터가 없어 식 (6) 의 $\mathrm{Prec}$ 이 정의되지 않는다.

### 7.2 Interactive Heatmap on GitHub Pages

GitHub 은 markdown 안의 JavaScript 를 실행하지 않으므로, Fig 1 처럼 $p$ 를 몇 개로 고정한 그림만 이 문서에 둔다. $p$, $R$, $F$ 를 slider 로 바꾸며 식 (7) 의 F1-score 와 식 (8) 의 $\mathrm{Prec}$ 을 보는 interactive heatmap 은 HTML 파일로 두고 GitHub Pages 로 연다.

이 문서의 folder 구성은 아래이다.

```text
F1-Score/
├── f1-score-ko.md
├── f1-score.html
├── f1-score-ko_fig/f1-score-heatmap.svg
└── src/f1_score_heatmap_figure.py
```

- [f1-score.html](f1-score.html) 은 Plotly.js 를 CDN 에서 불러 식 (7) 을 browser 안에서 계산하며, 별도의 backend server 가 없다.
- GitHub Pages 는 저장소의 Settings 에서 Pages 를 열고, Source 를 `Deploy from a branch`, Branch 를 `main`, folder 를 `/ (root)` 로 두어 켠다. 저장소 맨 위의 빈 파일 `.nojekyll` 은 Pages 가 `.md` 파일을 Jekyll 로 build 하지 않고 그대로 올리게 한다.
- 켠 뒤의 주소는 [https://ykim2718.github.io/Math/F1-Score/f1-score.html](https://ykim2718.github.io/Math/F1-Score/f1-score.html) 이다.
- Fig 1 은 같은 folder 의 [src/f1_score_heatmap_figure.py](src/f1_score_heatmap_figure.py) 로 그린다. `python3 src/f1_score_heatmap_figure.py --output-folder f1-score-ko_fig` 로 실행하며, numpy 와 matplotlib 이 필요하다.

---

## Appendix A. Terminology

- **anomaly ratio**: 평가 데이터 가운데 실제로 abnormal 인 데이터의 비율. Prevalence, positive class ratio 라고도 한다.
- **confusion matrix**: 실제 class 와 판정한 class 의 조합마다 데이터 개수를 센 표. 두 class 이면 $\mathrm{TP}$, $\mathrm{FN}$, $\mathrm{FP}$, $\mathrm{TN}$ 네 칸이다.
- **FDC (fault detection and classification)**: 공정 장비의 sensor 데이터로 abnormal Run 을 찾아내고 그 종류를 가리는 일.
- **FPR (false positive rate)**: 실제로 normal 인 데이터 가운데 abnormal 로 판정한 비율.
- **GitHub Pages**: GitHub 저장소의 HTML 파일을 web page 로 여는 GitHub 의 hosting 기능.
- **Run**: 반도체 공정에서 장비가 wafer 한 장 또는 한 묶음을 처리하는 한 번의 작업.
- **조화평균 (harmonic mean)**: 두 양수 $a$, $b$ 에 대해 $2ab/(a+b)$ 로 구하는 평균. 두 값 가운데 작은 값에 가깝다.

특수 기호는 아래처럼 읽는다.

- $:=$: 영어로 "is defined as", 한국어로 "로 정의한다" 라 읽는다.
- $p_{\min}$: 영어로 "p min", 한국어로 "p 최소" 라 읽는다.

## Appendix B. Derivation

### B.1 F1-Score in Recall, FPR and Anomaly Ratio

```math
\mathrm{TP} = RpN \hspace{19em} (10)
```

- 식 (10): 식 (5) 의 $\mathrm{TP} + \mathrm{FN} = pN$ 을 식 (3) 에 넣는다.

```math
\mathrm{FN} = (1-R)pN \hspace{19em} (11)
```

- 식 (11): 식 (5) 의 $\mathrm{TP} + \mathrm{FN} = pN$ 에서 식 (10) 을 뺀다.

```math
\mathrm{FP} = F(1-p)N \hspace{19em} (12)
```

- 식 (12): 식 (2) 와 식 (5) 에서 $\mathrm{FP} + \mathrm{TN} = (1-p)N$ 이고, 이를 식 (4) 에 넣는다.

```math
\mathrm{Prec} = \frac{RpN}{RpN + F(1-p)N} \hspace{19em} (13)
```

- 식 (13): 식 (10) 과 식 (12) 를 식 (6) 에 넣는다.

분자와 분모를 $N \gt 0$ 으로 나누면 식 (8) 이 성립한다.

```math
\mathrm{Prec} = \frac{Rp}{Rp + F(1-p)} \hspace{19em} (8)
```

```math
F_1 = \frac{2\,\mathrm{TP}}{2\,\mathrm{TP} + \mathrm{FP} + \mathrm{FN}} \hspace{19em} (14)
```

- 식 (14): 식 (1) 에 식 (3) 과 식 (6) 을 넣고, 분자와 분모에 $(\mathrm{TP}+\mathrm{FP})(\mathrm{TP}+\mathrm{FN})/\mathrm{TP}$ 를 곱한다. $\mathrm{TP} = 0$ 이면 $R = 0$ 이고 식 (14) 와 식 (7) 이 모두 0 이다.

```math
F_1 = \frac{2RpN}{2RpN + F(1-p)N + (1-R)pN} \hspace{19em} (15)
```

- 식 (15): 식 (10), 식 (11), 식 (12) 를 식 (14) 에 넣는다.

분자와 분모를 $N \gt 0$ 으로 나누고 분모를 $2Rp + (1-R)p + F(1-p) = (1+R-F)p + F$ 로 정리하면 식 (7) 이 성립한다.

```math
F_1(R, F, p) = \frac{2Rp}{(1+R-F)p + F} \hspace{19em} (7)
```

### B.2 Minimum Anomaly Ratio for an F1-Score Target

```math
F_1(R, F, p) \ge \tau \iff 2Rp \ge \tau \left( (1+R-F)p + F \right) \hspace{19em} (16)
```

- 식 (16): 식 (7) 의 양수인 분모를 양변에 곱한다.

```math
2Rp \ge \tau \left( (1+R-F)p + F \right) \iff \left( 2R - \tau(1+R) + \tau F \right) p \ge \tau F \hspace{19em} (17)
```

- 식 (17): $p$ 가 든 항을 왼쪽 변으로 모은다.

```math
\left( 2R - \tau(1+R) + \tau F \right) p \ge \tau F \iff p \ge \frac{\tau F}{2R - \tau(1+R) + \tau F} \hspace{19em} (18)
```

- 식 (18): $2R - \tau(1+R) + \tau F \gt 0$ 일 때 양변을 그 값으로 나눈다. $\tau \lt 2R/(1+R)$ 이면 $2R - \tau(1+R) \gt 0$ 이므로 이 조건이 성립한다.

따라서 식 (9) 가 성립한다.

```math
p_{\min} = \frac{\tau F}{2R - \tau(1+R) + \tau F} \hspace{19em} (9)
```

$F \gt 0$ 이면 $p_{\min} \lt 1$ 은 $\tau F \lt 2R - \tau(1+R) + \tau F$, 곧 $\tau \lt 2R/(1+R)$ 과 같다. 그래서 $F \gt 0$ 이고 $\tau$ 가 $2R/(1+R)$ 이상이면 $0 \lt p \lt 1$ 인 어떤 $p$ 로도 목표를 이루지 못한다. $F = 0$ 이면 식 (7) 이 $p$ 와 무관하게 $2R/(1+R)$ 이므로, 목표는 $\tau \le 2R/(1+R)$ 일 때 모든 $p$ 에서 이루어진다.
