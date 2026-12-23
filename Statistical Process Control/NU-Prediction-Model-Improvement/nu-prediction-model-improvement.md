# NU Prediction Model Improvement
Version 73 | Created: 2026-12-19 | Updated: 2026-12-23 07:13 UTC<br>
1218 lines | Reading: ~90 min | Understanding: ~4.5 h (senior science and engineering undergraduate)<br>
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
    - [6.5 Sensitivity](#65-sensitivity)
    - [6.6 Allowed Ranges for the Target Maximum of the NU APE Quantile](#66-allowed-ranges-for-the-target-maximum-of-the-nu-ape-quantile)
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
    - [B.3 Sensitivity](#b3-sensitivity)
    - [B.4 Error Bound](#b4-error-bound)
    - [B.5 Upper Bound on the Change](#b5-upper-bound-on-the-change)
- [Appendix C. Shapley Contributions of the Improvement Factors](#appendix-c-shapley-contributions-of-the-improvement-factors)
- [Appendix D. Model Improvement Optimization](#appendix-d-model-improvement-optimization)
    - [D.1 Objective Function](#d1-objective-function)
    - [D.2 Constraints](#d2-constraints)
    - [D.3 Constrained Optimization](#d3-constrained-optimization)
- [Appendix E. Within-Wafer Improvement and NU Improvement](#appendix-e-within-wafer-improvement-and-nu-improvement)
    - [E.1 Notation and Assumptions](#e1-notation-and-assumptions)
    - [E.2 Standard Deviation Prediction Error Reduction](#e2-standard-deviation-prediction-error-reduction)
    - [E.3 Wafer-Level NU APE and Its Quantile](#e3-wafer-level-nu-ape-and-its-quantile)
    - [E.4 Common Error Ratio](#e4-common-error-ratio)
    - [E.5 Wafer-Dependent Error Ratio](#e5-wafer-dependent-error-ratio)
- [Appendix F. Representative NU of Multiple Wafers](#appendix-f-representative-nu-of-multiple-wafers)
    - [F.1 Definition](#f1-definition)
    - [F.2 Relationship with the NU Arithmetic Mean](#f2-relationship-with-the-nu-arithmetic-mean)
    - [F.3 Application to Model Evaluation](#f3-application-to-model-evaluation)
- [Appendix G. Theoretical Limitations](#appendix-g-theoretical-limitations)
    - [G.1 Improvement Factor Decomposition](#g1-improvement-factor-decomposition)
    - [G.2 Sensitivity](#g2-sensitivity)

## 1. Purpose

**Problem Statement**:

- A systematic quantitative method is needed for comparing and improving models that predict wafer site-level deposition thickness from the NU perspective.

**Goal**:

1. Judge the NU prediction improvement of the Proposed Model over the Baseline Model by a single $q$ quantile of the NU APEs that pairs each wafer with itself.
2. Split that improvement into the effect of the Between-Wafer factor, the effect of the Within-Wafer factor and their interaction, and compare the observed improvement effect of each factor.
3. Set the improvement conditions under which neither the Between-Wafer nor the Within-Wafer prediction loss exceeds that of the Baseline Model and the $q$ quantile of the NU APEs decreases.
4. Set, from the true NU, the allowed ranges of the mean thickness and standard deviation RPEs that keep the $q$ quantile of the NU APEs at or below a target maximum.
    - From the upper bounds on the mean thickness and variance RPEs, obtain the upper bound on the change of the $q$ quantile of the NU APEs.

**Non-Goal**:

- NU improvement and process control (APC) of the actual deposition process.
- Development of general model performance metrics unrelated to NU prediction.
- Selection and implementation of a specific AI/ML model or algorithm.
- Analysis of site-level deposition thickness prediction errors not directly related to NU prediction.

## 2. Summary

1. The NU prediction improvement of a model is judged by the change and the reduction rate of the $q$ quantile of the NU APEs computed wafer by wafer ([6.3](#63-nu-ape-quantile-and-model-improvement)).
    - The two metrics that summarize the wafers without pairing them let over-prediction on one wafer cancel under-prediction on another, so they are not used to judge an improvement ([5.1](#51-comparison)).
2. The NU prediction error is a joint function of the RPEs of the mean thickness and of the standard deviation, and because the interaction effect is defined as the residual term, the improvement splits exactly into a Between-Wafer effect, a Within-Wafer effect and an interaction effect ([6.4](#64-improvement-factor-decomposition), [Appendix B.1](#b1-nu-prediction-error-in-the-relative-errors)).
    - On a wafer where the two RPEs are equal, the NU prediction error is 0 and the two errors cancel each other ([6.4](#64-improvement-factor-decomposition), [Eq. (23)](#eq-23)).
    - The magnitude of the sensitivity to the standard deviation RPE divided by that of the sensitivity to the mean thickness RPE equals the true NU divided by the predicted NU ([6.5](#65-sensitivity), [Eq. (28)](#eq-28)).
    - When only the Within-Wafer factor is improved, reducing the standard deviation RPE further does not always reduce the $q$ quantile of the NU APEs ([Appendix E.4](#e4-common-error-ratio), [E.5](#e5-wafer-dependent-error-ratio)).
3. The Proposed Model is the candidate with the smallest $q$ quantile of the NU APEs among those whose Between-Wafer and Within-Wafer prediction losses are both no larger than those of the Baseline Model and whose $q$ quantile of the NU APEs is smaller than that of the Baseline Model ([Appendix D.3](#d3-constrained-optimization)).
4. If the mean thickness and standard deviation RPEs of every wafer are kept within $U_\mu$ and $U_\sigma$, the $q$ quantile of the NU APEs does not exceed $(U_\sigma + U_\mu) / (1 - U_\mu)$ times the $q$ quantile of the true NU ([6.6](#66-allowed-ranges-for-the-target-maximum-of-the-nu-ape-quantile), [Eq. (29)](#eq-29)).
    - As a result, the allowed range of the standard deviation RPE that guarantees a target maximum $T$ for the $q$ quantile of the NU APEs is set by the $q$ quantile of the true NU alone ([6.6](#66-allowed-ranges-for-the-target-maximum-of-the-nu-ape-quantile), [Eq. (30)](#eq-30)).
    - If the mean thickness and variance RPEs of the Proposed Model are kept within $U_\mu$ and $U_{\sigma^2}$ ($U_{\sigma^2} \le 1$) on every wafer, the change of the $q$ quantile of the NU APEs does not exceed $\left( 1 - \sqrt{1 - U_{\sigma^2}} + U_\mu \right) / (1 - U_\mu)$ times the $q$ quantile of the true NU minus the $q$ quantile of the NU APEs of the Baseline Model ([6.6](#66-allowed-ranges-for-the-target-maximum-of-the-nu-ape-quantile), [Eq. (34)](#eq-34)).

## 3. Notation

Table 1. Symbols

| Symbol                       | Meaning                                                                                 | Unit   | Symbol                       | Meaning                                                                                 | Unit |
| :--------------------------: | :-------------------------------------------------------------------------------------: | :----: | :--------------------------: | :-------------------------------------------------------------------------------------: | :--: |
| $M$                          | number of sample wafers, $M \ge 1$                                                      | -      | $NU_{i,\mathrm{pred}}^{(m)}$ | predicted NU, $NU_{i,\mathrm{pred}}^{(m)} \ge 0$                                        | %    |
| $N$                          | number of measurement sites per wafer, $N \ge 2$                                        | -      | $E_i^{(m)}$                  | NU APE, $E_i^{(m)} \ge 0$                                                               | %p   |
| $i$                          | wafer index, $1 \le i \le M$                                                            | -      | $q$                          | probability of the quantile, $0 \le q \le 1$                                            | -    |
| $j$                          | measurement site index, $1 \le j \le N$                                                 | -      | $Q_q$                        | $q$th quantile operator                                                                 | -    |
| $m \in \lbrace b, p \rbrace$ | Baseline or Proposed Model                                                              | -      | $D^{(m)}$                    | $q$ quantile of the NU APEs, $D^{(m)} \ge 0$                                            | %p   |
| $y_{ij}$                     | measured deposition thickness                                                           | length | $\Delta D$                   | change of the $q$ quantile of the NU APEs, $\Delta D \ge -D^{(b)}$                      | %p   |
| $\hat{y}_{ij}^{(m)}$         | predicted deposition thickness                                                          | length | $R$                          | reduction rate of the $q$ quantile of the NU APEs, $R \le 1$                            | -    |
| $\mu_i$                      | measured mean thickness, $\mu_i \gt 0$                                                  | length | $e_{\mu,i}^{(m)}$            | mean thickness RPE, $e_{\mu,i}^{(m)} \gt -1$                                            | -    |
| $\hat{\mu}_i^{(m)}$          | predicted mean thickness, $\hat{\mu}_i^{(m)} \gt 0$                                     | length | $e_{\sigma,i}^{(m)}$         | standard deviation RPE, $e_{\sigma,i}^{(m)} \ge -1$                                     | -    |
| $s_{ij}$                     | measured spatial variation component                                                    | length | $I_\mu$                      | Between-Wafer improvement effect, $I_\mu \le D^{(b)}$                                   | %p   |
| $\hat{s}_{ij}^{(m)}$         | predicted spatial variation component                                                   | length | $I_\sigma$                   | Within-Wafer improvement effect, $I_\sigma \le D^{(b)}$                                 | %p   |
| $\sigma_i$                   | measured thickness standard deviation, $\sigma_i \gt 0$                                 | length | $S_{\mu,i}$                  | sensitivity to the mean thickness RPE                                                   | %p   |
| $\hat{\sigma}_i^{(m)}$       | predicted thickness standard deviation, $\hat{\sigma}_i^{(m)} \ge 0$                    | length | $S_{\sigma,i}$               | sensitivity to the standard deviation RPE                                               | %p   |
| $NU_{i,\mathrm{true}}$       | true NU, $NU_{i,\mathrm{true}} \gt 0$                                                   | %      | $I_{\mathrm{combined}}$      | combined improvement effect, $I_{\mathrm{combined}} \le D^{(b)}$                        | %p   |
| $e_{\sigma^2,i}^{(m)}$       | variance RPE, $e_{\sigma^2,i}^{(m)} \ge -1$                                             | -      | $I_{\mathrm{interaction}}$   | interaction effect                                                                      | %p   |
| $U_\mu$                      | upper bound on the size of the mean thickness RPE over all wafers, $0 \le U_\mu \lt 1$  | -      | $U_\sigma$                   | upper bound on the size of the standard deviation RPE over all wafers, $U_\sigma \ge 0$ | -    |
| $U_{\sigma^2}$               | upper bound on the size of the variance RPE over all wafers, $0 \le U_{\sigma^2} \le 1$ | -      | $T$                          | target maximum of the $q$ quantile of the NU APEs, $T \ge 0$                            | %p   |

$Q_q$ is the quantile operator that maps $M$ values to one value, and every other symbol is a scalar. NU and its errors are computed as ratios in the equations and written in % and %p, multiplied by 100, in the tables and numbers. A symbol with a hat or with the superscript $(m)$ is computed from the predictions of model $m$. How to read the special symbols is in [Appendix A.3](#a3-symbol-pronunciation).

- **$Q_q$**: $q$th quantile ($0 \le q \le 1$). With the $M$ values sorted as $x_{(1)} \le \cdots \le x_{(M)}$ and $h = (M - 1)\, q + 1$, the linearly interpolated value $Q_q = x_{(\lfloor h \rfloor)} + (h - \lfloor h \rfloor) \left( x_{(\lfloor h \rfloor + 1)} - x_{(\lfloor h \rfloor)} \right)$ (Hyndman–Fan type 7). If $h = M$, $Q_q = x_{(M)}$. $q = 0$ gives the minimum and $q = 1$ the maximum.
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

The NU prediction error divides along two axes, the error component and the way the wafers are summarized, and this document uses the $q$ quantile of the NU APEs that keeps both components and summarizes paired wafers. The first axis has two categories. Deposition thickness is the sum of the wafer mean and the spatial variation component around it, and NU is set by two quantities, the mean thickness and the standard deviation of the spatial variation component, so the two variables that determine the NU prediction error are distinguished as the error of the mean thickness (Between-Wafer) and the error of the standard deviation (Within-Wafer). The second axis also has two categories. The summarizing methods compared in this document split in two by whether the wafers are paired with themselves before the two models are compared.

The two axes are in Fig 1 below.

<img src="nu-prediction-model-improvement_fig/fig1.svg" width="606" style="max-width: 100%;" alt="Fig 1">

<a id="fig-1"></a>
Fig 1. Two axes of the NU prediction error

- The first axis separates the thickness component an error comes from; the second separates the order in which the $M$ wafers are reduced to one number.

The hierarchy from the NU prediction error to the improvement judgment is in Fig 2 below.

<img src="nu-prediction-model-improvement_fig/fig2.svg" width="606" style="max-width: 100%;" alt="Fig 2">

<a id="fig-2"></a>
Fig 2. Hierarchy from the wafer-level error to the factor decomposition

- The first three steps are summary steps: each step down reduces the number of values and loses the information in the bottom line of its card.
- The factor decomposition cannot be obtained from $D^{(m)}$ and $R$; it comes from $D_{uv}$ of the virtual combinations (Table 4) built from the wafer-level RPEs. Its effects are mathematical effects of virtual combinations, not causal effects ([Section 4](#4-assumptions)).

### 5.1 Comparison

The three representative metrics compare as in Table 2 below.

Table 2. Representative metrics over multiple wafers

| Metric                                                    | Wafer pairing | Over/under cancellation | Error                                                                                             | Required data                              |
| :-------------------------------------------------------: | :-----------: | :---------------------: | :-----------------------------------------------------------------------------------------------: | :----------------------------------------: |
| $`D^{(m)} = Q_q\lbrace E_i^{(m)}\rbrace`$ | yes           | none                    | $`Q_q\lbrace \lvert NU_{i,\mathrm{pred}} - NU_{i,\mathrm{true}} \rvert\rbrace`$                   | true and predicted NU of each wafer        |
| $`Q_q\lbrace NU_i\rbrace`$                                | no            | occurs                  | $`\lvert Q_q\lbrace NU_{i,\mathrm{pred}}\rbrace - Q_q\lbrace NU_{i,\mathrm{true}}\rbrace \rvert`$ | true and predicted NU of each wafer        |
| $NU_{\mathrm{rep}} = \bar\sigma / \bar\mu$                | no            | occurs                  | $\lvert NU_{\mathrm{rep,pred}} - NU_{\mathrm{rep,true}} \rvert$                                   | mean thickness and std. dev. of each wafer |

- Only $D^{(m)}$ compares the true and predicted NU of the same wafer before summarizing, so over-prediction on one wafer does not cancel under-prediction on another.
- The two quantiles of $Q_q\lbrace NU_i\rbrace$ can come from different wafers, so its error can be 0 even when the NU of every wafer is predicted wrongly.
- $NU_{\mathrm{rep}}$ is the NU average weighted by mean thickness; it cannot be computed from the wafer NU values alone and also needs the mean thicknesses. Its definition is in [Appendix F](#appendix-f-representative-nu-of-multiple-wafers).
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

The change of the NU APE on each wafer is below.

<a id="eq-12"></a>

```math
\Delta E_i := E_i^{(p)} - E_i^{(b)} \hspace{19em} (12)
```

When NU is written in percent (%), $E_i^{(m)}$ is in %p.

### 6.3 NU APE Quantile and Model Improvement

#### What

The NU APEs of the $M$ wafers are summarized into one number, and the reduction of that number from the Baseline Model to the Proposed Model is checked. The two NU values of the same wafer are compared first, so no cancellation between wafers occurs ([5.1](#51-comparison)).

#### How

> **Definition: NU APE quantile**<br>
> For model $m$, $D^{(m)}$ is the $q$th quantile of the NU APEs $E_i^{(m)}$ of the $M$ wafers. $Q_q$ is the Hyndman–Fan type 7 linearly interpolated quantile [[1](#ref-1)].
> <a id="eq-13"></a>
>
> ```math
> D^{(m)} := Q_q \left( {\lbrace E_i^{(m)} \rbrace}_{i=1}^{M} \right) \hspace{19em} (13)
> ```

The change and the reduction rate are below.

<a id="eq-14"></a>

```math
\Delta D := D^{(p)} - D^{(b)} \hspace{19em} (14)\ \text{🌳}
```

<a id="eq-15"></a>

```math
R := 1 - \frac{D^{(p)}}{D^{(b)}} \hspace{19em} (15)
```

Compute Eq. (11) → (13) → (14), (15) in order. $Q_q$ is `numpy.quantile(errors, q)` (default `method="linear"`, type 7).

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

<a id="eq-16"></a>

```math
e_{\mu,i}^{(m)} := \frac{\hat{\mu}_i^{(m)} - \mu_i}{\mu_i} \hspace{19em} (16)
```

<a id="eq-17"></a>

```math
e_{\sigma,i}^{(m)} := \frac{\hat{\sigma}_i^{(m)} - \sigma_i}{\sigma_i} \hspace{19em} (17)
```

In the two RPEs, the NU APE is written as below.

<a id="eq-18"></a>

```math
E_i^{(m)} = NU_{i,\mathrm{true}} \left| \frac{e_{\sigma,i}^{(m)} - e_{\mu,i}^{(m)}}{1 + e_{\mu,i}^{(m)}} \right| \hspace{19em} (18)\ \text{📌}
```

The fraction on the right-hand side, once rearranged, is the NU RPE whose denominator is the true NU, so multiplying it by the true NU gives the left-hand side of Eq. (18), the NU APE $E_i^{(m)} = \lvert NU_{i,\mathrm{pred}}^{(m)} - NU_{i,\mathrm{true}} \rvert$. The derivation is in [Appendix B.1](#b1-nu-prediction-error-in-the-relative-errors). 📌

#### How

The right-hand side of Eq. (18) is defined as a function $F_i$ of any two RPEs, where $a$ is the value put in for the mean thickness RPE and $c$ the value put in for the standard deviation RPE.

<a id="eq-19"></a>

```math
F_i(a, c) := NU_{i,\mathrm{true}} \left| \frac{c - a}{1 + a} \right| \hspace{19em} (19)
```

Mixing the RPEs of the two models gives the NU APEs of four combinations.

Table 4. Improvement factor combinations

| Case | Between-Wafer factor | Within-Wafer factor | NU prediction error                                   |
| :--: | :------------------: | :-----------------: | :---------------------------------------------------: |
| 00   | Baseline             | Baseline            | $E_{00,i} = F_i(e_{\mu,i}^{(b)}, e_{\sigma,i}^{(b)})$ |
| 10   | Proposed             | Baseline            | $E_{10,i} = F_i(e_{\mu,i}^{(p)}, e_{\sigma,i}^{(b)})$ |
| 01   | Baseline             | Proposed            | $E_{01,i} = F_i(e_{\mu,i}^{(b)}, e_{\sigma,i}^{(p)})$ |
| 11   | Proposed             | Proposed            | $E_{11,i} = F_i(e_{\mu,i}^{(p)}, e_{\sigma,i}^{(p)})$ |

The $q$ quantile of the NU APEs of each combination is below, where $u$ and $v$ are the two digits of the Case in Table 4, each 0 or 1.

<a id="eq-20"></a>

```math
D_{uv} := Q_q \left( {\lbrace E_{uv,i} \rbrace}_{i=1}^{M} \right) \hspace{19em} (20)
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

<a id="eq-21"></a>

```math
I_{\mathrm{combined}} = I_\mu + I_\sigma + I_{\mathrm{interaction}} \hspace{19em} (21)
```

Case 00 and Case 11 reproduce the NU prediction errors of the Baseline Model and the Proposed Model, so the combined improvement effect is the change of the $q$ quantile of the NU APEs with its sign reversed. The proof is in [Appendix B.2](#b2-combined-effect-and-model-improvement).

<a id="eq-22"></a>

```math
I_{\mathrm{combined}} = -\Delta D \hspace{19em} (22)
```

The split of the $q$ quantile of the NU APEs of each model and of $R$ into the contributions of the two factors is in [Appendix C](#appendix-c-shapley-contributions-of-the-improvement-factors).

#### Interpretation

Table 6. Interaction effect

| Condition                        | Meaning                                         |
| :------------------------------: | :---------------------------------------------: |
| $I_{\mathrm{interaction}} \gt 0$ | combined effect larger than the sum of the two  |
| $I_{\mathrm{interaction}} = 0$   | combined effect equal to the sum of the two     |
| $I_{\mathrm{interaction}} \lt 0$ | combined effect smaller than the sum of the two |

- $I_\mu$ and $I_\sigma$ are the improvement effects of each factor observed on this data; they do not reflect the remaining improvable amount or its difficulty, so by themselves they are not an improvement priority.
- The numerator of Eq. (18) is the difference of the two RPEs, so on a wafer where the two are equal the NU APE is 0.

<a id="eq-23"></a>

```math
e_{\sigma,i}^{(m)} = e_{\mu,i}^{(m)} \quad \Rightarrow \quad E_i^{(m)} = 0 \hspace{19em} (23)
```

- The cancellation of Eq. (23) also occurs when both the mean thickness and the standard deviation are predicted wrongly, so a small $D^{(m)}$ does not mean that the two components are predicted accurately. The prediction losses of the two components are checked separately by the constraints of [Appendix D](#appendix-d-model-improvement-optimization).
- The theoretical limitations of the factor decomposition are in [Appendix G.1](#g1-improvement-factor-decomposition).

### 6.5 Sensitivity

#### What

How strongly the NU APE of wafer $i$ responds to changes in the two RPEs is checked. The values of this section are computed for a given model $m$, and the superscript $(m)$ is omitted.

<a id="eq-24"></a>

```math
S_{\mu,i} := \frac{\partial E_i}{\partial e_{\mu,i}} \hspace{19em} (24)
```

<a id="eq-25"></a>

```math
S_{\sigma,i} := \frac{\partial E_i}{\partial e_{\sigma,i}} \hspace{19em} (25)
```

#### How

When $e_{\sigma,i} \ne e_{\mu,i}$, differentiating Eq. (18) gives the following. The derivation is in [Appendix B.3](#b3-sensitivity).

<a id="eq-26"></a>

```math
S_{\mu,i} = -NU_{i,\mathrm{true}}\, \mathrm{sgn}(e_{\sigma,i} - e_{\mu,i})\, \frac{1 + e_{\sigma,i}}{(1 + e_{\mu,i})^2} \hspace{19em} (26)
```

<a id="eq-27"></a>

```math
S_{\sigma,i} = NU_{i,\mathrm{true}}\, \mathrm{sgn}(e_{\sigma,i} - e_{\mu,i})\, \frac{1}{1 + e_{\mu,i}} \hspace{19em} (27)
```

At $e_{\sigma,i} = e_{\mu,i}$ the absolute value function is not differentiable, and $E_i$ is at its minimum 0.

#### Interpretation

The ratio of the magnitudes of the two sensitivities is the true NU divided by the predicted NU. It follows from dividing the magnitudes of Eqs. (26) and (27) and substituting $`1 + e_{\mu,i} = \hat{\mu}_i / \mu_i`$ and $`1 + e_{\sigma,i} = \hat{\sigma}_i / \sigma_i`$.

<a id="eq-28"></a>

```math
\frac{\lvert S_{\sigma,i} \rvert}{\lvert S_{\mu,i} \rvert} = \frac{1 + e_{\mu,i}}{1 + e_{\sigma,i}} = \frac{NU_{i,\mathrm{true}}}{NU_{i,\mathrm{pred}}} \hspace{19em} (28)\ \text{📌}
```

- On a wafer whose NU is over-predicted ($NU_{i,\mathrm{pred}} \gt NU_{i,\mathrm{true}}$), the error is more sensitive to the mean thickness RPE.
- On a wafer whose NU is under-predicted, the error is more sensitive to the standard deviation RPE.
- The sensitivity is the local slope at the current error point and is not the size of the error that can actually be removed.
- The theoretical limitations of the sensitivity are in [Appendix G.2](#g2-sensitivity).

### 6.6 Allowed Ranges for the Target Maximum of the NU APE Quantile

#### What

**The target is to keep the $q$ quantile of the NU APEs, $D^{(m)}$, at or below a target maximum $T$.** An upper bound on the size of the two RPEs of every wafer sets an upper bound on $D^{(m)}$ through the $q$ quantile of the true NU alone. Solving this bound for $T$ sets, from the true NU, the allowed range of the standard deviation RPE that guarantees $D^{(m)} \le T$.

#### How

If $`\max_i \lvert e_{\mu,i}^{(m)} \rvert \le U_\mu`$ and $`\max_i \lvert e_{\sigma,i}^{(m)} \rvert \le U_\sigma`$, $D^{(m)}$ does not exceed the bound below. Here $\max_i$ is the maximum over all wafers, with $`0 \le U_\mu \lt 1`$ and $`U_\sigma \ge 0`$. The derivation is in [Appendix B.4](#b4-error-bound).

<a id="eq-29"></a>

```math
D^{(m)} \le \frac{U_\sigma + U_\mu}{1 - U_\mu}\, Q_q \left( {\lbrace NU_{i,\mathrm{true}} \rbrace}_{i=1}^{M} \right) \hspace{19em} (29)
```

Setting the right-hand side of Eq. (29) equal to $T$ and solving gives the largest $U_\sigma$ that guarantees $D^{(m)} \le T$ for a given $U_\mu$.

<a id="eq-30"></a>

```math
U_\sigma = \frac{T\, (1 - U_\mu)}{Q_q \left( {\lbrace NU_{i,\mathrm{true}} \rbrace}_{i=1}^{M} \right)} - U_\mu \hspace{19em} (30)\ \text{📌}
```

The same condition is written for the variance with the variance RPE.

<a id="eq-31"></a>

```math
e_{\sigma^2,i}^{(m)} := \left( 1 + e_{\sigma,i}^{(m)} \right)^2 - 1 \hspace{19em} (31)
```

The largest $U_{\sigma^2}$ for which $`\lvert e_{\sigma^2,i}^{(m)} \rvert \le U_{\sigma^2}`$ gives $`\lvert e_{\sigma,i}^{(m)} \rvert \le U_\sigma`$ is below.

<a id="eq-32"></a>

```math
U_{\sigma^2} = 2 U_\sigma - U_\sigma^2 \hspace{19em} (32)\ \text{📌}
```

Subtracting $D^{(b)}$ from both sides of the target condition $D^{(p)} \le T$ and using Eq. (14) gives the relation between $T$ and $\Delta D$ below.

<a id="eq-33"></a>

```math
D^{(p)} \le T \iff \Delta D \le T - D^{(b)} \hspace{19em} (33)
```

For $0 \le U_\sigma \le 1$, solving Eq. (32) for $U_\sigma$ gives $U_\sigma = 1 - \sqrt{1 - U_{\sigma^2}}$. Putting this into Eq. (30), solving for $T$ and substituting $T$ into Eq. (33) writes the upper bound on $\Delta D$ with the variance bound $U_{\sigma^2}$ ([Appendix B.5](#b5-upper-bound-on-the-change)).

<a id="eq-34"></a>

```math
\Delta D \le \frac{1 - \sqrt{1 - U_{\sigma^2}} + U_\mu}{1 - U_\mu}\, Q_q \left( {\lbrace NU_{i,\mathrm{true}} \rbrace}_{i=1}^{M} \right) - D^{(b)} \hspace{19em} (34)\ \text{🌳}
```

The condition $0 \le U_\sigma \le 1$ of Eq. (32) and Eq. (34) means that the upper bound on the size of the standard deviation RPE is between 0 % and 100 %.

- At $U_\sigma = 0$, the predicted standard deviation must equal the measured standard deviation on every wafer. At $U_\sigma = 1$, the predicted standard deviation may range from 0 to 2 times the measured standard deviation.
- For $U_\sigma \lt 1$, the predicted standard deviation is limited to between $(1 - U_\sigma)$ and $(1 + U_\sigma)$ times the measured standard deviation. A smaller $U_\sigma$ narrows this range. At $U_\sigma = 0.5$ it is between 0.5 and 1.5 times, and Eq. (32) gives $U_{\sigma^2} = 0.75$.
- For $U_\sigma \gt 1$, Eq. (32) cannot be used. Putting in $U_\sigma = 1.5$ gives 0.75, the same as $U_\sigma = 0.5$, so $U_{\sigma^2}$ does not determine a single $U_\sigma$.

#### Interpretation

- Eq. (29) is a sufficient condition over all wafers. The actual $D^{(m)}$ can be smaller than the bound.
- If $U_\sigma$ of Eq. (30) is negative, that $U_\mu$ cannot guarantee the target maximum $T$ through Eq. (29).
- A 0.01 increase of $U_\mu$ reduces $U_\sigma$ of Eq. (30) by $`0.01 \left( 1 + T / Q_q(\lbrace NU_{i,\mathrm{true}} \rbrace) \right)`$.
- Eq. (30) needs only the $q$ quantile of the true NU. The accuracy specification can therefore be set before a model is built.
- The range of Eq. (32) has equal widths above and below. The range of the variance RPE equivalent to $`\lvert e_{\sigma,i}^{(m)} \rvert \le U_\sigma`$ is wider above, at $2 U_\sigma + U_\sigma^2$ ([Appendix B.4](#b4-error-bound)).
- $T - D^{(b)}$ of Eq. (33) is the largest $\Delta D$ that meets the target. If $T \lt D^{(b)}$, a Proposed Model that meets the target always has $\Delta D \lt 0$.
- Eq. (34) holds when the Proposed Model keeps the mean thickness RPE within $U_\mu$ and the variance RPE within $U_{\sigma^2}$ on every wafer. If the right-hand side is negative, $\Delta D \lt 0$ is guaranteed.

## 7. Worked Example

Five wafers ($M = 5$) and $q = 0.95$ follow the calculation of Section 6. The RPEs are values chosen to show the calculation, and the P95 of five wafers illustrates the procedure; it is not a statistically stable model evaluation.

Table 7. Example wafers

| $i$ | $NU_{i,\mathrm{true}}$ (%) | $e_{\mu,i}^{(b)}$ | $e_{\sigma,i}^{(b)}$ | $e_{\mu,i}^{(p)}$ | $e_{\sigma,i}^{(p)}$ |
| :-: | :------------------------: | :---------------: | :------------------: | :---------------: | :------------------: |
| 1   | 3.0                        | 0.02              | 0.20                 | 0.01              | 0.05                 |
| 2   | 2.5                        | -0.01             | -0.15                | 0.00              | -0.04                |
| 3   | 4.0                        | 0.03              | 0.10                 | 0.02              | 0.06                 |
| 4   | 3.5                        | 0.00              | 0.25                 | 0.01              | 0.08                 |
| 5   | 2.0                        | -0.02             | -0.10                | -0.01             | 0.02                 |

Eq. (19) gives the NU APEs of the four combinations in Table 8 below. The last row is $D_{uv}$ of Eq. (20).

Table 8. NU APEs of the four cases (%p)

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

The last row of Table 8 gives the quantities of Sections 6.3 and 6.4 in Table 9 below.

Table 9. Model improvement of the example (%p except $R$)

| Quantity                 | Value   | Quantity                   | Value   |
| :----------------------: | :-----: | :------------------------: | :-----: |
| $D^{(b)}$  | 0.8059  | $I_\mu$                    | 0.0277  |
| $D^{(p)}$  | 0.2254  | $I_\sigma$                 | 0.5586  |
| $\Delta D$ | -0.5805 | $I_{\mathrm{combined}}$    | 0.5805  |
| $R$ (%)    | 72.0    | $I_{\mathrm{interaction}}$ | -0.0058 |

- $\Delta D \lt 0$, so by Table 3 the Proposed Model is improved.
- $I_\sigma$ is about 20 times $I_\mu$, so most of the improvement on these data is the effect of the Within-Wafer factor.
- Wafer 4's error drops from 0.8750 to 0.8317 %p in Case 10, where only the Between-Wafer factor changes, while those of wafers 1, 2, 3 and 5 rise. Wafer 1 has $e_{\sigma,1} - e_{\mu,1} = 0.18$ in the Baseline, and in Case 10, where $e_{\mu,1}$ drops from 0.02 to 0.01, that difference grows to 0.19.

The sensitivities of wafer 1 for the Baseline Model follow from Eqs. (26), (27) and (28) below. Its predicted NU is $3.0 \times 1.20 / 1.02 = 3.529$ % by Eq. (B3).

Table 10. Sensitivity of wafer 1 for the Baseline Model (%p per unit relative error)

| $S_{\mu,1}$ | $S_{\sigma,1}$ | $\lvert S_{\sigma,1} \rvert / \lvert S_{\mu,1} \rvert$ | $NU_{1,\mathrm{true}} / NU_{1,\mathrm{pred}}^{(b)}$ |
| :---------: | :------------: | :----------------------------------------------------: | :-------------------------------------------------: |
| -3.460      | 2.941          | 0.850                                                  | 0.850                                               |

- Wafer 1 over-predicts NU, so its error is more sensitive to the mean thickness RPE.

For Goal 4, the accuracy specification that guarantees a target $T = 0.5$ %p is set from the true NU of Table 7. $Q_{0.95}$ of the true NU is 3.9 %, interpolated at 0.8 between the fourth sorted value 3.5 % and the fifth 4.0 %. With $U_\mu = 0.02$, Eq. (30) gives $U_\sigma = 0.5 \times 0.98 / 3.9 - 0.02 = 0.1056$, and Eq. (32) gives $U_{\sigma^2} = 0.2001$.

Table 11. Error bound check of the example models ($U_\mu = 0.02$, $U_\sigma = 0.1056$)

| Model    | Max $\lvert e_{\mu,i} \rvert$ | Max $\lvert e_{\sigma,i} \rvert$ | Within both bounds | $D^{(m)}$ (%p) |
| :------: | :---------------------------: | :------------------------------: | :----------------: | :------------: |
| Baseline | 0.03                          | 0.25                             | No                 | 0.8059         |
| Proposed | 0.02                          | 0.08                             | Yes                | 0.2254         |

- The Proposed Model is within both bounds. Eq. (29) guarantees $D^{(p)} \le 0.5$ %p, and the actual $D^{(p)}$ is 0.2254 %p.
- The standard deviation RPE of the Baseline Model exceeds the bound, and $D^{(b)}$ is 0.8059 %p, above the target.

## 8. Application

- Use this method when the predictions of both models are available at the same measurement sites of the same sample wafers ([Section 4](#4-assumptions)).
- With several Proposed Model candidates, pick the one with the smallest $D^{(p)}$ among those whose Between-Wafer and Within-Wafer prediction losses are both no larger than those of the Baseline Model and whose $D^{(p)} \lt D^{(b)}$. The definitions of the two losses and the optimization are in [Appendix D](#appendix-d-model-improvement-optimization).
- When only the Within-Wafer factor is improved, there is a reduction rate of the standard deviation RPE that minimizes $D^{(p)}$, and it may depend on $q$. The calculation is in [Appendix E](#appendix-e-within-wafer-improvement-and-nu-improvement).
- The effects of the factor combinations are effects of virtual combinations ([Section 4](#4-assumptions)), so before fixing the direction of an actual improvement, retrain a model with that factor changed and check its $D^{(p)}$.
- When only the true NU is available and no model exists yet, set the accuracy specification that guarantees a target maximum for the $q$ quantile of the NU APEs with Eq. (30) and Eq. (32) ([6.6](#66-allowed-ranges-for-the-target-maximum-of-the-nu-ape-quantile)).
- An application of this method to the development of a deposition thickness model for semiconductor wafers is [NU Prediction Model Improvement: Case Study](nu-prediction-model-improvement-case-study-ko.md) (Korean).

## References

<a id="ref-1"></a>
[1] Hyndman, R. J., & Fan, Y. (1996). [Sample Quantiles in Statistical Packages](https://doi.org/10.1080/00031305.1996.10473566). *The American Statistician*, 50(4), 361–365.

<a id="ref-2"></a>
[2] Shapley Decomposition. [https://github.com/ykim2718/Math/blob/main/Shapley-Decomposition/shapley-decomposition-ko.md](https://github.com/ykim2718/Math/blob/main/Shapley-Decomposition/shapley-decomposition-ko.md)

---

## Appendix A. Terminology

### A.1 Glossary

- **APC**: Process control that adjusts the conditions of the next process from measurements.
- **APE**: the absolute difference between the predicted value and the measured value.
- **Baseline Model**: the prediction model fixed as the reference of the comparison.
- **Between-Wafer**: variation between wafers. The component in which the mean thickness $\mu_i$ of each wafer changes with $i$.
- **NU**: The thickness standard deviation of a wafer divided by its mean thickness, multiplied by 100 when written in percent.
- **Proposed Model**: the prediction model compared with the Baseline Model.
- **RPE**: the difference of the predicted value minus the measured value, divided by the measured value.
- **sgn**: sign function. The function that gives 1 for a positive number, 0 for 0 and -1 for a negative number.
- **Shapley decomposition**: a method that splits a change made by several factors together into factor contributions, each the average of its marginal contributions over all orders of adding the factors [[2](#ref-2)]. This note splits the $q$ quantile of the NU APEs $D^{(m)}$ of each model into the contribution $\phi_\mu^{(m)}$ of the mean thickness prediction error and the contribution $\phi_\sigma^{(m)}$ of the standard deviation prediction error ([Appendix C](#appendix-c-shapley-contributions-of-the-improvement-factors)).
- **Within-Wafer**: variation within a wafer. The spatial variation component $s_{ij}$ that changes with the measurement site $j$.

### A.2 Abbreviations

- **APC**: advanced process control
- **APE**: absolute prediction error
- **NU**: Non-Uniformity
- **RPE**: relative prediction error

### A.3 Symbol Pronunciation

- $\hat{y}$: read "y hat" in English and "와이 햇" in Korean.
- $U_\mu$: read "U mu" in English and "유 뮤" in Korean.
- $U_\sigma$: read "U sigma" in English and "유 시그마" in Korean.
- $U_{\sigma^2}$: read "U sigma squared" in English and "유 시그마 제곱" in Korean.
- $\sum$: read "sum" in English and "시그마" in Korean.
- $\partial$: read "partial" in English and "편미분" in Korean.
- $\phi$: read "phi" in English and "파이" in Korean.
- $\lvert x \rvert$: read "absolute value of x" in English and "x 의 절대값" in Korean.
- $\in$: read "element of" in English and "속한다" in Korean.
- $\Rightarrow$: read "implies" in English and "이면" in Korean.
- $\iff$: read "if and only if" in English and "동치" in Korean.
- $:=$: read "is defined as" in English and "로 정의한다" in Korean.

## Appendix B. Derivation

### B.1 NU Prediction Error in the Relative Errors

Solving Eqs. (16) and (17) for the predictions gives the following.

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

Multiplying this by $NU_{i,\mathrm{true}} \gt 0$ and taking the absolute value gives Eq. (18).

### B.2 Combined Effect and Model Improvement

By Table 4 and Eq. (18), $E_{00,i} = E_i^{(b)}$ and $E_{11,i} = E_i^{(p)}$, so Eqs. (13), (14) and (20) give the following.

```math
I_{\mathrm{combined}} = D_{00} - D_{11} = D^{(b)} - D^{(p)} = -\Delta D
```

### B.3 Sensitivity

When $e_{\sigma,i} \ne e_{\mu,i}$, the derivative of $\lvert x \rvert$ is $\mathrm{sgn}(x)$, so the inside of the absolute value in Eq. (18) is differentiated and multiplied by $\mathrm{sgn}(e_{\sigma,i} - e_{\mu,i})$. The assumption of [Section 4](#4-assumptions) gives $1 + e_{\mu,i} \gt 0$, so the sign of the denominator does not change. Differentiating the inside of the absolute value by the two RPEs gives the following.

<a id="eq-b4"></a>

```math
\frac{\partial}{\partial e_{\mu,i}} \frac{e_{\sigma,i} - e_{\mu,i}}{1 + e_{\mu,i}} = \frac{-(1 + e_{\mu,i}) - (e_{\sigma,i} - e_{\mu,i})}{(1 + e_{\mu,i})^2} = -\frac{1 + e_{\sigma,i}}{(1 + e_{\mu,i})^2} \hspace{19em} (B4)
```

<a id="eq-b5"></a>

```math
\frac{\partial}{\partial e_{\sigma,i}} \frac{e_{\sigma,i} - e_{\mu,i}}{1 + e_{\mu,i}} = \frac{1}{1 + e_{\mu,i}} \hspace{19em} (B5)
```

Multiplying Eqs. (B4) and (B5) by $NU_{i,\mathrm{true}}\, \mathrm{sgn}(e_{\sigma,i} - e_{\mu,i})$ gives Eqs. (26) and (27).

### B.4 Error Bound

If $`\max_i \lvert e_{\mu,i}^{(m)} \rvert \le U_\mu`$ and $`\max_i \lvert e_{\sigma,i}^{(m)} \rvert \le U_\sigma`$, the size of the numerator of Eq. (18) does not exceed the following.

<a id="eq-b6"></a>

```math
\left| e_{\sigma,i}^{(m)} - e_{\mu,i}^{(m)} \right| \le \left| e_{\sigma,i}^{(m)} \right| + \left| e_{\mu,i}^{(m)} \right| \le U_\sigma + U_\mu \hspace{19em} (B6)
```

- Eq. (B6): the triangle inequality.

<a id="eq-b7"></a>

```math
1 + e_{\mu,i}^{(m)} \ge 1 - U_\mu \gt 0 \hspace{19em} (B7)
```

- Eq. (B7): $`e_{\mu,i}^{(m)} \ge -U_\mu`$ and $U_\mu \lt 1$.

<a id="eq-b8"></a>

```math
E_i^{(m)} \le NU_{i,\mathrm{true}}\, \frac{U_\sigma + U_\mu}{1 - U_\mu} \hspace{19em} (B8)
```

- Eq. (B8): Eq. (B6) in the numerator and Eq. (B7) in the denominator of Eq. (18).

If no wafer value increases, $Q_q$ does not increase. Applying $Q_q$ to both sides of Eq. (B8) and taking the common factor of the right-hand side out of $Q_q$ by positive homogeneity ([Appendix E.4](#e4-common-error-ratio)), Eq. (29) holds.

```math
D^{(m)} \le \frac{U_\sigma + U_\mu}{1 - U_\mu}\, Q_q \left( {\lbrace NU_{i,\mathrm{true}} \rbrace}_{i=1}^{M} \right) \hspace{19em} (29)
```

Setting the right-hand side of Eq. (29) equal to $T$ and solving for $U_\sigma$ gives Eq. (30). Substituting $`e_{\sigma,i}^{(m)} = \pm U_\sigma`$ into Eq. (31), the range equivalent to $`\lvert e_{\sigma,i}^{(m)} \rvert \le U_\sigma`$ is below.

<a id="eq-b9"></a>

```math
-\left( 2 U_\sigma - U_\sigma^2 \right) \le e_{\sigma^2,i}^{(m)} \le 2 U_\sigma + U_\sigma^2 \hspace{19em} (B9)\ \text{📌}
```

- Eq. (B9): The left end is $(1 - U_\sigma)^2 - 1$ and the right end is $(1 + U_\sigma)^2 - 1$. The left end has the smaller absolute value, $2 U_\sigma - U_\sigma^2$, which is $`U_{\sigma^2}`$ in Eq. (32).
- Both ends of Eq. (B9) are functions of $U_\sigma$, not of the standard deviation $\sigma_i$. Because $U_\sigma$ bounds the size of the standard deviation RPE on every wafer, fixing it gives every wafer the same two ends, whatever its $\sigma_i$. For $U_\sigma = 0.5$ the ends are $-0.75$ and $1.25$.

### B.5 Upper Bound on the Change

Writing $T$ in Eq. (33) with $U_\mu$ and $`U_{\sigma^2}`$ gives Eq. (34). Let the Proposed Model keep $`\lvert e_{\mu,i}^{(p)} \rvert \le U_\mu`$ and $`\lvert e_{\sigma^2,i}^{(p)} \rvert \le U_{\sigma^2}`$ on every wafer, with $0 \le U_\mu \lt 1$ and $0 \le U_\sigma \le 1$.

<a id="eq-b10"></a>

```math
1 - U_{\sigma^2} = \left( 1 - U_\sigma \right)^2 \quad \Rightarrow \quad U_\sigma = 1 - \sqrt{1 - U_{\sigma^2}} \hspace{19em} (B10)
```

- Eq. (B10): Both sides of Eq. (32) are subtracted from 1, and then the square root is taken. Because $U_\sigma \le 1$, $1 - U_\sigma \ge 0$.

<a id="eq-b11"></a>

```math
-U_\sigma = \sqrt{1 - U_{\sigma^2}} - 1 \le e_{\sigma,i}^{(p)} \le \sqrt{1 + U_{\sigma^2}} - 1 \le U_\sigma \hspace{19em} (B11)
```

- Eq. (B11): Eq. (31) is solved as $`e_{\sigma,i}^{(p)} = \sqrt{1 + e_{\sigma^2,i}^{(p)}} - 1`$, and $`\lvert e_{\sigma^2,i}^{(p)} \rvert \le U_{\sigma^2}`$ is put in. The equality on the left is Eq. (B10), and the inequality on the right comes from $`\sqrt{1 + U_{\sigma^2}} + \sqrt{1 - U_{\sigma^2}} \le 2`$. Keeping the variance RPE within $`U_{\sigma^2}`$ therefore also keeps the standard deviation RPE within $U_\sigma$, so Eq. (29) applies.

<a id="eq-b12"></a>

```math
T = \frac{U_\sigma + U_\mu}{1 - U_\mu}\, Q_q \left( {\lbrace NU_{i,\mathrm{true}} \rbrace}_{i=1}^{M} \right) = \frac{1 - \sqrt{1 - U_{\sigma^2}} + U_\mu}{1 - U_\mu}\, Q_q \left( {\lbrace NU_{i,\mathrm{true}} \rbrace}_{i=1}^{M} \right) \hspace{19em} (B12)
```

- Eq. (B12): Eq. (30) is solved for $T$, and Eq. (B10) is put in. This $T$ equals the right-hand side of Eq. (29), so $D^{(p)} \le T$.

If $D^{(p)} \le T$, Eq. (33) gives $\Delta D \le T - D^{(b)}$. Putting in Eq. (B12) yields Eq. (34).

```math
\Delta D \le T - D^{(b)} = \frac{1 - \sqrt{1 - U_{\sigma^2}} + U_\mu}{1 - U_\mu}\, Q_q \left( {\lbrace NU_{i,\mathrm{true}} \rbrace}_{i=1}^{M} \right) - D^{(b)} \hspace{19em} (34)
```

## Appendix C. Shapley Contributions of the Improvement Factors

Case 10 and Case 01 of Table 4 are virtual combinations that mix the RPEs of the two models. Here the models are not mixed: the $q$ quantile of the NU APEs of each model is split into the contributions of the mean thickness prediction error and the standard deviation prediction error, and then the two models are compared. The reference is the true values where both RPEs are 0, and $F_i(0, 0) = 0$ in Eq. (19).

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

Since $R = (D^{(b)} - D^{(p)}) / D^{(b)}$ from Eq. (15) and Eq. (C5), $R$ splits into the contribution of the $\sigma$ improvement and that of the $\mu$ improvement when $D^{(b)} \gt 0$.

<a id="eq-c6"></a>

```math
R = \underbrace{\frac{\phi_\sigma^{(b)} - \phi_\sigma^{(p)}}{D^{(b)}}}_{\sigma\ \text{contribution}} + \underbrace{\frac{\phi_\mu^{(b)} - \phi_\mu^{(p)}}{D^{(b)}}}_{\mu\ \text{contribution}} \hspace{19em} (C6)
```

- Each term is the decrease $\phi^{(b)} - \phi^{(p)}$ of the Shapley contribution of that factor, divided by the $q$ quantile of the NU APEs $D^{(b)}$ of the Baseline Model.
- Splitting $\Delta D$ directly with the combinations of Table 4 passes through Case 10 and Case 01, which mix the two models, so those contributions differ from the two terms of Eq. (C6).
- Because of error cancellation, $\phi_\mu^{(m)} \ge 0$ and $\phi_\sigma^{(m)} \ge 0$ are not guaranteed, so each term of Eq. (C6) can be negative or exceed 100 %.

The three quantities below for the standard deviation factor generally differ. A large $\sigma$ contribution in Eq. (C6) alone does not establish that the better standard deviation prediction caused the performance gain.

Table C1. Three quantities for the standard deviation factor

| Quantity                              | Expression                              | Meaning                                                                                            |
| :-----------------------------------: | :-------------------------------------: | :------------------------------------------------------------------------------------------------: |
| Error contribution of each model      | $\phi_\sigma^{(m)}$                     | Shapley contribution of the standard deviation prediction error to $D^{(m)}$                       |
| Error reduction contribution between models | $\phi_\sigma^{(b)} - \phi_\sigma^{(p)}$ | numerator of the $\sigma$ term of Eq. (C6)                                                   |
| Effect of removing the standard deviation error | $D^{(m)} - D_\mu^{(m)}$       | virtual effect of setting only the standard deviation error to 0; not an achievable or maximum improvement |

## Appendix D. Model Improvement Optimization

### D.1 Objective Function

The Baseline Model is fixed, so $D^{(b)}$ is a constant, and minimizing $\Delta D$ of Eq. (14) is the same as minimizing $D^{(p)}$.

<a id="eq-d1"></a>

```math
\min \Delta D \iff \min D^{(p)} \hspace{19em} (D1)
```

### D.2 Constraints

Because of the cancellation of Eq. (23), a model that predicts both thickness components worse can still have a small $D^{(p)}$. The prediction losses of the two components are defined separately so that such a model is not picked.

<a id="eq-d2"></a>

```math
L_{\mathrm{between}}^{(m)} := \frac{1}{M} \sum_{i=1}^{M} \left( \hat{\mu}_i^{(m)} - \mu_i \right)^2 \hspace{19em} (D2)
```

<a id="eq-d3"></a>

```math
L_{\mathrm{within}}^{(m)} := \frac{1}{MN} \sum_{i=1}^{M} \sum_{j=1}^{N} \left( \hat{s}_{ij}^{(m)} - s_{ij} \right)^2 \hspace{19em} (D3)
```

Since $\hat{y}_{ij}^{(m)} - y_{ij} = (\hat{\mu}_i^{(m)} - \mu_i) + (\hat{s}_{ij}^{(m)} - s_{ij})$ and Eqs. (5) and (6) give $\sum_j s_{ij} = \sum_j \hat{s}_{ij}^{(m)} = 0$, the cross term vanishes and the total site-level prediction loss is the sum of the two losses.

<a id="eq-d4"></a>

```math
L_{\mathrm{all}}^{(m)} := \frac{1}{MN} \sum_{i=1}^{M} \sum_{j=1}^{N} \left( \hat{y}_{ij}^{(m)} - y_{ij} \right)^2 = L_{\mathrm{between}}^{(m)} + L_{\mathrm{within}}^{(m)} \hspace{19em} (D4)
```

$\sigma_i$ and $\hat{\sigma}_i^{(m)}$ of Eqs. (7) and (8) are the RMS of the spatial variation components, so the reverse triangle inequality gives $(\hat{\sigma}_i^{(m)} - \sigma_i)^2 \le \frac{1}{N} \sum_j (\hat{s}_{ij}^{(m)} - s_{ij})^2$. By Eq. (17), $\hat{\sigma}_i^{(m)} - \sigma_i = \sigma_i\, e_{\sigma,i}^{(m)}$, and averaging over the wafers gives the following.

<a id="eq-d5"></a>

```math
\frac{1}{M} \sum_{i=1}^{M} \sigma_i^2 \left( e_{\sigma,i}^{(m)} \right)^2 \le L_{\mathrm{within}}^{(m)} \hspace{19em} (D5)
```

- $L_{\mathrm{within}}^{(m)}$ is an upper bound of the mean squared standard deviation prediction error. A smaller bound does not guarantee a smaller standard deviation prediction error.
- The two constraints prevent worsening only at the level of the mean loss over $M$ wafers; the loss of an individual wafer can grow.

### D.3 Constrained Optimization

<a id="eq-d6"></a>

```math
\begin{array}{ll}
\min & D^{(p)} \\
\mathrm{subject\ to} & D^{(p)} \lt D^{(b)} \\
& L_{\mathrm{between}}^{(p)} \le L_{\mathrm{between}}^{(b)} \\
& L_{\mathrm{within}}^{(p)} \le L_{\mathrm{within}}^{(b)}
\end{array}
\hspace{19em} (D6)
```

The minimization runs over the set of Proposed Model candidates. For each candidate, do the following in order.

1. Compute $L_{\mathrm{between}}^{(p)}$ and $L_{\mathrm{within}}^{(p)}$ with Eqs. (D2) and (D3).
2. Drop the candidate if either value exceeds that of the Baseline Model.
3. Compute $D^{(p)}$ of every remaining candidate with Eq. (13), drop the candidates with $D^{(p)} \ge D^{(b)}$ and pick the smallest.

If no candidate remains, no candidate reduced $D^{(p)}$ below $D^{(b)}$ without worsening either component, so the Baseline Model is kept.

## Appendix E. Within-Wafer Improvement and NU Improvement

In a virtual scenario where only the Within-Wafer prediction is improved, this appendix sets the relation between the reduction rate of the standard deviation RPE and the improvement of the $q$ quantile of the NU APEs $D^{(p)} = Q_q(\lbrace E_i^{(p)} \rbrace)$.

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
| $R_{\sigma,q}^{\ast}$ | $R_\sigma$ that minimizes $D^{(p)}$ under wafer-dependent $k_i$                      |
| $m_\mu$               | mean of the distribution of $e_{\mu,i}$ of the Baseline model                        |
| $s_\mu$               | standard deviation of the distribution of $e_{\mu,i}$ of the Baseline model          |
| $m_\sigma$            | mean of the distribution of $e_{\sigma,i}^{(b)}$ of the Baseline model               |
| $s_\sigma$            | standard deviation of the distribution of $e_{\sigma,i}^{(b)}$ of the Baseline model |

- An improvement scenario with a fixed mean thickness RPE is assumed.

<a id="eq-e1"></a>

```math
e_{\mu,i}^{(p)} = e_{\mu,i}^{(b)} = e_{\mu,i} \hspace{19em} (E1)
```

- The same $R_\sigma$ applies to every wafer; this is a virtual scenario, not guaranteed to hold for an actual model. If the reduction rate differs by wafer, put the wafer-level rates into Eq. (E4) and compute $Q_q$.
- The standard deviation RPE does not switch to the opposite sign ($0 \le R_\sigma \le 1$).
- $D^{(b)} \gt 0$. E.4 and E.5, which use $k_i$, also need $e_{\sigma,i}^{(b)} \ne 0$.
- A better prediction of the standard deviation does not guarantee a better prediction of the whole Within-Wafer spatial variation component. The relation in the other direction is Eq. (D5).

### E.2 Standard Deviation Prediction Error Reduction

$R_\sigma$ is the reduction rate below. It is undefined on a wafer with $e_{\sigma,i}^{(b)} = 0$, so the improvement scenario is defined by Eq. (E3), and Eq. (E2) is its reading on wafers with $e_{\sigma,i}^{(b)} \ne 0$.

<a id="eq-e2"></a>

```math
R_\sigma := 1 - \frac{\left| e_{\sigma,i}^{(p)} \right|}{\left| e_{\sigma,i}^{(b)} \right|} \hspace{19em} (E2)
```

The improvement scenario is below; when $e_{\sigma,i}^{(b)} \ne 0$ it equals Eq. (E2).

<a id="eq-e3"></a>

```math
e_{\sigma,i}^{(p)} = (1 - R_\sigma)\, e_{\sigma,i}^{(b)}, \quad R_\sigma \in [0, 1] \hspace{19em} (E3)
```

At $R_\sigma = 0$, $e_{\sigma,i}^{(p)} = e_{\sigma,i}^{(b)}$, and by Eq. (E1) the mean thickness RPE is also the same, so the Proposed Model and the Baseline Model have the same wafer-level predictions of mean thickness, standard deviation and NU. The site-level thickness profiles $\hat{y}_{ij}^{(m)}$ need not be the same.

### E.3 Wafer-Level NU APE and Its Quantile

Substituting Eqs. (E1) and (E3) into Eq. (18) makes the NU APE of wafer $i$ and its $q$ quantile functions of $R_\sigma$.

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

| Condition       | $D^{(p)}$                                       | $R_\sigma^{\ast}$ |
| :-------------: | :---------------------------------------------: | :---------------: |
| $k \le 0$       | monotonically decreasing                        | 1                 |
| $0 \lt k \lt 1$ | decreasing up to $R_\sigma = 1 - k$, then increasing | $1 - k$      |
| $k \gt 1$       | monotonically increasing                        | 0                 |
| $k = 1$         | $D^{(b)} = 0$, so $R$ is undefined              | -                 |

That $D^{(p)}$ grows again for $R_\sigma \gt R_\sigma^{\ast}$ is because Eq. (E1) fixes $e_{\mu,i}$, so the cancellation of Eq. (23) is largest at $R_\sigma^{\ast}$ and weakens beyond it.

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

If $k_i$ differs by wafer, the error of wafer $i$ in Eq. (E4) reaches 0 at $R_\sigma = 1 - k_i$, so the wafers may have different minimizers. Then $D^{(p)}$ may not reach 0, $R$ generally differs from $R_\sigma$, and $R$ and the minimizer may depend on $q$. A general single closed form is hard to write, so the minimizer is defined below and approximated by a grid search over $R_\sigma$.

<a id="eq-e14"></a>

```math
R_{\sigma,q}^{\ast} = \underset{0 \le R_\sigma \le 1}{\mathrm{arg\,min}}\; D^{(p)} \hspace{19em} (E14)
```

Reducing the standard deviation RPE further therefore does not always reduce the $q$ quantile of the NU APEs. A numerical example on a test dataset generated from assumed distributions is in Fig E1 below.

<img src="nu-prediction-model-improvement_fig/test-dataset-validation-flow.svg" width="680" style="max-width: 100%;" alt="Fig E1">

Fig E1. Numerical illustration of the Baseline and Proposed models on a simulated test dataset

- The test dataset is wafers $i = 1, \dots, M$ ($M = 100$), with true NU drawn from $NU_{i,\mathrm{true}} \sim U[2, 4]$ % (seed 1).
- The Baseline model's RPEs are drawn from $e_{\mu,i} \sim N(m_\mu, s_\mu^2)$ and $e_{\sigma,i}^{(b)} \sim N(m_\sigma, s_\sigma^2)$. $X_i \sim$ distribution means that each wafer draws its own value from the same distribution.
- The normal distributions are assumptions for illustration, with no measured basis.
- The Proposed model's RPEs follow Eqs. (E1) and (E3), so Fig E1 and Fig E2 are numerical results of the assumed improvement scenario, not a validation of an actual model.

Plotting $D^{(p)}$ over $R_\sigma$ for the wafers of Fig E1 gives Fig E2 below.

<img src="nu-prediction-model-improvement_fig/within-wafer-improvement.svg" width="700" style="max-width: 100%;" alt="Fig E2">

Fig E2. $q$ quantile of the NU APEs of the Proposed model over the reduction rate $R_\sigma$

- The dashed line is $D^{(b)}$, and the arrow head touches the Proposed minimum at the approximation of $R_{\sigma,q}^{\ast}$ of Eq. (E14).
- $R_{\sigma,q}^{\ast}$ may change with $q$. The $k_i$ differ by wafer, so when $q$ changes, the wafer that sets $Q_q$ changes.
- The values of Fig E1 and Fig E2 are computed by [src/within_wafer_improvement_figure.py](src/within_wafer_improvement_figure.py) in the same folder. Run it as `python3 src/within_wafer_improvement_figure.py --output-folder nu-prediction-model-improvement_fig`; it needs numpy and matplotlib. $R_{\sigma,q}^{\ast}$ is approximated by a search over $R_\sigma$ in steps of 0.1 %.
- The interactive chart that shows $D^{(p)}$ while sliders change $q$, $M$, the error distributions and $R_\sigma$ is [within-wafer-improvement](https://ykim2718.github.io/Math/Statistical%20Process%20Control/NU-Prediction-Model-Improvement/within-wafer-improvement.html). It draws its own random sample, so its values differ from Fig E1 and Fig E2 for the same settings.

## Appendix F. Representative NU of Multiple Wafers

$NU_{\mathrm{rep}}$ of [5.1](#51-comparison) is the NU computed after first averaging the mean thicknesses and the thickness standard deviations.

### F.1 Definition

The averages of the mean thickness $\mu_i$ and the thickness standard deviation $\sigma_i$ over $M$ wafers are below.

<a id="eq-f1"></a>

```math
\bar{\mu} = \frac{1}{M} \sum_{i=1}^{M} \mu_i \hspace{19em} (F1)
```

<a id="eq-f2"></a>

```math
\bar{\sigma} = \frac{1}{M} \sum_{i=1}^{M} \sigma_i \hspace{19em} (F2)
```

> **Definition: Representative NU**<br>
> The representative NU of $M$ wafers is the average thickness standard deviation divided by the average mean thickness.
> <a id="eq-f3"></a>
>
> ```math
> NU_{\mathrm{rep}} := \frac{\bar{\sigma}}{\bar{\mu}} = \frac{\sum_{i=1}^{M} \sigma_i}{\sum_{i=1}^{M} \mu_i} \hspace{19em} (F3)
> ```

### F.2 Relationship with the NU Arithmetic Mean

The arithmetic mean of the wafer NU values $NU_i = \sigma_i / \mu_i$ is below.

<a id="eq-f4"></a>

```math
NU_{\mathrm{avg}} = \frac{1}{M} \sum_{i=1}^{M} \frac{\sigma_i}{\mu_i} \hspace{19em} (F4)
```

Substituting $\sigma_i = \mu_i\, NU_i$ into Eq. (F3) shows that the representative NU is the NU average weighted by mean thickness, so $NU_{\mathrm{rep}}$ is read as a thickness-weighted mean NU.

<a id="eq-f5"></a>

```math
NU_{\mathrm{rep}} = \sum_{i=1}^{M} w_i\, NU_i \hspace{19em} (F5)
```

<a id="eq-f6"></a>

```math
w_i = \frac{\mu_i}{\sum_{k=1}^{M} \mu_k} \hspace{19em} (F6)
```

With the covariance defined with denominator $M$, Eqs. (F4) and (F5) give the following.

<a id="eq-f7"></a>

```math
NU_{\mathrm{rep}} = NU_{\mathrm{avg}} + \frac{\mathrm{Cov}(\mu, NU)}{\bar{\mu}} \hspace{19em} (F7)
```

So $NU_{\mathrm{rep}} = NU_{\mathrm{avg}} \iff \mathrm{Cov}(\mu, NU) = 0$, and equal mean thickness on every wafer is one such case.

### F.3 Application to Model Evaluation

Applying the same equations to the Baseline Model and the Proposed Model gives the following. The true representative NU $NU_{\mathrm{rep,true}}$ is Eq. (F3), and $\overline{\hat{\sigma}}^{(m)}$ and $\overline{\hat{\mu}}^{(m)}$ are Eqs. (F2) and (F1) computed from the predictions.

<a id="eq-f8"></a>

```math
NU_{\mathrm{rep,pred}}^{(m)} = \frac{\overline{\hat{\sigma}}^{(m)}}{\overline{\hat{\mu}}^{(m)}} \hspace{19em} (F8)
```

<a id="eq-f9"></a>

```math
E_{\mathrm{NU,rep}}^{(m)} = \left| NU_{\mathrm{rep,pred}}^{(m)} - NU_{\mathrm{rep,true}} \right| \hspace{19em} (F9)
```

- The representative NU writes the NU prediction error with only two values, the mean of the wafer mean thicknesses and the mean of the wafer standard deviations.
- It compares after summing, so it is a different metric from $D^{(m)}$ of Eq. (13) ([5.1](#51-comparison)).

## Appendix G. Theoretical Limitations

### G.1 Improvement Factor Decomposition

The theoretical and mathematical limitations of the factor decomposition of [6.4](#64-improvement-factor-decomposition) are below.

Table G1. Theoretical limitations of the improvement factor decomposition

| No. | Limitation | Mathematical content |
| :-: | :-- | :-- |
| 1 | Path dependence | $`I_\mu = D_{00} - D_{10}`$ is one path of a sequential decomposition and generally differs from $`D_{01} - D_{11}`$ of the other path. The two are equal only when $`Q_q \circ F`$ is additively separable in its two arguments. |
| 2 | Non-identifiability of the interaction | $`I_{\mathrm{interaction}}`$ is defined as a residual, so Eq. (21) is an identity by definition and cannot be falsified. The rule that splits the interaction between the two factors (half each for Shapley) is a choice of axioms and is not unique. |
| 3 | Non-additivity of $`F`$ | $`F_i(a, c) = NU_{i,\mathrm{true}} \lvert c - a \rvert / (1 + a)`$ is not additively separable in $`a`$ and $`c`$ because of the absolute value, and $`a`$ also appears in the denominator. So the interaction is not 0 even at the wafer level. |
| 4 | Non-smoothness | $`F_i`$ is not differentiable at $`c = a`$, and on a wafer where the sign flips, improving one factor can increase the error. So $`I_\mu \lt 0`$ or $`I_\sigma \lt 0`$ is possible (Case 10 of [Section 7](#7-worked-example)). |
| 5 | Nonlinearity of $`Q_q`$ | A quantile is not additive over sums: $`Q_q(X + Y) \ne Q_q(X) + Q_q(Y)`$. The wafer that sets the order statistic changes with the case, so a wafer-level decomposition does not carry over to the representative value. |
| 6 | Discontinuous sensitivity of $`Q_q`$ | Where the ranks change, $`D_{uv}`$ is not differentiable in its inputs, so $`I_\mu`$ and $`I_\sigma`$ can jump with a small change of the errors. |
| 7 | Domain of the counterfactual cases | $`(e_{\mu,i}^{(p)}, e_{\sigma,i}^{(b)})`$ of Case 10 and 01 is not a point that any model actually produced. If the two RPEs are correlated, the point can lie outside the feasible set. |
| 8 | Dependence on the parametrization | Parametrizing the same predictions differently, as relative errors $`(e_\mu, e_\sigma)`$, absolute errors $`(\hat{\mu} - \mu, \hat{\sigma} - \sigma)`$ or log ratios $`(\ln \hat{\mu}/\mu, \ln \hat{\sigma}/\sigma)`$, can change $`I_\mu`$ and $`I_\sigma`$. There is no theoretical basis for choosing the relative errors. |
| 9 | Two-factor projection | NU is a function of $`\sigma`$ and $`\mu`$ only, so the information of the spatial profile is reduced to the single value $`\sigma`$. Different profile errors with the same $`\sigma`$ are not distinguished. |

- With log ratios, $`\ln (NU_{i,\mathrm{pred}} / NU_{i,\mathrm{true}}) = \ln (1 + e_{\sigma,i}) - \ln (1 + e_{\mu,i})`$ is additively separable, so the interaction of items 1–3 vanishes before the absolute value is taken.

### G.2 Sensitivity

The theoretical and mathematical limitations of the sensitivity of [6.5](#65-sensitivity) are below.

Table G2. Theoretical limitations of the sensitivity

| No. | Limitation | Mathematical content |
| :-: | :-- | :-- |
| 1 | Locality | The sensitivity is a first-order partial derivative, so $`\Delta E_i \approx S_{\mu,i}\, \Delta e_{\mu,i} + S_{\sigma,i}\, \Delta e_{\sigma,i}`$ holds only for small changes. $`E_i`$ is nonlinear in $`e_{\mu,i}`$ ($`\partial^2 E_i / \partial e_{\mu,i}^2 \ne 0`$), so the first-order approximation fails for finite changes. |
| 2 | Kink | At $`e_{\sigma,i} = e_{\mu,i}`$ it is not differentiable, and past that point $`\mathrm{sgn}`$ flips and both sensitivities change sign. The first-order approximation cannot be used for a change across the kink. |
| 3 | Independent-change assumption | A partial derivative fixes the other RPE. When both change together in an actual model, one sensitivity alone cannot predict the change of $`E_i`$. |
| 4 | Dependence on the parametrization | The sensitivity is a change per unit RPE. For example $`\partial E_i / \partial \hat{\mu}_i = S_{\mu,i} / \mu_i`$, so rescaling the variables changes the magnitudes and the ratio of Eq. (28). The ratio of Eq. (28) does not compare how hard each factor is to improve. |
| 5 | Wafer level only | The sensitivity is for $`E_i`$. The sensitivity of $`D^{(m)} = Q_q`$ is, on an interval where the ranks are fixed, a weighted sum of the sensitivities of the wafer (two wafers when interpolating) that sets the quantile, and it is undefined where the ranks change. |
| 6 | Dependence on the evaluation point | The sensitivity is computed at the current error point of model $`m`$, so at the point of another model or after an improvement its value and sign can differ. |
