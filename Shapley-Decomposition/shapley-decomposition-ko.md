# Shapley Decomposition
Version 3 | Created: 2026-12-19 | Updated: 2026-12-20 17:30 UTC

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
- [References](#references)
- [Appendix A. Terminology](#appendix-a-terminology)
- [Appendix B. Derivation](#appendix-b-derivation)
    - [B.1 Equivalence of the Two Forms](#b1-equivalence-of-the-two-forms)
    - [B.2 Efficiency](#b2-efficiency)
    - [B.3 Two-Factor Product](#b3-two-factor-product)
- [Appendix C. Computation in Python](#appendix-c-computation-in-python)
- [Appendix D. Answers to the Exercises](#appendix-d-answers-to-the-exercises)

## 1. Purpose

**Problem Statement**:

- 여러 요인이 함께 만들어 낸 결과 (매출 변화, 회귀 model 의 R², 예측값 하나) 를 요인별 기여도 (contribution) 로 나눌 때, 요인 사이에 상호작용이 있으면 요인을 넣는 순서에 따라 각 요인의 한계 기여가 달라진다. 순서 하나를 골라 계산하면 그 순서를 고른 판단이 결과에 섞인다.

**Goal**:

1. 협력 게임 (cooperative game) 의 Shapley value 를 두 형태 (부분집합 형태, 순열 형태) 로 정의하고 둘이 같음을 보인다.
2. Shapley value 를 유일하게 정하는 네 공리를 설명한다.
3. 같은 정의를 세 응용 — 변화량 분해, R² 분해 (LMG / Shapley–Owen), model 설명 (SHAP) — 에 적용하고, 손으로 검산할 수 있는 숫자 예제로 보인다.
4. 계산량과 근사, 해석의 한계를 정리한다.

**Non-Goal**:

- 비협력 게임 이론 (Nash 균형 등) 과 core, nucleolus 같은 다른 해 개념은 다루지 않는다.
- SHAP library 의 내부 algorithm (KernelSHAP 의 weight 유도, TreeSHAP 의 다항 시간 algorithm) 은 개요만 다룬다.

## 2. Summary

- Shapley value 는 모든 참가자 투입 순서에 대한 한계 기여의 평균이다.
- Shapley value 는 efficiency, symmetry, null player, additivity 의 네 공리를 만족하는 유일한 배분 규칙이다.
- 일반적인 정확 계산은 참가자 수에 지수적인 계산량을 요구하므로, 근사 또는 model 특화 algorithm 을 쓸 수 있다.
- 결과는 가치 함수와 참가자 정의에 의존하며, 인과적 기여도를 보장하지 않는다.

## 3. Notation

Table 1. Symbols

| Symbol | Meaning |
| :---: | :---: |
| $`N = \{1, \dots, n\}`$ | 참가자 (player) 의 집합. 응용에서는 요인, 설명변수, feature |
| $`S \subseteq N`$ | 연합 (coalition). 참가자의 부분집합 |
| $`\lvert S \rvert`$ | 연합 $`S`$ 의 원소 수 |
| $`\bar S = N \setminus S`$ | $`S`$ 에 속하지 않는 참가자의 집합 |
| $`v : 2^N \to \mathbb{R}`$ | 가치 함수 (value function). 연합마다 실수 하나를 준다. $`v(\varnothing)`$ 은 0 이 아니어도 된다 |
| $`\Delta_i(S) = v(S \cup \{i\}) - v(S)`$ | $`i \notin S`$ 인 연합 $`S`$ 에 $`i`$ 가 들어올 때의 한계 기여 (marginal contribution). 가치의 변화량이며 음수일 수 있다 |
| $`w(S)`$ | 식 (1) 에서 $`\Delta_i(S)`$ 에 곱하는 가중치 |
| $`\pi`$ | $`N`$ 의 순열 (투입 순서). 모두 $`n!`$ 개 |
| $`P_i^\pi`$ | 순열 $`\pi`$ 에서 $`i`$ 보다 앞에 오는 참가자의 집합 |
| $`\phi_i(v)`$ | 게임 $`v`$ 에서 참가자 $`i`$ 의 Shapley value |
| $`u_T`$ | 연합 $`T`$ 의 unanimity game. $`T \subseteq S`$ 이면 $`u_T(S) = 1`$, 아니면 0 |
| $`c_T`$ | 연합 $`T`$ 의 Harsanyi dividend |

- 가치 함수에서 $`v(\varnothing)`$ 을 뺀 정규화된 게임 $`\tilde v(S) = v(S) - v(\varnothing)`$ 은 $`\tilde v(\varnothing) = 0`$ 이고, 한계 기여가 $`v`$ 와 같으므로 $`\phi_i(\tilde v) = \phi_i(v)`$ 이다. 그래서 $`v(\varnothing) = 0`$ 인 R² 분해와 $`v(\varnothing) \ne 0`$ 인 SHAP 을 한 정의로 다룬다.

## 4. Definition

### 4.1 Subset Form

```math
\phi_i(v) = \sum_{S \subseteq N \setminus \{i\}} w(S)\, \Delta_i(S)
\hspace{19em} (1)
```

```math
w(S) := \frac{\lvert S \rvert!\,(n - \lvert S \rvert - 1)!}{n!} = \frac{1}{n} \cdot \frac{1}{\binom{n-1}{\lvert S \rvert}}
\hspace{14em} (2)
```

- $`\Delta_i(S)`$ 는 $`i`$ 가 없는 연합 $`S`$ 에 $`i`$ 가 합류했을 때의 가치 변화량이다.
- 식 (2) 의 둘째 변은 $`i`$ 를 뺀 $`n-1`$ 명 가운데 크기 $`\lvert S \rvert`$ 인 연합이 $`\binom{n-1}{\lvert S \rvert}`$ 개임을 쓴 것이다. 식 (1) 은 "연합 크기를 $`0, 1, \dots, n-1`$ 중에서 균등하게 고르고, 그 크기 안에서 연합을 균등하게 고른 다음 한계 기여의 기댓값을 취한 것" 이다.

### 4.2 Permutation Form

```math
\phi_i(v) = \frac{1}{n!} \sum_{\pi} \Delta_i(P_i^\pi)
\hspace{19em} (3)
```

순열 $`\pi`$ 마다 $`i`$ 의 한계 기여 $`\Delta_i(P_i^\pi)`$ 를 구하고, $`n!`$ 개 순열에 대해 평균한 값이 Shapley value 이다. 식 (1) 과 식 (3) 이 같다는 증명은 [Appendix B.1](#b1-equivalence-of-the-two-forms) 에 있다.

- 식 (3) 은 특정 순서 선택에 대한 의존성을 평균으로 없앤다. Monte Carlo 근사 (10 절) 의 출발점이다.
- 식 (1) 은 계산에 쓴다. 참가자 하나에 대해 서로 다른 항이 $`2^{n-1}`$ 개뿐이다.

## 5. Axioms and Uniqueness

Shapley (1953) [[1](#ref-1)] 는 아래 네 공리를 동시에 만족하는 배분 규칙 $`\phi`$ 가 식 (1) 뿐임을 보였다.

Table 2. Shapley axioms

| Axiom | Statement | Interpretation |
| :---: | :---: | :---: |
| Efficiency | $`\sum_{i \in N} \phi_i(v) = v(N) - v(\varnothing)`$ | 기여도의 합이 전체 변화량과 같다. 잔여항이 없다 |
| Symmetry | 모든 $`S \subseteq N \setminus \{i, j\}`$ 에서 $`v(S \cup \{i\}) = v(S \cup \{j\})`$ 이면 $`\phi_i = \phi_j`$ | 이름만 다르고 역할이 같으면 기여도도 같다 |
| Null player | 모든 $`S`$ 에서 $`\Delta_i(S) = 0`$ 이면 $`\phi_i = 0`$ | 가치를 바꾸지 않으면 기여도가 0 이다 |
| Additivity | $`\phi_i(v + v') = \phi_i(v) + \phi_i(v')`$ | 두 게임의 합의 기여도는 각 기여도의 합이다 |

문헌에 따라 null player 조건을 dummy axiom 이라 부르기도 한다. 두 개념의 관계는 [Appendix A](#appendix-a-terminology) 의 dummy player 에 있다.

배분 규칙을 하나로 정하려면 efficiency 외의 공리가 필요하다. 균등 배분 $`\phi_i = [v(N) - v(\varnothing)] / n`$ 도 efficiency 를 만족하지만, 한계 기여가 모두 0 인 참가자에게도 기여도를 주어 null player 를 어긴다. 유일성 증명은 네 단계이며, Shapley value 의 성질과 응용은 Roth (1988) [[2](#ref-2)] 에 모여 있다.

1. **Existence**: 식 (1) 은 네 공리를 만족한다. Efficiency 의 증명은 [Appendix B.2](#b2-efficiency) 에 있다. 식 (1) 이 $`v`$ 에 선형이므로 additivity 가, 모든 $`\Delta_i(S) = 0`$ 이면 모든 항이 0 이므로 null player 가, $`w(S)`$ 가 $`\lvert S \rvert`$ 에만 의존하므로 symmetry 가 성립한다.
2. **Uniqueness**: Unanimity game $`c_T u_T`$ 에서 $`T`$ 밖의 참가자는 null player 이므로 0 을, $`T`$ 의 구성원은 서로 symmetric 하므로 같은 값을 받는다. Efficiency 로 그 값은 $`c_T / \lvert T \rvert`$ 이다.
3. **Generalization**: 모든 연합에 $`v(\varnothing)`$ 을 주는 상수 게임에서는 모든 참가자가 null player 이므로 기여도가 0 이다. 정규화된 게임은 $`\tilde v = \sum_{T \ne \varnothing} c_T u_T`$ 로 유일하게 쓰인다. Additivity 로 합치면 아래 식이 나온다.

```math
\phi_i(v) = \sum_{T \subseteq N,\ i \in T} \frac{c_T}{\lvert T \rvert}
\hspace{19em} (4)
```

4. **Conclusion**: 네 공리를 만족하는 배분 규칙은 모두 식 (4) 와 같다. 식 (1) 은 1 단계에서 네 공리를 만족하므로 식 (4) 와 같고, 네 공리를 만족하는 유일한 배분 규칙이다.

- 식 (4) 에서 연합 $`T`$ 의 Harsanyi dividend $`c_T`$ 는 $`T`$ 에 속한 참가자에게만 균등하게 나뉜다. 7 절의 교차항 배분과 11 절의 상호작용 배분은 모두 식 (4) 의 결과이다.
- Shapley 분해를 쓰면 네 공리를 만족하는 배분 규칙을 선택한 것이다. 이 유일성은 배분 규칙에 대한 것이며, 가치 함수 $`v`$ 와 참가자 정의가 응용에 맞는지는 따로 확인한다 (11 절).

## 6. Worked Example: Three-Player Game

세 참가자 A, B, C 의 가치 함수가 Table 3 이라 하자.

Table 3. Value function

| $`S`$ | $`\varnothing`$ | A | B | C | AB | AC | BC | ABC |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| $`v(S)`$ | 0 | 10 | 20 | 30 | 40 | 50 | 60 | 90 |

**순열 형태로 계산.** 여섯 가지 투입 순서마다 각 참가자의 한계 기여를 적는다.

Table 4. Marginal contributions by order

| Order | A | B | C | Sum |
| :---: | :---: | :---: | :---: | :---: |
| A → B → C | 10 | 30 | 50 | 90 |
| A → C → B | 10 | 40 | 40 | 90 |
| B → A → C | 20 | 20 | 50 | 90 |
| B → C → A | 30 | 20 | 40 | 90 |
| C → A → B | 20 | 40 | 30 | 90 |
| C → B → A | 30 | 30 | 30 | 90 |
| **평균 $`\phi_i`$** | **20** | **30** | **40** | **90** |

- 순서마다 A 의 한계 기여는 10 에서 30 까지 세 배 차이가 난다. 순서 하나만 골라 "A 의 기여" 를 말하면 그 차이가 그대로 결론에 들어간다.
- 각 행의 합이 $`v(N) - v(\varnothing) = 90`$ 이므로 평균의 합도 90 이다 ([Appendix B.2](#b2-efficiency)).

**부분집합 형태로 검산.** $`n = 3`$ 이면 식 (2) 의 가중치는 $`\lvert S \rvert = 0, 1, 2`$ 에 대해 $`1/3, 1/6, 1/3`$ 이다.

```math
\phi_A = \tfrac13 (10 - 0) + \tfrac16 (40 - 20) + \tfrac16 (50 - 30) + \tfrac13 (90 - 60) = 20
\hspace{10em} (5)
```

## 7. Application 1: Decomposition of a Change

결과 $`Y = f(x_1, \dots, x_n)`$ 가 기준 시점 0 에서 비교 시점 1 로 바뀌었을 때, 변화량 $`\Delta Y = f(x^1) - f(x^0)`$ 를 요인별로 나눈다 [[3](#ref-3)]. 참가자는 요인이고, 연합 $`S`$ 의 가치는 "$`S`$ 에 속한 요인만 시점 1 값으로 바꾸고 나머지는 시점 0 에 둔 결과" 이다.

```math
v(S) := f\bigl(x^1_S,\, x^0_{\bar S}\bigr)
\hspace{19em} (6)
```

$`v(\varnothing) = f(x^0)`$, $`v(N) = f(x^1)`$ 이므로 efficiency 에 따라 기여도의 합은 $`\Delta Y`$ 이다.

**예: 매출 = 가격 × 수량.** $`P_0 = 10`$, $`Q_0 = 100`$ ($`Y_0 = 1000`$) 에서 $`P_1 = 12`$, $`Q_1 = 110`$ ($`Y_1 = 1320`$) 으로 바뀌어 $`\Delta Y = 320`$ 이다.

Table 5. Order-dependent split of a revenue change

| Order | Price contribution | Quantity contribution | Sum |
| :---: | :---: | :---: | :---: |
| 가격 먼저 | $`(12-10)\cdot 100 = 200`$ | $`12 \cdot (110-100) = 120`$ | 320 |
| 수량 먼저 | $`(12-10)\cdot 110 = 220`$ | $`10 \cdot (110-100) = 100`$ | 320 |
| **Shapley (평균)** | **210** | **110** | **320** |

두 요인의 곱이면 Shapley value 는 닫힌 형태를 갖는다. 유도는 [Appendix B.3](#b3-two-factor-product) 에 있다.

```math
\phi_P = \Delta P \cdot \frac{Q_0 + Q_1}{2}
\hspace{19em} (7)
```

```math
\phi_Q = \Delta Q \cdot \frac{P_0 + P_1}{2}
\hspace{19em} (8)
```

- 순서를 하나로 고정한 분해는 교차항 $`\Delta P \cdot \Delta Q = 20`$ 을 나중에 들어간 요인에 모두 준다 (Table 5). Shapley 분해는 교차항, 곧 연합 {P, Q} 의 Harsanyi dividend 를 식 (4) 에 따라 반씩 나눈다.
- 가치 함수 식 (6) 을 모든 요인 조합에서 정의하고 평가할 수 있으면 같은 분해를 적용할 수 있다. 반도체 공정의 수율 변화를 장비·recipe·자재 요인으로 나눌 때는 시점 0 과 1 의 조건을 섞은 상태 $`(x^1_S, x^0_{\bar S})`$ 가 물리적으로 실현되지 않을 수 있다. 이때는 그 상태의 $`f`$ 를 평가할 model 이 따로 필요하고, 분해 결과는 그 model 의 신뢰성을 넘지 못한다.

## 8. Application 2: Decomposition of R²

회귀분석에서 전체 R² 에 대한 설명변수별 기여도는, 설명변수가 서로 상관되어 있으면 투입 순서에 따라 달라진다 (sequential sums of squares, Type I SS 의 문제). 참가자를 설명변수, 가치를 그 변수들로 적합한 OLS 의 R² 로 둔다.

```math
v(S) := R^2(S), \quad v(\varnothing) = 0
\hspace{19em} (9)
```

```math
\sum_{j=1}^{p} \phi_j = R^2(N)
\hspace{19em} (10)
```

이 분해를 LMG (Lindeman, Merenda & Gold, 1980) [[4](#ref-4)] 또는 Shapley–Owen 분해라 부르며, R 의 `relaimpo` package [[5](#ref-5)] 가 `type = "lmg"` 로 계산한다.

**예.** 표준화된 세 설명변수 $`x_1, x_2, x_3`$ 와 $`y`$ 의 상관이 $`r_{y} = (0.6,\ 0.5,\ 0.3)`$, 설명변수끼리의 상관이 $`r_{12} = 0.5`$, $`r_{13} = 0.2`$, $`r_{23} = 0.1`$ 이라 하자. 부분집합 $`S`$ 의 R² 는 $`R^2(S) = r_{y,S}^\top R_{SS}^{+}\, r_{y,S}`$ 이다. 여기서 $`r_{y,S}`$ 는 $`S`$ 의 변수와 $`y`$ 의 상관 vector, $`R_{SS}`$ 는 $`S`$ 의 변수끼리의 상관행렬, $`R_{SS}^{+}`$ 는 그 Moore–Penrose pseudoinverse 이다. $`R_{SS}`$ 가 정칙이면 $`R_{SS}^{+} = R_{SS}^{-1}`$ 이다.

Table 6. R² of every subset model

| $`S`$ | $`\varnothing`$ | {1} | {2} | {3} | {1,2} | {1,3} | {2,3} | {1,2,3} |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| $`R^2(S)`$ | 0 | 0.3600 | 0.2500 | 0.0900 | 0.4133 | 0.3938 | 0.3131 | 0.4471 |

식 (2) 의 가중치 $`1/3, 1/6, 1/6, 1/3`$ 을 적용한다.

```math
\phi_1 = \tfrac13(0.3600) + \tfrac16(0.4133 - 0.2500) + \tfrac16(0.3938 - 0.0900) + \tfrac13(0.4471 - 0.3131) = 0.2425
\hspace{2em} (11)
```

```math
\phi_2 = \tfrac13(0.2500) + \tfrac16(0.4133 - 0.3600) + \tfrac16(0.3131 - 0.0900) + \tfrac13(0.4471 - 0.3938) = 0.1472
\hspace{2em} (12)
```

```math
\phi_3 = \tfrac13(0.0900) + \tfrac16(0.3938 - 0.3600) + \tfrac16(0.3131 - 0.2500) + \tfrac13(0.4471 - 0.4133) = 0.0574
\hspace{2em} (13)
```

Table 7. Relative importance measures on the same data

| Measure | $`x_1`$ | $`x_2`$ | $`x_3`$ | Sum | Note |
| :---: | :---: | :---: | :---: | :---: | :---: |
| Shapley (LMG) $`\phi_j`$ | 0.2425 | 0.1472 | 0.0574 | **0.4471** | 합 = R², 비음수 |
| Shapley 비율 | 54.2 % | 32.9 % | 12.8 % | 100 % | 반올림하여 표시한 합은 99.9 % |
| 단순 $`r_{yj}^2`$ | 0.3600 | 0.2500 | 0.0900 | 0.7000 | 합이 R² 와 일치하지 않을 수 있음 |
| 표준화 계수 제곱 $`\beta_j^2`$ | 0.1842 | 0.0711 | 0.0352 | 0.2905 | 변수 간 교차항을 반영하지 않음 |
| Pratt $`\beta_j r_{yj}`$ | 0.2575 | 0.1333 | 0.0562 | 0.4471 | 합 = R², 음수 가능 |

- 표준화된 OLS 에서 전체 R² 는 표준화 회귀계수 $`\beta_j`$ 와 설명변수끼리의 상관 $`r_{jk}`$ 로 아래처럼 나뉜다.

```math
R^2 = \sum_{j} \beta_j^2 + 2 \sum_{j \lt k} \beta_j \beta_k r_{jk}
\hspace{19em} (14)
```

- 식 (14) 의 교차항은 양수일 수도 음수일 수도 있다. 이 data 에서는 교차항이 0.1566 이어서 $`\sum_j \beta_j^2 = 0.2905`$ 가 R² 보다 작고, $`\sum_j r_{yj}^2 = 0.7000`$ 은 R² 보다 크다. 다른 data 에서는 두 대소가 모두 뒤집힐 수 있다. Shapley 분해는 교차항을 순서 평균으로 나눠 합을 정확히 R² 에 맞춘다.
- 절편을 포함한 OLS 의 in-sample R² 는, 같은 관측 data 와 같은 $`y`$ 로 적합한 nested model 사이에서 $`S \subseteq T`$ 이면 $`R^2(S) \le R^2(T)`$ 이다. 이 단조성 (monotonicity) 에서 모든 $`\Delta_j(S) \ge 0`$ 이고 $`\phi_j \ge 0`$ 이다. 비음수성은 Shapley value 의 성질이 아니라 가치 함수의 성질이다. Test R², cross-validation R², adjusted R² 를 가치 함수로 쓰면 단조성이 보장되지 않아 $`\phi_j`$ 가 음수일 수 있다.
- Pratt 측도는 합은 맞지만 suppressor 변수가 있으면 음수가 나온다.

## 9. Application 3: SHAP for Model Explanation

Lundberg & Lee (2017) [[6](#ref-6)] 의 SHAP (SHapley Additive exPlanations) 은 **model 예측값 하나**를 feature 별로 나눈다. 참가자는 feature, 연합 $`S`$ 의 가치는 "$`S`$ 의 feature 값만 알 때 model 예측의 기댓값" 이다. 기댓값은 기준 분포 (reference distribution) $`P_{\mathrm{ref}}`$ 에서 구한다.

```math
v_x(S) := \mathbb{E}_{X \sim P_{\mathrm{ref}}}\bigl[ f(X) \mid X_S = x_S \bigr]
\hspace{14em} (15)
```

```math
f(x) = \phi_0 + \sum_{j=1}^{p} \phi_j(x)
\hspace{19em} (16)
```

- $`\phi_0 = v_x(\varnothing) = \mathbb{E}_{X \sim P_{\mathrm{ref}}}[f(X)]`$ 는 기준값 (base value) 이다. $`P_{\mathrm{ref}}`$ 로는 학습 자료, 별도의 background dataset 또는 다른 기준 분포를 쓸 수 있다.
- $`\phi_j(x)`$ 는 이 sample 에서 feature $`j`$ 가 model 예측값을 기준값에서 얼마나 바꾸었는지이다. 식 (16) 은 efficiency 이며, waterfall plot 의 막대를 모두 더하면 model 예측값이 된다.
- 선형 model $`f(x) = \beta_0 + \sum_j \beta_j x_j`$ 에서 feature 가 독립이면 $`\phi_j(x) = \beta_j (x_j - \mathbb{E}[x_j])`$ 이다.
- 조건부 기댓값 대신 $`X_{\bar S}`$ 를 주변분포 (background dataset) 에서 뽑는 interventional SHAP 과, 조건부분포를 쓰는 observational (conditional) SHAP 은 feature 가 상관되어 있으면 결과가 다르다. 어떤 $`v`$ 를 썼는지 밝힌다 [[7](#ref-7)].
- Sample 별 $`\lvert\phi_j\rvert`$ 의 평균은 전역 feature importance 로 쓰인다.

세 응용은 가치 함수만 다르고, 모두 $`v(N) - v(\varnothing) = \sum_i \phi_i(v)`$ 를 분해한다.

Table 8. Three applications as one game

| Application | Player | $`v(S)`$ | $`v(N) - v(\varnothing)`$ |
| :---: | :---: | :---: | :---: |
| 변화량 분해 | 요인 | $`f(x^1_S, x^0_{\bar S})`$ | $`f(x^1) - f(x^0)`$ |
| R² 분해 (LMG) | 설명변수 | $`R^2(S)`$ | $`R^2(N)`$ |
| SHAP | Feature | $`\mathbb{E}[f(X) \mid X_S = x_S]`$ | $`f(x) - \mathbb{E}[f(X)]`$ |

## 10. Computation

정확 계산은 연합 수 $`2^n`$ 이 지수적으로 늘어나므로, 가치 함수 한 번의 평가 비용에 따라 근사 계산이 필요해진다. 연합 수는 $`n = 20`$ 에서 $`2^{20} = 1{,}048{,}576`$, $`n = 30`$ 에서 약 $`1.07 \times 10^9`$ 이다.

Table 9. Computation methods

| Method | Procedure | Value function evaluations | Result |
| :---: | :---: | :---: | :---: |
| Exact subset | 식 (1), 모든 연합 평가 | $`2^n`$ (caching) | Exact |
| Exact permutation | 식 (3), 모든 순열 평가 | 최대 $`n \cdot n!`$ | Exact |
| Monte Carlo | 식 (3), 순열 $`M`$ 개 표본추출 | 최대 $`Mn`$ | Approximate |
| KernelSHAP | 표본 연합에서 가중 최소제곱 회귀 | 표본 수에 의존 | Exact 또는 approximate |
| TreeSHAP | Tree 구조 활용 | Model 구조에 의존 | 정의된 가치 함수와 algorithm 의 가정 아래에서 exact |

- **Exact subset**: 연합마다 $`v`$ 를 한 번만 평가하고 저장해 두면 평가는 $`2^n`$ 회이다. 저장하지 않으면 참가자마다 $`2^n`$ 회, 모두 $`n 2^n`$ 회를 호출한다. 기여도를 합산하는 연산은 저장 여부와 무관하게 $`O(n 2^n)`$ 이다.
- **Monte Carlo**: 식 (3) 에서 순열 $`\pi_1, \dots, \pi_M`$ 을 무작위로 뽑아 평균한다. 불편 추정량이고 표준오차는 $`O(1/\sqrt{M})`$ 이며, 순열마다 $`n`$ 번의 평가로 모든 참가자의 기여도를 한꺼번에 얻는다. 8 절 예제에서 $`M = 2000`$ 이면 $`(0.2395,\ 0.1500,\ 0.0576)`$ 로 정확값과 소수 둘째 자리까지 맞는다 ([Appendix C](#appendix-c-computation-in-python)).
- **KernelSHAP**: Shapley value 를 추정하도록 설계된 특수한 가중 최소제곱 회귀를 쓴다. 회귀 weight 는 식 (2) 의 $`w(S)`$ 와 다르다. Model 에 무관하다.
- **TreeSHAP**: Tree ensemble 의 구조를 이용해 다항 시간에 계산한다. 정확성은 선택한 가치 함수와 feature dependence 처리 방식에 대한 것이다. XGBoost, LightGBM 에 내장되어 있다.

## 11. Limitations

1. **가치 함수가 답을 정한다.** 같은 자료라도 $`v`$ 를 R², 조건부 기댓값, 주변 기댓값 중 무엇으로 두느냐에 따라 기여도가 달라진다. Shapley 분해는 $`v`$ 를 정한 다음 네 공리를 만족하는 유일한 배분 규칙이다. 결과를 믿으려면 세 가지를 따로 확인한다.
    - Efficiency: 전체 변화량 $`v(N) - v(\varnothing)`$ 이 보존되는가.
    - 공리적 유일성: 배분 규칙이 네 공리로 정해졌는가.
    - 가치 함수의 타당성: 배분 대상과 $`v`$ 가 응용의 질문에 맞는가. 앞의 두 가지는 이것을 보장하지 않는다.
2. **인과 해석이 아니다.** 상관된 변수들은 중복된 정보를 제공하므로, 가치 함수의 정의에 따라 기여도가 그 변수들에 나뉠 수 있다. 이 배분은 symmetry 공리의 결과가 아니다. Symmetry 는 모든 $`S \subseteq N \setminus \{i, j\}`$ 에서 $`v(S \cup \{i\}) = v(S \cup \{j\})`$ 일 때만 적용되며, $`\mathrm{Corr}(X_i, X_j) \approx 1`$ 만으로는 이 조건이 보장되지 않는다. "$`x_2`$ 의 기여도가 32.9 % 이므로 $`x_2`$ 를 바꾸면 R² 가 32.9 % 준다" 는 해석은 틀렸다.
3. **상호작용은 평균 속에 묻힌다.** 각 연합 $`T`$ 의 상호작용 성분 $`c_T`$ 는 식 (4) 에 따라 $`T`$ 에 속한 참가자에게 균등하게 나뉜다. 상호작용 자체를 보려면 Shapley interaction index 를 따로 계산한다.
4. **참가자 정의에 따라 달라진다.** 변수의 복제 또는 group 화는 게임의 참가자 구조를 바꾸므로, 전체 참가자의 Shapley value 가 달라질 수 있다 (replication sensitivity). 원래 변수의 기여도가 두 복제 변수에 그대로 나뉘는 것이 아니다. 8 절 자료에 $`x_1`$ 의 복제 변수를 더하면 $`x_1`$ 계열의 합은 0.2425 에서 0.2802 로 늘고 $`x_2`$, $`x_3`$ 의 기여도는 줄어든다 ([Appendix D](#appendix-d-answers-to-the-exercises) 5 번). 기여도를 group 단위로 보고하려면 group 을 하나의 참가자로 둔 group Shapley 를, group 안의 개별 변수 기여도까지 필요하면 group 사이 배분과 group 안 배분을 함께 다루는 Owen value 를 쓴다. 어느 쪽을 쓸지는 기여도를 보고할 단위가 정한다.
5. **변화량 분해에서 기준 시점의 선택.** 식 (6) 은 시점 0 과 1 을 바꾸어도 부호만 바뀌지만, 셋 이상의 시점을 연쇄하면 경로에 따라 결과가 달라진다.

## 12. Lecture Plan and Exercises

Table 10. 75-minute lecture plan

| Time | Topic | Material |
| :---: | :---: | :---: |
| 0–10 분 | 동기: 매출 변화 320 을 가격과 수량으로 나누면 순서에 따라 200/120 또는 220/100 | Table 5 |
| 10–25 분 | 협력 게임, 순열 형태의 정의, 세 사람 게임을 칠판에서 계산 | Table 3, 4 |
| 25–35 분 | 부분집합 형태와 가중치의 해석, 두 형태의 동치 | 식 (1)–(3), 식 (5), B.1 |
| 35–45 분 | 네 공리와 유일성 (증명 개요) | Table 2, 식 (4) |
| 45–60 분 | R² 분해: 다른 중요도 측도와 비교 | Table 6, 7 |
| 60–70 분 | SHAP, 계산량과 근사 | 식 (15), (16), Table 9 |
| 70–75 분 | 한계와 정리 | 11 절 |

**Exercises** (답은 [Appendix D](#appendix-d-answers-to-the-exercises))

1. 세 사람 게임에서 $`v(\{A\}) = v(\{B\}) = v(\{C\}) = 0`$, 두 사람 연합은 모두 60, $`v(N) = 90`$ 이다. 각자의 Shapley value 를 구하고 어떤 공리로 계산 없이 답할 수 있는지 설명하라.
2. 장갑 게임: A 는 왼쪽 장갑, B 와 C 는 오른쪽 장갑을 하나씩 가졌다. 한 켤레를 만든 연합의 가치는 1, 아니면 0 이다. Shapley value 를 구하라.
3. 식 (7) 과 식 (8) 을 유도하고, $`Y = P \cdot Q \cdot R`$ 의 세 요인 곱에서 $`\phi_P`$ 의 닫힌 형태를 구하라.
4. 두 설명변수에서 $`\phi_1 = \tfrac12\bigl[R^2(\{1\}) + R^2(\{1,2\}) - R^2(\{2\})\bigr]`$ 임을 보이고, $`x_1, x_2`$ 가 서로 직교이면 $`\phi_j = r_{yj}^2`$ 임을 보여라.
5. 8 절 자료에 $`x_1`$ 과 상관이 1 인 복제 변수 $`x_1'`$ 을 추가하면 기여도가 어떻게 되는지 예측하고, 그 결과가 11 절의 어느 한계에 해당하는지 말하라.

## References

<a id="ref-1"></a>
[1] Shapley, L. S. (1953). [A value for n-person games](https://doi.org/10.1515/9781400881970-018). In H. W. Kuhn & A. W. Tucker (Eds.), *Contributions to the Theory of Games II* (pp. 307–317). Princeton University Press.<br>
<a id="ref-2"></a>
[2] Roth, A. E. (Ed.) (1988). [*The Shapley Value: Essays in Honor of Lloyd S. Shapley*](https://doi.org/10.1017/CBO9780511528446). Cambridge University Press.<br>
<a id="ref-3"></a>
[3] Shorrocks, A. F. (2013). [Decomposition procedures for distributional analysis: A unified framework based on the Shapley value](https://doi.org/10.1007/s10888-011-9214-z). *Journal of Economic Inequality*, 11(1), 99–126.<br>
<a id="ref-4"></a>
[4] Lindeman, R. H., Merenda, P. F., & Gold, R. Z. (1980). [*Introduction to Bivariate and Multivariate Analysis*](https://openlibrary.org/books/OL4415265M). Scott, Foresman. ISBN 0-673-15099-2.<br>
<a id="ref-5"></a>
[5] Grömping, U. (2006). [Relative importance for linear regression in R: The package relaimpo](https://doi.org/10.18637/jss.v017.i01). *Journal of Statistical Software*, 17(1), 1–27.<br>
<a id="ref-6"></a>
[6] Lundberg, S. M., & Lee, S.-I. (2017). [A unified approach to interpreting model predictions](https://proceedings.neurips.cc/paper/2017/hash/8a20a8621978632d76c43dfd28b67767-Abstract.html). *Advances in Neural Information Processing Systems*, 30.<br>
<a id="ref-7"></a>
[7] Molnar, C. (2022). [*Interpretable Machine Learning*](https://christophm.github.io/interpretable-ml-book/) (2nd ed.), Chapters on Shapley values and SHAP.

---

## Appendix A. Terminology

- **coalition (연합)**: 참가자 집합 $`N`$ 의 부분집합.
- **dummy player**: 모든 $`S`$ 에서 $`\Delta_i(S) = c_i`$ 로 한계 기여가 상수인 참가자. Shapley value 는 $`\phi_i = c_i`$ 이다. Null player 는 $`c_i = 0`$ 인 특수한 경우이다.
- **efficiency**: 기여도의 합이 $`v(N) - v(\varnothing)`$ 과 같다는 성질.
- **group Shapley**: 변수 group 을 하나의 참가자로 두고 구한 Shapley value.
- **Harsanyi dividend**: $`v(S) - v(\varnothing) = \sum_{T \subseteq S,\ T \ne \varnothing} c_T`$ 를 모든 $`S`$ 에서 만족하는 계수 $`c_T`$. 연합 $`T`$ 의 순수 기여 성분이다.
- **LMG**: Lindeman–Merenda–Gold 의 상대 중요도. R² 를 가치 함수로 둔 Shapley value.
- **marginal contribution (한계 기여)**: 연합 $`S`$ 에 참가자 $`i`$ 가 합류할 때의 가치 변화량 $`\Delta_i(S) = v(S \cup \{i\}) - v(S)`$.
- **monotonicity (단조성)**: $`S \subseteq T`$ 이면 $`v(S) \le v(T)`$ 인 가치 함수의 성질. 이때 모든 $`\phi_i \ge 0`$ 이다.
- **null player**: 모든 $`S`$ 에서 $`\Delta_i(S) = 0`$ 인 참가자.
- **Owen value**: 참가자를 미리 group 으로 묶은 게임에서, group 사이 배분과 group 안 배분을 모두 Shapley 방식으로 정한 배분 규칙.
- **reference distribution (기준 분포)**: SHAP 에서 기준값 $`\phi_0 = \mathbb{E}_{X \sim P_{\mathrm{ref}}}[f(X)]`$ 와 가치 함수의 기댓값을 구하는 분포 $`P_{\mathrm{ref}}`$.
- **replication sensitivity**: 참가자를 복제하거나 묶으면 다른 참가자를 포함한 모든 Shapley value 가 바뀌는 성질.
- **SHAP**: 예측값 하나를 feature 별로 나누는 Shapley value 기반 설명 방법.
- **unanimity game**: $`T \subseteq S`$ 인 연합 $`S`$ 만 1 을 얻고 나머지는 0 을 얻는 게임 $`u_T`$.
- **value function (가치 함수)**: 모든 연합에 그 연합이 얻는 값을 대응시키는 함수 $`v : 2^N \to \mathbb{R}`$. 게임 이론에서는 characteristic function (특성 함수) 이라고도 부른다.

## Appendix B. Derivation

### B.1 Equivalence of the Two Forms

식 (3) 의 $`n!`$ 개 순열을 "$`i`$ 앞에 오는 집합 $`P_i^\pi = S`$" 별로 묶는다. $`i`$ 앞에 정확히 $`S`$ 가 오는 순열의 수는, $`S`$ 를 앞에 놓는 순서 $`\lvert S\rvert!`$ 가지와 $`i`$ 뒤의 나머지 $`n - \lvert S\rvert - 1`$ 명을 놓는 순서 $`(n - \lvert S\rvert - 1)!`$ 가지의 곱이다. 이 순열들에서 $`i`$ 의 한계 기여는 모두 $`\Delta_i(S)`$ 이다.

```math
\frac{1}{n!}\sum_{\pi} \Delta_i(P_i^\pi)
= \sum_{S \subseteq N\setminus\{i\}} \frac{\lvert S\rvert!\,(n-\lvert S\rvert-1)!}{n!}\,\Delta_i(S)
\hspace{8em} (17)
```

- 식 (17): 같은 $`S`$ 를 갖는 순열을 묶고, 그 수 $`\lvert S\rvert!\,(n-\lvert S\rvert-1)!`$ 를 곱했다.

식 (17) 의 오른쪽 변의 계수가 식 (2) 의 $`w(S)`$ 이므로, 식 (3) 의 값은 식 (1) 과 같다.

```math
\phi_i(v) = \sum_{S \subseteq N \setminus \{i\}} w(S)\, \Delta_i(S)
\hspace{19em} (1)
```

### B.2 Efficiency

순열 $`\pi = (\pi_1, \dots, \pi_n)`$ 하나에서 한계 기여를 모두 더하면 망원급수 (telescoping sum) 가 된다.

```math
\sum_{k=1}^{n} \bigl[ v(\{\pi_1,\dots,\pi_k\}) - v(\{\pi_1,\dots,\pi_{k-1}\}) \bigr] = v(N) - v(\varnothing)
\hspace{8em} (18)
```

모든 순열에서 합이 같으므로 순열 평균인 $`\sum_i \phi_i`$ 도 $`v(N) - v(\varnothing)`$ 이다.

### B.3 Two-Factor Product

$`Y = PQ`$ 에서 $`n = 2`$ 이면 식 (2) 의 가중치는 $`\lvert S\rvert = 0, 1`$ 에 대해 모두 $`1/2`$ 이다.

```math
\phi_P = \tfrac12\bigl[(P_1 Q_0 - P_0 Q_0) + (P_1 Q_1 - P_0 Q_1)\bigr]
\hspace{14em} (19)
```

- 식 (19): 식 (1) 에 $`S = \varnothing`$ 과 $`S = \{Q\}`$ 의 한계 기여를 넣었다.

```math
\phi_Q = \tfrac12\bigl[(P_0 Q_1 - P_0 Q_0) + (P_1 Q_1 - P_1 Q_0)\bigr]
\hspace{14em} (20)
```

- 식 (20): 식 (1) 에 $`S = \varnothing`$ 과 $`S = \{P\}`$ 의 한계 기여를 넣었다.

식 (19) 와 식 (20) 을 $`\Delta P`$ 와 $`\Delta Q`$ 로 묶으면 식 (7) 과 식 (8) 이 성립한다.

```math
\phi_P = \Delta P \cdot \frac{Q_0 + Q_1}{2}
\hspace{19em} (7)
```

```math
\phi_Q = \Delta Q \cdot \frac{P_0 + P_1}{2}
\hspace{19em} (8)
```

## Appendix C. Computation in Python

6 절과 8 절의 값, 10 절의 Monte Carlo 근사, Appendix D 5 번의 복제 변수 예를 재현한다. NumPy 외의 package 는 쓰지 않는다.

- `make_r2` 는 `lru_cache` 로 연합마다 $`R^2(S)`$ 를 한 번만 계산한다. 연합은 `frozenset` 으로 넘긴다.
- 복제 변수가 있으면 $`R_{SS}`$ 가 singular 이므로 `np.linalg.solve` 대신 `np.linalg.pinv` 로 $`R^2(S) = r_{y,S}^\top R_{SS}^{+} r_{y,S}`$ 를 계산한다.

```python
# Python
from functools import lru_cache
from itertools import combinations
from math import factorial
import numpy as np


def shapley(players, v):
    """Exact Shapley value by the subset form, Eq. (1)."""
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


def make_r2(r_y, R_xx):
    """Return a cached R^2(S) of standardized variables; S must be a frozenset.

    pinv keeps R^2(S) defined when R_SS is singular (duplicated variables).
    """
    @lru_cache(maxsize=None)
    def r2(S):
        idx = sorted(S)
        if not idx:
            return 0.0
        r = r_y[idx]
        return float(r @ np.linalg.pinv(R_xx[np.ix_(idx, idx)]) @ r)
    return r2


# Section 6: three-player game
table = {'': 0, 'A': 10, 'B': 20, 'C': 30, 'AB': 40, 'AC': 50, 'BC': 60, 'ABC': 90}
v_game = lambda S: table[''.join(sorted(S))]
phi = shapley(list('ABC'), v_game)
print("game :", {k: round(x, 4) for k, x in phi.items()})

# Section 8: R^2 decomposition (LMG) from the correlation matrix
r_y = np.array([0.6, 0.5, 0.3])
R_xx = np.array([[1.0, 0.5, 0.2],
                 [0.5, 1.0, 0.1],
                 [0.2, 0.1, 1.0]])
r2 = make_r2(r_y, R_xx)
phi = shapley([0, 1, 2], r2)
info = r2.cache_info()
print("LMG  :", {j + 1: round(x, 4) for j, x in phi.items()},
      "sum =", round(sum(phi.values()), 4), "R2 =", round(r2(frozenset({0, 1, 2})), 4))
print("calls =", info.hits + info.misses, "evaluations =", info.misses)

# Section 10: permutation sampling, Eq. (3)
rng = np.random.default_rng(0)
M, acc = 2000, np.zeros(3)
for _ in range(M):
    S = frozenset()
    for i in rng.permutation(3):
        i = int(i)
        acc[i] += r2(S | {i}) - r2(S)
        S = S | {i}
print("MC   :", np.round(acc / M, 4))

# Appendix D.5: x1' duplicates x1 (R_SS becomes singular)
r_y4 = np.array([0.6, 0.6, 0.5, 0.3])
R_xx4 = np.array([[1.0, 1.0, 0.5, 0.2],
                  [1.0, 1.0, 0.5, 0.2],
                  [0.5, 0.5, 1.0, 0.1],
                  [0.2, 0.2, 0.1, 1.0]])
r2_dup = make_r2(r_y4, R_xx4)
phi = shapley([0, 1, 2, 3], r2_dup)
print("dup  :", {k: round(x, 4) for k, x in zip(["1", "1'", "2", "3"], phi.values())},
      "sum =", round(sum(phi.values()), 4))
```

출력:

```text
game : {'A': 20.0, 'B': 30.0, 'C': 40.0}
LMG  : {1: 0.2425, 2: 0.1472, 3: 0.0574} sum = 0.4471 R2 = 0.4471
calls = 24 evaluations = 8
MC   : [0.2395 0.15   0.0576]
dup  : {'1': 0.1401, "1'": 0.1401, '2': 0.1166, '3': 0.0503} sum = 0.4471
```

- `calls = 24` 는 caching 이 없을 때의 호출 수 $`n 2^n = 3 \cdot 8`$ 이고, `evaluations = 8` 은 실제 평가 수 $`2^n`$ 이다.

실무에서는 R² 분해에 R `relaimpo::calc.relimp(type = "lmg")` 또는 Python `dominance-analysis` 를, 예측값 분해에 Python `shap` (`shap.TreeExplainer`, `shap.KernelExplainer`) 을 쓴다.

## Appendix D. Answers to the Exercises

1. 세 사람이 symmetric 하므로 symmetry 와 efficiency 만으로 $`\phi_A = \phi_B = \phi_C = 90/3 = 30`$ 이다.
2. 여섯 순서 가운데 A 가 켤레를 완성하는 (한계 기여 1 인) 경우는 A 가 첫째가 아닌 네 경우이므로 $`\phi_A = 4/6 = 2/3`$, $`\phi_B = \phi_C = 1/6`$ 이다. 희소한 쪽 (왼쪽 장갑) 이 큰 기여도를 받는다.
3. 식 (7) 과 식 (8) 의 유도는 [Appendix B.3](#b3-two-factor-product) 에 있다. 세 요인 곱에서는 $`\lvert S\rvert = 0, 1, 2`$ 의 가중치 $`1/3, 1/6, 1/3`$ 으로 $`\phi_P = \Delta P\left[\tfrac13 Q_0R_0 + \tfrac16 (Q_1R_0 + Q_0R_1) + \tfrac13 Q_1R_1\right]`$ 이다.
4. $`n = 2`$ 이면 가중치가 모두 $`1/2`$ 이어서 $`\phi_1 = \tfrac12[R^2(\{1\}) - 0] + \tfrac12[R^2(\{1,2\}) - R^2(\{2\})]`$ 이다. 직교이면 $`R^2(\{1,2\}) = r_{y1}^2 + r_{y2}^2`$ 이므로 $`\phi_1 = r_{y1}^2`$ 이다.
5. $`x_1`$ 과 $`x_1'`$ 은 열이 같아 모든 $`S`$ 에서 $`v(S \cup \{1\}) = v(S \cup \{1'\})`$ 이므로 symmetry 로 같은 기여도를 받는다. 둘 중 하나가 이미 있으면 다른 하나의 한계 기여는 0 이다. $`R_{SS}`$ 가 singular 이므로 pseudoinverse 로 계산하면 $`\phi_1 = \phi_{1'} = 0.1401`$, $`\phi_2 = 0.1166`$, $`\phi_3 = 0.0503`$ 이고 합은 0.4471 이다 ([Appendix C](#appendix-c-computation-in-python)). 비율은 각각 31.3 %, 31.3 %, 26.1 %, 11.2 % 이다. $`x_1`$ 계열의 합 0.2802 (62.7 %) 는 원래 $`\phi_1`$ 0.2425 (54.2 %) 보다 커서, 원래 기여도가 두 복제 변수에 그대로 나뉘지 않는다. 11 절의 4 번, 참가자 정의의 문제이다.
