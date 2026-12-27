# Simplex Representation and Ternary Diagram
Version 5 | Created: 2026-12-27 | Updated: 2026-12-27 12:45 UTC<br>
총 228 줄 | 읽기 약 20 분 | 이해 약 1 시간 (이공계 학부 4학년 기준)

- [1. Simplex](#1-simplex)
- [2. Normalization to a Composition](#2-normalization-to-a-composition)
- [3. Ternary Diagram](#3-ternary-diagram)
    - [3.1 Barycentric Coordinates](#31-barycentric-coordinates)
    - [3.2 Reading a Point](#32-reading-a-point)
- [4. Information Loss](#4-information-loss)
- [5. Visualization Methods](#5-visualization-methods)
- [6. Applications](#6-applications)
- [7. Classification](#7-classification)
- [8. Key Takeaway](#8-key-takeaway)
- [References](#references)
- [Appendix A. Terminology](#appendix-a-terminology)
    - [A.1 Glossary](#a1-glossary)
    - [A.2 Symbol Pronunciation](#a2-symbol-pronunciation)
- [Appendix B. Quiz](#appendix-b-quiz)

## 1. Simplex

Ternary diagram 은 세 factor 의 상대적 구성비를 2 차원으로 표현한다. 이 문서는 일반 개념인 simplex 를 먼저 정의하고, ternary diagram 을 그 특수한 사례로 설명한다.

Simplex 는 선분, 삼각형, 사면체를 임의의 차원으로 일반화한 도형이다 [[1](#ref-1)]. 차원이 1, 2, 3 인 simplex 는 아래 Fig 1 이다.

<img src="simplex-representation-and-ternary-diagram-ko_fig/fig1.svg" width="606" style="max-width: 100%;" alt="Fig 1">

Fig 1. Simplexes of dimension 1, 2 and 3

음이 아니고 합이 1 인 $n$ 개의 수를 모두 모은 집합은 $(n - 1)$-simplex 이다. 이를 standard simplex 라 하며, $\mathbf{x} = (x_1, \ldots, x_n)$ 으로 쓰면 아래와 같다 [[1](#ref-1)].

```math
\Delta^{n-1} = \left\{ \mathbf{x} \in \mathbb{R}_{\ge 0}^{n} \;\middle|\; \sum_{i=1}^{n} x_i = 1 \right\}
```

수는 $n$ 개이지만 등식 제약이 하나이므로 자유도는 $n - 1$ 이고, 이것이 simplex 의 차원이다. Factor 수와 simplex 의 관계는 아래 Table 1 이다.

Table 1. Number of factors and simplex

| Factor 수 | Simplex         | 표현 형태      |
| :-------: | :-------------: | :------------: |
| 2         | 1-Simplex       | 선분           |
| 3         | 2-Simplex       | 삼각형         |
| 4         | 3-Simplex       | 사면체         |
| $n$       | $(n-1)$-Simplex | 고차원 Simplex |

## 2. Normalization to a Composition

세 factor $A$, $B$, $C$ 가 음이 아니고 합 $S$ 가 양수이면 아래와 같이 정규화한다.

```math
S = A + B + C \gt 0, \qquad a = \frac{A}{S}, \quad b = \frac{B}{S}, \quad c = \frac{C}{S}
```

정규화한 값은 $a + b + c = 1$ 을 만족하므로 $(a, b, c)$ 는 2-simplex 의 한 점이고, 자유도는 2 이다. 그래서 세 값을 평면에 그릴 수 있다.

$(a, b, c)$ 를 구성비로 해석하려면 세 factor 가 서로 비교 가능한 척도여야 한다.

## 3. Ternary Diagram

### 3.1 Barycentric Coordinates

Ternary diagram (삼원도) 은 barycentric coordinates (무게중심 좌표) 에 기반한 정삼각형 좌표계이다 [[2](#ref-2)] [[3](#ref-3)]. 정삼각형의 꼭짓점을 아래와 같이 둔다.

```math
V_A = \left( \frac{1}{2}, \frac{\sqrt{3}}{2} \right), \qquad V_B = (0, 0), \qquad V_C = (1, 0)
```

구성비 $(a, b, c)$ 의 점 $P$ 는 세 꼭짓점을 $a$, $b$, $c$ 로 가중 평균한 위치이다.

```math
P = a V_A + b V_B + c V_C
```

좌표로 쓰면 아래와 같다.

```math
x = \frac{a}{2} + c, \qquad y = \frac{\sqrt{3}}{2}\, a
```

$(a, b, c) = (0.2, 0.3, 0.5)$ 이면 $(x, y) = (0.6, 0.173)$ 이다.

### 3.2 Reading a Point

같은 점을 ternary diagram 에 나타내면 아래 Fig 2 이다.

<img src="simplex-representation-and-ternary-diagram-ko_fig/fig2.svg" width="606" style="max-width: 100%;" alt="Fig 2">

Fig 2. Ternary diagram with the point $(a, b, c) = (0.2, 0.3, 0.5)$

Factor 값을 바꾸며 점의 이동을 보는 interactive chart: [https://ykim2718.github.io/Math/Geometry/simplex-representation-and-ternary-diagram-interactive-ko.html](https://ykim2718.github.io/Math/Geometry/simplex-representation-and-ternary-diagram-interactive-ko.html)

- **꼭짓점**: 해당 factor 가 100 % 인 상태이다.
- **대변**: 꼭짓점과 마주 보는 변이며, 해당 factor 가 0 % 인 상태이다.
- **격자선**: 한 factor 의 구성비가 일정한 선이며, 그 factor 의 대변과 평행하다. $a$ 는 왼쪽 변, $b$ 는 밑변, $c$ 는 오른쪽 변의 눈금으로 읽는다.
- **점**: 세 점선이 만나는 곳이다. 합이 1 이므로 두 값을 읽으면 나머지 하나가 정해진다.

## 4. Information Loss

정규화하면 절대적 크기 $S$ 가 사라진다. 크기가 다른 세 sample 의 구성비는 아래 Table 2 이다.

Table 2. Samples with the same composition

| $A$ | $B$ | $C$ | $S$  | $(a, b, c)$       |
| :-: | :-: | :-: | :--: | :---------------: |
| 2   | 3   | 5   | 10   | $(0.2, 0.3, 0.5)$ |
| 20  | 30  | 50  | 100  | $(0.2, 0.3, 0.5)$ |
| 200 | 300 | 500 | 1000 | $(0.2, 0.3, 0.5)$ |

세 점의 위치는 같다. $S$ 를 점의 면적이나 색상으로 표현하면 크기 정보를 더할 수 있으며, 면적으로 나타낸 예는 아래 Fig 3 이다.

<img src="simplex-representation-and-ternary-diagram-ko_fig/fig3.svg" width="606" style="max-width: 100%;" alt="Fig 3">

Fig 3. Samples of Table 2 in a ternary scatter and a ternary bubble plot

$S$ 를 알면 $(A, B, C) = S\,(a, b, c)$ 로 원래 값을 복원할 수 있다.

## 5. Visualization Methods

점의 위치와 추가 정보에 따른 시각화 방법은 아래 Table 3 이다.

Table 3. Visualization methods for three factors

| Method          | Position       | Additional Information  |
| :-------------: | :------------: | :---------------------: |
| Ternary Scatter | 구성비         | 없음                    |
| Ternary Bubble  | 구성비         | 점 면적: $S$            |
| Ternary Color   | 구성비         | 색상: $S$ 또는 response |
| Ternary Contour | 구성비         | Response surface        |
| 3D Scatter      | 원래 factor 값 | 독립적인 세 변수        |

목적에 따른 시각화 방법은 아래 Table 4 이다. Thumbnail 을 누르면 원본 이미지가 열린다.

Table 4. Visualization methods by purpose

| Thumbnail | Method | Purpose |
| :-------: | :----: | :-----: |
| <a href="simplex-representation-and-ternary-diagram-ko_fig/original/ternary-scatter-plot-no-legend.jpg"><img src="simplex-representation-and-ternary-diagram-ko_fig/thumbnail/ternary-scatter-plot-no-legend.jpg" width="200" alt="Ternary Scatter Plot"></a> | **Ternary Scatter Plot** | 세 factor 의 상대적 비율을 표현한다. |
| <a href="simplex-representation-and-ternary-diagram-ko_fig/original/ternary-bubble-plot.jpg"><img src="simplex-representation-and-ternary-diagram-ko_fig/thumbnail/ternary-bubble-plot.jpg" width="200" alt="Ternary Bubble Plot"></a> | **Ternary Bubble Plot** | 상대적 비율은 위치로, 절대적 크기는 점의 크기로 표현한다. |
| <a href="simplex-representation-and-ternary-diagram-ko_fig/original/ternary-contour-plot-no-legend.jpg"><img src="simplex-representation-and-ternary-diagram-ko_fig/thumbnail/ternary-contour-plot-no-legend.jpg" width="200" alt="Ternary Contour Plot"></a> | **Ternary Contour Plot** | 세 factor 의 조합에 따른 성능, loss, R² 등의 결과를 색상과 등고선으로 표현한다. |

## 6. Applications

- **Mixture Design**: 최적 혼합비를 분석한다. 성분의 비율을 factor 로 하고, 비율의 합이 100 % 라는 제약을 두는 실험 계획이다 [[4](#ref-4)].
- **Process Optimization**: 구성비와 공정 성능의 관계를 분석한다.
- **AI/ML**: 음이 아닌 feature 또는 loss component 의 상대적 기여도를 나타낸다.
- **Multi-objective Optimization**: 비교 가능한 목적 함수 사이의 상대적 균형을 나타낸다.
- **Sensitivity Analysis**: 구성비 변화에 따른 response 를 분석한다.

Response 가 전체 크기 $S$ 에도 의존하면 $S$ 를 고정하거나 별도로 고려해야 한다.

## 7. Classification

Ternary diagram 은 단순한 시각화 기법이 아니라, simplex 와 barycentric coordinates 에 기반한 좌표 표현 방법이다. 학문적 분류는 아래 Table 5 이다.

Table 5. Fields related to the ternary diagram

| Category                           | 관련 개념                        | 관련성 |
| :--------------------------------: | :------------------------------: | :----: |
| Geometry                           | Simplex, Barycentric Coordinates | 핵심   |
| Compositional Data Analysis (CoDA) | 구성비 데이터 분석               | 핵심   |
| Data Visualization                 | 다변수 데이터 시각화             | 핵심   |
| Statistics                         | Mixture Design, DOE              | 응용   |
| Optimization                       | Constrained Optimization         | 응용   |
| AI/ML                              | Feature 및 Loss 구성비 분석      | 응용   |

Math 안에서의 위치는 아래와 같다.

```text
Math
└── Geometry
    ├── Coordinate Systems
    │   ├── Cartesian Coordinates
    │   ├── Polar Coordinates
    │   ├── Barycentric Coordinates
    │   └── Ternary Diagram
    └── Simplex
```

## 8. Key Takeaway

Ternary diagram 은 2-simplex 의 특수한 시각적 표현이다. 세 factor 의 합이 알려진 상수이면 정보 손실 없이 표현할 수 있으며, 그렇지 않으면 전체 크기 $S$ 를 별도로 보존해야 한다. Factor 가 4 개 이상이면 같은 정의가 $(n - 1)$-simplex 로 확장된다.

## References

<a id="ref-1"></a>
[1] Wikipedia. [Simplex](https://en.wikipedia.org/wiki/Simplex).<br>
<a id="ref-2"></a>
[2] Weisstein, E. W. [Barycentric Coordinates](https://mathworld.wolfram.com/BarycentricCoordinates.html). MathWorld, A Wolfram Resource.<br>
<a id="ref-3"></a>
[3] Wikipedia. [Ternary plot](https://en.wikipedia.org/wiki/Ternary_plot).<br>
<a id="ref-4"></a>
[4] NIST/SEMATECH. [What is a mixture design?](https://www.itl.nist.gov/div898/handbook/pri/section5/pri54.htm) e-Handbook of Statistical Methods, 5.5.4.

---

## Appendix A. Terminology

### A.1 Glossary

- **barycentric coordinates**: 점을 꼭짓점들의 가중 평균으로 나타낼 때의 가중치. 가중치의 합은 1 로 둔다.
- **composition (구성비)**: 각 성분을 전체 합으로 나눈 값의 묶음.
- **response**: factor 에 따라 달라지는 측정 결과.
- **자유도**: 제약을 만족하면서 독립적으로 정할 수 있는 값의 개수.

### A.2 Symbol Pronunciation

- $\Delta^{n-1}$: 영어로 "delta n minus one", 한국어로 "델타 엔 마이너스 일" 이라 읽는다.
- $\mathbb{R}_{\ge 0}^{n}$: 영어로 "non-negative R n", 한국어로 "음이 아닌 실수 엔 차원 공간" 이라 읽는다.
- $\sum$: 영어로 "sum", 한국어로 "시그마" 라 읽는다.

## Appendix B. Quiz

1. Factor 가 5 개인 구성비는 몇 차원 simplex 의 점인가? ([꼭지 1](#1-simplex))
2. $(A, B, C) = (6, 3, 3)$ 을 정규화하고, 평면 좌표 $(x, y)$ 를 구하라. ([꼭지 2](#2-normalization-to-a-composition), [꼭지 3.1](#31-barycentric-coordinates))
3. 점이 변 $BC$ 위에 있으면 $a$ 는 얼마인가? ([꼭지 3.2](#32-reading-a-point))
4. $(1, 1, 2)$ 와 $(10, 10, 20)$ 은 ternary scatter 에서 구별되는가? ([꼭지 4](#4-information-loss))

<details>
<summary>Show answers</summary>

1. 4 차원이다. $n = 5$ 이므로 4-simplex 이다.
2. $S = 12$ 이므로 $(a, b, c) = (0.5, 0.25, 0.25)$ 이다. $x = 0.25 + 0.25 = 0.5$, $y = 0.433$ 이다.
3. 0 이다. 변 $BC$ 는 꼭짓점 $A$ 의 대변이다.
4. 구별되지 않는다. 둘 다 $(0.25, 0.25, 0.5)$ 이며, $S$ 는 4 와 40 으로 다르다.

</details>
