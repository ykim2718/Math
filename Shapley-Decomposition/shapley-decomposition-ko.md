# Shapley Decomposition
Version 1 | Created: 2026-12-19 | Updated: 2026-12-19 18:00 UTC

- [1. Purpose](#1-purpose)
- [2. Summary](#2-summary)
- [3. Notation](#3-notation)
- [4. Definition](#4-definition)
    - [4.1 Subset Form](#41-subset-form)
    - [4.2 Permutation Form](#42-permutation-form)
- [5. Axioms and Uniqueness](#5-axioms-and-uniqueness)
- [6. Worked Example: Three-Player Game](#6-worked-example-three-player-game)
- [7. Application 1: Decomposition of a Change](#7-application-1-decomposition-of-a-change)
- [8. Application 2: Decomposition of R²](#8-application-2-decomposition-of-r)
- [9. Application 3: SHAP for Model Explanation](#9-application-3-shap-for-model-explanation)
- [10. Computation](#10-computation)
- [11. Limitations](#11-limitations)
- [12. Lecture Plan and Exercises](#12-lecture-plan-and-exercises)
- [Appendix A. Terminology](#appendix-a-terminology)
- [Appendix B. Derivation](#appendix-b-derivation)
    - [B.1 Equivalence of the Two Forms](#b1-equivalence-of-the-two-forms)
    - [B.2 Efficiency](#b2-efficiency)
    - [B.3 Two-Factor Product](#b3-two-factor-product)
- [Appendix C. Computation in Python](#appendix-c-computation-in-python)
- [Appendix D. Answers to the Exercises](#appendix-d-answers-to-the-exercises)
- [References](#references)

## 1. Purpose

**Problem Statement**:<br>
여러 요인이 함께 만들어 낸 결과 (매출 변화, 회귀 model 의 R², 예측값 하나) 를 요인별 몫으로 나누려 할 때, 요인을 넣는 순서에 따라 각 요인의 몫이 달라진다. 순서 하나를 골라 계산하면 그 순서를 고른 사람의 판단이 결과에 섞인다.

**Goal**:

1. 협력 게임 (cooperative game) 의 Shapley value 를 두 형태 (부분집합 형태, 순열 형태) 로 정의하고 둘이 같음을 보인다.
2. Shapley value 를 유일하게 정하는 네 공리를 설명한다.
3. 같은 정의를 세 응용 — 변화량 분해, R² 분해 (LMG / Shapley–Owen), model 설명 (SHAP) — 에 적용하고, 손으로 검산할 수 있는 수치 예제로 보인다.
4. 계산량과 근사, 해석의 한계를 정리한다.

**Non-Goal**:

- 비협력 게임 이론 (Nash 균형 등) 과 core, nucleolus 같은 다른 해 개념은 다루지 않는다.
- SHAP library 의 내부 algorithm (KernelSHAP 의 weight 유도, TreeSHAP 의 다항 시간 algorithm) 은 개요만 다룬다.

## 2. Summary

- Shapley 분해는 "전원이 함께 만든 값 $`v(N)`$" 을 각 요인 $`i`$ 의 몫 $`\phi_i`$ 로 나누되, **모든 투입 순서에 대해 요인 $`i`$ 의 한계 기여 (marginal contribution) 를 평균**한 값을 몫으로 삼는다.
- 이렇게 나눈 몫은 합이 정확히 $`v(N) - v(\varnothing)`$ 이 되고 (efficiency), 같은 역할의 요인은 같은 몫을 받으며 (symmetry), 아무 기여도 없는 요인은 0 을 받고 (null player), 두 게임을 더하면 몫도 더해진다 (additivity). 이 네 성질을 모두 만족하는 분해는 Shapley value 하나뿐이다.
- 요인이 $`n`$ 개이면 부분집합 $`2^n`$ 개의 값을 모두 알아야 하므로, 요인이 많으면 순열을 표본추출하는 Monte Carlo 근사나 model 구조를 이용한 algorithm (TreeSHAP) 을 쓴다.
- 결과는 "가치 함수 $`v`$ 를 어떻게 정의했는가" 에 전적으로 달려 있으며, 상관된 요인 사이에서는 몫을 나눠 가질 뿐 인과 효과를 말해 주지 않는다.

## 3. Notation

Table 1. Symbols

| Symbol | Meaning |
| --- | --- |
| $`N = \{1, \dots, n\}`$ | 참가자 (player) 의 집합. 응용에서는 요인, 설명변수, feature |
| $`S \subseteq N`$ | 연합 (coalition). 참가자의 부분집합 |
| $`\lvert S \rvert`$ | 연합 $`S`$ 의 원소 수 |
| $`v : 2^N \to \mathbb{R}`$ | 특성 함수 (characteristic function), 가치 함수. $`v(\varnothing) = 0`$ 으로 둔다 |
| $`v(S \cup \{i\}) - v(S)`$ | 연합 $`S`$ 에 $`i`$ 가 들어올 때의 한계 기여 |
| $`\pi`$ | $`N`$ 의 순열 (투입 순서). 모두 $`n!`$ 개 |
| $`P_i^\pi`$ | 순열 $`\pi`$ 에서 $`i`$ 보다 앞에 오는 참가자의 집합 |
| $`\phi_i(v)`$ | 게임 $`v`$ 에서 참가자 $`i`$ 의 Shapley value |

## 4. Definition

### 4.1 Subset Form

```math
\phi_i(v) = \sum_{S \subseteq N \setminus \{i\}} \frac{\lvert S \rvert!\,(n - \lvert S \rvert - 1)!}{n!} \,\bigl[ v(S \cup \{i\}) - v(S) \bigr]
\hspace{10em} (1)
```

- 대괄호 안: $`i`$ 가 없는 연합 $`S`$ 에 $`i`$ 가 합류했을 때 늘어나는 값이다.
- 가중치: $`i`$ 를 뺀 $`n-1`$ 명 가운데 크기 $`\lvert S \rvert`$ 인 연합은 $`\binom{n-1}{\lvert S \rvert}`$ 개이므로, 가중치를 다시 쓰면

```math
\frac{\lvert S \rvert!\,(n - \lvert S \rvert - 1)!}{n!} = \frac{1}{n} \cdot \frac{1}{\binom{n-1}{\lvert S \rvert}}
\hspace{19em} (2)
```

  즉 "**연합 크기를 $`0, 1, \dots, n-1`$ 중에서 균등하게 고르고, 그 크기 안에서 연합을 균등하게 고른** 다음 한계 기여의 기댓값을 취한 것" 이다. 강의에서는 이 읽기가 가장 직관적이다.

### 4.2 Permutation Form

```math
\phi_i(v) = \frac{1}{n!} \sum_{\pi} \bigl[ v(P_i^\pi \cup \{i\}) - v(P_i^\pi) \bigr]
\hspace{19em} (3)
```

참가자가 무작위 순서로 한 명씩 방에 들어오고, 들어오는 순간 늘어난 값을 그 사람의 몫으로 준다. 모든 $`n!`$ 개 순서에 대해 이 몫을 평균한 것이 Shapley value 이다. 식 (1) 과 식 (3) 이 같은 이유는 Appendix B.1 에 있다.

- 식 (3) 은 **순서 의존성을 평균으로 없앤다**는 Shapley 분해의 동기를 그대로 보여 주고, Monte Carlo 근사 (10 절) 의 출발점이 된다.
- 식 (1) 은 **계산할 때** 쓴다. 서로 다른 항이 $`2^{n-1}`$ 개뿐이기 때문이다.

## 5. Axioms and Uniqueness

Shapley (1953) 는 아래 네 공리를 동시에 만족하는 배분 규칙 $`\phi`$ 가 식 (1) 뿐임을 보였다.

Table 2. Shapley axioms

| Axiom | Statement | 해석 |
| --- | --- | --- |
| Efficiency | $`\sum_{i \in N} \phi_i(v) = v(N) - v(\varnothing)`$ | 몫의 합이 전체와 정확히 같다. 설명되지 않은 잔여항이 없다 |
| Symmetry | 모든 $`S \not\ni i, j`$ 에서 $`v(S \cup \{i\}) = v(S \cup \{j\})`$ 이면 $`\phi_i = \phi_j`$ | 이름만 다르고 역할이 같으면 몫도 같다 |
| Null player (dummy) | 모든 $`S`$ 에서 $`v(S \cup \{i\}) = v(S)`$ 이면 $`\phi_i = 0`$ | 아무것도 더하지 않으면 몫이 없다 |
| Additivity (linearity) | $`\phi_i(v + w) = \phi_i(v) + \phi_i(w)`$ | 두 게임의 합의 몫은 각 몫의 합이다 |

- 증명의 골자: 모든 게임은 unanimity game $`u_T(S) = \mathbf{1}[T \subseteq S]`$ 들의 선형결합으로 유일하게 쓰인다 ($`v = \sum_T c_T u_T`$, $`c_T`$ 는 Harsanyi dividend). Symmetry, null player, efficiency 로 $`\phi_i(c_T u_T) = c_T / \lvert T \rvert`$ ($`i \in T`$), 0 ($`i \notin T`$) 이 강제되고, additivity 로 합치면 식 (1) 이 나온다.
- 따라서 "Shapley 분해를 쓴다" 는 것은 "이 네 성질을 원한다" 는 선언과 같다. 어느 성질이 응용에서 부적절한지가 곧 Shapley 분해를 쓰지 말아야 할 이유가 된다 (11 절).

## 6. Worked Example: Three-Player Game

세 참가자 A, B, C 의 가치 함수가 Table 3 과 같다고 하자.

Table 3. Characteristic function

| $`S`$ | $`\varnothing`$ | A | B | C | AB | AC | BC | ABC |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| $`v(S)`$ | 0 | 10 | 20 | 30 | 40 | 50 | 60 | 90 |

**순열 형태로 계산.** 여섯 가지 투입 순서마다 각 참가자가 들어올 때 늘어난 값을 적는다.

Table 4. Marginal contributions by order

| Order | A | B | C | 합 |
| --- | --- | --- | --- | --- |
| A → B → C | 10 | 30 | 50 | 90 |
| A → C → B | 10 | 40 | 40 | 90 |
| B → A → C | 20 | 20 | 50 | 90 |
| B → C → A | 30 | 20 | 40 | 90 |
| C → A → B | 20 | 40 | 30 | 90 |
| C → B → A | 30 | 30 | 30 | 90 |
| **평균 $`\phi_i`$** | **20** | **30** | **40** | **90** |

- 순서마다 A 의 몫은 10 에서 30 까지 세 배 차이가 난다. 순서 하나만 골라 "A 의 기여" 를 말하면 그 차이가 그대로 결론에 들어간다.
- 각 행의 합이 90 이므로 평균의 합도 90 이다. 이것이 efficiency 가 성립하는 이유이다 (Appendix B.2).

**부분집합 형태로 검산.** $`n = 3`$ 이면 식 (1) 의 가중치는 $`\lvert S \rvert = 0, 1, 2`$ 에 대해 $`1/3, 1/6, 1/3`$ 이다.

```math
\phi_A = \tfrac13 (10 - 0) + \tfrac16 (40 - 20) + \tfrac16 (50 - 30) + \tfrac13 (90 - 60) = \tfrac{10}{3} + \tfrac{20}{6} + \tfrac{20}{6} + 10 = 20
\hspace{4em} (4)
```

## 7. Application 1: Decomposition of a Change

경제학·경영학에서 가장 자주 만나는 형태이다 (Shorrocks, 2013). 결과 $`Y = f(x_1, \dots, x_n)`$ 가 기준 시점 0 에서 비교 시점 1 로 바뀌었을 때, 변화량 $`\Delta Y = f(x^1) - f(x^0)`$ 를 요인별로 나눈다. 참가자는 요인이고, 연합 $`S`$ 의 가치는 "$`S`$ 에 속한 요인만 시점 1 값으로 바꾸고 나머지는 시점 0 에 둔 결과의 변화" 이다.

```math
v(S) = f\bigl(x^1_S,\, x^0_{N \setminus S}\bigr) - f(x^0)
\hspace{19em} (5)
```

**예: 매출 = 가격 × 수량.** $`P_0 = 10,\ Q_0 = 100`$ ($`Y_0 = 1000`$) 에서 $`P_1 = 12,\ Q_1 = 110`$ ($`Y_1 = 1320`$) 으로 바뀌어 $`\Delta Y = 320`$ 이다.

Table 5. Order-dependent split of a revenue change

| 순서 | 가격 효과 | 수량 효과 | 합 |
| --- | --- | --- | --- |
| 가격 먼저 | $`(12-10)\cdot 100 = 200`$ | $`12 \cdot (110-100) = 120`$ | 320 |
| 수량 먼저 | $`(12-10)\cdot 110 = 220`$ | $`10 \cdot (110-100) = 100`$ | 320 |
| **Shapley (평균)** | **210** | **110** | **320** |

두 요인의 곱이면 Shapley 몫은 닫힌 형태를 갖는다 (Appendix B.3).

```math
\phi_P = \Delta P \cdot \frac{Q_0 + Q_1}{2}, \qquad \phi_Q = \Delta Q \cdot \frac{P_0 + P_1}{2}
\hspace{14em} (6)
```

- 순서를 하나로 고정하는 Laspeyres·Paasche 식 분해는 교차항 $`\Delta P \cdot \Delta Q = 20`$ 을 어느 한쪽에 몰아준다. Shapley 분해는 교차항을 반씩 나눈다.
- 같은 틀이 Oaxaca–Blinder 임금 격차 분해, 지니계수의 요인 분해, 성장 회계 (growth accounting), 반도체 공정의 수율 변화를 장비·recipe·자재 요인으로 나누는 문제에 그대로 쓰인다.

## 8. Application 2: Decomposition of R²

회귀분석에서 "어느 설명변수가 R² 를 얼마나 설명하는가" 는 설명변수가 서로 상관되어 있으면 투입 순서에 따라 달라진다 (sequential sums of squares, Type I SS 의 문제). 참가자를 설명변수, 가치를 그 변수들로 적합한 OLS 의 R² 로 두면

```math
v(S) = R^2(S), \qquad \sum_{j=1}^{p} \phi_j = R^2(\text{full model})
\hspace{15em} (7)
```

이 분해를 LMG (Lindeman, Merenda & Gold, 1980) 또는 Shapley–Owen 분해라 부르며, R 의 `relaimpo` package 가 `type = "lmg"` 로 계산한다.

**예.** 표준화된 세 설명변수 $`x_1, x_2, x_3`$ 와 $`y`$ 의 상관이 $`r_{y} = (0.6,\ 0.5,\ 0.3)`$, 설명변수끼리의 상관이 $`r_{12} = 0.5,\ r_{13} = 0.2,\ r_{23} = 0.1`$ 이라 하자. 부분집합 $`S`$ 의 R² 는 $`R^2(S) = r_{y,S}^\top R_{SS}^{-1}\, r_{y,S}`$ 이다.

Table 6. R² of every subset model

| $`S`$ | $`\varnothing`$ | {1} | {2} | {3} | {1,2} | {1,3} | {2,3} | {1,2,3} |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| $`R^2(S)`$ | 0 | 0.3600 | 0.2500 | 0.0900 | 0.4133 | 0.3938 | 0.3131 | 0.4471 |

식 (1) 의 가중치 $`1/3, 1/6, 1/6, 1/3`$ 을 적용하면

```math
\begin{aligned}
\phi_1 &= \tfrac13(0.3600) + \tfrac16(0.4133 - 0.2500) + \tfrac16(0.3938 - 0.0900) + \tfrac13(0.4471 - 0.3131) = 0.2425 \\
\phi_2 &= \tfrac13(0.2500) + \tfrac16(0.4133 - 0.3600) + \tfrac16(0.3131 - 0.0900) + \tfrac13(0.4471 - 0.3938) = 0.1472 \\
\phi_3 &= \tfrac13(0.0900) + \tfrac16(0.3938 - 0.3600) + \tfrac16(0.3131 - 0.2500) + \tfrac13(0.4471 - 0.4133) = 0.0574
\end{aligned}
\hspace{2em} (8)
```

Table 7. Relative importance measures on the same data

| Measure | $`x_1`$ | $`x_2`$ | $`x_3`$ | 합 | 비고 |
| --- | --- | --- | --- | --- | --- |
| Shapley (LMG) $`\phi_j`$ | 0.2425 | 0.1472 | 0.0574 | **0.4471** | 합 = R², 모두 양수 |
| Shapley 비율 | 54.2 % | 32.9 % | 12.8 % | 100 % | |
| 단순 $`r_{yj}^2`$ | 0.3600 | 0.2500 | 0.0900 | 0.7000 | 공유분산을 중복 계산 |
| 표준화 계수 제곱 $`\beta_j^2`$ | 0.1842 | 0.0711 | 0.0352 | 0.2905 | 공유분산을 누락 |
| Pratt $`\beta_j r_{yj}`$ | 0.2575 | 0.1333 | 0.0562 | 0.4471 | 합 = R², 음수가 될 수 있음 |

- 단순 상관 제곱은 $`x_1`$ 과 $`x_2`$ 가 함께 설명하는 부분을 두 번 세어 합이 R² 를 넘고, 표준화 계수 제곱은 그 부분을 아무에게도 주지 않아 합이 R² 에 못 미친다. Shapley 분해는 공유 부분을 순서 평균으로 나눠 합을 정확히 R² 에 맞춘다.
- R² 는 변수를 더해서 줄지 않으므로 $`\phi_j \ge 0`$ 이 보장된다. Pratt 측도는 합은 맞지만 suppressor 변수가 있으면 음수가 나온다.

## 9. Application 3: SHAP for Model Explanation

Lundberg & Lee (2017) 의 SHAP (SHapley Additive exPlanations) 은 **예측값 하나**를 feature 별로 나눈다. 참가자는 feature, 연합 $`S`$ 의 가치는 "$`S`$ 의 feature 값만 알 때 model 이 내놓는 예측의 기댓값" 이다.

```math
v_x(S) = \mathbb{E}\bigl[ f(X) \mid X_S = x_S \bigr], \qquad
f(x) = \underbrace{\mathbb{E}[f(X)]}_{\phi_0} + \sum_{j=1}^{p} \phi_j(x)
\hspace{6em} (9)
```

- $`\phi_0`$ 는 기준값 (base value, 학습 자료에 대한 예측 평균) 이고, 각 $`\phi_j(x)`$ 는 이 sample 에서 feature $`j`$ 가 예측을 기준값에서 얼마나 밀어 올리거나 내렸는지이다. Efficiency 덕분에 waterfall plot 의 막대를 모두 더하면 실제 예측값이 된다.
- 선형 model $`f(x) = \beta_0 + \sum_j \beta_j x_j`$ 에서 feature 가 독립이면 $`\phi_j(x) = \beta_j (x_j - \mathbb{E}[x_j])`$ 이다. SHAP 은 이 직관을 비선형 model 로 넓힌 것이다.
- 조건부 기댓값 대신 $`X_{N\setminus S}`$ 를 주변분포 (배경 자료) 에서 뽑는 interventional SHAP 과, 조건부분포를 쓰는 observational (conditional) SHAP 은 feature 가 상관되어 있으면 결과가 다르다. 어떤 $`v`$ 를 썼는지 반드시 밝혀야 한다.
- Sample 별 $`\lvert\phi_j\rvert`$ 의 평균은 전역 feature importance 로 쓰인다.

Table 8. Three applications as one game

| 응용 | 참가자 | $`v(S)`$ | $`v(N) - v(\varnothing)`$ |
| --- | --- | --- | --- |
| 변화량 분해 | 요인 | $`S`$ 만 시점 1 로 바꾼 결과의 변화 | 총 변화량 $`\Delta Y`$ |
| R² 분해 (LMG) | 설명변수 | $`S`$ 로 적합한 model 의 R² | 전체 model 의 R² |
| SHAP | Feature | $`S`$ 만 알 때 예측의 기댓값 | 예측값 − 기준값 |

## 10. Computation

- **정확 계산**: 식 (1) 은 $`v`$ 를 $`2^n`$ 번 평가해야 한다. R² 분해에서는 회귀를 $`2^p`$ 번 적합하는 셈이어서 $`p \approx 15 \sim 20`$ 이 현실적 한계이다.
- **순열 표본추출 (Monte Carlo)**: 식 (3) 에서 순열 $`\pi_1, \dots, \pi_M`$ 을 무작위로 뽑아 평균한다. 불편 추정량이고 표준오차는 $`O(1/\sqrt{M})`$ 이며, 순열마다 $`n`$ 번의 평가로 모든 참가자의 몫을 한꺼번에 얻는다. 8 절 예제에서 $`M = 2000`$ 이면 $`(0.2395,\ 0.1500,\ 0.0576)`$ 로 정확값과 소수 둘째 자리까지 맞는다 (Appendix C).
- **KernelSHAP**: 식 (1) 의 가중치를 가중 최소제곱 문제의 weight 로 바꿔 표본 연합에서 $`\phi`$ 를 회귀로 추정한다. Model 에 무관하다.
- **TreeSHAP**: Tree ensemble 의 구조를 이용해 정확한 값을 다항 시간에 계산한다. XGBoost, LightGBM 에 내장되어 있다.

## 11. Limitations

1. **가치 함수가 답을 정한다.** 같은 자료라도 $`v`$ 를 R², 조건부 기댓값, 주변 기댓값 중 무엇으로 두느냐에 따라 몫이 달라진다. Shapley 분해는 $`v`$ 를 정한 다음의 "공정한 배분 규칙" 일 뿐이다.
2. **인과 해석이 아니다.** 상관된 두 변수 중 하나만 실제 원인이어도 Symmetry 때문에 몫이 나뉜다. "$`x_2`$ 의 몫이 33 % 이므로 $`x_2`$ 를 바꾸면 R² 가 33 % 준다" 는 해석은 틀렸다.
3. **상호작용은 평균 속에 묻힌다.** 교차항은 참가자 수로 똑같이 나뉘므로 (5 절의 $`c_T / \lvert T\rvert`$), 상호작용 자체를 보려면 Shapley interaction index 를 따로 계산해야 한다.
4. **요인을 어떻게 묶느냐에 따라 달라진다.** 한 변수를 두 개의 거의 같은 변수로 쪼개면 원래 몫이 둘로 나뉜다. 상관이 높은 변수는 group 으로 묶어 하나의 참가자로 다루는 편이 낫다 (group Shapley, Owen value).
5. **변화량 분해에서 기준 시점의 선택.** 식 (5) 는 시점 0 과 1 을 바꾸어도 부호만 바뀌지만, 셋 이상의 시점을 연쇄하면 경로에 따라 결과가 달라진다.

## 12. Lecture Plan and Exercises

Table 9. 75-minute lecture plan

| 시간 | 내용 | 자료 |
| --- | --- | --- |
| 0–10 분 | 동기: 매출 변화 320 을 가격과 수량으로 나누면 순서에 따라 200/120 또는 220/100 | Table 5 |
| 10–25 분 | 협력 게임, 순열 형태의 정의, 세 사람 게임을 칠판에서 계산 | Table 3, 4 |
| 25–35 분 | 부분집합 형태와 가중치의 해석, 두 형태의 동치 | 식 (1)–(4), B.1 |
| 35–45 분 | 네 공리와 유일성 (증명 개요) | Table 2 |
| 45–60 분 | R² 분해: 다른 중요도 측도와 비교 | Table 6, 7 |
| 60–70 분 | SHAP, 계산량과 근사 | 식 (9), 10 절 |
| 70–75 분 | 한계와 정리 | 11 절 |

**Exercises** (답은 Appendix D)

1. 세 사람 게임에서 $`v(\{A\}) = v(\{B\}) = v(\{C\}) = 0`$, 두 사람 연합은 모두 60, $`v(N) = 90`$ 이다. 각자의 Shapley value 를 구하고 어떤 공리로 계산 없이 답할 수 있는지 설명하라.
2. 장갑 게임: A 는 왼쪽 장갑, B 와 C 는 오른쪽 장갑을 하나씩 가졌다. 한 켤레를 만든 연합의 가치는 1, 아니면 0 이다. Shapley value 를 구하라.
3. 식 (6) 을 유도하고, $`Y = P \cdot Q \cdot R`$ 의 세 요인 곱에서 $`\phi_P`$ 의 닫힌 형태를 구하라.
4. 두 설명변수에서 $`\phi_1 = \tfrac12\bigl[R^2(\{1\}) + R^2(\{1,2\}) - R^2(\{2\})\bigr]`$ 임을 보이고, $`x_1, x_2`$ 가 서로 직교이면 $`\phi_j = r_{yj}^2`$ 임을 보여라.
5. 8 절 자료에 $`x_1`$ 과 상관이 1 인 복제 변수 $`x_1'`$ 을 추가하면 $`\phi_1`$ 이 어떻게 되는지 예측하고, 그 결과가 11 절의 어느 한계에 해당하는지 말하라.

## Appendix A. Terminology

- **characteristic function (특성 함수)**: 모든 연합에 그 연합이 얻는 값을 대응시키는 함수 $`v`$.
- **coalition (연합)**: 참가자 집합의 부분집합.
- **efficiency**: 몫의 합이 전체 연합의 가치와 같다는 성질.
- **Harsanyi dividend**: 게임을 unanimity game 의 선형결합으로 쓸 때의 계수. 연합 $`T`$ 가 "자기만의 시너지" 로 만든 값.
- **LMG**: Lindeman–Merenda–Gold 의 상대 중요도. R² 를 가치 함수로 둔 Shapley value.
- **marginal contribution (한계 기여)**: 연합에 한 참가자가 합류할 때 늘어나는 가치.
- **Owen value**: 참가자를 미리 group 으로 묶은 상태에서의 Shapley value 일반화.
- **SHAP**: 예측값 하나를 feature 별로 나누는 Shapley value 기반 설명 방법.
- **unanimity game**: $`T`$ 를 모두 포함하는 연합만 1 을 얻는 게임 $`u_T`$.

## Appendix B. Derivation

### B.1 Equivalence of the Two Forms

식 (3) 의 $`n!`$ 개 순열을 "$`i`$ 앞에 오는 집합 $`P_i^\pi = S`$" 별로 묶는다. $`i`$ 앞에 정확히 $`S`$ 가 오는 순열의 수는, $`S`$ 를 앞에 놓는 순서 $`\lvert S\rvert!`$ 가지와 $`i`$ 뒤의 나머지 $`n - \lvert S\rvert - 1`$ 명을 놓는 순서 $`(n - \lvert S\rvert - 1)!`$ 가지의 곱이다. 이 순열들에서 $`i`$ 의 한계 기여는 모두 $`v(S\cup\{i\}) - v(S)`$ 로 같으므로

```math
\frac{1}{n!}\sum_{\pi} \bigl[v(P_i^\pi \cup \{i\}) - v(P_i^\pi)\bigr]
= \sum_{S \subseteq N\setminus\{i\}} \frac{\lvert S\rvert!\,(n-\lvert S\rvert-1)!}{n!}\bigl[v(S\cup\{i\}) - v(S)\bigr]
\hspace{3em} (10)
```

이고, 이는 식 (1) 이다.

### B.2 Efficiency

순열 $`\pi = (\pi_1, \dots, \pi_n)`$ 하나에서 한계 기여를 모두 더하면 망원급수 (telescoping sum) 가 된다.

```math
\sum_{k=1}^{n} \bigl[ v(\{\pi_1,\dots,\pi_k\}) - v(\{\pi_1,\dots,\pi_{k-1}\}) \bigr] = v(N) - v(\varnothing)
\hspace{8em} (11)
```

모든 순열에서 합이 같으므로 순열 평균인 $`\sum_i \phi_i`$ 도 $`v(N) - v(\varnothing)`$ 이다. Table 4 의 각 행 합이 90 인 것이 이것이다.

### B.3 Two-Factor Product

$`Y = PQ`$ 에서 $`n = 2`$ 이면 가중치는 $`\lvert S\rvert = 0, 1`$ 에 대해 모두 $`1/2`$ 이다.

```math
\begin{aligned}
\phi_P &= \tfrac12\bigl[(P_1 Q_0 - P_0 Q_0) + (P_1 Q_1 - P_0 Q_1)\bigr]
= \tfrac12 \Delta P\,(Q_0 + Q_1) \\
\phi_Q &= \tfrac12\bigl[(P_0 Q_1 - P_0 Q_0) + (P_1 Q_1 - P_1 Q_0)\bigr]
= \tfrac12 \Delta Q\,(P_0 + P_1)
\end{aligned}
\hspace{8em} (12)
```

두 식을 더하면 $`\tfrac12[\Delta P(Q_0+Q_1) + \Delta Q(P_0+P_1)] = P_1Q_1 - P_0Q_0`$ 로 efficiency 가 확인된다.

## Appendix C. Computation in Python

6 절과 8 절의 값, 10 절의 Monte Carlo 근사를 재현한다. NumPy 외의 package 는 쓰지 않는다.

```python
from itertools import combinations, permutations
from math import factorial
import numpy as np

def shapley(players, v):
    """식 (1): 부분집합 형태의 정확한 Shapley value."""
    n = len(players)
    phi = {}
    for i in players:
        others = [p for p in players if p != i]
        total = 0.0
        for k in range(n):
            w = factorial(k) * factorial(n - k - 1) / factorial(n)
            for S in combinations(others, k):
                S = frozenset(S)
                total += w * (v(S | {i}) - v(S))
        phi[i] = total
    return phi

# 6 절: 세 사람 게임
table = {'': 0, 'A': 10, 'B': 20, 'C': 30, 'AB': 40, 'AC': 50, 'BC': 60, 'ABC': 90}
v_game = lambda S: table[''.join(sorted(S))]
print("game :", shapley(list('ABC'), v_game))

# 8 절: 상관행렬로부터 R² 분해 (LMG)
r_y = np.array([0.6, 0.5, 0.3])
R_xx = np.array([[1.0, 0.5, 0.2],
                 [0.5, 1.0, 0.1],
                 [0.2, 0.1, 1.0]])

def r2(S):
    idx = sorted(S)
    if not idx:
        return 0.0
    r = r_y[idx]
    return float(r @ np.linalg.solve(R_xx[np.ix_(idx, idx)], r))

phi = shapley([0, 1, 2], r2)
print("LMG  :", {j + 1: round(x, 4) for j, x in phi.items()},
      "sum =", round(sum(phi.values()), 4), "R2 =", round(r2({0, 1, 2}), 4))

# 10 절: 순열 표본추출 근사 (식 (3))
rng = np.random.default_rng(0)
M, acc = 2000, np.zeros(3)
for _ in range(M):
    S = set()
    for i in rng.permutation(3):
        acc[i] += r2(S | {i}) - r2(S)
        S |= {i}
print("MC   :", np.round(acc / M, 4))
```

출력:

```text
game : {'A': 20.0, 'B': 29.999999999999996, 'C': 39.99999999999999}
LMG  : {1: 0.2425, 2: 0.1472, 3: 0.0574} sum = 0.4471 R2 = 0.4471
MC   : [0.2395 0.15   0.0576]
```

실무에서는 R² 분해에 R `relaimpo::calc.relimp(type = "lmg")` 또는 Python `dominance-analysis` 를, 예측값 분해에 Python `shap` (`shap.TreeExplainer`, `shap.KernelExplainer`) 을 쓴다.

## Appendix D. Answers to the Exercises

1. 세 사람이 대칭이므로 symmetry 와 efficiency 만으로 $`\phi_A = \phi_B = \phi_C = 90/3 = 30`$ 이다.
2. 여섯 순서 가운데 A 가 켤레를 완성하는 (한계 기여 1 인) 경우는 A 가 첫째가 아닌 네 경우이므로 $`\phi_A = 4/6 = 2/3`$, $`\phi_B = \phi_C = 1/6`$ 이다. 희소한 쪽 (왼쪽 장갑) 이 큰 몫을 받는다.
3. 식 (6) 은 Appendix B.3. 세 요인 곱에서는 $`\lvert S\rvert = 0, 1, 2`$ 의 가중치 $`1/3, 1/6, 1/3`$ 으로 $`\phi_P = \Delta P\left[\tfrac13 Q_0R_0 + \tfrac16 (Q_1R_0 + Q_0R_1) + \tfrac13 Q_1R_1\right]`$ 이다.
4. $`n = 2`$ 이면 가중치가 모두 $`1/2`$ 이어서 $`\phi_1 = \tfrac12[R^2(\{1\}) - 0] + \tfrac12[R^2(\{1,2\}) - R^2(\{2\})]`$ 이다. 직교이면 $`R^2(\{1,2\}) = r_{y1}^2 + r_{y2}^2`$ 이므로 $`\phi_1 = r_{y1}^2`$ 이다.
5. $`x_1`$ 과 $`x_1'`$ 은 symmetry 에 의해 같은 몫을 받고, 둘 중 하나가 이미 있으면 다른 하나의 한계 기여는 0 이다. 계산하면 $`\phi_1 = \phi_{1'} = 0.1401`$, $`\phi_2 = 0.1166`$, $`\phi_3 = 0.0503`$ (합은 그대로 0.4471) 이다. 같은 정보를 담은 변수 하나가 0.2425 에서 0.1401 로 줄어 "가장 중요한 변수" 의 몫이 $`x_2`$ 와 비슷해 보이며, 둘을 합친 0.2802 는 원래보다 커서 $`x_2, x_3`$ 의 몫을 빼앗는다. 11 절의 4 번, 요인을 묶는 방식의 문제이다.

## References

1. Shapley, L. S. (1953). A value for n-person games. In H. W. Kuhn & A. W. Tucker (Eds.), *Contributions to the Theory of Games II* (pp. 307–317). Princeton University Press.
2. Lindeman, R. H., Merenda, P. F., & Gold, R. Z. (1980). *Introduction to Bivariate and Multivariate Analysis*. Scott, Foresman.
3. Grömping, U. (2006). Relative importance for linear regression in R: The package relaimpo. *Journal of Statistical Software*, 17(1), 1–27.
4. Shorrocks, A. F. (2013). Decomposition procedures for distributional analysis: A unified framework based on the Shapley value. *Journal of Economic Inequality*, 11(1), 99–126.
5. Lundberg, S. M., & Lee, S.-I. (2017). A unified approach to interpreting model predictions. *Advances in Neural Information Processing Systems*, 30.
6. Roth, A. E. (Ed.) (1988). *The Shapley Value: Essays in Honor of Lloyd S. Shapley*. Cambridge University Press.
7. Molnar, C. (2022). *Interpretable Machine Learning* (2nd ed.), Chapters on Shapley values and SHAP.
