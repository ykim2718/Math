# NU Prediction Model Improvement
Version 118 | Created: 2026-12-19 | Updated: 2026-12-23 18:31 UTC<br>
1334 lines | Reading: ~90 min | Understanding: ~4.5 h (senior science and engineering undergraduate)<br>
Slides: [NU Prediction Model Improvement](https://ykim2718.github.io/Math/Statistical%20Process%20Control/NU-Prediction-Model-Improvement/nu-prediction-model-improvement-slides-ko.html) (Korean)

- [1. Purpose](#1-purpose)
- [2. Summary](#2-summary)
- [3. Notation](#3-notation)
- [4. Assumptions](#4-assumptions)
- [5. Taxonomy and its Hierarchy](#5-taxonomy-and-its-hierarchy)
    - [5.1 Comparison](#51-comparison)
- [6. Principle](#6-principle)
    - [6.1 Thickness Decomposition](#61-thickness-decomposition)
    - [6.2 Wafer-Level NU Prediction Error](#62-wafer-level-nu-prediction-error)
    - [6.3 NU APE Quantile and Model Improvement](#63-nu-ape-quantile-and-model-improvement)
    - [6.4 Improvement Factor Decomposition](#64-improvement-factor-decomposition)
    - [6.5 NU Upper Bound](#65-nu-upper-bound)
    - [6.6 Guaranteed Minimum Improvement](#66-guaranteed-minimum-improvement)
- [7. Worked Example](#7-worked-example)
- [8. Application](#8-application)
- [References](#references)
- [Appendix A. Terminology](#appendix-a-terminology)
    - [A.1 Glossary](#a1-glossary)
    - [A.2 Abbreviations](#a2-abbreviations)
    - [A.3 Symbol Pronunciation](#a3-symbol-pronunciation)
- [Appendix B. Derivation](#appendix-b-derivation)
    - [B.1 NU Prediction Error in the Relative Errors](#b1-nu-prediction-error-in-the-relative-errors)
    - [B.2 Combined Effect and Model Improvement](#b2-combined-effect-and-model-improvement)
    - [B.3 Error Bound](#b3-error-bound)
    - [B.4 Sharp Upper Bound](#b4-sharp-upper-bound)
- [Appendix C. Shapley Contributions of the Improvement Factors](#appendix-c-shapley-contributions-of-the-improvement-factors)
- [Appendix D. Representative NU of Multiple Wafers](#appendix-d-representative-nu-of-multiple-wafers)
    - [D.1 Definition](#d1-definition)
    - [D.2 Relationship with the NU Arithmetic Mean](#d2-relationship-with-the-nu-arithmetic-mean)
    - [D.3 Application to Model Evaluation](#d3-application-to-model-evaluation)
- [Appendix E. Within-Wafer Improvement: NU APE Quantile and Guaranteed Minimum Improvement](#appendix-e-within-wafer-improvement-nu-ape-quantile-and-guaranteed-minimum-improvement)
    - [E.1 Notation and Assumptions](#e1-notation-and-assumptions)
    - [E.2 Standard Deviation Prediction Error Reduction](#e2-standard-deviation-prediction-error-reduction)
    - [E.3 Wafer-Level NU APE and Its Quantile](#e3-wafer-level-nu-ape-and-its-quantile)
    - [E.4 Common Error Ratio](#e4-common-error-ratio)
    - [E.5 Wafer-Dependent Error Ratio](#e5-wafer-dependent-error-ratio)
    - [E.6 Numerical Check of the Guaranteed Minimum Improvement](#e6-numerical-check-of-the-guaranteed-minimum-improvement)
- [Appendix F. Theoretical Limitations](#appendix-f-theoretical-limitations)
    - [F.1 Improvement Factor Decomposition](#f1-improvement-factor-decomposition)

## 1. Purpose

**Problem Statement**:

- A systematic quantitative method is needed for comparing and improving models that predict wafer site-level deposition thickness from the NU perspective.

**Goal**:

1. Judge the NU prediction improvement of the Proposed Model over the Baseline Model by a single $q$ quantile of the NU APEs that pairs each wafer with itself.
2. Split that improvement into the effect of the Between-Wafer factor, the effect of the Within-Wafer factor and their interaction, and compare the improvement effect of each factor.
3. From the upper bound on the mean thickness RPE and the upper bound on the standard deviation or variance RPE, obtain the NU Upper Bound, which limits the $q$ quantile of the NU APEs, and the Guaranteed Minimum Improvement, the smallest improvement that the Proposed Model guarantees.
    - With the NU Upper Bound, set the allowed RPE range that guarantees a target maximum for the $q$ quantile of the NU APEs.
    - When the Guaranteed Minimum Improvement is positive, judge that the improvement is guaranteed for a Proposed Model that satisfies the specified RPE bounds.

**Non-Goal**:

- NU improvement and process control (APC) of the actual deposition process.
- Development of general model performance metrics unrelated to NU prediction.
- Selection and implementation of a specific AI/ML model or algorithm.
- Analysis of site-level deposition thickness prediction errors not directly related to NU prediction.

## 2. Summary

1. The NU prediction improvement of a model is judged by the change and the reduction rate of the $q$ quantile of the NU APEs computed wafer by wafer ([6.3](#63-nu-ape-quantile-and-model-improvement)).
    - The two metrics that summarize the wafers without pairing them can let over-prediction on one wafer cancel under-prediction on another, so they are not used to judge an improvement ([5.1](#51-comparison)).
2. The NU APE is a joint function of the RPEs of the mean thickness and of the standard deviation, and because the interaction effect is defined as the residual term, the improvement splits exactly into a Between-Wafer effect, a Within-Wafer effect and an interaction effect ([6.4](#64-improvement-factor-decomposition), [Appendix B.1](#b1-nu-prediction-error-in-the-relative-errors)).
    - On a wafer where the two RPEs are equal, the NU APE is 0 and the two errors cancel each other ([6.4](#64-improvement-factor-decomposition), [Eq. (22)](#eq-22)).
    - When only the Within-Wafer factor is improved, reducing the standard deviation RPE further does not always reduce the $q$ quantile of the NU APEs ([Appendix E.4](#e4-common-error-ratio), [E.5](#e5-wafer-dependent-error-ratio)).
3. If the sizes of the mean thickness and standard deviation RPEs are within $B_\mu$ and $B_\sigma$ on every wafer, the $q$ quantile of the NU APEs does not exceed the NU Upper Bound, $(B_\sigma + B_\mu) / (1 - B_\mu)$ times the $q$ quantile of the true NU ([6.5](#65-nu-upper-bound), [Eq. (23)](#eq-23)).
    - The allowed range of $B_\sigma$ that guarantees a target maximum is set by that target maximum, $B_\mu$ and the $q$ quantile of the true NU ([6.5](#65-nu-upper-bound), [Eq. (27)](#eq-27)).
    - When the bound $B_{\sigma^2}$ on the variance RPE is given instead, it sets $B_\sigma$ ([6.5](#65-nu-upper-bound), [Eq. (26)](#eq-26)). The bound taken directly from $B_{\sigma^2}$, without $B_\sigma$, is smaller or equal, and the largest $B_{\sigma^2}$ that guarantees a target maximum is also available directly ([6.6](#66-guaranteed-minimum-improvement), [Eq. (35)](#eq-35), [Eq. (37)](#eq-37)).
    - The improvement of a Proposed Model that satisfies the specified RPE bounds is guaranteed when the Guaranteed Minimum Improvement, the $q$ quantile of the NU APEs of the Baseline Model minus the NU Upper Bound of the Proposed Model, is positive ([6.6](#66-guaranteed-minimum-improvement), [Eq. (31)](#eq-31)).

## 3. Notation

Table 1. Symbols

| Symbol                       | Meaning                                                                                | Unit   | Symbol                       | Meaning                                                                                 | Unit |
| :--------------------------: | :------------------------------------------------------------------------------------: | :----: | :--------------------------: | :-------------------------------------------------------------------------------------: | :--: |
| $M$                          | number of sample wafers, $M \ge 1$                                                     | -      | $NU_{i,\mathrm{pred}}^{(m)}$ | predicted NU, $NU_{i,\mathrm{pred}}^{(m)} \ge 0$                                        | %    |
| $N$                          | number of measurement sites per wafer, $N \ge 2$                                       | -      | $E_i^{(m)}$                  | NU APE, $E_i^{(m)} \ge 0$                                                               | %p   |
| $i$                          | wafer index, $1 \le i \le M$                                                           | -      | $q$                          | probability of the quantile, $0 \le q \le 1$                                            | -    |
| $j$                          | measurement site index, $1 \le j \le N$                                                | -      | $Q_q$                        | $q$th quantile operator                                                                 | -    |
| $m \in \lbrace b, p \rbrace$ | Baseline or Proposed Model                                                             | -      | $D^{(m)}$                    | $q$ quantile of the NU APEs, $D^{(m)} \ge 0$                                            | %p   |
| $y_{ij}$                     | measured deposition thickness                                                          | length | $\Delta D$                   | change of the $q$ quantile of the NU APEs, $\Delta D \ge -D^{(b)}$                      | %p   |
| $\hat{y}_{ij}^{(m)}$         | predicted deposition thickness                                                         | length | $R$                          | reduction rate of the $q$ quantile of the NU APEs, $R \le 1$                            | -    |
| $\mu_i$                      | measured mean thickness, $\mu_i \gt 0$                                                 | length | $e_{\mu,i}^{(m)}$            | mean thickness RPE, $e_{\mu,i}^{(m)} \gt -1$                                            | -    |
| $\hat{\mu}_i^{(m)}$          | predicted mean thickness, $\hat{\mu}_i^{(m)} \gt 0$                                    | length | $e_{\sigma,i}^{(m)}$         | standard deviation RPE, $e_{\sigma,i}^{(m)} \ge -1$                                     | -    |
| $s_{ij}$                     | measured spatial variation component                                                   | length | $I_\mu$                      | Between-Wafer improvement effect, $I_\mu \le D^{(b)}$                                   | %p   |
| $\hat{s}_{ij}^{(m)}$         | predicted spatial variation component                                                  | length | $I_\sigma$                   | Within-Wafer improvement effect, $I_\sigma \le D^{(b)}$                                 | %p   |
| $\sigma_i$                   | measured thickness standard deviation, $\sigma_i \gt 0$                                | length | $I_{\mathrm{combined}}$      | combined improvement effect, $I_{\mathrm{combined}} \le D^{(b)}$                        | %p   |
| $\hat{\sigma}_i^{(m)}$       | predicted thickness standard deviation, $\hat{\sigma}_i^{(m)} \ge 0$                   | length | $I_{\mathrm{interaction}}$   | interaction effect                                                                      | %p   |
| $NU_{i,\mathrm{true}}$       | true NU, $NU_{i,\mathrm{true}} \gt 0$                                                  | %      | $B_\sigma$                   | upper bound on the size of the standard deviation RPE over all wafers, $B_\sigma \ge 0$ | -    |
| $e_{\sigma^2,i}^{(m)}$       | variance RPE, $e_{\sigma^2,i}^{(m)} \ge -1$                                            | -      | $B_{\sigma^2}$               | upper bound on the size of the variance RPE over all wafers, $B_{\sigma^2} \ge 0$       | -    |
| $B_\mu$                      | upper bound on the size of the mean thickness RPE over all wafers, $0 \le B_\mu \lt 1$ | -      | $T$                          | target maximum of the $q$ quantile of the NU APEs, $T \ge 0$                            | %p   |
| $A_q$                        | $q$ quantile of the true NU, $A_q \gt 0$                                               | %      | $B_{\sigma^2,\mathrm{max}}$  | largest $B_{\sigma^2}$ that keeps a given bound or target maximum, Eq. (28) or Eq. (37) | -    |
| $A$                          | NU Upper Bound of the Proposed Model, $A \ge 0$                                        | %p     | $I_{\mathrm{min}}$           | Guaranteed Minimum Improvement, $I_{\mathrm{min}} \le D^{(b)}$                          | %p   |
| $t$                          | target maximum divided by the $q$ quantile of the true NU, $T / A_q$, $t \ge 0$        | -      |                              |                                                                                         |      |

$Q_q$ is the quantile operator that maps $M$ values to one value, and every other symbol is a scalar. NU and its errors are computed as ratios in the equations and written in % and %p, multiplied by 100, in the tables and numbers. A symbol with a hat or with the superscript $(m)$ is computed from the predictions of model $m$. How to read the special symbols is in [Appendix A.3](#a3-symbol-pronunciation).

- **$Q_q$**: $q$th quantile ($0 \le q \le 1$). With the $M$ values sorted as $x_{(1)} \le \cdots \le x_{(M)}$ and $h = (M - 1)\, q + 1$, the linearly interpolated value $Q_q = x_{(\lfloor h \rfloor)} + (h - \lfloor h \rfloor) \left( x_{(\lfloor h \rfloor + 1)} - x_{(\lfloor h \rfloor)} \right)$ (Hyndman–Fan type 7 [[1](#ref-1)]). If $h = M$, $Q_q = x_{(M)}$. $q = 0$ gives the minimum and $q = 1$ the maximum.
- **$A_q$**: $q$ quantile of the true NU, $`A_q := Q_q \left( {\lbrace NU_{i,\mathrm{true}} \rbrace}_{i=1}^{M} \right)`$.
- **%p**: percentage point. The plain difference of two percentage (%) values.
- **P95**: $Q_q$ with $q = 0.95$.

## 4. Assumptions

- The Baseline Model and the Proposed Model are compared at the same measurement sites of the same sample wafers.
- The measured and predicted mean thicknesses are positive, so $`1 + e_{\mu,i}^{(m)} = \hat{\mu}_i^{(m)} / \mu_i \gt 0`$.
- The measured thickness standard deviation is positive. The standard deviation RPE is defined by dividing by it.
- The $q$ quantile of the NU APEs, $D^{(m)}$, is computed with $Q_q$. The equations are the same for every $q$, and the calculation examples of this document use $q = 0.95$ (P95).
- The reduction rate of the $q$ quantile of the NU APEs is defined when $D^{(b)} \gt 0$.
- The improvement effects of the factor combinations are this document's own proposal, computed from virtual combinations that mix the RPEs of the two models, and they do not guarantee the effect of actually improving a model one factor at a time.

## 5. Taxonomy and its Hierarchy

The NU prediction error divides along two axes, the error component and the way the wafers are summarized, and this document uses the $q$ quantile of the NU APEs, which keeps both components and summarizes paired wafers. The mean thickness and the standard deviation set NU, so there are two error components, Between-Wafer and Within-Wafer. There are also two ways to summarize, by whether the two NUs of the same wafer are paired first. Fig 1 below shows the two axes.

<img src="nu-prediction-model-improvement_fig/fig1.svg" width="606" style="max-width: 100%;" alt="Fig 1">

<a id="fig-1"></a>
Fig 1. Two axes of the NU prediction error

- The first axis separates the thickness component an error comes from; the second separates the order in which the $M$ wafers are reduced to one number.

The hierarchy from the NU prediction error to the improvement judgment is in Fig 2 below.

<img src="nu-prediction-model-improvement_fig/fig2.svg" width="606" style="max-width: 100%;" alt="Fig 2">

<a id="fig-2"></a>
Fig 2. Hierarchy from the wafer-level error to the factor decomposition and the upper bounds

- The first three steps are summary steps: each step down reduces the number of values and loses the information in the bottom line of its card.
- The factor decomposition cannot be obtained from $D^{(m)}$ and $R$; it comes from $D_{uv}$ of the virtual combinations (Table 4) built from the wafer-level RPEs. Its effects are mathematical effects of virtual combinations, not causal effects ([Section 4](#4-assumptions)).
- The NU Upper Bound ([6.5](#65-nu-upper-bound)) is the upper bound on $D^{(m)}$, and the Guaranteed Minimum Improvement ([6.6](#66-guaranteed-minimum-improvement)) is the upper bound on $\Delta D$ with its sign reversed. Neither is a summary step. Both come from the bounds $B_\mu$ and $B_\sigma$ on the RPE sizes and the $q$ quantile of the true NU, and the Guaranteed Minimum Improvement also needs $D^{(b)}$.

### 5.1 Comparison

The three representative metrics compare as in Table 2 below.

Table 2. Representative metrics over multiple wafers

| Metric                                     | Wafer pairing | Over/under cancellation | Error                                                                                             | Required data                              |
| :----------------------------------------: | :-----------: | :---------------------: | :-----------------------------------------------------------------------------------------------: | :----------------------------------------: |
| $D^{(m)}$                                  | yes           | none                    | $`Q_q\lbrace \lvert NU_{i,\mathrm{pred}} - NU_{i,\mathrm{true}} \rvert\rbrace`$                   | true and predicted NU of each wafer        |
| $`Q_q\lbrace NU_i\rbrace`$                 | no            | can occur               | $`\lvert Q_q\lbrace NU_{i,\mathrm{pred}}\rbrace - Q_q\lbrace NU_{i,\mathrm{true}}\rbrace \rvert`$ | true and predicted NU of each wafer        |
| $NU_{\mathrm{rep}} = \bar\sigma / \bar\mu$ | no            | can occur               | $\lvert NU_{\mathrm{rep,pred}} - NU_{\mathrm{rep,true}} \rvert$                                   | mean thickness and std. dev. of each wafer |

- Only $D^{(m)}$ compares the true and predicted NU of the same wafer before summarizing, so over-prediction on one wafer does not cancel under-prediction on another.
- The two quantiles of $Q_q\lbrace NU_i\rbrace$ can come from different wafers, so its error can be 0 even when the NU of every wafer is predicted wrongly.
- $NU_{\mathrm{rep}}$ is the NU average weighted by mean thickness; it cannot be computed from the wafer NU values alone and also needs the mean thicknesses. Its definition is in [Appendix D](#appendix-d-representative-nu-of-multiple-wafers).
- This document therefore judges a model improvement by $D^{(m)}$.

## 6. Principle

### 6.1 Thickness Decomposition

Measured and predicted deposition thickness are split into the wafer mean and the spatial variation component.

<a id="eq-1"></a>

```math
y_{ij} = \mu_i + s_{ij} \hspace{19em} (1)
```

<a id="eq-2"></a>

```math
\hat{y}_{ij}^{(m)} = \hat{\mu}_i^{(m)} + \hat{s}_{ij}^{(m)} \hspace{19em} (2)
```

The Between-Wafer component is the wafer mean thickness.

<a id="eq-3"></a>

```math
\mu_i := \frac{1}{N} \sum_{j=1}^{N} y_{ij} \hspace{19em} (3)
```

<a id="eq-4"></a>

```math
\hat{\mu}_i^{(m)} := \frac{1}{N} \sum_{j=1}^{N} \hat{y}_{ij}^{(m)} \hspace{19em} (4)
```

The Within-Wafer component is the spatial variation component and the standard deviation that measures its spread.

<a id="eq-5"></a>

```math
s_{ij} := y_{ij} - \mu_i \hspace{19em} (5)
```

<a id="eq-6"></a>

```math
\hat{s}_{ij}^{(m)} := \hat{y}_{ij}^{(m)} - \hat{\mu}_i^{(m)} \hspace{19em} (6)
```

<a id="eq-7"></a>

```math
\sigma_i := \sqrt{\frac{1}{N} \sum_{j=1}^{N} s_{ij}^2} \hspace{19em} (7)
```

<a id="eq-8"></a>

```math
\hat{\sigma}_i^{(m)} := \sqrt{\frac{1}{N} \sum_{j=1}^{N} \left( \hat{s}_{ij}^{(m)} \right)^2} \hspace{19em} (8)
```

The standard deviation is the population standard deviation divided by $N$. Dividing by $N - 1$ instead scales both the true and the predicted standard deviation by $\sqrt{N / (N - 1)}$, so $e_{\sigma,i}^{(m)}$ and $R$ stay the same, while NU, $E_i^{(m)}$, $D^{(m)}$ and $\Delta D$ grow by the same factor.

### 6.2 Wafer-Level NU Prediction Error

> **Definition: NU**<br>
> The true NU and the NU predicted by model $m$ are the thickness standard deviation of wafer $i$ divided by its mean thickness.
> <a id="eq-9"></a>
>
> ```math
> NU_{i,\mathrm{true}} := \frac{\sigma_i}{\mu_i} \hspace{19em} (9)
> ```
> <a id="eq-10"></a>
>
> ```math
> NU_{i,\mathrm{pred}}^{(m)} := \frac{\hat{\sigma}_i^{(m)}}{\hat{\mu}_i^{(m)}} \hspace{19em} (10)
> ```

> **Definition: NU APE**<br>
> The NU APE of model $m$ on wafer $i$ is the absolute difference between the predicted NU and the true NU.
> <a id="eq-11"></a>
>
> ```math
> E_i^{(m)} := \left| NU_{i,\mathrm{pred}}^{(m)} - NU_{i,\mathrm{true}} \right| \hspace{19em} (11)
> ```

When NU is written in percent (%), $E_i^{(m)}$ is in %p.

### 6.3 NU APE Quantile and Model Improvement

#### What

The NU APEs of the $M$ wafers are summarized into one number, and the reduction of that number from the Baseline Model to the Proposed Model is checked. The two NU values of the same wafer are compared first, so no cancellation between wafers occurs ([5.1](#51-comparison)).

#### How

> **Definition: NU APE quantile**<br>
> For model $m$, $D^{(m)}$ is the $q$th quantile of the NU APEs $E_i^{(m)}$ of the $M$ wafers.
> <a id="eq-12"></a>
>
> ```math
> D^{(m)} := Q_q \left( {\lbrace E_i^{(m)} \rbrace}_{i=1}^{M} \right) \hspace{19em} (12)
> ```

The change and the reduction rate are below.

<a id="eq-13"></a>

```math
\Delta D := D^{(p)} - D^{(b)} \hspace{19em} (13)
```

<a id="eq-14"></a>

```math
R := 1 - \frac{D^{(p)}}{D^{(b)}} \hspace{19em} (14)
```

Compute Eq. (11) → (12) → (13), (14) in order. $Q_q$ is computed by `numpy.quantile(errors, q)`.

#### Interpretation

Table 3. Model performance

| Model performance | $\Delta D$ | $R$ |
| :---------------: | :----------------------: | :---------------: |
| improved          | $\lt 0$                  | $\gt 0$           |
| unchanged         | $= 0$                    | $= 0$             |
| degraded          | $\gt 0$                  | $\lt 0$           |

- $R$ depends on $q$. It is independent of $q$ when the Proposed Model's error on every wafer is the Baseline Model's error times one common number ([Appendix E.4](#e4-common-error-ratio)).
- When $D^{(b)} = 0$, $R$ cannot be computed and only $\Delta D$ is used.

### 6.4 Improvement Factor Decomposition

#### What

The improvement of the $q$ quantile of the NU APEs is split into the effects of the Between-Wafer factor and the Within-Wafer factor. The two factors are the RPEs of the wafer mean thickness and of the thickness standard deviation.

<a id="eq-15"></a>

```math
e_{\mu,i}^{(m)} := \frac{\hat{\mu}_i^{(m)} - \mu_i}{\mu_i} \hspace{19em} (15)
```

<a id="eq-16"></a>

```math
e_{\sigma,i}^{(m)} := \frac{\hat{\sigma}_i^{(m)} - \sigma_i}{\sigma_i} \hspace{19em} (16)
```

In the two RPEs, the NU APE is written as below.

<a id="eq-17"></a>

```math
E_i^{(m)} = NU_{i,\mathrm{true}} \left| \frac{e_{\sigma,i}^{(m)} - e_{\mu,i}^{(m)}}{1 + e_{\mu,i}^{(m)}} \right| \hspace{19em} (17)\ \text{📌}
```

The fraction on the right-hand side is the NU RPE, so multiplying its absolute value by the true NU gives the left-hand side of Eq. (17), the NU APE $E_i^{(m)} = \lvert NU_{i,\mathrm{pred}}^{(m)} - NU_{i,\mathrm{true}} \rvert$. The derivation is in [Appendix B.1](#b1-nu-prediction-error-in-the-relative-errors). 📌

#### How

The right-hand side of Eq. (17) is defined as a function $F_i$ of any two RPEs, where $a$ is the value put in for the mean thickness RPE and $c$ the value put in for the standard deviation RPE.

<a id="eq-18"></a>

```math
F_i(a, c) := NU_{i,\mathrm{true}} \left| \frac{c - a}{1 + a} \right| \hspace{19em} (18)
```

Mixing the RPEs of the two models gives the NU APEs of four combinations.

Table 4. Improvement factor combinations

| Case | Between-Wafer factor | Within-Wafer factor | NU APE                                                |
| :--: | :------------------: | :-----------------: | :---------------------------------------------------: |
| 00   | Baseline             | Baseline            | $E_{00,i} = F_i(e_{\mu,i}^{(b)}, e_{\sigma,i}^{(b)})$ |
| 10   | Proposed             | Baseline            | $E_{10,i} = F_i(e_{\mu,i}^{(p)}, e_{\sigma,i}^{(b)})$ |
| 01   | Baseline             | Proposed            | $E_{01,i} = F_i(e_{\mu,i}^{(b)}, e_{\sigma,i}^{(p)})$ |
| 11   | Proposed             | Proposed            | $E_{11,i} = F_i(e_{\mu,i}^{(p)}, e_{\sigma,i}^{(p)})$ |

The $q$ quantile of the NU APEs of each combination is below, where $u$ and $v$ are the two digits of the Case in Table 4, each 0 or 1.

<a id="eq-19"></a>

```math
D_{uv} := Q_q \left( {\lbrace E_{uv,i} \rbrace}_{i=1}^{M} \right) \hspace{19em} (19)
```

The differences of the four values define the improvement effects.

Table 5. Individual and combined improvement effects

| Improvement factor | Improvement effect                                                    |
| :----------------: | :-------------------------------------------------------------------: |
| Between-Wafer      | $I_\mu = D_{00} - D_{10}$                                             |
| Within-Wafer       | $I_\sigma = D_{00} - D_{01}$                                          |
| Combined           | $I_{\mathrm{combined}} = D_{00} - D_{11}$                             |
| Interaction        | $I_{\mathrm{interaction}} = I_{\mathrm{combined}} - I_\mu - I_\sigma$ |

Because $I_{\mathrm{interaction}}$ is defined as in Table 5, the combined improvement effect splits exactly into the sum of the three effects.

<a id="eq-20"></a>

```math
I_{\mathrm{combined}} = I_\mu + I_\sigma + I_{\mathrm{interaction}} \hspace{19em} (20)
```

Eq. (20) is an identity that holds by definition, not a separate mathematical finding or a verified result. Written out in $D_{uv}$, the four definitions of Table 5 give the interaction effect below.

```math
I_{\mathrm{interaction}} = D_{10} + D_{01} - D_{00} - D_{11}
```

This is the discrete mixed difference that represents the non-additive effect of the two factors.

Case 00 and Case 11 reproduce the NU APEs of the Baseline Model and the Proposed Model, so the combined improvement effect is the change of the $q$ quantile of the NU APEs with its sign reversed. The proof is in [Appendix B.2](#b2-combined-effect-and-model-improvement).

<a id="eq-21"></a>

```math
I_{\mathrm{combined}} = -\Delta D \hspace{19em} (21)\ \text{📌}
```

The split of the $q$ quantile of the NU APEs of each model and of $R$ into the contributions of the two factors is in [Appendix C](#appendix-c-shapley-contributions-of-the-improvement-factors).

#### Interpretation

Table 6. Interaction effect

| Condition                        | Meaning                                         |
| :------------------------------: | :---------------------------------------------: |
| $I_{\mathrm{interaction}} \gt 0$ | combined effect larger than the sum of the two  |
| $I_{\mathrm{interaction}} = 0$   | combined effect equal to the sum of the two     |
| $I_{\mathrm{interaction}} \lt 0$ | combined effect smaller than the sum of the two |

- $I_\mu$ and $I_\sigma$ are the improvement effects of each factor computed from the virtual combinations; they do not reflect the remaining improvable amount or its difficulty, so by themselves they are not an improvement priority.
- The numerator of Eq. (17) is the difference of the two RPEs, so on a wafer where the two are equal the NU APE is 0.

<a id="eq-22"></a>

```math
e_{\sigma,i}^{(m)} = e_{\mu,i}^{(m)} \quad \Rightarrow \quad E_i^{(m)} = 0 \hspace{19em} (22)
```

- The cancellation of Eq. (22) also occurs when both the mean thickness and the standard deviation are predicted wrongly, so a small $D^{(m)}$ does not mean that the two components are predicted accurately.
- The theoretical limitations of the factor decomposition are in [Appendix F.1](#f1-improvement-factor-decomposition).

### 6.5 NU Upper Bound

#### What

**With upper bounds $B_\mu$ and $B_\sigma$ on the size of the mean thickness and standard deviation RPEs of model $m$, the right-hand side of Eq. (23) is the upper bound on $D^{(m)}$, the $q$ quantile of the NU APEs.** This document calls this bound the NU Upper Bound.

<a id="eq-23"></a>

```math
D^{(m)} \le \frac{B_\sigma + B_\mu}{1 - B_\mu}\, A_q \hspace{19em} (23)\ \text{🌳}
```

- Eq. (23) holds when $`\lvert e_{\mu,i}^{(m)} \rvert \le B_\mu`$ and $`\lvert e_{\sigma,i}^{(m)} \rvert \le B_\sigma`$ on every wafer. The two bounds lie in $0 \le B_\mu \lt 1$ and $B_\sigma \ge 0$.
- It needs only $A_q$, the $q$ quantile of the true NU ([Section 3](#3-notation)). With $B_\mu$ and $B_\sigma$ specified in advance, the upper bound on $D^{(m)}$ is therefore available before a model is built. It holds only if the model, once built, satisfies the two specified bounds.
- Every wafer means the $M$ evaluated wafers from which $A_q$ and $D^{(m)}$ are computed, not wafers produced in the future. For new wafers, Eq. (23) can be used only after checking that they satisfy the two bounds and recomputing $A_q$ from their true NU.

#### How

The derivation of Eq. (23) is in [Appendix B.3](#b3-error-bound). When the bound $`B_{\sigma^2}`$ is placed on the variance RPE instead of the standard deviation RPE, $B_\sigma$ comes from $`B_{\sigma^2}`$. The variance RPE is defined from the standard deviation RPE.

<a id="eq-24"></a>

```math
e_{\sigma^2,i}^{(m)} := \left( 1 + e_{\sigma,i}^{(m)} \right)^2 - 1 \hspace{19em} (24)
```

Eq. (24) gives $`e_{\sigma,i}^{(m)} = \sqrt{1 + e_{\sigma^2,i}^{(m)}} - 1`$, and with $`\lvert e_{\sigma^2,i}^{(m)} \rvert \le B_{\sigma^2}`$ the range of $`e_{\sigma,i}^{(m)}`$ is Eq. (25). Its lower end is the limit of under-prediction and its upper end that of over-prediction.

<a id="eq-25"></a>

```math
\sqrt{\max(1 - B_{\sigma^2},\, 0)} - 1 \le e_{\sigma,i}^{(m)} \le \sqrt{1 + B_{\sigma^2}} - 1 \hspace{19em} (25)
```

$B_\sigma$ is the larger of the sizes of the two ends.

<a id="eq-26"></a>

```math
B_\sigma =
\begin{cases}
1 - \sqrt{1 - B_{\sigma^2}} & 0 \le B_{\sigma^2} \le 1 \\
1 & 1 \lt B_{\sigma^2} \le 3 \\
\sqrt{1 + B_{\sigma^2}} - 1 & B_{\sigma^2} \gt 3
\end{cases}
\hspace{19em} (26)\ \text{📌}
```

Eqs. (25) and (26) are derived in [Appendix B.3](#b3-error-bound).

When a target maximum $T$ is fixed first, the NU Upper Bound, the right-hand side of Eq. (23), is kept at or below $T$ and solved for $B_\sigma$. Eq. (27) is the allowed range of $B_\sigma$ that guarantees $D^{(m)} \le T$, and its right-hand side is the largest allowed value.

<a id="eq-27"></a>

```math
0 \le B_\sigma \le \frac{T\, (1 - B_\mu)}{A_q} - B_\mu \hspace{19em} (27)\ \text{📌}
```

With the bound on the standard deviation RPE fixed at $B_\sigma$, the largest allowed bound on the variance RPE, $`B_{\sigma^2,\mathrm{max}}`$, comes from solving Eq. (26) for $`B_{\sigma^2}`$: its first case for $B_\sigma \lt 1$ and its third case for $B_\sigma \ge 1$.

<a id="eq-28"></a>

```math
B_{\sigma^2,\mathrm{max}} =
\begin{cases}
2 B_\sigma - B_\sigma^2 & 0 \le B_\sigma \lt 1 \\
(1 + B_\sigma)^2 - 1 & B_\sigma \ge 1
\end{cases}
\hspace{19em} (28)
```

#### Interpretation

- Reducing $B_\mu$ or $B_\sigma$ lowers the NU Upper Bound. When both are 0, the NU Upper Bound is 0.
- For $B_\sigma \ge 1$, the NU Upper Bound is at least $A_q$.
- A $B_\sigma$ that satisfies Eq. (27) exists only when $B_\mu \le T / (A_q + T)$. Above this $B_\mu$, $D^{(m)} \le T$ cannot be guaranteed even with a perfect standard deviation prediction ($B_\sigma = 0$).
- $B_\sigma$ limits the predicted standard deviation to between $\max(0, 1 - B_\sigma)$ and $(1 + B_\sigma)$ times the measured one. At $B_\sigma = 0.5$ the range is 0.5 to 1.5 times.
- $0 \le B_\sigma \le 1$ is equivalent to $`0 \le B_{\sigma^2} \le 3`$, not to $`0 \le B_{\sigma^2} \le 1`$.

Plotting Eq. (26) gives Fig 3 below.

<a id="fig-3"></a>

<img src="nu-prediction-model-improvement_fig/b-sigma-vs-b-variance.svg" width="600" style="max-width: 100%;" alt="Fig 3">

Fig 3. $B_\sigma$ of Eq. (26) over $B_{\sigma^2}$

- In the orange range $`1 \le B_{\sigma^2} \le 3`$, $B_\sigma$ stays at 1, so Eq. (28) takes the right end of the range, 3, at $B_\sigma = 1$.
- The figure is drawn by [src/b_sigma_figure.py](src/b_sigma_figure.py). Run it as `python3 src/b_sigma_figure.py --output-folder nu-prediction-model-improvement_fig`; it needs numpy and matplotlib.

### 6.6 Guaranteed Minimum Improvement

#### What

**With $A$ as the NU Upper Bound of the Proposed Model, the combined improvement effect $`I_{\mathrm{combined}}`$ is at least $`I_{\mathrm{min}} = D^{(b)} - A`$.** This document calls $`I_{\mathrm{min}}`$ the Guaranteed Minimum Improvement.

<a id="eq-29"></a>

```math
D^{(p)} \le A \hspace{19em} (29)
```

<a id="eq-30"></a>

```math
I_{\mathrm{min}} := D^{(b)} - A \hspace{19em} (30)
```

Eqs. (13) and (21) give $`I_{\mathrm{combined}} = D^{(b)} - D^{(p)}`$, so Eq. (29) leads to Eq. (31). Dividing it by $D^{(b)}$ gives Eq. (32), the lower bound on the reduction rate $R$.

<a id="eq-31"></a>

```math
I_{\mathrm{combined}} \ge \underbrace{D^{(b)} - A}_{I_{\mathrm{min}}} \hspace{19em} (31)\ \text{🌳}
```

<a id="eq-32"></a>

```math
R \ge \frac{I_{\mathrm{min}}}{D^{(b)}}, \quad D^{(b)} \gt 0 \hspace{19em} (32)
```

- $A$ is the right-hand side of Eq. (23), or that of Eq. (35) below, which comes directly from the bound $`B_{\sigma^2}`$ on the variance RPE. Eqs. (31) and (32) stay the same with either one. When $`B_{\sigma^2}`$ is specified and Eq. (23) is used, $B_\sigma$ comes from Eq. (26).
- Eq. (31) holds when the Proposed Model satisfies, on every wafer, the two RPE bounds from which $A$ is computed. Nothing is guaranteed for a Proposed Model that does not satisfy them.
- It needs only $A_q$ of the $M$ evaluated wafers and $D^{(b)}$ of the Baseline Model. With the two RPE bounds specified in advance, $`I_{\mathrm{min}}`$ is therefore available before the Proposed Model is built.
- As in [6.5](#65-nu-upper-bound), every wafer means the $M$ evaluated wafers. The improvement on wafers produced in the future is not guaranteed.

#### How

With the right-hand side of Eq. (23) as $A$, Eq. (13) gives Eq. (33), the upper bound on $\Delta D$. The right-hand side of Eq. (33) is $`-I_{\mathrm{min}}`$. The derivation is in [Appendix B.3](#b3-error-bound).

<a id="eq-33"></a>

```math
\Delta D \le \frac{B_\sigma + B_\mu}{1 - B_\mu}\, A_q - D^{(b)} \hspace{19em} (33)
```

Eq. (34) turns a target maximum $T$ into a target for $\Delta D$. If $T \lt D^{(b)}$, a Proposed Model that meets the target is improved.

<a id="eq-34"></a>

```math
D^{(p)} \le T \iff \Delta D \le T - D^{(b)} \hspace{19em} (34)
```

The bound of Eq. (23) with $B_\sigma$ from Eq. (26) is valid, but it may not be the smallest one when only the bound $`B_{\sigma^2}`$ on the variance RPE is given, because Eq. (26) applies the larger of the over- and under-prediction sizes to both directions. The NU Upper Bound taken directly from $`B_{\sigma^2}`$, without $B_\sigma$, is below.

<a id="eq-35"></a>

```math
D^{(m)} \le A_q\, \max \left\lbrace \frac{\sqrt{1 + B_{\sigma^2}}}{1 - B_\mu} - 1,\ 1 - \frac{\sqrt{\max(1 - B_{\sigma^2},\, 0)}}{1 + B_\mu} \right\rbrace \hspace{19em} (35)
```

Eq. (35) holds when $`\lvert e_{\mu,i}^{(m)} \rvert \le B_\mu`$ and $`\lvert e_{\sigma^2,i}^{(m)} \rvert \le B_{\sigma^2}`$ on every wafer. The two bounds lie in $0 \le B_\mu \lt 1$ and $`B_{\sigma^2} \ge 0`$. The first value in the max is the size of the NU RPE at the largest over-prediction of NU, and the second is that at the largest under-prediction. The derivation is in [Appendix B.3](#b3-error-bound).

Conversely, keeping the right-hand side of Eq. (35) at or below a target maximum $T$ and solving for $`B_{\sigma^2}`$ gives the largest $`B_{\sigma^2}`$ that guarantees $D^{(m)} \le T$ directly, without $B_\sigma$. Let $t$ be $T$ divided by $A_q$.

<a id="eq-36"></a>

```math
t := \frac{T}{A_q} \hspace{19em} (36)
```

<a id="eq-37"></a>

```math
B_{\sigma^2,\mathrm{max}} =
\begin{cases}
\min \left\lbrace (1 - B_\mu)^2 (1 + t)^2 - 1,\ 1 - (1 + B_\mu)^2 (1 - t)^2 \right\rbrace & 0 \le t \lt 1 \\
(1 - B_\mu)^2 (1 + t)^2 - 1 & t \ge 1
\end{cases}
\hspace{19em} (37)\ \text{📌}
```

- The first value comes from the over-prediction constraint and the second from the under-prediction constraint. For $t \ge 1$ the second constraint always holds, because the under-prediction size does not exceed 1. The derivation is in [Appendix B.3](#b3-error-bound).
- An allowed $`B_{\sigma^2}`$ exists only when $B_\mu \le T / (A_q + T)$, the same condition as for Eq. (27).
- The bound of Eq. (35) is smaller than or equal to the one from Eqs. (23) and (26), so $`B_{\sigma^2,\mathrm{max}}`$ of Eq. (37) is larger than or equal to the value from Eq. (27) followed by Eq. (28).

#### Interpretation

Table 7. Guaranteed Minimum Improvement

| Condition                | Meaning                                    |
| :----------------------: | :----------------------------------------: |
| $I_{\mathrm{min}} \gt 0$ | improvement guaranteed                     |
| $I_{\mathrm{min}} = 0$   | no worsening guaranteed                    |
| $I_{\mathrm{min}} \lt 0$ | no guarantee on whether the model improves |

- A negative right-hand side of Eq. (33) ($`I_{\mathrm{min}} \gt 0`$) is a sufficient condition for improvement. The actual $\Delta D$ can be negative even when the right-hand side of Eq. (33) is positive. The numerical check on a simulated test dataset is in [Appendix E.6](#e6-numerical-check-of-the-guaranteed-minimum-improvement).
- At the same $B_\mu$, reducing $`B_{\sigma^2}`$ does not increase the right-hand side of Eq. (33). $B_\sigma$ of Eq. (26) stays at 1 for $`1 \le B_{\sigma^2} \le 3`$, so the right-hand side of Eq. (33) is also constant there. When $B_\mu$ and $`B_{\sigma^2}`$ are both 0, the right-hand side of Eq. (33) equals $-D^{(b)}$.
- The largest $`B_{\sigma^2}`$ that keeps the right-hand side of Eq. (33) at or below 0 is $`B_{\sigma^2,\mathrm{max}}`$, converted by Eq. (28) from the largest $B_\sigma$ that Eq. (27) allows for $T = D^{(b)}$. With the right-hand side of Eq. (35) as $A$, it is the value of Eq. (37) for $T = D^{(b)}$. At the same $B_\mu$, a smaller $`B_{\sigma^2}`$ guarantees improvement. If the largest $B_\sigma$ of Eq. (27) is 1, or $t$ of Eq. (37) is 1, however, $`B_{\sigma^2} \lt 1`$ is needed.
- Eq. (35) is the smallest bound (Sharp Upper Bound) when $B_\mu$, $`B_{\sigma^2}`$ and $A_q$ are all that is given. The general definition and examples are in [Appendix B.4](#b4-sharp-upper-bound).
- For $`B_{\sigma^2} \ge 1`$, $A$ is at least $A_q$ with either Eq. (23) or Eq. (35). When $A_q$ is not below $D^{(b)}$, $`I_{\mathrm{min}}`$ therefore cannot be positive, and improvement cannot be guaranteed.

## 7. Worked Example

The purpose of this example is to carry out the three Goals of [Section 1](#1-purpose) from start to finish on a small data set. It judges the improvement of the Proposed Model by the NU APE $q$ quantile, splits that improvement into the effects of the factors, and then checks with the NU Upper Bound and the Guaranteed Minimum Improvement whether the target and the improvement are guaranteed.

Five wafers ($M = 5$) and $q = 0.95$ follow the calculation of Section 6. The RPEs are values chosen to show the calculation, and the P95 of five wafers illustrates the procedure; it is not a statistically stable model evaluation.

Table 8. Example wafers

| $i$ | $NU_{i,\mathrm{true}}$ (%) | $e_{\mu,i}^{(b)}$ | $e_{\sigma,i}^{(b)}$ | $e_{\mu,i}^{(p)}$ | $e_{\sigma,i}^{(p)}$ |
| :-: | :------------------------: | :---------------: | :------------------: | :---------------: | :------------------: |
| 1   | 3.0                        | 0.02              | 0.20                 | 0.01              | 0.05                 |
| 2   | 2.5                        | -0.01             | -0.15                | 0.00              | -0.04                |
| 3   | 4.0                        | 0.03              | 0.10                 | 0.02              | 0.06                 |
| 4   | 3.5                        | 0.00              | 0.25                 | 0.01              | 0.08                 |
| 5   | 2.0                        | -0.02             | -0.10                | -0.01             | 0.02                 |

Eq. (18) gives the NU APEs of the four combinations in Table 9 below. The last row is $D_{uv}$ of Eq. (19).

Table 9. NU APEs of the four cases (%p)

| $i$      | $E_{00,i}$ | $E_{10,i}$ | $E_{01,i}$ | $E_{11,i}$ |
| :------: | :--------: | :--------: | :--------: | :--------: |
| 1        | 0.5294     | 0.5644     | 0.0882     | 0.1188     |
| 2        | 0.3535     | 0.3750     | 0.0758     | 0.1000     |
| 3        | 0.2718     | 0.3137     | 0.1165     | 0.1569     |
| 4        | 0.8750     | 0.8317     | 0.2800     | 0.2426     |
| 5        | 0.1633     | 0.1818     | 0.0816     | 0.0606     |
| $D_{uv}$ | 0.8059     | 0.7782     | 0.2473     | 0.2254     |

- For $Q_{0.95}$, the equation of [Section 3](#3-notation) gives $h = (5 - 1) \times 0.95 + 1 = 4.8$, so the quantile interpolates 0.8 of the way from the fourth to the fifth sorted value: $D_{00} = 0.5294 + 0.8 \times (0.8750 - 0.5294) = 0.8059$ %p.
- $E_{00,1}$ is $3.0 \times \lvert 0.20 - 0.02 \rvert / 1.02 = 0.5294$ %p.

The last row of Table 9 gives the quantities of Sections 6.3 and 6.4 in Table 10 below.

Table 10. Model improvement of the example (%p except $R$)

| Quantity                 | Value   | Quantity                   | Value   |
| :----------------------: | :-----: | :------------------------: | :-----: |
| $D^{(b)}$  | 0.8059  | $I_\mu$                    | 0.0277  |
| $D^{(p)}$  | 0.2254  | $I_\sigma$                 | 0.5586  |
| $\Delta D$ | -0.5805 | $I_{\mathrm{combined}}$    | 0.5805  |
| $R$ (%)    | 72.0    | $I_{\mathrm{interaction}}$ | -0.0058 |

- $\Delta D \lt 0$, so by Table 3 the Proposed Model is improved.
- $I_\sigma$ is about 20 times $I_\mu$, so most of the improvement on these data is the effect of the Within-Wafer factor.
- Wafer 4's error drops from 0.8750 to 0.8317 %p in Case 10, where only the Between-Wafer factor changes, while those of wafers 1, 2, 3 and 5 rise. Wafer 1 has $e_{\sigma,1} - e_{\mu,1} = 0.18$ in the Baseline, and in Case 10, where $e_{\mu,1}$ drops from 0.02 to 0.01, that difference grows to 0.19.

The accuracy specification that guarantees a target $T = 0.5$ %p is set from the true NU of Table 8. $Q_{0.95}$ of the true NU is 3.9 %, interpolated at 0.8 between the fourth sorted value 3.5 % and the fifth 4.0 %. With $B_\mu = 0.02$, the largest $B_\sigma$ by Eq. (27) is $0.5 \times 0.98 / 3.9 - 0.02 = 0.1056$, and Eq. (28) gives $`B_{\sigma^2,\mathrm{max}} = 0.200122\ldots`$, which rounds to 0.2001. The calculations below use the unrounded value. $B_\sigma$ and $`B_{\sigma^2}`$ are set to these largest values. $B_\mu = 0.02$ is within $T / (A_q + T) = 0.5 / 4.4 = 0.1136$, so a $B_\sigma$ that satisfies Eq. (27) exists.

Table 11. Error bound check of the example models ($B_\mu = 0.02$, $B_\sigma = 0.1056$)

| Model    | Max $\lvert e_{\mu,i} \rvert$ | Max $\lvert e_{\sigma,i} \rvert$ | Within both bounds | $D^{(m)}$ (%p) |
| :------: | :---------------------------: | :------------------------------: | :----------------: | :------------: |
| Baseline | 0.03                          | 0.25                             | No                 | 0.8059         |
| Proposed | 0.02                          | 0.08                             | Yes                | 0.2254         |

- The Proposed Model is within both bounds. Eq. (23) guarantees $D^{(p)} \le 0.5$ %p, and the actual $D^{(p)}$ is 0.2254 %p. The largest magnitude of its variance RPE, 0.1664, is also within $B_{\sigma^2} = 0.2001$, so Eq. (33) gives $\Delta D \le 0.5 - 0.8059 = -0.3059$ %p, and the actual $\Delta D$ is -0.5805 %p.
- Putting the unrounded $`B_{\sigma^2} = 0.200122\ldots`$ directly into Eq. (35) gives $D^{(p)} \le 0.4804$ %p and $\Delta D \le 0.4804 - 0.8059 = -0.3255$ %p, smaller bounds than 0.5 %p of Eq. (23) and -0.3059 %p of Eq. (33).
- Eq. (37) starts directly from $T = 0.5$ %p. With $t = 0.5 / 3.9 = 0.1282$, the over-prediction value is $0.98^2 \times 1.1282^2 - 1 = 0.2224$ and the under-prediction value is $1 - 1.02^2 \times 0.8718^2 = 0.2093$. The smaller one, $`B_{\sigma^2,\mathrm{max}} = 0.2093`$, is larger than 0.2001 of Eq. (28).
- The Baseline Model exceeds both bounds: its largest mean thickness RPE size, 0.03, is above $B_\mu = 0.02$, and its largest standard deviation RPE size, 0.25, is above $B_\sigma = 0.1056$. $D^{(b)}$ is 0.8059 %p, above the target.

Table 12 below takes each of the two NU Upper Bounds above as $A$, with $`I_{\mathrm{min}}`$ from Eq. (30) and the lower bound of $R$ from Eq. (32).

Table 12. Guaranteed Minimum Improvement of the example ($D^{(b)} = 0.8059$ %p)

| NU Upper Bound | $A$ (%p) | $I_{\mathrm{min}}$ (%p) | Lower bound of $R$ (%) |
| :------------: | :------: | :---------------------: | :--------------------: |
| Eq. (23)       | 0.5000   | 0.3059                  | 38.0                   |
| Eq. (35)       | 0.4804   | 0.3255                  | 40.4                   |

- Both values of $`I_{\mathrm{min}}`$ are positive, so by Table 7 the improvement of the Proposed Model is guaranteed.
- The actual $`I_{\mathrm{combined}}`$ is 0.5805 %p and the actual $R$ is 72.0 % (Table 10), both above the two lower bounds.
- $A$ of Eq. (35) is smaller, which makes its $`I_{\mathrm{min}}`$ larger by 0.0196 %p.

## 8. Application

- Judging a model improvement needs the predictions of both models and the measurements at the same measurement sites of the same sample wafers ([Section 4](#4-assumptions)). Setting an accuracy specification in advance does not need the predictions of the Proposed Model.
- When only the Within-Wafer factor is improved, there is a reduction rate of the standard deviation RPE that minimizes $D^{(p)}$, and it may depend on $q$. The calculation is in [Appendix E](#appendix-e-within-wafer-improvement-nu-ape-quantile-and-guaranteed-minimum-improvement).
- The effects of the factor combinations are effects of virtual combinations ([Section 4](#4-assumptions)), so before fixing the direction of an actual improvement, retrain a model with that factor changed and check its $D^{(p)}$.
- The data needed for an accuracy specification depend on the goal. A specification that guarantees a target maximum for the $q$ quantile of the NU APEs needs only the true NU: Eq. (27) gives $B_\sigma$, and Eq. (28) or Eq. (37) gives $`B_{\sigma^2}`$ ([6.5](#65-nu-upper-bound), [6.6](#66-guaranteed-minimum-improvement)). One that also guarantees improvement needs $D^{(b)}$ of the Baseline Model as well.
- An application of this method to the development of a deposition thickness model for semiconductor wafers is [NU Prediction Model Improvement: Case Study](nu-prediction-model-improvement-case-study-ko.md) (Korean).

## References

<a id="ref-1"></a>
[1] Hyndman, R. J., & Fan, Y. (1996). [Sample Quantiles in Statistical Packages](https://doi.org/10.1080/00031305.1996.10473566). *The American Statistician*, 50(4), 361–365.<br>
<a id="ref-2"></a>
[2] yRocket. [Shapley Decomposition](https://github.com/ykim2718/Math/blob/main/Shapley-Decomposition/shapley-decomposition-ko.md). GitHub.<br>
<a id="ref-3"></a>
[3] Wikipedia. [Upper and lower bounds](https://en.wikipedia.org/wiki/Upper_and_lower_bounds).

---

## Appendix A. Terminology

### A.1 Glossary

- **APC**: Process control that adjusts the conditions of the next process from measurements.
- **APE**: the absolute difference between the predicted value and the measured value.
- **Baseline Model**: the prediction model fixed as the reference of the comparison.
- **Between-Wafer**: variation between wafers. The component in which the mean thickness $\mu_i$ of each wafer changes with $i$.
- **Guaranteed Minimum Improvement**: $`I_{\mathrm{min}} = D^{(b)} - A`$ of Eq. (30). It is the lower bound on the combined improvement effect $`I_{\mathrm{combined}}`$ guaranteed by a Proposed Model that satisfies the specified RPE bounds, and the name is given by this document.
- **NU**: The thickness standard deviation of a wafer divided by its mean thickness, multiplied by 100 when written in percent.
- **NU Upper Bound**: the right-hand side of Eq. (23). It is the upper bound of the $q$ quantile $D^{(m)}$ of the NU APEs, and the name is given by this document. Taken directly from the bound on the variance RPE, it is the right-hand side of Eq. (35).
- **Proposed Model**: the prediction model compared with the Baseline Model.
- **RPE**: the difference of the predicted value minus the measured value, divided by the measured value.
- **Shapley decomposition**: a method that splits a change made by several factors together into factor contributions, each the average of its marginal contributions over all orders of adding the factors [[2](#ref-2)]. Its use in this document is in [Appendix C](#appendix-c-shapley-contributions-of-the-improvement-factors).
- **Sharp Upper Bound**: an upper bound that holds in every case allowed by the given conditions and is reached with equality in one of them, so it cannot be lowered.
- **Within-Wafer**: variation within a wafer. The spatial variation component $s_{ij}$ that changes with the measurement site $j$.

### A.2 Abbreviations

- **APC**: advanced process control
- **APE**: absolute prediction error
- **NU**: Non-Uniformity
- **RPE**: relative prediction error

### A.3 Symbol Pronunciation

- $\hat{y}$: read "y hat" in English and "와이 햇" in Korean.
- $B_\mu$: read "B mu" in English and "비 뮤" in Korean.
- $B_\sigma$: read "B sigma" in English and "비 시그마" in Korean.
- $B_{\sigma^2}$: read "B sigma squared" in English and "비 시그마 제곱" in Korean.
- $\sum$: read "sum" in English and "시그마" in Korean.
- $\phi$: read "phi" in English and "파이" in Korean.
- $\lvert x \rvert$: read "absolute value of x" in English and "x 의 절대값" in Korean.
- $\in$: read "element of" in English and "속한다" in Korean.
- $\Rightarrow$: read "implies" in English and "이면" in Korean.
- $\iff$: read "if and only if" in English and "동치" in Korean.
- $:=$: read "is defined as" in English and "로 정의한다" in Korean.

## Appendix B. Derivation

### B.1 NU Prediction Error in the Relative Errors

Solving Eqs. (15) and (16) for the predictions gives the following.

<a id="eq-b1"></a>

```math
\hat{\mu}_i^{(m)} = \mu_i \left( 1 + e_{\mu,i}^{(m)} \right) \hspace{19em} (B1)
```

<a id="eq-b2"></a>

```math
\hat{\sigma}_i^{(m)} = \sigma_i \left( 1 + e_{\sigma,i}^{(m)} \right) \hspace{19em} (B2)
```

Substituting the two into Eq. (10) and using Eq. (9), the predicted NU is the true NU times the ratio of the two factors.

<a id="eq-b3"></a>

```math
NU_{i,\mathrm{pred}}^{(m)} = NU_{i,\mathrm{true}}\, \frac{1 + e_{\sigma,i}^{(m)}}{1 + e_{\mu,i}^{(m)}} \hspace{19em} (B3)
```

Dividing Eq. (B3) by the true NU and subtracting 1 writes the NU RPE, whose denominator is the true NU, in the two RPEs.

```math
\frac{NU_{i,\mathrm{pred}}^{(m)} - NU_{i,\mathrm{true}}}{NU_{i,\mathrm{true}}} = \frac{1 + e_{\sigma,i}^{(m)}}{1 + e_{\mu,i}^{(m)}} - 1 = \frac{e_{\sigma,i}^{(m)} - e_{\mu,i}^{(m)}}{1 + e_{\mu,i}^{(m)}}
```

Multiplying this by $NU_{i,\mathrm{true}} \gt 0$ and taking the absolute value gives Eq. (17).

### B.2 Combined Effect and Model Improvement

By Table 4 and Eq. (17), $E_{00,i} = E_i^{(b)}$ and $E_{11,i} = E_i^{(p)}$, so Eqs. (12), (13) and (19) give the following.

```math
I_{\mathrm{combined}} = D_{00} - D_{11} = D^{(b)} - D^{(p)} = -\Delta D
```

### B.3 Error Bound

If $`\max_i \lvert e_{\mu,i}^{(m)} \rvert \le B_\mu \lt 1`$ and $`\max_i \lvert e_{\sigma,i}^{(m)} \rvert \le B_\sigma`$, the triangle inequality and $`e_{\mu,i}^{(m)} \ge -B_\mu`$ limit the numerator and the denominator of Eq. (17) as follows.

<a id="eq-b4"></a>

```math
\left| e_{\sigma,i}^{(m)} - e_{\mu,i}^{(m)} \right| \le \left| e_{\sigma,i}^{(m)} \right| + \left| e_{\mu,i}^{(m)} \right| \le B_\sigma + B_\mu \hspace{19em} (B4)
```

<a id="eq-b5"></a>

```math
1 + e_{\mu,i}^{(m)} \ge 1 - B_\mu \gt 0 \hspace{19em} (B5)
```

Putting both into Eq. (17) gives the following.

<a id="eq-b6"></a>

```math
E_i^{(m)} \le NU_{i,\mathrm{true}}\, \frac{B_\sigma + B_\mu}{1 - B_\mu} \hspace{19em} (B6)
```

If no wafer value increases, $Q_q$ does not increase. Applying $Q_q$ to both sides of Eq. (B6) and taking the common factor of the right-hand side out of $Q_q$ by positive homogeneity ([Appendix E.4](#e4-common-error-ratio)), Eq. (B7) below holds, which is Eq. (23).

<a id="eq-b7"></a>

```math
D^{(m)} \le \frac{B_\sigma + B_\mu}{1 - B_\mu}\, A_q \hspace{19em} (B7)
```

Let model $m$ keep $`\lvert e_{\mu,i}^{(m)} \rvert \le B_\mu`$ and $`\lvert e_{\sigma^2,i}^{(m)} \rvert \le B_{\sigma^2}`$ on every wafer, with $0 \le B_\mu \lt 1$ and $`B_{\sigma^2} \ge 0`$.

<a id="eq-b8"></a>

```math
\sqrt{\max(1 - B_{\sigma^2},\, 0)} - 1 \le e_{\sigma,i}^{(m)} \le \sqrt{1 + B_{\sigma^2}} - 1 \hspace{19em} (B8)
```

- Eq. (B8): the solution of Eq. (24), $`e_{\sigma,i}^{(m)} = \sqrt{1 + e_{\sigma^2,i}^{(m)}} - 1`$, increases with $`e_{\sigma^2,i}^{(m)}`$. The end values of $`-B_{\sigma^2} \le e_{\sigma^2,i}^{(m)} \le B_{\sigma^2}`$ and $`e_{\sigma^2,i}^{(m)} \ge -1`$ are put in, which gives Eq. (25).

<a id="eq-b9"></a>

```math
\left| e_{\sigma,i}^{(m)} \right| \le \max \left\lbrace 1 - \sqrt{\max(1 - B_{\sigma^2},\, 0)},\ \sqrt{1 + B_{\sigma^2}} - 1 \right\rbrace = B_\sigma \hspace{19em} (B9)
```

- Eq. (B9): $B_\sigma$ is the larger magnitude of the two limits in Eq. (B8), and the three cases below give Eq. (26). Keeping the variance RPE within $`B_{\sigma^2}`$ therefore also keeps the standard deviation RPE within $B_\sigma$, so Eq. (B7) applies.
    - $`B_{\sigma^2} \le 1`$: $`1 - \sqrt{1 - B_{\sigma^2}}`$, because $`(\sqrt{1 + B_{\sigma^2}} + \sqrt{1 - B_{\sigma^2}})^2 = 2 + 2 \sqrt{1 - B_{\sigma^2}^2} \le 4`$ gives $`\sqrt{1 + B_{\sigma^2}} - 1 \le 1 - \sqrt{1 - B_{\sigma^2}}`$.
    - $`1 \lt B_{\sigma^2} \le 3`$: the under-prediction size is 1. The over-prediction size reaches 1 when $`\sqrt{1 + B_{\sigma^2}} - 1 = 1`$, that is at $`B_{\sigma^2} = 3`$, so 3 is the boundary value, and up to it $B_\sigma$ is 1.
    - $`B_{\sigma^2} \gt 3`$: $`\sqrt{1 + B_{\sigma^2}} - 1`$, because it is larger than 1.

Putting Eq. (B7) into Eq. (13) gives Eq. (B10) below, which is Eq. (33).

<a id="eq-b10"></a>

```math
\Delta D = D^{(p)} - D^{(b)} \le \frac{B_\sigma + B_\mu}{1 - B_\mu}\, A_q - D^{(b)} \hspace{19em} (B10)
```

Eq. (35) comes straight from Eq. (B3), without Eq. (B7). Eq. (24) gives $`1 + e_{\sigma,i}^{(m)} = \sqrt{1 + e_{\sigma^2,i}^{(m)}}`$, so the ratio of the two NUs in Eq. (B3) is $`\sqrt{1 + e_{\sigma^2,i}^{(m)}} / (1 + e_{\mu,i}^{(m)})`$. It increases with $`e_{\sigma^2,i}^{(m)}`$ and decreases with $`e_{\mu,i}^{(m)}`$, so the end values of the two RPEs give Eq. (B11) below.

<a id="eq-b11"></a>

```math
\frac{\sqrt{\max(1 - B_{\sigma^2},\, 0)}}{1 + B_\mu} \le \frac{NU_{i,\mathrm{pred}}^{(m)}}{NU_{i,\mathrm{true}}} \le \frac{\sqrt{1 + B_{\sigma^2}}}{1 - B_\mu} \hspace{19em} (B11)
```

The size of this ratio minus 1 does not exceed the larger of the sizes at the two ends of Eq. (B11).

<a id="eq-b12"></a>

```math
E_i^{(m)} = NU_{i,\mathrm{true}} \left| \frac{NU_{i,\mathrm{pred}}^{(m)}}{NU_{i,\mathrm{true}}} - 1 \right| \le NU_{i,\mathrm{true}}\, \max \left\lbrace \frac{\sqrt{1 + B_{\sigma^2}}}{1 - B_\mu} - 1,\ 1 - \frac{\sqrt{\max(1 - B_{\sigma^2},\, 0)}}{1 + B_\mu} \right\rbrace \hspace{19em} (B12)
```

As for Eq. (B7), applying $Q_q$ to both sides of Eq. (B12) and taking the common factor out of $Q_q$ gives Eq. (35).

- **Comparison with Eq. (B7)**: both values in the max of Eq. (35) are at most $(B_\sigma + B_\mu) / (1 - B_\mu)$, as shown below, so the right-hand side of Eq. (35) is smaller than or equal to that of Eq. (B7) with $B_\sigma$ from Eq. (26).
    - First value: $`(\sqrt{1 + B_{\sigma^2}} - 1 + B_\mu) / (1 - B_\mu)`$, and $`\sqrt{1 + B_{\sigma^2}} - 1 \le B_\sigma`$ by Eq. (B9).
    - Second value: $`(1 - \sqrt{\max(1 - B_{\sigma^2},\, 0)} + B_\mu) / (1 + B_\mu)`$, and $`1 - \sqrt{\max(1 - B_{\sigma^2},\, 0)} \le B_\sigma`$ by Eq. (B9), with a denominator of at least $1 - B_\mu$.
- **Sharp Upper Bound**: Eqs. (B12) and (35) hold with equality when the two RPEs of every wafer are the end values that give the larger value in the max. These are $`e_{\sigma^2,i}^{(m)} = B_{\sigma^2}`$ and $`e_{\mu,i}^{(m)} = -B_\mu`$ for the first value, and $`e_{\sigma^2,i}^{(m)} = -\min(B_{\sigma^2}, 1)`$ and $`e_{\mu,i}^{(m)} = B_\mu`$ for the second. No smaller bound exists under the same conditions.

Eq. (37) comes from keeping the right-hand side of Eq. (35) at or below $T$ and dividing both sides by $A_q$. Both values in the max must be at most $t$ of Eq. (36), so the two inequalities are solved for $`B_{\sigma^2}`$.

<a id="eq-b13"></a>

```math
\frac{\sqrt{1 + B_{\sigma^2}}}{1 - B_\mu} - 1 \le t \iff B_{\sigma^2} \le (1 - B_\mu)^2 (1 + t)^2 - 1 \hspace{19em} (B13)
```

<a id="eq-b14"></a>

```math
1 - \frac{\sqrt{\max(1 - B_{\sigma^2},\, 0)}}{1 + B_\mu} \le t \iff B_{\sigma^2} \le 1 - (1 + B_\mu)^2 (1 - t)^2, \quad 0 \le t \lt 1 \hspace{19em} (B14)
```

- For $0 \le t \lt 1$ both conditions must hold, so $`B_{\sigma^2,\mathrm{max}}`$ is the smaller of the two right-hand sides. For $t \ge 1$ the left-hand side of Eq. (B14) does not exceed 1 and so is always at most $t$, which leaves only Eq. (B13).
- $`B_{\sigma^2} \ge 0`$ in Eq. (B13) needs $(1 - B_\mu)(1 + t) \ge 1$, that is $B_\mu \le t / (1 + t) = T / (A_q + T)$. Then $B_\mu \le t / (1 - t)$ also holds, so the right-hand side of Eq. (B14) is at least 0 as well.

### B.4 Sharp Upper Bound

> **Definition: Sharp Upper Bound**<br>
> Let $S$ be the set of all $x$ that satisfy the given conditions. A real number $C$ is a Sharp Upper Bound of the function $g$ on $S$ if $g(x)$ is at most $C$ for every $x$ in $S$ and equals $C$ at one or more points $x^{\ast}$ of $S$.
>
> <a id="eq-b15"></a>
>
> ```math
> g(x) \le C \quad \mathrm{for\ all}\ x \in S \hspace{19em} (B15)
> ```
>
> <a id="eq-b16"></a>
>
> ```math
> g(x^{\ast}) = C \quad \mathrm{for\ some}\ x^{\ast} \in S \hspace{19em} (B16)
> ```

This is the general definition for an upper bound of a function [[3](#ref-3)]. Eq. (B15) makes $C$ an upper bound, and Eq. (B16) makes it impossible to lower. Any value below $C$ is also below $`g(x^{\ast}) = C`$, so it breaks Eq. (B15) at $`x^{\ast}`$ and is not an upper bound.

Table B1 below gives examples with ordinary functions.

Table B1. Upper bounds of two functions

| $g(x)$        | $S$             | $C$ | Eq. (B15)           | Eq. (B16)           | Sharp |
| :-----------: | :-------------: | :-: | :-----------------: | :-----------------: | :---: |
| $x^2$         | $0 \le x \le 2$ | 5   | Yes                 | No                  | No    |
| $x^2$         | $0 \le x \le 2$ | 4   | Yes                 | Yes, $x^{\ast} = 2$ | Yes   |
| $x^2$         | $0 \le x \le 2$ | 3   | No, $2^2 = 4 \gt 3$ | -                   | -     |
| $x / (1 + x)$ | $x \ge 0$       | 1   | Yes                 | No                  | No    |

- $x^2$: 5 is an upper bound but can be lowered to 4. The value 4 is reached at $x = 2$, so it cannot be lowered. The value 3 is not an upper bound.
- $x / (1 + x)$: the function approaches 1 as $x$ grows, so no upper bound is below 1, yet no $x$ gives exactly 1. The value 1 is therefore the least upper bound without satisfying Eq. (B16). A Sharp Upper Bound is always the least upper bound, but the converse does not hold.

In this document $x$ is the pair of RPEs of every wafer, $S$ is the set of cases that keep both RPE bounds, and $g$ is $D^{(m)}$. The values of [Section 7](#7-worked-example) ($A_q = 3.9$ %, $q = 0.95$) give Table B2 below.

Table B2. Sharpness of the two NU Upper Bounds in the example

| NU Upper Bound | Given bounds                            | Value (%p) | RPEs that reach it                                         | Sharp |
| :------------: | :-------------------------------------: | :--------: | :--------------------------------------------------------: | :---: |
| Eq. (23)       | $B_\mu = 0.02$, $B_\sigma = 0.1056$     | 0.5000     | $e_{\mu,i}^{(m)} = -0.02$, $e_{\sigma,i}^{(m)} = 0.1056$   | Yes   |
| Eq. (23)       | $B_\mu = 0.02$, $B_{\sigma^2} = 0.2001$ | 0.5000     | None                                                       | No    |
| Eq. (35)       | $B_\mu = 0.02$, $B_{\sigma^2} = 0.2001$ | 0.4804     | $e_{\mu,i}^{(m)} = 0.02$, $e_{\sigma^2,i}^{(m)} = -0.2001$ | Yes   |

- **Given conditions**: the same Eq. (23) is a Sharp Upper Bound when $B_\sigma$ is given, but not when $`B_{\sigma^2}`$ is given. With $`B_{\sigma^2} = 0.2001`$, Eq. (B8) limits $`e_{\sigma,i}^{(m)}`$ to at most 0.0955, so it cannot take the value 0.1056 that equality needs.
- **Equality**: 0.4804 %p of Eq. (35) is $D^{(m)}$ when every wafer has the two RPEs in Table B2. $`e_{\sigma^2,i}^{(m)} = -0.2001`$ means $`e_{\sigma,i}^{(m)} = -0.1056`$, which gives $3.9 \times \lvert -0.1056 - 0.02 \rvert / 1.02 = 0.4804$ %p. The general equality conditions are in [Appendix B.3](#b3-error-bound).
- **Gap to the actual value**: a Sharp Upper Bound is the largest value among the cases that satisfy the conditions, and it does not mean that the actual value of a given model is close to it. The Proposed Model in Table 11 keeps both bounds, yet its $D^{(p)}$ is 0.2254 %p.

## Appendix C. Shapley Contributions of the Improvement Factors

Case 10 and Case 01 of Table 4 are virtual combinations that mix the RPEs of the two models. Here the models are not mixed: the $q$ quantile of the NU APEs of each model is split into the contributions of the mean thickness prediction error and the standard deviation prediction error, and then the two models are compared. The reference is the true values where both RPEs are 0, and $F_i(0, 0) = 0$ in Eq. (18).

The $q$ quantiles of the NU APEs of model $m$ when only the mean thickness prediction or only the standard deviation prediction is wrong are below.

<a id="eq-c1"></a>

```math
D_\mu^{(m)} := Q_q \left( {\lbrace F_i(e_{\mu,i}^{(m)}, 0) \rbrace}_{i=1}^{M} \right) \hspace{19em} (C1)
```

<a id="eq-c2"></a>

```math
D_\sigma^{(m)} := Q_q \left( {\lbrace F_i(0, e_{\sigma,i}^{(m)}) \rbrace}_{i=1}^{M} \right) \hspace{19em} (C2)
```

The Shapley decomposition [[2](#ref-2)] splits the change $D^{(m)}$ from the true values to model $m$ between the two factors. Each contribution is the average of the marginal contributions over the two orders of adding the factors.

<a id="eq-c3"></a>

```math
\phi_\mu^{(m)} := \frac{1}{2}\left[ D_\mu^{(m)} + \left( D^{(m)} - D_\sigma^{(m)} \right) \right] \hspace{19em} (C3)
```

<a id="eq-c4"></a>

```math
\phi_\sigma^{(m)} := \frac{1}{2}\left[ D_\sigma^{(m)} + \left( D^{(m)} - D_\mu^{(m)} \right) \right] \hspace{19em} (C4)
```

- The two contributions add up to $D^{(m)}$, and the interaction effect $D^{(m)} - D_\mu^{(m)} - D_\sigma^{(m)}$ of the two factors is split in half [[2](#ref-2)].

<a id="eq-c5"></a>

```math
\phi_\mu^{(m)} + \phi_\sigma^{(m)} = D^{(m)} \hspace{19em} (C5)
```

Since $R = (D^{(b)} - D^{(p)}) / D^{(b)}$ from Eq. (14) and Eq. (C5), $R$ splits into the contribution of the $\sigma$ improvement and that of the $\mu$ improvement when $D^{(b)} \gt 0$.

<a id="eq-c6"></a>

```math
R = \underbrace{\frac{\phi_\sigma^{(b)} - \phi_\sigma^{(p)}}{D^{(b)}}}_{\sigma\ \text{contribution}} + \underbrace{\frac{\phi_\mu^{(b)} - \phi_\mu^{(p)}}{D^{(b)}}}_{\mu\ \text{contribution}} \hspace{19em} (C6)
```

- Each term is the decrease $\phi^{(b)} - \phi^{(p)}$ of the Shapley contribution of that factor, divided by the $q$ quantile of the NU APEs $D^{(b)}$ of the Baseline Model.
- Splitting $\Delta D$ directly with the combinations of Table 4 passes through Case 10 and Case 01, which mix the two models, so those contributions generally differ from the two terms of Eq. (C6).
- Because of error cancellation, $\phi_\mu^{(m)} \ge 0$ and $\phi_\sigma^{(m)} \ge 0$ are not guaranteed, so each term of Eq. (C6) can be negative or exceed 100 %.

The three quantities below for the standard deviation factor generally differ. A large $\sigma$ contribution in Eq. (C6) alone does not establish that the better standard deviation prediction caused the performance gain.

Table C1. Three quantities for the standard deviation factor

| Quantity                              | Expression                              | Meaning                                                                                            |
| :-----------------------------------: | :-------------------------------------: | :------------------------------------------------------------------------------------------------: |
| Error contribution of each model      | $\phi_\sigma^{(m)}$                     | Shapley contribution of the standard deviation prediction error to $D^{(m)}$                       |
| Error reduction contribution between models | $\phi_\sigma^{(b)} - \phi_\sigma^{(p)}$ | numerator of the $\sigma$ term of Eq. (C6)                                                   |
| Effect of removing the standard deviation error | $D^{(m)} - D_\mu^{(m)}$       | virtual effect of setting only the standard deviation error to 0; not an achievable or maximum improvement |

## Appendix D. Representative NU of Multiple Wafers

$NU_{\mathrm{rep}}$ of [5.1](#51-comparison) is defined here and compared with the arithmetic mean of the wafer-level NU.

### D.1 Definition

The averages of the mean thickness $\mu_i$ and the thickness standard deviation $\sigma_i$ over $M$ wafers are below.

<a id="eq-d1"></a>

```math
\bar{\mu} := \frac{1}{M} \sum_{i=1}^{M} \mu_i \hspace{19em} (D1)
```

<a id="eq-d2"></a>

```math
\bar{\sigma} := \frac{1}{M} \sum_{i=1}^{M} \sigma_i \hspace{19em} (D2)
```

> **Definition: Representative NU**<br>
> The representative NU of $M$ wafers is the average thickness standard deviation divided by the average mean thickness.
> <a id="eq-d3"></a>
>
> ```math
> NU_{\mathrm{rep}} := \frac{\bar{\sigma}}{\bar{\mu}} = \frac{\sum_{i=1}^{M} \sigma_i}{\sum_{i=1}^{M} \mu_i} \hspace{19em} (D3)
> ```

### D.2 Relationship with the NU Arithmetic Mean

The arithmetic mean of the wafer NU values $NU_i = \sigma_i / \mu_i$ is below.

<a id="eq-d4"></a>

```math
NU_{\mathrm{avg}} := \frac{1}{M} \sum_{i=1}^{M} \frac{\sigma_i}{\mu_i} \hspace{19em} (D4)
```

Substituting $\sigma_i = \mu_i\, NU_i$ into Eq. (D3) shows that the representative NU is the NU average weighted by mean thickness.

<a id="eq-d5"></a>

```math
NU_{\mathrm{rep}} = \sum_{i=1}^{M} w_i\, NU_i \hspace{19em} (D5)
```

<a id="eq-d6"></a>

```math
w_i := \frac{\mu_i}{\sum_{k=1}^{M} \mu_k} \hspace{19em} (D6)
```

With the covariance defined with denominator $M$, Eqs. (D4) and (D5) give the following.

<a id="eq-d7"></a>

```math
NU_{\mathrm{rep}} = NU_{\mathrm{avg}} + \frac{\mathrm{Cov}(\mu, NU)}{\bar{\mu}} \hspace{19em} (D7)
```

So $NU_{\mathrm{rep}} = NU_{\mathrm{avg}} \iff \mathrm{Cov}(\mu, NU) = 0$, and equal mean thickness on every wafer is one such case.

### D.3 Application to Model Evaluation

Applying the same equations to the Baseline Model and the Proposed Model gives the following. The true representative NU $NU_{\mathrm{rep,true}}$ is Eq. (D3), and $\overline{\hat{\sigma}}^{(m)}$ and $\overline{\hat{\mu}}^{(m)}$ are Eqs. (D2) and (D1) computed from the predictions.

<a id="eq-d8"></a>

```math
NU_{\mathrm{rep,pred}}^{(m)} := \frac{\overline{\hat{\sigma}}^{(m)}}{\overline{\hat{\mu}}^{(m)}} \hspace{19em} (D8)
```

<a id="eq-d9"></a>

```math
E_{\mathrm{NU,rep}}^{(m)} := \left| NU_{\mathrm{rep,pred}}^{(m)} - NU_{\mathrm{rep,true}} \right| \hspace{19em} (D9)
```

- $E_{\mathrm{NU,rep}}^{(m)}$ needs no wafer-level NU; it uses the mean of the wafer mean thicknesses and the mean of the wafer standard deviations.
- It compares after summing, so it is a different metric from $D^{(m)}$ of Eq. (12) ([5.1](#51-comparison)).

## Appendix E. Within-Wafer Improvement: NU APE Quantile and Guaranteed Minimum Improvement

In a virtual scenario where only the Within-Wafer prediction is improved, this appendix sets the relation between the reduction rate of the standard deviation RPE and the improvement of the $q$ quantile of the NU APEs $D^{(p)} = Q_q(\lbrace E_i^{(p)} \rbrace)$, and checks Eq. (33) numerically on a test dataset of the same scenario.

### E.1 Notation and Assumptions

Table E1. Symbols of Appendix E

| Symbol                | Meaning                                                                              |
| :-------------------: | :----------------------------------------------------------------------------------: |
| $e_{\mu,i}$           | mean thickness RPE of wafer $i$ (common to both models)                              |
| $e_{\sigma,i}^{(b)}$  | Baseline standard deviation RPE of wafer $i$                                         |
| $e_{\sigma,i}^{(p)}$  | Proposed standard deviation RPE of wafer $i$                                         |
| $R_\sigma$            | reduction rate of the standard deviation RPE (common to all wafers)                  |
| $k_i$                 | error ratio $e_{\mu,i} / e_{\sigma,i}^{(b)}$ of wafer $i$                            |
| $R_\sigma^{\ast}$     | $R_\sigma$ that minimizes $D^{(p)}$ under a common $k$                               |
| $R_{\sigma,i}^{\ast}$ | $R_\sigma$ that minimizes the NU APE of wafer $i$                                    |
| $R_{\sigma,q}^{\ast}$ | $R_\sigma$ that minimizes $D^{(p)}$ under wafer-dependent $k_i$                      |
| $m_\mu$               | mean of the distribution of $e_{\mu,i}$ of the Baseline Model                        |
| $s_\mu$               | standard deviation of the distribution of $e_{\mu,i}$ of the Baseline Model          |
| $m_\sigma$            | mean of the distribution of $e_{\sigma,i}^{(b)}$ of the Baseline Model               |
| $s_\sigma$            | standard deviation of the distribution of $e_{\sigma,i}^{(b)}$ of the Baseline Model |

- An improvement scenario with a fixed mean thickness RPE is assumed.

<a id="eq-e1"></a>

```math
e_{\mu,i}^{(p)} = e_{\mu,i}^{(b)} = e_{\mu,i} \hspace{19em} (E1)
```

- The same $R_\sigma$ applies to every wafer; this is a virtual scenario, not guaranteed to hold for an actual model. If the reduction rate differs by wafer, put the wafer-level rates into Eq. (E4) and compute $Q_q$.
- The standard deviation RPE does not switch to the opposite sign ($0 \le R_\sigma \le 1$).
- $D^{(b)} \gt 0$. E.4 and E.5, which use $k_i$, also need $e_{\sigma,i}^{(b)} \ne 0$.
- A better prediction of the standard deviation does not guarantee a better prediction of the whole Within-Wafer spatial variation component.

### E.2 Standard Deviation Prediction Error Reduction

On a wafer with $e_{\sigma,i}^{(b)} \ne 0$, $R_\sigma$ is the reduction rate below.

<a id="eq-e2"></a>

```math
R_\sigma := 1 - \frac{\left| e_{\sigma,i}^{(p)} \right|}{\left| e_{\sigma,i}^{(b)} \right|} \hspace{19em} (E2)
```

The sign of the standard deviation RPE does not change ([E.1](#e1-notation-and-assumptions)), so solving Eq. (E2) for $e_{\sigma,i}^{(p)}$ gives the equation below. The improvement scenario uses it on wafers with $e_{\sigma,i}^{(b)} = 0$ as well.

<a id="eq-e3"></a>

```math
e_{\sigma,i}^{(p)} = (1 - R_\sigma)\, e_{\sigma,i}^{(b)}, \quad R_\sigma \in [0, 1] \hspace{19em} (E3)
```

At $R_\sigma = 0$, $e_{\sigma,i}^{(p)} = e_{\sigma,i}^{(b)}$, and by Eq. (E1) the mean thickness RPE is also the same, so the Proposed Model and the Baseline Model have the same wafer-level predictions of mean thickness, standard deviation and NU. The site-level thickness profiles $\hat{y}_{ij}^{(m)}$ need not be the same.

### E.3 Wafer-Level NU APE and Its Quantile

Substituting Eqs. (E1) and (E3) into Eq. (17) makes the NU APE of wafer $i$ and its $q$ quantile functions of $R_\sigma$.

<a id="eq-e4"></a>

```math
E_i(R_\sigma) = NU_{i,\mathrm{true}} \left| \frac{(1 - R_\sigma)\, e_{\sigma,i}^{(b)} - e_{\mu,i}}{1 + e_{\mu,i}} \right| \hspace{19em} (E4)
```

<a id="eq-e5"></a>

```math
D(R_\sigma) := Q_q \left( {\lbrace E_i(R_\sigma) \rbrace}_{i=1}^{M} \right) \hspace{19em} (E5)
```

<a id="eq-e6"></a>

```math
D^{(b)} = D(0), \qquad D^{(p)} = D(R_\sigma) \hspace{19em} (E6)
```

<a id="eq-e7"></a>

```math
R = 1 - \frac{D(R_\sigma)}{D(0)} \hspace{19em} (E7)
```

$E_i^{(b)} = E_i(0)$ and $E_i^{(p)} = E_i(R_\sigma)$, and wafers with $e_{\sigma,i}^{(b)} = 0$ are included.

### E.4 Common Error Ratio

If $k_i = k$ ($k \ne 1$) on every wafer, then $e_{\mu,i} = k\, e_{\sigma,i}^{(b)}$. Substituting this into Eq. (E4) and dividing $E_i(R_\sigma)$ by $E_i(0)$ cancels the common factor $NU_{i,\mathrm{true}}\, \lvert e_{\sigma,i}^{(b)} \rvert / (1 + e_{\mu,i})$.

<a id="eq-e8"></a>

```math
E_i^{(p)} = \frac{\left| 1 - R_\sigma - k \right|}{\left| 1 - k \right|}\, E_i^{(b)} \hspace{19em} (E8)
```

Every wafer error is multiplied by the same number, so the positive homogeneity of $Q_q$, $Q_q(cX) = c\, Q_q(X)$ ($c \ge 0$), gives the following.

<a id="eq-e9"></a>

```math
D^{(p)} = \frac{\left| 1 - R_\sigma - k \right|}{\left| 1 - k \right|}\, D^{(b)} \hspace{19em} (E9)
```

<a id="eq-e10"></a>

```math
R = 1 - \frac{\left| 1 - R_\sigma - k \right|}{\left| 1 - k \right|} \hspace{19em} (E10)
```

Eq. (E10) has no $q$, so $R$ is independent of $q$. $D^{(p)}$ of Eq. (E9) is the absolute value of a linear function of $R_\sigma$, so the reduction rate that minimizes it on $[0, 1]$ is below.

<a id="eq-e11"></a>

```math
R_\sigma^{\ast} = \min\left( 1, \max(0, 1 - k) \right) \hspace{19em} (E11)
```

Table E2. $D^{(p)}$ over $R_\sigma \in [0, 1]$ by $k$

| Condition       | $D^{(p)}$                                                  | $R_\sigma^{\ast}$ |
| :-------------: | :--------------------------------------------------------: | :---------------: |
| $k \le 0$       | monotonically decreasing                                   | 1                 |
| $0 \lt k \lt 1$ | decreasing up to $R_\sigma = 1 - k$, then increasing       | $1 - k$           |
| $k \gt 1$       | monotonically increasing                                   | 0                 |
| $k = 1$         | monotonically increasing from $D^{(b)} = 0$, $R$ undefined | 0                 |

$k = 1$ is an exception outside the assumption $D^{(b)} \gt 0$ of E.1. Eqs. (E8) to (E10) do not apply, but Eq. (E4) becomes $`E_i(R_\sigma) = NU_{i,\mathrm{true}}\, R_\sigma \lvert e_{\sigma,i}^{(b)} \rvert / (1 + e_{\mu,i})`$, so $D^{(p)}$ is smallest at $R_\sigma = 0$.

That $D^{(p)}$ grows again for $R_\sigma \gt R_\sigma^{\ast}$ is because Eq. (E1) fixes $e_{\mu,i}$, so the cancellation of Eq. (22) is largest at $R_\sigma^{\ast}$ and weakens beyond it.

In particular, if $e_{\mu,i} = 0$ ($k = 0$) on every wafer, the following holds.

<a id="eq-e12"></a>

```math
\Delta D = -R_\sigma\, D^{(b)} \hspace{19em} (E12)
```

<a id="eq-e13"></a>

```math
R = R_\sigma \hspace{19em} (E13)
```

The reduction rate of the standard deviation RPE then equals the reduction rate of the $q$ quantile of the NU APEs.

### E.5 Wafer-Dependent Error Ratio

If $k_i$ differs by wafer, the wafers may have different minimizers. $R_\sigma$ lies in $[0, 1]$, so the $R_\sigma$ that minimizes the error of wafer $i$ in Eq. (E4) is below.

<a id="eq-e14"></a>

```math
R_{\sigma,i}^{\ast} := \min\left( 1, \max(0, 1 - k_i) \right) \hspace{19em} (E14)
```

The smallest error is 0 only on wafers with $1 - k_i \in [0, 1]$. Then $D^{(p)}$ may not reach 0, $R$ generally differs from $R_\sigma$, and $R$ and the minimizer may depend on $q$ because a change of $q$ changes the wafer that sets $Q_q$. A general single closed form is hard to write, so the minimizer is defined below and approximated by a grid search over $R_\sigma$.

<a id="eq-e15"></a>

```math
R_{\sigma,q}^{\ast} = \underset{0 \le R_\sigma \le 1}{\mathrm{arg\,min}}\; D^{(p)} \hspace{19em} (E15)
```

Reducing the standard deviation RPE further therefore does not always reduce the $q$ quantile of the NU APEs. A numerical example on a test dataset generated from assumed distributions is in Fig E1 below.

<img src="nu-prediction-model-improvement_fig/test-dataset-validation-flow.svg" width="680" style="max-width: 100%;" alt="Fig E1">

Fig E1. Numerical illustration of the Baseline Model and the Proposed Model on a simulated test dataset

- The test dataset is wafers $i = 1, \dots, M$ ($M = 100$), with true NU drawn from the uniform distribution from 2 % to 4 % (seed 1).
- The Baseline Model's RPEs are drawn from $e_{\mu,i} \sim N(m_\mu, s_\mu^2)$ and $e_{\sigma,i}^{(b)} \sim N(m_\sigma, s_\sigma^2)$. $X_i \sim$ distribution means that each wafer draws its own value from the same distribution.
- The normal distributions are assumptions for illustration, with no measured basis. A normal distribution can give values of -1 or less, so an RPE of -1 or less is redrawn until it is greater than -1. This keeps the predicted mean thickness and the predicted standard deviation positive.
- The Proposed Model's RPEs follow Eqs. (E1) and (E3), so Fig E1 and Fig E2 are numerical results of the assumed improvement scenario, not a validation of an actual model.

Plotting $D^{(p)}$ over $R_\sigma$ for the wafers of Fig E1 gives Fig E2 below.

<img src="nu-prediction-model-improvement_fig/within-wafer-improvement.svg" width="700" style="max-width: 100%;" alt="Fig E2">

Fig E2. $q$ quantile of the NU APEs of the Proposed Model over the reduction rate $R_\sigma$

- The dashed line is $D^{(b)}$, and the arrow head touches the minimum of the Proposed Model at the approximation of $R_{\sigma,q}^{\ast}$ of Eq. (E15).
- The values of Fig E1 and Fig E2 are computed by [src/within_wafer_improvement_figure.py](src/within_wafer_improvement_figure.py) in the same folder. Run it as `python3 src/within_wafer_improvement_figure.py --output-folder nu-prediction-model-improvement_fig`; it needs numpy and matplotlib. $R_{\sigma,q}^{\ast}$ is approximated by a search over $R_\sigma$ in steps of 0.1 %.
- The interactive chart that shows $D^{(p)}$ while sliders change $q$, $M$, the error distributions and $R_\sigma$ is [within-wafer-improvement](https://ykim2718.github.io/Math/Statistical%20Process%20Control/NU-Prediction-Model-Improvement/within-wafer-improvement.html). It draws its own random sample, so its values differ from Fig E1 and Fig E2 for the same settings.

### E.6 Numerical Check of the Guaranteed Minimum Improvement

On the test dataset of E.5, the actual $\Delta D$ is below the upper bound of Eq. (33) at every $R_\sigma$. This section only checks the numerical implementation; the general validity of Eq. (33) rests on the derivation in [Appendix B.3](#b3-error-bound).

The two limits $B_\mu$ and $B_{\sigma^2}$ are set to the largest RPE magnitudes of the Proposed Model, the smallest values that satisfy the condition of Eq. (33). Eq. (E1) fixes the RPE of the mean thickness, so $B_\mu$ does not depend on $R_\sigma$, and $B_{\sigma^2}$ comes from substituting Eq. (E3) into Eq. (24).

<a id="eq-e16"></a>

```math
B_\mu = \max_i \left| e_{\mu,i} \right| \hspace{19em} (E16)
```

<a id="eq-e17"></a>

```math
B_{\sigma^2} = \max_i \left| \left( 1 + (1 - R_\sigma)\, e_{\sigma,i}^{(b)} \right)^2 - 1 \right| \hspace{19em} (E17)
```

$B_\mu = 0.1113$ is below 1, and $`B_{\sigma^2}`$ is at most 1, from 0.5720 at $R_\sigma = 0$ to 0 at $R_\sigma = 100$ %, so Eq. (26) gives $`B_\sigma = 1 - \sqrt{1 - B_{\sigma^2}}`$.

For the wafers of Fig E1, $Q_{0.95}$ of the true NU is 3.897 % and $D^{(b)}$ is 0.792 %p. The right-hand side of Eq. (33) and the actual $\Delta D$ computed from them are in Table E3 below.

Table E3. Upper bound on $\Delta D$ and actual $\Delta D$ at $q = 0.95$ ($B_\mu = 0.1113$)

| $R_\sigma$ (%) | $B_{\sigma^2}$ | Upper bound (%p) | Actual $\Delta D$ (%p) |
| :------------: | :------------: | :--------------: | :--------------------: |
| 0              | 0.5720         | 1.213            | 0.000                  |
| 25             | 0.4514         | 0.834            | -0.219                 |
| 50             | 0.3159         | 0.455            | -0.393                 |
| 75             | 0.1654         | 0.076            | -0.530                 |
| 90             | 0.0680         | -0.152           | -0.556                 |
| 100            | 0.0000         | -0.304           | -0.539                 |

- At $R_\sigma = 50$ %, the right-hand side of Eq. (33) is $\left( 1 - \sqrt{1 - 0.31587} + 0.11134 \right) / (1 - 0.11134) \times 3.8975 - 0.7919 = 0.455$ %p, and the actual $\Delta D$ is -0.393 %p.

Plotting the two values over $R_\sigma$ gives Fig E3 below.

<img src="nu-prediction-model-improvement_fig/delta-d-upper-bound.svg" width="700" style="max-width: 100%;" alt="Fig E3">

Fig E3. Upper bound on $\Delta D$ and actual $\Delta D$ over the reduction rate $R_\sigma$

- The bound is negative when $R_\sigma$ is 80.0 % or more, and there the improvement is guaranteed without computing the actual $\Delta D$. The Guaranteed Minimum Improvement is the bound with its sign reversed, so it is 0.304 %p at $R_\sigma = 100$ %.
- Below 80 % the bound is 0 or more, yet the actual $\Delta D$ is negative for $R_\sigma \gt 0$, because a negative right-hand side of Eq. (33) is a sufficient condition for improvement ([6.6](#66-guaranteed-minimum-improvement)).
- On 1000 test datasets (seeds 1 to 1000) with $R_\sigma$ in steps of 1 %, the computed values satisfy Eq. (33) at all 101,000 points. The smallest gap between the bound and the actual $\Delta D$ is 0.056 %p. Across these datasets $B_\mu$ is at most 0.178 and $`B_{\sigma^2}`$ at most 0.816.

The bound is larger than the actual $\Delta D$ because it is the value when the RPEs of every wafer are as large as $B_\mu$ and $B_\sigma$ at once without cancelling. Table E4 below gives the increase from applying the inequalities of Eq. (B4), Eq. (B5) and Eq. (B7) in turn to the actual $D^{(p)}$.

Table E4. Gap between the upper bound on $\Delta D$ and actual $\Delta D$ by replacement step (%p)

| $R_\sigma$ (%) | Sign cancellation, Eq. (B4) | Denominator, Eq. (B5) | Maximum over wafers, Eq. (B7) | Gap   |
| :------------: | :-------------------------: | :-------------------: | :---------------------------: | :---: |
| 0              | 0.277                       | 0.107                 | 0.829                         | 1.213 |
| 25             | 0.264                       | 0.070                 | 0.719                         | 1.053 |
| 50             | 0.200                       | 0.054                 | 0.593                         | 0.847 |
| 75             | 0.128                       | 0.016                 | 0.462                         | 0.605 |
| 90             | 0.063                       | 0.015                 | 0.326                         | 0.404 |
| 100            | 0.000                       | 0.011                 | 0.224                         | 0.235 |

- **Sign cancellation**: the actual error contains $`\lvert e_{\sigma,i}^{(p)} - e_{\mu,i} \rvert`$, which Eq. (B4) replaces with $`\lvert e_{\sigma,i}^{(p)} \rvert + \lvert e_{\mu,i} \rvert`$. On 84 % of the wafers $`e_{\sigma,i}^{(b)}`$ and $`e_{\mu,i}`$ have the same sign, so the two RPEs cancel in the actual error.
- **Denominator**: Eq. (B5) replaces $`1 + e_{\mu,i}`$ with $1 - B_\mu$.
- **Maximum over wafers**: Eq. (B7) sets the RPEs of every wafer to $B_\mu$ and $B_\sigma$ and multiplies by $Q_q$ of the true NU. It is 68 % of the gap at $R_\sigma = 0$.
- As $R_\sigma$ grows, $B_\sigma$ shrinks and so does the gap. Applying the inequalities in another order changes the value of each step but not their sum. Because of rounding, the three values can differ from the Gap by 0.001 %p in total.
- Table E3, Fig E3, Table E4 and the check on the 1000 datasets come from running [src/within_wafer_improvement_figure.py](src/within_wafer_improvement_figure.py) of E.5 with the same command.

## Appendix F. Theoretical Limitations

### F.1 Improvement Factor Decomposition

The theoretical and mathematical limitations of the factor decomposition of [6.4](#64-improvement-factor-decomposition) are below.

Table F1. Theoretical limitations of the improvement factor decomposition

| No. | Limitation | Mathematical content |
| :-: | :-- | :-- |
| 1 | Path dependence | $`I_\mu = D_{00} - D_{10}`$ is one path of a sequential decomposition and generally differs from $`D_{01} - D_{11}`$ of the other path. Their difference is $`I_{\mathrm{interaction}}`$, so they are equal only when the interaction effect is 0. |
| 2 | Causal non-identifiability of the interaction and non-uniqueness of its allocation | $`I_{\mathrm{interaction}} = D_{10} + D_{01} - D_{00} - D_{11}`$, so the values of the four cases determine the interaction effect uniquely. It comes from virtual combinations, however, so the causal interaction of the two factors is not identified. The rule that allocates this effect to the two factors (half each for Shapley) is a choice of axioms and is not unique. |
| 3 | Non-additivity of $`F`$ | $`F_i(a, c) = NU_{i,\mathrm{true}} \lvert c - a \rvert / (1 + a)`$ is not additively separable in $`a`$ and $`c`$ because of the absolute value, and $`a`$ also appears in the denominator. So the interaction can be nonzero even at the wafer level. |
| 4 | Non-smoothness | $`F_i`$ is not differentiable at $`c = a`$, and on a wafer where improving one factor enlarges $`\lvert c - a \rvert`$, the error can increase (Case 10 of wafer 1 in [Section 7](#7-worked-example)). So $`I_\mu \lt 0`$ or $`I_\sigma \lt 0`$ is possible. |
| 5 | Nonlinearity of $`Q_q`$ | A quantile is not additive over sums, so $`Q_q(X + Y)`$ and $`Q_q(X) + Q_q(Y)`$ generally differ. The wafer that sets the order statistic can change with the case, so a wafer-level decomposition does not carry over to the representative value. |
| 6 | Discontinuous sensitivity of $`Q_q`$ | Where the ranks change, $`D_{uv}`$ is continuous in the errors but may not be differentiable. At a point where it is not, the rate at which $`I_\mu`$ and $`I_\sigma`$ change with the errors can change abruptly. |
| 7 | Domain of the counterfactual cases | $`(e_{\mu,i}^{(p)}, e_{\sigma,i}^{(b)})`$ of Case 10 and 01 is not a point that any model actually produced. If the two RPEs are correlated, the point can lie outside the feasible set. |
| 8 | Dependence on the choice of factors | $`I_\mu`$ and $`I_\sigma`$ come from choosing the mean thickness and the standard deviation as the two factors. Choosing another pair that determines NU, such as the standard deviation and NU, changes the counterfactual cases and so the effects. With the same two factors, writing the errors as RPEs, as differences $`(\hat{\mu} - \mu, \hat{\sigma} - \sigma)`$ or as log ratios $`(\ln (\hat{\mu} / \mu), \ln (\hat{\sigma} / \sigma))`$ does not change the two effects. Log ratios apply only when $`\hat{\sigma}_i \gt 0`$. |
| 9 | Two-factor projection | NU is a function of $`\sigma`$ and $`\mu`$ only, so the information of the spatial profile is reduced to the single value $`\sigma`$. Different profile errors with the same $`\sigma`$ are not distinguished. |

- When $`\hat{\sigma}_i \gt 0`$, defining the NU prediction error as the log ratio makes it additively separable, $`\ln (NU_{i,\mathrm{pred}} / NU_{i,\mathrm{true}}) = \ln (1 + e_{\sigma,i}) - \ln (1 + e_{\mu,i})`$, so the wafer-level value has no interaction before the absolute value is taken.
