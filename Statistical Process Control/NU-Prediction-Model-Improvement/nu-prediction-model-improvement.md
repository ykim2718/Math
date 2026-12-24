# NU Prediction Model Improvement
Version 156 | Created: 2026-12-19 | Updated: 2026-12-24 18:33 UTC<br>
1706 lines | Reading: ~100 min | Understanding: ~5.5 h (senior science and engineering undergraduate)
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
    - [6.6 Guaranteed Minimum Improvement (GMI)](#66-guaranteed-minimum-improvement-gmi)
    - [6.7 NU Upper Bound from the Variance RPE](#67-nu-upper-bound-from-the-variance-rpe)
    - [6.8 NU Accuracy Improvement 🥑](#68-nu-accuracy-improvement-)
- [7. Worked Example](#7-worked-example)
    - [7.1 Model Improvement](#71-model-improvement)
    - [7.2 Improvement Factor Decomposition](#72-improvement-factor-decomposition)
    - [7.3 NU Upper Bound and GMI](#73-nu-upper-bound-and-gmi)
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
    - [B.4 GMI Comparison: Variance RPE versus Standard Deviation RPE](#b4-gmi-comparison-variance-rpe-versus-standard-deviation-rpe)
- [Appendix C. Shapley Contributions of the Improvement Factors](#appendix-c-shapley-contributions-of-the-improvement-factors)
- [Appendix D. Effect of Within-Wafer Improvement on the NU APE Quantile](#appendix-d-effect-of-within-wafer-improvement-on-the-nu-ape-quantile)
    - [D.1 Notation and Assumptions](#d1-notation-and-assumptions)
    - [D.2 Standard Deviation Prediction Error Reduction](#d2-standard-deviation-prediction-error-reduction)
    - [D.3 NU APE as a Function of the Reduction Rate](#d3-nu-ape-as-a-function-of-the-reduction-rate)
    - [D.4 Reduction Rate Minimizing the NU APE Quantile](#d4-reduction-rate-minimizing-the-nu-ape-quantile)
- [Appendix E. NU Benchmarks](#appendix-e-nu-benchmarks)
    - [E.1 Industry Requirements and Equipment Specifications](#e1-industry-requirements-and-equipment-specifications)
    - [E.2 Reported Process Performance](#e2-reported-process-performance)

## 1. Purpose

**Problem Statement**:

- A systematic quantitative method is needed for comparing and improving models that predict wafer site-level thickness in semiconductor thin film deposition processes from the NU perspective.

**Goal**:

1. Judge the NU prediction improvement of the Proposed Model over the Baseline Model by a single $q$ quantile of the NU APEs that pairs each wafer with itself.
2. Split that improvement into the effect of the Between-Wafer factor, the effect of the Within-Wafer factor and their interaction, and compare the improvement effect of each factor.
3. From the upper bound on the mean thickness RPE and the upper bound on the standard deviation or variance RPE, obtain the NU Upper Bound, which limits the $q$ quantile of the NU APEs, and the GMI, the smallest improvement that the Proposed Model guarantees.
    - With the NU Upper Bound, set the allowed RPE range that guarantees a target maximum for the $q$ quantile of the NU APEs.
    - When the GMI is positive, judge that the improvement is guaranteed for a Proposed Model that satisfies the RPE bounds specified for each wafer.
    - Obtain the NU Upper Bound under a lower standard deviation ratio, reached by reducing the over-dispersion.

**Non-Goal**:

- NU improvement and process control (APC) of the actual deposition process.
- Development of general model performance metrics unrelated to NU prediction.
- Selection and implementation of a specific AI/ML model or algorithm.
- Analysis of site-level thickness prediction errors not directly related to NU prediction.

## 2. Summary

1. The NU prediction improvement of a model is judged by the change and the reduction rate of the $q$ quantile of the NU APEs computed wafer by wafer ([6.3](#63-nu-ape-quantile-and-model-improvement)).
    - The two metrics that summarize the wafers without pairing them can let over-prediction on one wafer cancel under-prediction on another, so they are not used to judge an improvement ([5.1](#51-comparison)).
2. The NU APE is a joint function of the RPEs of the mean thickness and of the standard deviation, and because the interaction effect is defined as the residual term, the improvement splits exactly into a Between-Wafer effect, a Within-Wafer effect and an interaction effect ([6.4](#64-improvement-factor-decomposition), [Appendix B.1](#b1-nu-prediction-error-in-the-relative-errors)).
    - On a wafer where the two RPEs are equal, the NU APE is 0 and the two errors cancel each other ([6.4](#64-improvement-factor-decomposition), [Eq. (22)](#eq-22)).
    - When only the Within-Wafer factor is improved, reducing the standard deviation RPE further does not always reduce the $q$ quantile of the NU APEs ([Appendix D.4](#d4-reduction-rate-minimizing-the-nu-ape-quantile)).
3. If the sizes of the mean thickness and standard deviation RPEs are within $B_\mu$ and $B_\sigma$ on every wafer, the $q$ quantile of the NU APEs does not exceed the NU Upper Bound, $(B_\sigma + B_\mu) / (1 - B_\mu)$ times the $q$ quantile of the true NU ([6.5](#65-nu-upper-bound), [Eq. (23)](#eq-23)).
    - The allowed range of $B_\sigma$ that guarantees a target maximum is set by that target maximum, $B_\mu$ and the $q$ quantile of the true NU ([6.5](#65-nu-upper-bound), [Eq. (27)](#eq-27)).
    - When the bound $B_{\sigma^2}$ on the variance RPE is given instead, it sets $B_\sigma$ ([6.5](#65-nu-upper-bound), [Eq. (26)](#eq-26)). The bound taken directly from $B_{\sigma^2}$, without $B_\sigma$, is smaller or equal, and the largest $B_{\sigma^2}$ that guarantees a target maximum is also available directly ([6.7](#67-nu-upper-bound-from-the-variance-rpe), [Eq. (35)](#eq-35), [Eq. (37)](#eq-37)).
    - The GMI is the $q$ quantile of the NU APEs of the Baseline Model minus the NU Upper Bound of the Proposed Model computed from wafer-wise RPE bounds. When it is positive, the improvement of a Proposed Model that satisfies those bounds is guaranteed ([6.6](#66-guaranteed-minimum-improvement-gmi), [Eq. (31)](#eq-31)).
    - When every $\hat{\sigma}_i^{(p)}$ moves toward their mean by the same factor, a virtual condition that lowers the standard deviation ratio to $\kappa$, the NU Upper Bound is $T(\kappa)$ ([6.8](#68-nu-accuracy-improvement-), [Eq. (41)](#eq-41)).

## 3. Notation

Table 1. Symbols

| Symbol                       | Meaning                                                                                 | Unit   | Symbol                       | Meaning                                                                                  | Unit |
| :--------------------------: | :-------------------------------------------------------------------------------------: | :----: | :--------------------------: | :--------------------------------------------------------------------------------------: | :--: |
| $M$                          | number of sample wafers, $M \ge 1$                                                      | -      | $NU_{i,\mathrm{pred}}^{(m)}$ | predicted NU, $NU_{i,\mathrm{pred}}^{(m)} \ge 0$                                         | %    |
| $N$                          | number of measurement sites per wafer, $N \ge 2$                                        | -      | $E_i^{(m)}$                  | NU APE, $E_i^{(m)} \ge 0$                                                                | %p   |
| $i$                          | wafer index, $1 \le i \le M$                                                            | -      | $q$                          | probability of the quantile, $0 \le q \le 1$                                             | -    |
| $j$                          | measurement site index, $1 \le j \le N$                                                 | -      | $Q_q$                        | $q$th quantile operator                                                                  | -    |
| $m \in \lbrace b, p \rbrace$ | Baseline or Proposed Model                                                              | -      | $D^{(m)}$                    | $q$ quantile of the NU APEs, $D^{(m)} \ge 0$                                             | %p   |
| $y_{ij}$                     | measured thickness                                                                      | length | $\Delta D$                   | change of the $q$ quantile of the NU APEs, $\Delta D \ge -D^{(b)}$                       | %p   |
| $\hat{y}_{ij}^{(m)}$         | predicted thickness                                                                     | length | $R$                          | reduction rate of the $q$ quantile of the NU APEs, $R \le 1$                             | -    |
| $\mu_i$                      | measured mean thickness, $\mu_i \gt 0$                                                  | length | $e_{\mu,i}^{(m)}$            | mean thickness RPE, $e_{\mu,i}^{(m)} \gt -1$                                             | -    |
| $\hat{\mu}_i^{(m)}$          | predicted mean thickness, $\hat{\mu}_i^{(m)} \gt 0$                                     | length | $e_{\sigma,i}^{(m)}$         | standard deviation RPE, $e_{\sigma,i}^{(m)} \ge -1$                                      | -    |
| $s_{ij}$                     | measured spatial variation component                                                    | length | $I_\mu$                      | Between-Wafer improvement effect, $I_\mu \le D^{(b)}$                                    | %p   |
| $\hat{s}_{ij}^{(m)}$         | predicted spatial variation component                                                   | length | $I_\sigma$                   | Within-Wafer improvement effect, $I_\sigma \le D^{(b)}$                                  | %p   |
| $\sigma_i$                   | measured thickness standard deviation, $\sigma_i \gt 0$                                 | length | $I_{\mathrm{combined}}$      | combined improvement effect, $I_{\mathrm{combined}} \le D^{(b)}$                         | %p   |
| $\hat{\sigma}_i^{(m)}$       | predicted thickness standard deviation, $\hat{\sigma}_i^{(m)} \ge 0$                    | length | $I_{\mathrm{interaction}}$   | interaction effect                                                                       | %p   |
| $NU_{i,\mathrm{true}}$       | true NU, $NU_{i,\mathrm{true}} \gt 0$                                                   | %      | $B_\sigma$                   | upper bound on the size of the standard deviation RPE over all wafers, $B_\sigma \ge 0$  | -    |
| $e_{\sigma^2,i}^{(m)}$       | variance RPE, $e_{\sigma^2,i}^{(m)} \ge -1$                                             | -      | $B_{\sigma^2}$               | upper bound on the size of the variance RPE over all wafers, $B_{\sigma^2} \ge 0$        | -    |
| $B_\mu$                      | upper bound on the size of the mean thickness RPE over all wafers, $0 \le B_\mu \lt 1$  | -      | $T$                          | target maximum of the $q$ quantile of the NU APEs, $T \ge 0$                             | %p   |
| $A_q$                        | $q$ quantile of the true NU, $A_q \gt 0$                                                | %      | $B_{\sigma^2,\mathrm{max}}$  | largest $B_{\sigma^2}$ that keeps a given bound or target maximum, Eq. (28) or Eq. (37)  | -    |
| $A$                          | NU Upper Bound of the Proposed Model from wafer-wise bounds, $A \ge 0$                  | %p     | $I_{\mathrm{min}}$           | GMI, $I_{\mathrm{min}} \le D^{(b)}$                                                      | %p   |
| $t$                          | target maximum divided by the $q$ quantile of the true NU, $T / A_q$, $t \ge 0$         | -      | $A_i$                        | upper bound on the NU APE of wafer $i$, $A_i \ge 0$                                      | %p   |
| $B_{\mu,i}$                  | upper bound on the size of the mean thickness RPE of wafer $i$, $0 \le B_{\mu,i} \lt 1$ | -      | $B_{\sigma,i}$               | upper bound on the size of the standard deviation RPE of wafer $i$, $B_{\sigma,i} \ge 0$ | -    |
| $\bar{\hat{\sigma}}^{(p)}$   | mean of $\hat{\sigma}_i^{(p)}$ over the wafers, Eq. (38)                                | length | $\kappa^{(p)}$               | current standard deviation ratio, Eq. (39), $\kappa^{(p)} \gt 0$                         | -    |
| $\kappa$                     | target standard deviation ratio, $0 \le \kappa \le \kappa^{(p)}$                        | -      | $T(\kappa)$                  | NU Upper Bound at the standard deviation ratio $\kappa$, Eq. (41), $T(\kappa) \ge 0$     | %p   |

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
- The NU Upper Bound ([6.5](#65-nu-upper-bound)) is the upper bound on $D^{(m)}$, and the GMI ([6.6](#66-guaranteed-minimum-improvement-gmi)) is the upper bound on $\Delta D$ with its sign reversed. Neither is a summary step. $A$ in Fig 2 is the NU Upper Bound from the wafer-wise RPE bounds $`B_{\mu,i}`$ and $`B_{\sigma,i}`$ and the true NU of each wafer, and the GMI also needs $D^{(b)}$.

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
- $\bar\sigma$ is the mean of the wafer thickness standard deviations, and $\bar\mu$ is the mean of the wafer mean thicknesses. $NU_{\mathrm{rep}}$ is the NU average weighted by mean thickness; it cannot be computed from the wafer NU values alone and also needs the mean thicknesses.
- This document therefore judges a model improvement by $D^{(m)}$.

## 6. Principle

### 6.1 Thickness Decomposition

Measured and predicted thickness are split into the wafer mean and the spatial variation component.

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

Two papers on thin-film deposition on 200 mm wafers also compute the thickness NU from the standard deviation.

- Faraz et al. [[2](#ref-2)] define the thickness NU as the ratio of the standard deviation of the thicknesses measured at several points across the wafer to their average, in percent. This definition is the same as Eq. (9).
- Guzey et al. [[3](#ref-3)] compute the 1σ NU from the thicknesses measured at 49 points across the wafer, and define it as the standard deviation divided by the mean thickness. This definition is also the same as Eq. (9).

NU targets surveyed in the literature are in [Appendix E](#appendix-e-nu-benchmarks).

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

- $R$ depends on $q$. It is independent of $q$ when the Proposed Model's error on every wafer is the Baseline Model's error times one common number, by the positive homogeneity of $Q_q$ ([Appendix B.3](#b3-error-bound)).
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

### 6.6 Guaranteed Minimum Improvement (GMI)

#### What

**With the two RPE bounds set wafer by wafer and $A$ as the $q$ quantile of the wafer-level upper bounds on the NU APE, the combined improvement effect $`I_{\mathrm{combined}}`$ is at least $`I_{\mathrm{min}} = D^{(b)} - A`$.** This document calls $`I_{\mathrm{min}}`$ the GMI.

<a id="eq-29"></a>

```math
D^{(p)} \le A \hspace{19em} (29)
```

<a id="eq-30"></a>

```math
I_{\mathrm{min}} := D^{(b)} - A \hspace{19em} (30)\ \text{🌳}
```

Eqs. (13) and (21) give $`I_{\mathrm{combined}} = D^{(b)} - D^{(p)}`$, so Eq. (29) leads to Eq. (31). Dividing it by $D^{(b)}$ gives Eq. (32), the lower bound on the reduction rate $R$.

<a id="eq-31"></a>

```math
I_{\mathrm{combined}} \ge \underbrace{D^{(b)} - A}_{I_{\mathrm{min}}} \hspace{19em} (31)
```

<a id="eq-32"></a>

```math
R \ge \frac{I_{\mathrm{min}}}{D^{(b)}}, \quad D^{(b)} \gt 0 \hspace{19em} (32)
```

- $A$ is Eq. (34) below. Eq. (31) holds when the Proposed Model satisfies, on every wafer, the two wafer-wise RPE bounds from which $A$ is computed. Nothing is guaranteed for a Proposed Model that does not satisfy them.
- It needs only the true NU of the $M$ evaluated wafers and $D^{(b)}$ of the Baseline Model. With the two RPE bounds of each wafer specified in advance, $`I_{\mathrm{min}}`$ is therefore available before the Proposed Model is built.
- As in [6.5](#65-nu-upper-bound), every wafer means the $M$ evaluated wafers. The improvement on wafers produced in the future is not guaranteed.

#### How

The two RPE bounds of wafer $i$ are $`\lvert e_{\mu,i}^{(p)} \rvert \le B_{\mu,i}`$ and $`\lvert e_{\sigma,i}^{(p)} \rvert \le B_{\sigma,i}`$, with $`0 \le B_{\mu,i} \lt 1`$ and $`B_{\sigma,i} \ge 0`$. The upper bound $A_i$ on the NU APE of wafer $i$ is then Eq. (33), and $A$ is the $q$ quantile of $A_i$, Eq. (34). The derivation is in [Appendix B.3](#b3-error-bound).

<a id="eq-33"></a>

```math
A_i := NU_{i,\mathrm{true}}\, \frac{B_{\sigma,i} + B_{\mu,i}}{1 - B_{\mu,i}} \hspace{19em} (33)
```

<a id="eq-34"></a>

```math
A := Q_q \left( {\lbrace A_i \rbrace}_{i=1}^{M} \right) \hspace{19em} (34)
```

- When the bound on the variance RPE is set wafer by wafer, Eq. (26) applied to each wafer gives $`B_{\sigma,i}`$. The GMIs from the two RPEs are compared in [Appendix B.4](#b4-gmi-comparison-variance-rpe-versus-standard-deviation-rpe).
- Eq. (23) is the case where every wafer has the same bounds $B_\mu$ and $B_\sigma$. If $`B_{\mu,i} \le B_\mu`$ and $`B_{\sigma,i} \le B_\sigma`$ on every wafer, $A$ is smaller than or equal to the right-hand side of Eq. (23).

#### Interpretation

Improvement of the Proposed Model is guaranteed when $`I_{\mathrm{min}} \gt 0`$, which by Eq. (30) is the same as $A \lt D^{(b)}$.

Table 7. GMI

| $A$ and $D^{(b)}$ | Condition                | Meaning                                    |
| :---------------: | :----------------------: | :----------------------------------------: |
| $A \lt D^{(b)}$   | $I_{\mathrm{min}} \gt 0$ | improvement guaranteed                     |
| $A = D^{(b)}$     | $I_{\mathrm{min}} = 0$   | no worsening guaranteed                    |
| $A \gt D^{(b)}$   | $I_{\mathrm{min}} \lt 0$ | no guarantee on whether the model improves |

- $`I_{\mathrm{min}} \gt 0`$ is a sufficient condition for improvement. The actual $\Delta D$ can be negative even when $`I_{\mathrm{min}}`$ is negative.
- Reducing $`B_{\mu,i}`$ or $`B_{\sigma,i}`$ lowers $A_i$, so $`I_{\mathrm{min}}`$ does not decrease. When every bound is 0, $`I_{\mathrm{min}}`$ equals $D^{(b)}$.
- With the RPE sizes of a finished Proposed Model as the bounds, $D^{(p)}$ is directly available, so $`I_{\mathrm{min}}`$ is then a check of the calculation, not an advance guarantee.

### 6.7 NU Upper Bound from the Variance RPE

#### What

**When only the bound $`B_{\sigma^2}`$ on the variance RPE, common to all wafers, is given, the NU Upper Bound is the right-hand side of Eq. (35).** The bound of Eq. (23) with $B_\sigma$ from Eq. (26) is also valid but may not be the smallest one, because Eq. (26) applies the larger of the over- and under-prediction sizes to both directions.

<a id="eq-35"></a>

```math
D^{(m)} \le A_q\, \max \left\lbrace \frac{\sqrt{1 + B_{\sigma^2}}}{1 - B_\mu} - 1,\ 1 - \frac{\sqrt{\max(1 - B_{\sigma^2},\, 0)}}{1 + B_\mu} \right\rbrace \hspace{19em} (35)
```

Eq. (35) holds when $`\lvert e_{\mu,i}^{(m)} \rvert \le B_\mu`$ and $`\lvert e_{\sigma^2,i}^{(m)} \rvert \le B_{\sigma^2}`$ on every wafer. The two bounds lie in $0 \le B_\mu \lt 1$ and $`B_{\sigma^2} \ge 0`$. The first value in the max is the size of the NU RPE at the largest over-prediction of NU, and the second is that at the largest under-prediction. The derivation is in [Appendix B.3](#b3-error-bound).

#### How

Keeping the right-hand side of Eq. (35) at or below a target maximum $T$ and solving for $`B_{\sigma^2}`$ gives the largest $`B_{\sigma^2}`$ that guarantees $D^{(m)} \le T$ directly, without $B_\sigma$. Let $t$ be $T$ divided by $A_q$.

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

- Eq. (35) is the smallest bound (Sharp Upper Bound) when $B_\mu$, $`B_{\sigma^2}`$ and $A_q$ are all that is given. The general definition and examples of a Sharp Upper Bound are in [Sharp Upper Bound Quick Start](../../Sharp-Upper-Bound/sharp-upper-bound-quick-start-ko.md) (Korean).
- Setting $T = D^{(b)}$ gives the largest common bounds that guarantee $D^{(p)} \le D^{(b)}$, from Eqs. (27) and (28) for Eq. (23), or from Eq. (37) for Eq. (35).
- For $`B_{\sigma^2} \ge 1`$, the right-hand sides of Eqs. (23) and (35) are both at least $A_q$.

### 6.8 NU Accuracy Improvement 🥑

#### What

**When the over-dispersion of the Proposed Model is reduced so that its standard deviation ratio falls to $\kappa$, the NU Upper Bound is $T(\kappa)$ of Eq. (41).** The standard deviation ratio is the standard deviation of $`\hat{\sigma}_i^{(p)}`$ over the $M$ wafers divided by that of $`\sigma_i`$. Its current value is $`\kappa^{(p)}`$ of Eq. (39), and a value above 1 is over-dispersion.

- Every $`\hat{\sigma}_i^{(p)}`$ is assumed to move toward their mean by the same factor $`\kappa / \kappa^{(p)}`$. The mean of $`\hat{\sigma}_i^{(p)}`$ and the mean thickness RPEs do not change.
- This assumption is this document's own proposal and has no source in the literature. It is a virtual condition for computing $T(\kappa)$, not a method of improving a model.
- The ranges are $`\kappa^{(p)} \gt 0`$, $`0 \le \kappa \le \kappa^{(p)}`$ and $`\lvert e_{\mu,i}^{(p)} \rvert \lt 1`$, and the $`\sigma_i`$ are not all equal.

#### How

Eq. (38) is the mean of $`\hat{\sigma}_i^{(p)}`$. Its second equality solves Eq. (16) for $`\hat{\sigma}_i^{(p)}`$.

<a id="eq-38"></a>

```math
\bar{\hat{\sigma}}^{(p)} := \frac{1}{M} \sum_{i=1}^{M} \hat{\sigma}_i^{(p)} = \frac{1}{M} \sum_{i=1}^{M} \sigma_i \left( 1 + e_{\sigma,i}^{(p)} \right) \hspace{19em} (38)
```

Eq. (39) is the current standard deviation ratio, where $\bar{\sigma}$ is the mean of $`\sigma_i`$.

<a id="eq-39"></a>

```math
\kappa^{(p)} := \sqrt{\frac{\sum_{i=1}^{M} \left( \hat{\sigma}_i^{(p)} - \bar{\hat{\sigma}}^{(p)} \right)^2}{\sum_{i=1}^{M} \left( \sigma_i - \bar{\sigma} \right)^2}} \hspace{19em} (39)
```

Scaling the distance of $`\hat{\sigma}_i^{(p)}`$ from the mean by $`\kappa / \kappa^{(p)}`$ and putting the result into Eq. (16) gives Eq. (40), the standard deviation RPE at the ratio $\kappa$.

<a id="eq-40"></a>

```math
e_{\sigma,i}(\kappa) := \frac{1}{\sigma_i} \left[ \bar{\hat{\sigma}}^{(p)} + \frac{\kappa}{\kappa^{(p)}} \left( \sigma_i \left( 1 + e_{\sigma,i}^{(p)} \right) - \bar{\hat{\sigma}}^{(p)} \right) \right] - 1 \hspace{19em} (40)
```

With $`\lvert e_{\sigma,i}(\kappa) \rvert`$ and $`\lvert e_{\mu,i}^{(p)} \rvert`$ as $`B_{\sigma,i}`$ and $`B_{\mu,i}`$ in Eq. (33), the $q$ quantile of Eq. (34) becomes Eq. (41).

<a id="eq-41"></a>

```math
T(\kappa) := Q_q \left( {\left\lbrace NU_{i,\mathrm{true}}\, \frac{\left| e_{\sigma,i}(\kappa) \right| + \left| e_{\mu,i}^{(p)} \right|}{1 - \left| e_{\mu,i}^{(p)} \right|} \right\rbrace}_{i=1}^{M} \right) \hspace{19em} (41)\ \text{📌}
```

#### Interpretation

- $T(\kappa)$ is an upper bound on $D^{(p)}$ at the standard deviation ratio $\kappa$ and can serve as the target maximum $T$. The GMI is then $D^{(b)} - T(\kappa)$ by Eq. (30).
- At $`\kappa = \kappa^{(p)}`$, $T(\kappa)$ equals $A$ with the current RPE sizes of the Proposed Model as the wafer-wise bounds.
- A smaller $\kappa$ does not always give a smaller $T(\kappa)$. On a wafer where $`\hat{\sigma}_i^{(p)}`$ equals $`\sigma_i`$ but differs from the mean, moving toward the mean increases the size of the standard deviation RPE.
- Even at $\kappa = 1$, the difference between the mean of $`\hat{\sigma}_i^{(p)}`$ and $\bar{\sigma}$ remains, so $T(\kappa)$ is not guaranteed to reach 0.

## 7. Worked Example

The purpose of this example is to work through the three Goals of [Section 1](#1-purpose) on a small data set. The numbers below are those of the Goals.

1. Judge the improvement of the Proposed Model by the NU APE $q$ quantile ([7.1](#71-model-improvement)).
2. Split that improvement into the effects of the Between-Wafer factor, the Within-Wafer factor and their interaction, and compare them ([7.2](#72-improvement-factor-decomposition)).
3. Check with the NU Upper Bound and the GMI whether the target maximum and the improvement are guaranteed ([7.3](#73-nu-upper-bound-and-gmi)).

Five wafers ($M = 5$) and $q = 0.95$ follow the calculation of Section 6. The RPEs are values chosen to show the calculation, and the P95 of five wafers illustrates the procedure; it is not a statistically stable model evaluation.

Table 8. Example wafers

| $i$ | $NU_{i,\mathrm{true}}$ (%) | $e_{\mu,i}^{(b)}$ | $e_{\sigma,i}^{(b)}$ | $e_{\mu,i}^{(p)}$ | $e_{\sigma,i}^{(p)}$ |
| :-: | :------------------------: | :---------------: | :------------------: | :---------------: | :------------------: |
| 1   | 3                          | 0.02              | 0.2                  | 0.01              | 0.05                 |
| 2   | 2.5                        | -0.01             | -0.15                | 0                 | -0.04                |
| 3   | 4                          | 0.03              | 0.1                  | 0.02              | 0.06                 |
| 4   | 3.5                        | 0                 | 0.25                 | 0.01              | 0.08                 |
| 5   | 2                          | -0.02             | -0.1                 | -0.01             | 0.02                 |

Eq. (18) gives the NU APEs of the four combinations in Table 9 below. The last row is $D_{uv}$ of Eq. (19).

Table 9. NU APEs of the four cases (%p)

| $i$      | $E_{00,i}$ | $E_{10,i}$ | $E_{01,i}$ | $E_{11,i}$ |
| :------: | :--------: | :--------: | :--------: | :--------: |
| 1        | 0.5294     | 0.5644     | 0.08824    | 0.1188     |
| 2        | 0.3535     | 0.375      | 0.07576    | 0.1        |
| 3        | 0.2718     | 0.3137     | 0.1165     | 0.1569     |
| 4        | 0.875      | 0.8317     | 0.28       | 0.2426     |
| 5        | 0.1633     | 0.1818     | 0.08163    | 0.06061    |
| $D_{uv}$ | 0.8059     | 0.7782     | 0.2473     | 0.2254     |

- For $Q_{0.95}$, the equation of [Section 3](#3-notation) gives $h = (5 - 1) \times 0.95 + 1 = 4.8$, so the quantile interpolates 0.8 of the way from the fourth to the fifth sorted value: $D_{00} = 0.5294 + 0.8 \times (0.875 - 0.5294) = 0.8059$ %p.
- $E_{00,1}$ is $3 \times \lvert 0.2 - 0.02 \rvert / 1.02 = 0.5294$ %p.

### 7.1 Model Improvement

The NU APE $q$ quantile falls by 72.03 %, from 0.8059 to 0.2254 %p, so $\Delta D \lt 0$ and by Table 3 the Proposed Model is improved.

Case 00 is the Baseline Model and Case 11 the Proposed Model, so $D^{(b)} = D_{00}$ and $D^{(p)} = D_{11}$. These two values of Table 9 give $\Delta D$ and $R$ of Section 6.3 in Table 10 below.

Table 10. Model improvement of the example (%p except $R$)

| $D^{(b)}$ | $D^{(p)}$ | $\Delta D$ | $R$ (%) |
| :-------: | :-------: | :--------: | :-----: |
| 0.8059    | 0.2254    | -0.5805    | 72.03   |

### 7.2 Improvement Factor Decomposition

Most of the improvement is the effect of the Within-Wafer factor: $I_\sigma$ is 0.5586 %p, about 20 times the 0.02766 %p of $I_\mu$.

The four $D_{uv}$ in the last row of Table 9 give the effects of Section 6.4 in Table 11 below.

Table 11. Factor effects of the example (%p)

| $I_\mu$ | $I_\sigma$ | $I_{\mathrm{interaction}}$ | $I_{\mathrm{combined}}$ |
| :-----: | :--------: | :------------------------: | :---------------------: |
| 0.02766 | 0.5586     | -0.005796                  | 0.5805                  |

- The three effects add up to $I_{\mathrm{combined}}$: $0.02766 + 0.5586 - 0.005796 = 0.5805$ %p.
- Wafer 4's error drops from 0.875 to 0.8317 %p in Case 10, where only the Between-Wafer factor changes, while those of wafers 1, 2, 3 and 5 rise. Wafer 1 has $e_{\sigma,1} - e_{\mu,1} = 0.18$ in the Baseline, and in Case 10, where $e_{\mu,1}$ drops from 0.02 to 0.01, that difference grows to 0.19.

### 7.3 NU Upper Bound and GMI

Both the target maximum $T = 0.5$ %p and the improvement are guaranteed: the Proposed Model is within the two RPE bounds, and $`I_{\mathrm{min}}`$ is positive at 0.481 %p.

The accuracy specification that guarantees a target $T = 0.5$ %p is set from the true NU of Table 8. $Q_{0.95}$ of the true NU is 3.9 %, interpolated at 0.8 between the fourth sorted value 3.5 % and the fifth 4 %. With $B_\mu = 0.02$, the largest $B_\sigma$ by Eq. (27) is $0.5 \times 0.98 / 3.9 - 0.02 = 0.1056$, and Eq. (28) gives $`B_{\sigma^2,\mathrm{max}} = 0.2001`$. The calculations below use the unrounded value. $B_\sigma$ and $`B_{\sigma^2}`$ are set to these largest values. $B_\mu = 0.02$ is within $T / (A_q + T) = 0.5 / 4.4 = 0.1136$, so a $B_\sigma$ that satisfies Eq. (27) exists.

Table 12. Error bound check of the example models ($B_\mu = 0.02$, $B_\sigma = 0.1056$)

| Model    | Max $\lvert e_{\mu,i} \rvert$ | Max $\lvert e_{\sigma,i} \rvert$ | Within both bounds | $D^{(m)}$ (%p) |
| :------: | :---------------------------: | :------------------------------: | :----------------: | :------------: |
| Baseline | 0.03                          | 0.25                             | No                 | 0.8059         |
| Proposed | 0.02                          | 0.08                             | Yes                | 0.2254         |

- The $D^{(m)}$ column is the $q$ quantile ([Eq. (12)](#eq-12), $q = 0.95$) of the NU APE $\lvert NU_{i,\mathrm{pred}}^{(m)} - NU_{i,\mathrm{true}} \rvert$ over the wafers.
- The Proposed Model is within both bounds. Eq. (23) guarantees $D^{(p)} \le 0.5$ %p, and the actual $D^{(p)}$ is 0.2254 %p. The largest magnitude of its variance RPE, 0.1664, is also within $B_{\sigma^2} = 0.2001$.
- Putting the unrounded $`B_{\sigma^2}`$ directly into Eq. (35) gives $D^{(p)} \le 0.4804$ %p, a smaller bound than 0.5 %p of Eq. (23).
- Eq. (37) starts directly from $T = 0.5$ %p. With $t = 0.5 / 3.9 = 0.1282$, the over-prediction value is $0.98^2 \times (1 + t)^2 - 1 = 0.2224$ and the under-prediction value is $1 - 1.02^2 \times (1 - t)^2 = 0.2093$. The smaller one, $`B_{\sigma^2,\mathrm{max}} = 0.2093`$, is larger than 0.2001 of Eq. (28).
- The Baseline Model exceeds both bounds: its largest mean thickness RPE size, 0.03, is above $B_\mu = 0.02$, and its largest standard deviation RPE size, 0.25, is above $B_\sigma = 0.1056$. $D^{(b)}$ is 0.8059 %p, above the target.

The GMI comes from wafer-wise bounds. Table 13 below takes the RPE sizes of the Proposed Model on each wafer in Table 8 as the bounds $`B_{\mu,i}`$ and $`B_{\sigma,i}`$, with $A_i$ from Eq. (33). The last row is $Q_{0.95}$ of the true NU, $A_i$ and $E_i^{(p)}$.

Table 13. Wafer-wise bounds of the example

| $i$        | $NU_{i,\mathrm{true}}$ (%) | $B_{\mu,i}$ | $B_{\sigma,i}$ | $A_i$ (%p) | $E_i^{(p)}$ (%p) |
| :--------: | :------------------------: | :---------: | :------------: | :--------: | :--------------: |
| 1          | 3                          | 0.01        | 0.05           | 0.1818     | 0.1188           |
| 2          | 2.5                        | 0           | 0.04           | 0.1        | 0.1              |
| 3          | 4                          | 0.02        | 0.06           | 0.3265     | 0.1569           |
| 4          | 3.5                        | 0.01        | 0.08           | 0.3182     | 0.2426           |
| 5          | 2                          | 0.01        | 0.02           | 0.06061    | 0.06061          |
| $Q_{0.95}$ | 3.9                        | -           | -              | 0.3249     | 0.2254           |

- $A_4$ is $3.5 \times (0.08 + 0.01) / (1 - 0.01) = 0.3182$ %p. $A$ of Eq. (34) is 0.3249 %p, interpolated at 0.8 between the fourth sorted value 0.3182 and the fifth 0.3265.
- $E_i^{(p)}$ is at most $A_i$ on every wafer.

Table 14 below compares $`I_{\mathrm{min}}`$ from Eq. (30) and the lower bound of $R$ from Eq. (32) with the actual values.

Table 14. GMI of the example ($D^{(b)} = 0.8059$ %p)

| $A$ (%p) | $I_{\mathrm{min}}$ (%p) | Lower bound of $R$ (%) | $I_{\mathrm{combined}}$ (%p) | $R$ (%) |
| :------: | :---------------------: | :--------------------: | :--------------------------: | :-----: |
| 0.3249   | 0.481                   | 59.69                  | 0.5805                       | 72.03   |

- $`I_{\mathrm{min}}`$ is positive, so by Table 7 the improvement of the Proposed Model is guaranteed.
- The actual $`I_{\mathrm{combined}}`$ (Table 11) and $R$ (Table 10) are above their lower bounds.
- The bounds come from the RPEs of the finished Proposed Model, so Table 14 is a check of the calculation, not an advance guarantee.

## 8. Application

- Judging a model improvement needs the predictions of both models and the measurements at the same measurement sites of the same sample wafers ([Section 4](#4-assumptions)). Setting an accuracy specification in advance does not need the predictions of the Proposed Model.
- When only the Within-Wafer factor is improved, there is a reduction rate of the standard deviation RPE that minimizes $D^{(p)}$, and it may depend on $q$. The calculation is in [Appendix D](#appendix-d-effect-of-within-wafer-improvement-on-the-nu-ape-quantile).
- The effects of the factor combinations are effects of virtual combinations ([Section 4](#4-assumptions)), so before fixing the direction of an actual improvement, retrain a model with that factor changed and check its $D^{(p)}$.
- The data needed for an accuracy specification depend on the goal. A specification that guarantees a target maximum for the $q$ quantile of the NU APEs needs only the true NU: Eq. (27) gives $B_\sigma$, and Eq. (28) or Eq. (37) gives $`B_{\sigma^2}`$ ([6.5](#65-nu-upper-bound), [6.7](#67-nu-upper-bound-from-the-variance-rpe)). One that also guarantees improvement needs $D^{(b)}$ of the Baseline Model as well, and the GMI gives the smallest improvement it guarantees ([6.6](#66-guaranteed-minimum-improvement-gmi)).
- An application of this method to the development of a thickness model for semiconductor wafers is [NU Prediction Model Improvement: Case Study](nu-prediction-model-improvement-case-study-ko.md) (Korean).

## References

<a id="ref-1"></a>
[1] Hyndman, R. J., & Fan, Y. (1996). [Sample Quantiles in Statistical Packages](https://doi.org/10.1080/00031305.1996.10473566). *The American Statistician*, 50(4), 361–365.<br>
<a id="ref-2"></a>
[2] Faraz, T., Knoops, H. C. M., Verheijen, M. A., van Helvoirt, C. A. A., Karwal, S., Sharma, A., Beladiya, V., Szeghalmi, A., Hausmann, D. M., Henri, J., Creatore, M., & Kessels, W. M. M. (2018). [Tuning Material Properties of Oxides and Nitrides by Substrate Biasing during Plasma-Enhanced Atomic Layer Deposition on Planar and 3D Substrate Topographies](https://doi.org/10.1021/acsami.8b00183). *ACS Applied Materials & Interfaces*, 10(15), 13158–13180.<br>
<a id="ref-3"></a>
[3] Guzey, K., Brechmann, N., Najafidehaghani, E., Gemming, T., Kaban, I., Schmickler, M., Glauber, J.-P., Hoffmann, V., Rogalla, D., Pérez, N., Parala, H., Nielsch, K., Schall-Giesecke, A. L., Devi, A., & Boysen, N. (2026). [Tunable Texture in ZnO Thin Films on 200 mm Wafers: Comparative Study of Zn(DMP)<sub>2</sub> and Diethylzinc Precursors for ALD](https://doi.org/10.1021/acsaelm.6c00358). *ACS Applied Electronic Materials*, 8(12), 4992–5006.<br>
<a id="ref-4"></a>
[4] yRocket. [Shapley Decomposition](https://github.com/ykim2718/Math/blob/main/Shapley-Decomposition/shapley-decomposition-ko.md). GitHub.<br>
<a id="ref-5"></a>
[5] Chu, S. (2014). [ALD Machines](https://doi.org/10.1007/978-1-4614-8054-9_9). In C. S. Hwang (Ed.), *Atomic Layer Deposition for Semiconductors* (pp. 241–255). Springer.<br>
<a id="ref-6"></a>
[6] Sumitomo Electric Industries. (2024). [Silicon Carbide Epitaxial Substrate, Method of Manufacturing Silicon Carbide Epitaxial Substrate, and Method of Manufacturing Silicon Carbide Semiconductor Device](https://patents.google.com/patent/US20240332364A1/en). US Patent Application 2024/0332364 A1.<br>
<a id="ref-7"></a>
[7] Coherent. (2023). [SiC Epitaxial Wafers](https://www.coherent.com/content/dam/coherent/site/en/resources/datasheet/materials/sic-epitaxy-wafer-ds.pdf#page=2). Datasheet, p. 2.<br>
<a id="ref-8"></a>
[8] Sumitomo Electric Industries. (2021). [Silicon Carbide Epitaxial Substrate and Method for Manufacturing Silicon Carbide Semiconductor Device](https://patents.google.com/patent/US11053607B2/en). US Patent 11,053,607 B2.<br>
<a id="ref-9"></a>
[9] C2MI. [SPT Micro AVP-8200 LSN](https://www.c2mi.ca/en/equipement/spts-avp-8200-lsn/).<br>
<a id="ref-10"></a>
[10] C2MI. [SPT Micro AVP-8200 TEOS](https://www.c2mi.ca/en/equipement/spts-avp-8200-teos/).<br>
<a id="ref-11"></a>
[11] C2MI. [SPT AVP-8200 ISDP](https://www.c2mi.ca/en/equipement/spts-avp-8200-isdp/).<br>
<a id="ref-12"></a>
[12] GSI. [UltraDep](https://www.giltech.com/GSI.htm).<br>
<a id="ref-13"></a>
[13] Tang, Z., Yu, P., Qi, Y., Wang, Z., Ning, J., & Ren, Z. (2026). [Preparation of High-Quality Low-Temperature PECVD Silicon Nitride Films: Effect of NH3 Precursor on Film Properties and RF Response Mechanism](https://doi.org/10.3390/coatings16060737). *Coatings*, 16(6), 737.<br>
<a id="ref-14"></a>
[14] Applied Materials. (2000). [Chamber Monitoring and Adjustment by Plasma RF Metrology](https://patents.google.com/patent/US6051284A/en). US Patent 6,051,284 A.<br>
<a id="ref-15"></a>
[15] Applied Materials. (2015). [Method for Ultra-Uniform Sputter Deposition Using Simultaneous RF and DC Power on Target](https://patents.google.com/patent/US8992741B2/en). US Patent 8,992,741 B2.<br>
<a id="ref-16"></a>
[16] Tokyo Electron. (2025). [Tokyo Electron IR Day](https://www.tel.com/ir/policy/mplan/i9nanv00000000ga-att/20250226_TELIRDay_E_rev.1_slide_r3.pdf#page=81). February 26, 2025, p. 81.<br>
<a id="ref-17"></a>
[17] Canon Anelva. [FC7100](https://manuals.plus/m/0e2d949375912dd1171b785a12969ce657ec9ca77489373fbcfdd8d8be98d403.pdf#page=18).<br>
<a id="ref-18"></a>
[18] Evatec. [Power ICs: New Cu Frontside Processes on 300mm](https://evatecnet.com/media/pr5ijeoi/evatec-layers-8-sap-power-frontsidecopper-sp.pdf#page=2). *LAYERS*, 8.<br>
<a id="ref-19"></a>
[19] National NanoFab Center. [Purchase requirement for Ti and Ni PVD equipment](https://www.nnfc.re.kr/thumbnail/viewer/1792317505314/index.html).<br>
<a id="ref-20"></a>
[20] Indian Institute of Science. (2025). [Request for Quotation for Sputtering System](https://www.iisc.ac.in/wp-content/uploads/2025/08/IISc-RFQ-Sputter-system_Global-Tender.pdf#page=12). Global Tender, p. 12, Item 34.<br>
<a id="ref-21"></a>
[21] Tanaka, K., et al. (2023). [Platinum-Based Sputtering Target, and Method for Producing the Same](https://patents.google.com/patent/US20230407459A1/en). US Patent Application 2023/0407459 A1.<br>
<a id="ref-22"></a>
[22] International Technology Roadmap for Semiconductors. (2007). [Front End Processes](https://www.semiconductors.org/wp-content/uploads/2018/08/2007FEP.pdf). *2007 Edition*.<br>
<a id="ref-23"></a>
[23] Gumpher, J., Bather, W. A., & Wedel, D. (2003). [LPCVD silicon nitride uniformity improvement using adaptive real-time temperature control](https://doi.org/10.1109/TSM.2002.807741). *IEEE Transactions on Semiconductor Manufacturing*, 16(1), 26–35.<br>
<a id="ref-24"></a>
[24] de Rouffignac, P. (2013). [CVD-11 TEOS Furnace SiO<sub>2</sub> Process](https://cns1.rc.fas.harvard.edu/facilities/docs/CVD-11%20TEOS-%20SiO2%20Process.pdf#page=3). Harvard CNS, p. 3.<br>
<a id="ref-25"></a>
[25] Lin, K., Li, X., Hu, Z., Chen, C., & Sun, J. (2026). [Improvement of Thickness Uniformity and Surface Roughness in PECVD SiN Waveguides](https://doi.org/10.1109/CSTIC68613.2026.11537473). *2026 Conference of Science and Technology of Integrated Circuits (CSTIC)*, 1–3.<br>
<a id="ref-26"></a>
[26] Doko, S., Matsui, N., Irisawa, T., Tsunekawa, K., Okamoto, K., & Funakubo, H. (2027). [40 nm-thick Pt/(Al<sub>0.9</sub>Sc<sub>0.1</sub>)N/Pt ferroelectric capacitor stacks for logic-embedded memory on 300 mm Si with wafer-scale uniformity and process stability](https://doi.org/10.1016/j.mee.2026.112496). *Microelectronic Engineering*, 307, 112496.<br>
<a id="ref-27"></a>
[27] Senzaki, Y., Barelli, C., Teasdale, D., Sisson, J., & Herring, R. (2001). [Single-wafer furnace RTCVD for silicon oxide, nitride, and oxynitride thin films](https://doi.org/10.1109/RTP.2001.1013766). *9th International Conference on Advanced Thermal Processing of Semiconductors, RTP 2001*, 197–200.

---

## Appendix A. Terminology

### A.1 Glossary

- **APC**: Process control that adjusts the conditions of the next process from measurements.
- **APE**: the absolute difference between the predicted value and the measured value.
- **Baseline Model**: the prediction model fixed as the reference of the comparison.
- **Between-Wafer**: variation between wafers. The component in which the mean thickness $\mu_i$ of each wafer changes with $i$.
- **EOT**: the thickness of a SiO<sub>2</sub> film with the same capacitance per unit area.
- **GMI**: $`I_{\mathrm{min}} = D^{(b)} - A`$ of Eq. (30). It is the lower bound on the combined improvement effect $`I_{\mathrm{combined}}`$ guaranteed by a Proposed Model that satisfies the RPE bounds specified for each wafer, and the name is given by this document.
- **NU**: The thickness standard deviation of a wafer divided by its mean thickness, multiplied by 100 when written in percent.
- **NU Upper Bound**: the right-hand side of Eq. (23). It is the upper bound of the $q$ quantile $D^{(m)}$ of the NU APEs, and the name is given by this document. Taken directly from the bound on the variance RPE, it is the right-hand side of Eq. (35), and from wafer-wise RPE bounds it is $A$ of Eq. (34).
- **over-dispersion**: the state in which the standard deviation of $`\hat{\sigma}_i^{(p)}`$ over the wafers is larger than that of $`\sigma_i`$, that is, $`\kappa^{(p)} \gt 1`$ in Eq. (39).
- **Proposed Model**: the prediction model compared with the Baseline Model.
- **RPE**: the difference of the predicted value minus the measured value, divided by the measured value.
- **Shapley decomposition**: a method that splits a change made by several factors together into factor contributions, each the average of its marginal contributions over all orders of adding the factors [[4](#ref-4)]. Its use in this document is in [Appendix C](#appendix-c-shapley-contributions-of-the-improvement-factors).
- **Sharp Upper Bound**: an upper bound that holds in every case allowed by the given conditions and is reached with equality in one of them, so it cannot be lowered.
- **Within-Wafer**: variation within a wafer. The spatial variation component $s_{ij}$ that changes with the measurement site $j$.

### A.2 Abbreviations

- **ALD**: atomic layer deposition
- **APC**: advanced process control
- **APE**: absolute prediction error
- **CVD**: chemical vapor deposition
- **EOT**: equivalent oxide thickness
- **GMI**: Guaranteed Minimum Improvement
- **ITRS**: International Technology Roadmap for Semiconductors
- **LPCVD**: low-pressure chemical vapor deposition
- **NU**: Non-Uniformity
- **PECVD**: plasma-enhanced chemical vapor deposition
- **PVD**: physical vapor deposition
- **RPE**: relative prediction error
- **RTCVD**: rapid thermal chemical vapor deposition
- **TEOS**: tetraethyl orthosilicate
- **WIWNU**: Within-Wafer Non-Uniformity

### A.3 Symbol Pronunciation

- $\hat{y}$: read "y hat" in English and "와이 햇" in Korean.
- $\bar{\sigma}$: read "sigma bar" in English and "시그마 바" in Korean.
- $B_\mu$: read "B mu" in English and "비 뮤" in Korean.
- $B_\sigma$: read "B sigma" in English and "비 시그마" in Korean.
- $B_{\sigma^2}$: read "B sigma squared" in English and "비 시그마 제곱" in Korean.
- $\sum$: read "sum" in English and "시그마" in Korean.
- $\phi$: read "phi" in English and "파이" in Korean.
- $\kappa$: read "kappa" in English and "카파" in Korean.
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

If no wafer value increases, $Q_q$ does not increase. Applying $Q_q$ to both sides of Eq. (B6) and taking the common factor of the right-hand side out of $Q_q$ by positive homogeneity $Q_q(cX) = c\, Q_q(X)$ ($c \ge 0$), Eq. (B7) below holds, which is Eq. (23).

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

With the wafer-wise bounds $`B_{\mu,i}`$ and $`B_{\sigma,i}`$, the inequalities from Eq. (B4) to Eq. (B6) hold on each wafer with $B_\mu$ and $B_\sigma$ replaced by $`B_{\mu,i}`$ and $`B_{\sigma,i}`$, so $E_i^{(p)}$ is at most $A_i$ of Eq. (33). Applying $Q_q$ to both sides gives Eq. (B10) below, which is Eq. (29).

<a id="eq-b10"></a>

```math
D^{(p)} = Q_q \left( {\lbrace E_i^{(p)} \rbrace}_{i=1}^{M} \right) \le Q_q \left( {\lbrace A_i \rbrace}_{i=1}^{M} \right) = A \hspace{19em} (B10)
```

- If $`B_{\mu,i} \le B_\mu`$ and $`B_{\sigma,i} \le B_\sigma`$ on every wafer, $A_i$ is at most the right-hand side of Eq. (B6). Applying $Q_q$ to both sides, $A$ is at most the right-hand side of Eq. (B7).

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

### B.4 GMI Comparison: Variance RPE versus Standard Deviation RPE

**From the same bound on the variance RPE, the GMI obtained directly from the variance RPE is larger than or equal to the GMI obtained by converting to the standard deviation RPE.** When the two bounds are set separately to the sizes of their own RPEs, neither GMI is always the larger.

Set the bound on the variance RPE of wafer $i$ as $`\lvert e_{\sigma^2,i}^{(p)} \rvert \le B_{\sigma^2,i}`$ and obtain $`B_{\sigma,i}`$ from Eq. (26). The comparison of Eqs. (B12) and (B7) holds on each wafer, so the two bounds divided by $`NU_{i,\mathrm{true}}`$ satisfy Eq. (B15) below.

<a id="eq-b15"></a>

```math
\max \left\lbrace \frac{\sqrt{1 + B_{\sigma^2,i}}}{1 - B_{\mu,i}} - 1,\ 1 - \frac{\sqrt{\max(1 - B_{\sigma^2,i},\, 0)}}{1 + B_{\mu,i}} \right\rbrace \le \frac{B_{\sigma,i} + B_{\mu,i}}{1 - B_{\mu,i}} \hspace{19em} (B15)
```

Multiplying both sides of Eq. (B15) by $`NU_{i,\mathrm{true}}`$ gives upper bounds on the NU APE of wafer $i$. The left-hand product is the bound obtained directly from the variance RPE, written $`A_{\sigma^2,i}`$, and the right-hand product is the bound from the standard deviation RPE, written $`A_{\sigma,i}`$. $`A_{\sigma,i}`$ is $A_i$ of Eq. (33).

<a id="eq-b16"></a>

```math
A_{\sigma^2,i} \le A_{\sigma,i} \hspace{19em} (B16)
```

If no wafer value increases, $Q_q$ does not increase. Applying $Q_q$ to both sides of Eq. (B16) therefore gives Eq. (B17) below. $A_\sigma$ at the right end is $A$ of Eq. (34).

<a id="eq-b17"></a>

```math
A_{\sigma^2} := Q_q \left( {\lbrace A_{\sigma^2,i} \rbrace}_{i=1}^{M} \right) \le Q_q \left( {\lbrace A_{\sigma,i} \rbrace}_{i=1}^{M} \right) = A_\sigma \hspace{19em} (B17)
```

$D^{(b)}$ is the same in both cases. Subtracting the two values of Eq. (B17) from $D^{(b)}$ reverses the inequality, and the two results are the respective GMIs. $`I_{\mathrm{min},\sigma}`$ at the right end is $`I_{\mathrm{min}}`$ of Eq. (30).

<a id="eq-b18"></a>

```math
I_{\mathrm{min},\sigma^2} := D^{(b)} - A_{\sigma^2} \ge D^{(b)} - A_\sigma = I_{\mathrm{min},\sigma} \hspace{19em} (B18)
```

Eq. (B12) gives $`E_i^{(p)} \le A_{\sigma^2,i}`$, so $`D^{(p)} \le A_{\sigma^2}`$. $`I_{\mathrm{min},\sigma^2}`$ is therefore also a lower bound on $`I_{\mathrm{combined}}`$.

- Eq. (B15) holds with equality when $`B_{\mu,i} = 0`$, $`B_{\sigma^2,i} = 0`$ or $`B_{\sigma^2,i} \ge 3`$. The two GMIs are equal if equality holds on every wafer, and the GMI from the variance RPE is larger if equality holds on no wafer.
- Eq. (B15) may fail when $`B_{\sigma,i}`$ and $`B_{\sigma^2,i}`$ are set separately to the sizes of their own RPEs. Table B1 below gives an example.

Table B1. Upper bound on the NU APE divided by $`NU_{i,\mathrm{true}}`$ ($`B_{\mu,i} = 0.02`$)

| $`e_{\sigma,i}^{(p)}`$ | $`B_{\sigma,i}`$ | $`B_{\sigma^2,i}`$ | Value from the standard deviation RPE | Value from the variance RPE | Result                                                    |
| :--------------------: | :--------------: | :----------------: | :-----------------------------------: | :-------------------------: | :-------------------------------------------------------: |
| -0.1                   | 0.1              | 0.19               | 0.1224                                | 0.1176                      | $`I_{\mathrm{min},\sigma^2} \gt I_{\mathrm{min},\sigma}`$ |
| 0.1                    | 0.1              | 0.21               | 0.1224                                | 0.1286                      | $`I_{\mathrm{min},\sigma^2} \lt I_{\mathrm{min},\sigma}`$ |

- The two values are the right-hand and left-hand sides of Eq. (B15). When every wafer has the same bounds, $A$ is this value times $A_q$, so the smaller value gives the larger GMI.
- On a wafer whose standard deviation is under-predicted, $`B_{\sigma,i}`$ from Eq. (26) equals the size of the standard deviation RPE, so Eq. (B15) holds.
- On a wafer whose standard deviation is over-predicted, $`B_{\sigma,i}`$ from Eq. (26) can be larger than the size of the standard deviation RPE, because the bound 0.21 on the variance RPE also allows an under-prediction of the same size.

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

The Shapley decomposition [[4](#ref-4)] splits the change $D^{(m)}$ from the true values to model $m$ between the two factors. Each contribution is the average of the marginal contributions over the two orders of adding the factors.

<a id="eq-c3"></a>

```math
\phi_\mu^{(m)} := \frac{1}{2}\left[ D_\mu^{(m)} + \left( D^{(m)} - D_\sigma^{(m)} \right) \right] \hspace{19em} (C3)
```

<a id="eq-c4"></a>

```math
\phi_\sigma^{(m)} := \frac{1}{2}\left[ D_\sigma^{(m)} + \left( D^{(m)} - D_\mu^{(m)} \right) \right] \hspace{19em} (C4)
```

- The two contributions add up to $D^{(m)}$, and the interaction effect $D^{(m)} - D_\mu^{(m)} - D_\sigma^{(m)}$ of the two factors is split in half [[4](#ref-4)].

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

## Appendix D. Effect of Within-Wafer Improvement on the NU APE Quantile

In a virtual scenario where only the Within-Wafer prediction is improved, this appendix sets the relation between the reduction rate of the standard deviation RPE and the improvement of the $q$ quantile of the NU APEs $D^{(p)} = Q_q(\lbrace E_i^{(p)} \rbrace)$.

### D.1 Notation and Assumptions

Table D1. Symbols of Appendix D

| Symbol                | Meaning                                                                              |
| :-------------------: | :----------------------------------------------------------------------------------: |
| $e_{\mu,i}$           | mean thickness RPE of wafer $i$ (common to both models)                              |
| $e_{\sigma,i}^{(b)}$  | Baseline standard deviation RPE of wafer $i$                                         |
| $e_{\sigma,i}^{(p)}$  | Proposed standard deviation RPE of wafer $i$                                         |
| $R_\sigma$            | reduction rate of the standard deviation RPE (common to all wafers)                  |
| $k_i$                 | error ratio $e_{\mu,i} / e_{\sigma,i}^{(b)}$ of wafer $i$                            |
| $R_{\sigma,i}^{\ast}$ | $R_\sigma$ that minimizes the NU APE of wafer $i$                                    |
| $R_{\sigma,q}^{\ast}$ | $R_\sigma$ that minimizes $D^{(p)}$ under wafer-dependent $k_i$                      |
| $m_\mu$               | mean of the distribution of $e_{\mu,i}$ of the Baseline Model                        |
| $s_\mu$               | standard deviation of the distribution of $e_{\mu,i}$ of the Baseline Model          |
| $m_\sigma$            | mean of the distribution of $e_{\sigma,i}^{(b)}$ of the Baseline Model               |
| $s_\sigma$            | standard deviation of the distribution of $e_{\sigma,i}^{(b)}$ of the Baseline Model |

- An improvement scenario with a fixed mean thickness RPE is assumed.

<a id="eq-d1"></a>

```math
e_{\mu,i}^{(p)} = e_{\mu,i}^{(b)} = e_{\mu,i} \hspace{19em} (D1)
```

- The same $R_\sigma$ applies to every wafer; this is a virtual scenario, not guaranteed to hold for an actual model. If the reduction rate differs by wafer, put the wafer-level rates into Eq. (D4) and compute $Q_q$.
- The standard deviation RPE does not switch to the opposite sign ($0 \le R_\sigma \le 1$).
- $D^{(b)} \gt 0$. D.4, which uses $k_i$, also needs $e_{\sigma,i}^{(b)} \ne 0$.
- A better prediction of the standard deviation does not guarantee a better prediction of the whole Within-Wafer spatial variation component.

### D.2 Standard Deviation Prediction Error Reduction

On a wafer with $e_{\sigma,i}^{(b)} \ne 0$, $R_\sigma$ is the reduction rate below.

<a id="eq-d2"></a>

```math
R_\sigma := 1 - \frac{\left| e_{\sigma,i}^{(p)} \right|}{\left| e_{\sigma,i}^{(b)} \right|} \hspace{19em} (D2)
```

The sign of the standard deviation RPE does not change ([D.1](#d1-notation-and-assumptions)), so solving Eq. (D2) for $e_{\sigma,i}^{(p)}$ gives the equation below. The improvement scenario uses it on wafers with $e_{\sigma,i}^{(b)} = 0$ as well.

<a id="eq-d3"></a>

```math
e_{\sigma,i}^{(p)} = (1 - R_\sigma)\, e_{\sigma,i}^{(b)}, \quad R_\sigma \in [0, 1] \hspace{19em} (D3)
```

At $R_\sigma = 0$, $e_{\sigma,i}^{(p)} = e_{\sigma,i}^{(b)}$, and by Eq. (D1) the mean thickness RPE is also the same, so the Proposed Model and the Baseline Model have the same wafer-level predictions of mean thickness, standard deviation and NU. The site-level thickness profiles $\hat{y}_{ij}^{(m)}$ need not be the same.

### D.3 NU APE as a Function of the Reduction Rate

Substituting Eqs. (D1) and (D3) into Eq. (17) makes the NU APE of wafer $i$ a function of $R_\sigma$.

<a id="eq-d4"></a>

```math
E_i(R_\sigma) = NU_{i,\mathrm{true}} \left| \frac{(1 - R_\sigma)\, e_{\sigma,i}^{(b)} - e_{\mu,i}}{1 + e_{\mu,i}} \right| \hspace{19em} (D4)
```

$E_i^{(b)} = E_i(0)$ and $E_i^{(p)} = E_i(R_\sigma)$, and wafers with $e_{\sigma,i}^{(b)} = 0$ are included. $D^{(b)}$ and $D^{(p)}$ follow from putting these two values into [Eq. (12)](#eq-12).

### D.4 Reduction Rate Minimizing the NU APE Quantile

If $k_i$ differs by wafer, the wafers may have different minimizers. $R_\sigma$ lies in $[0, 1]$, so the $R_\sigma$ that minimizes the error of wafer $i$ in Eq. (D4) is below.

<a id="eq-d5"></a>

```math
R_{\sigma,i}^{\ast} := \min\left( 1, \max(0, 1 - k_i) \right) \hspace{19em} (D5)
```

The smallest error is 0 only on wafers with $1 - k_i \in [0, 1]$. Then $D^{(p)}$ may not reach 0, $R$ generally differs from $R_\sigma$, and $R$ and the minimizer may depend on $q$ because a change of $q$ changes the wafer that sets $Q_q$. A general single closed form is hard to write, so the minimizer is defined below and approximated by a grid search over $R_\sigma$.

<a id="eq-d6"></a>

```math
R_{\sigma,q}^{\ast} = \underset{0 \le R_\sigma \le 1}{\mathrm{arg\,min}}\; D^{(p)} \hspace{19em} (D6)
```

Reducing the standard deviation RPE further therefore does not always reduce the $q$ quantile of the NU APEs. Plotting $D^{(p)}$ over $R_\sigma$ on a test dataset generated from assumed distributions gives Fig D1 below.

<img src="nu-prediction-model-improvement_fig/within-wafer-improvement.svg" width="700" style="max-width: 100%;" alt="Fig D1">

Fig D1. $q$ quantile of the NU APEs of the Proposed Model over the reduction rate $R_\sigma$

- The dashed line is $D^{(b)}$, and the arrow head touches the minimum of the Proposed Model at the approximation of $R_{\sigma,q}^{\ast}$ of Eq. (D6).
- The test dataset is wafers $i = 1, \dots, M$ ($M = 100$), with true NU drawn from the uniform distribution from 2 % to 4 % (seed 1).
- The Baseline Model's RPEs are drawn from $e_{\mu,i} \sim N(m_\mu, s_\mu^2)$ and $e_{\sigma,i}^{(b)} \sim N(m_\sigma, s_\sigma^2)$. $X_i \sim$ distribution means that each wafer draws its own value from the same distribution.
- The normal distributions are assumptions for illustration, with no measured basis. A normal distribution can give values of -1 or less, so an RPE of -1 or less is redrawn until it is greater than -1. This keeps the predicted mean thickness and the predicted standard deviation positive.
- The Proposed Model's RPEs follow Eqs. (D1) and (D3), so Fig D1 is a numerical result of the assumed improvement scenario, not a validation of an actual model.
- Fig D1 is computed by [src/within_wafer_improvement_figure.py](src/within_wafer_improvement_figure.py) in the same folder. Run it as `python3 src/within_wafer_improvement_figure.py --output-folder nu-prediction-model-improvement_fig`; it needs numpy and matplotlib. $R_{\sigma,q}^{\ast}$ is approximated by a search over $R_\sigma$ in steps of 0.1 %.
- The interactive chart that shows $D^{(p)}$ while sliders change $q$, $M$, the error distributions and $R_\sigma$ is [within-wafer-improvement](https://ykim2718.github.io/Math/Statistical%20Process%20Control/NU-Prediction-Model-Improvement/within-wafer-improvement.html). It draws its own random sample, so its values differ from Fig D1 for the same settings.

## Appendix E. NU Benchmarks

**In the surveyed literature, the thickness NU (1σ) in requirements and equipment specifications ranges from 0.5 % to 5 %, and 1 % appears most often.** This appendix lists the WIWNU of film thickness for PVD, CVD and ALD by process. The values are for NU itself, which differs from $T$, the target maximum of the NU APE $q$ quantile.

- **ALD**: the literature states a general industrial requirement of below 1 %.
- **PVD**: requirements of 1 % or less exist for advanced semiconductor processes, and commercial equipment reaches 0.5 %.
- **CVD**: equipment specifications range from 1 % to 2.5 % depending on material and process, and some processes have achieved below 1 %. Thickness specifications for SiC epitaxy are 3 % to 5 %.

### E.1 Industry Requirements and Equipment Specifications

Table E1 lists the requirements and equipment specifications.

Table E1. Industry requirements and equipment specifications by process

<table>
<thead>
<tr>
<th align="center">#</th>
<th align="center">Process</th>
<th align="center">NU (1σ)</th>
<th align="center">NU<br>Eq.</th>
<th align="center">Application / Specification</th>
<th align="center">Reference</th>
<th align="center">Year</th>
<th align="center" nowrap>Verified</th>
</tr>
</thead>
<tbody>
<tr>
<td align="center">1</td>
<td align="center" rowspan="2">ALD</td>
<td align="center" nowrap>&lt; 1 %</td>
<td align="center"></td>
<td align="center">General industrial ALD requirement</td>
<td align="center">

Chu, p. 242 [[5](#ref-5)]

</td>
<td align="center">2014</td>
<td align="center">✕</td>
</tr>
<tr>
<td align="center">2</td>
<td align="center" nowrap>&lt; 1 %</td>
<td align="center">Same</td>
<td align="center">General industrial process tolerance, depending on the application, citing Chu</td>
<td align="center">

Guzey et al., Section 2.1 [[3](#ref-3)]

</td>
<td align="center">2026</td>
<td align="center">△</td>
</tr>
<tr>
<td align="center">3</td>
<td align="center" rowspan="3">CVD (SiC Epitaxy)</td>
<td align="center">≤ 5 %, tighter target ≤ 2 %</td>
<td align="center">Same</td>
<td align="center">Design specification for SiC drift layer thickness, horizontal hot-wall CVD</td>
<td align="center">

Sumitomo Electric US20240332364A1 [[6](#ref-6)]

</td>
<td align="center">2024</td>
<td align="center">○</td>
</tr>
<tr>
<td align="center">4</td>
<td align="center" nowrap>3 %</td>
<td align="center">Same</td>
<td align="center">Standard product specification for N-type SiC epitaxial wafers, film thickness 5–30 μm</td>
<td align="center">

Coherent, p. 2 [[7](#ref-7)]

</td>
<td align="center">2023</td>
<td align="center">△</td>
</tr>
<tr>
<td align="center">5</td>
<td align="center">&lt; 5 %, preferred target &lt; 1 %</td>
<td align="center">Same</td>
<td align="center">Design specification for 4H-SiC epitaxial layer thickness, horizontal hot-wall CVD, edge exclusion 3 mm</td>
<td align="center">

Sumitomo Electric US11053607B2 [[8](#ref-8)]

</td>
<td align="center">2021</td>
<td align="center">○</td>
</tr>
<tr>
<td align="center">6</td>
<td align="center" rowspan="3">LPCVD</td>
<td align="center" nowrap>1 %</td>
<td align="center"></td>
<td align="center">Low-stress nitride</td>
<td align="center">

SPT AVP-8200 LSN [[9](#ref-9)]

</td>
<td align="center"></td>
<td align="center">○</td>
</tr>
<tr>
<td align="center">7</td>
<td align="center" nowrap>2.5 %</td>
<td align="center"></td>
<td align="center">TEOS oxide</td>
<td align="center">

SPT AVP-8200 TEOS [[10](#ref-10)]

</td>
<td align="center"></td>
<td align="center">○</td>
</tr>
<tr>
<td align="center">8</td>
<td align="center" nowrap>2.5 %</td>
<td align="center"></td>
<td align="center">In-situ doped polysilicon</td>
<td align="center">

SPT AVP-8200 ISDP [[11](#ref-11)]

</td>
<td align="center"></td>
<td align="center">○</td>
</tr>
<tr>
<td align="center">9</td>
<td align="center" rowspan="4">PECVD</td>
<td align="center" nowrap>1 %</td>
<td align="center"></td>
<td align="center">Typical performance</td>
<td align="center">

GSI UltraDep [[12](#ref-12)]

</td>
<td align="center"></td>
<td align="center">✕</td>
</tr>
<tr>
<td align="center">10</td>
<td align="center" nowrap>2 %</td>
<td align="center"></td>
<td align="center">Guaranteed performance</td>
<td align="center">

GSI UltraDep [[12](#ref-12)]

</td>
<td align="center"></td>
<td align="center">✕</td>
</tr>
<tr>
<td align="center">11</td>
<td align="center" nowrap>&lt; 2 %</td>
<td align="center">Same</td>
<td align="center">General customer specification for SiN films, 300 mm wafer, 49 measurement sites</td>
<td align="center">

Tang et al., Section 3.3 [[13](#ref-13)]

</td>
<td align="center">2026</td>
<td align="center">○</td>
</tr>
<tr>
<td align="center">12</td>
<td align="center" nowrap>≤ 1.5 %</td>
<td align="center">Same</td>
<td align="center">Industry acceptance level of the time for checking PECVD chamber alignment, 49 measurement sites</td>
<td align="center">

Applied Materials US6051284A [[14](#ref-14)]

</td>
<td align="center">2000</td>
<td align="center">○</td>
</tr>
<tr>
<td align="center">13</td>
<td align="center" rowspan="7">PVD</td>
<td align="center" nowrap>≤ 1 %</td>
<td align="center"></td>
<td align="center">Requirement for devices at 32 nm and below</td>
<td align="center">

Applied Materials [[15](#ref-15)]

</td>
<td align="center">2015</td>
<td align="center">△</td>
</tr>
<tr>
<td align="center">14</td>
<td align="center" nowrap>0.5 %</td>
<td align="center"></td>
<td align="center">LEXIA-EX equipment performance</td>
<td align="center">

Tokyo Electron, p. 81 [[16](#ref-16)]

</td>
<td align="center">2025</td>
<td align="center">○</td>
</tr>
<tr>
<td align="center">15</td>
<td align="center" nowrap>&lt; 1 %</td>
<td align="center"></td>
<td align="center">300 mm metal gate</td>
<td align="center">

Canon Anelva FC7100 [[17](#ref-17)]

</td>
<td align="center"></td>
<td align="center">✕</td>
</tr>
<tr>
<td align="center">16</td>
<td align="center" nowrap>&lt; 2.5 %</td>
<td align="center"></td>
<td align="center">300 mm WTi, thick Cu</td>
<td align="center">

Evatec CLUSTERLINE 300 [[18](#ref-18)]

</td>
<td align="center"></td>
<td align="center">○</td>
</tr>
<tr>
<td align="center">17</td>
<td align="center" nowrap>≤ 5 %</td>
<td align="center">Same</td>
<td align="center">Acceptance criterion for Ti and Ni sputtering equipment, 200 mm wafer, 49 measurement sites</td>
<td align="center">

National NanoFab Center [[19](#ref-19)]

</td>
<td align="center"></td>
<td align="center">✕</td>
</tr>
<tr>
<td align="center">18</td>
<td align="center" nowrap>&lt; 2.5 %</td>
<td align="center">Same</td>
<td align="center">Acceptance criterion for a sputtering system, 9 measurement sites on a wafer</td>
<td align="center">

Indian Institute of Science, p. 12 [[20](#ref-20)]

</td>
<td align="center">2025</td>
<td align="center">○</td>
</tr>
<tr>
<td align="center">19</td>
<td align="center" nowrap>≤ 3 %</td>
<td align="center">Same</td>
<td align="center">Acceptance criterion for a Pt sputtering target, 300 mm wafer, 30–50 measurement sites</td>
<td align="center">

Tanaka et al. [[21](#ref-21)]

</td>
<td align="center">2023</td>
<td align="center">○</td>
</tr>
<tr>
<td align="center">20</td>
<td align="center" rowspan="2">Not specified</td>
<td align="center" nowrap>&lt; 1.333 %</td>
<td align="center"></td>
<td align="center">Gate dielectric, EOT tolerance &lt; ±4 % (3σ) divided by 3</td>
<td align="center">

ITRS, Tables FEP4a and FEP4b [[22](#ref-22)]

</td>
<td align="center">2007</td>
<td align="center">○</td>
</tr>
<tr>
<td align="center">21</td>
<td align="center" nowrap>&lt; 1.667 %</td>
<td align="center"></td>
<td align="center">Flash interpoly dielectric, EOT tolerance &lt; ±5 % (3σ) divided by 3</td>
<td align="center">

ITRS, Table FEP7 [[22](#ref-22)]

</td>
<td align="center">2007</td>
<td align="center">○</td>
</tr>
</tbody>
</table>

Verified: ○ confirmed in the original, △ confirmed only in an abstract or an excerpt shown in search results, ✕ not confirmed.<br>
NU Eq.: "Same" means the definition of Eq. (9), and a blank means that the formula could not be confirmed.<br>
Year: the year of publication, and a blank means that no year could be confirmed for the source.

The source wording behind the values, by process:

- **ALD**: requirements stated at 1σ, directly comparable with NU of Eq. (9).
    - "Industrial processes typically permit a one-sigma (1σ) nonuniformity of less than 1%, depending on the application. Here, the 1σ nonuniformity is defined as the standard deviation divided by the mean film thickness." Guzey et al. [[3](#ref-3)]
    - "A typical one-sigma film thickness uniformity requirement for ALD is <1 %." Chu (Applied Materials Inc.), 9.1 Reactor Design Concepts [[5](#ref-5)]
- **Not specified**: 3σ tolerances of ITRS 2007, whose tables do not name the deposition process. This document obtained the values by dividing by 3.
    - "Thickness control EOT (% 3σ)", Table FEP4a and Table FEP4b [[22](#ref-22)]
    - "Flash interpoly dielectric thickness control EOT (% 3σ)", Table FEP7 [[22](#ref-22)]

### E.2 Reported Process Performance

Table E2 lists the values reported for actual processes.

Table E2. Reported process performance by process

<table>
<thead>
<tr>
<th align="center">#</th>
<th align="center">Process</th>
<th align="center">NU (1σ)</th>
<th align="center">NU<br>Eq.</th>
<th align="center">Film Material</th>
<th align="center">Reference</th>
<th align="center">Year</th>
<th align="center" nowrap>Verified</th>
</tr>
</thead>
<tbody>
<tr>
<td align="center">1</td>
<td align="center">ALD</td>
<td align="center" nowrap>0.7 %, 0.9 %</td>
<td align="center">Same</td>
<td align="center">ZnO</td>
<td align="center">

Guzey et al. [[3](#ref-3)]

</td>
<td align="center">2026</td>
<td align="center">✕</td>
</tr>
<tr>
<td align="center">2</td>
<td align="center" rowspan="2">LPCVD</td>
<td align="center" nowrap>0.79 %</td>
<td align="center"></td>
<td align="center">Si<sub>3</sub>N<sub>4</sub></td>
<td align="center">

Gumpher et al. [[23](#ref-23)]

</td>
<td align="center">2003</td>
<td align="center">△</td>
</tr>
<tr>
<td align="center">3</td>
<td align="center" nowrap>0.9 %</td>
<td align="center">Same</td>
<td align="center">TEOS SiO<sub>2</sub></td>
<td align="center">

Harvard CNS, p. 3 [[24](#ref-24)]

</td>
<td align="center">2013</td>
<td align="center">○</td>
</tr>
<tr>
<td align="center">4</td>
<td align="center">PECVD</td>
<td align="center" nowrap>&lt; 1 %</td>
<td align="center"></td>
<td align="center">SiN, 300 mm</td>
<td align="center">

Lin et al. [[25](#ref-25)]

</td>
<td align="center">2026</td>
<td align="center">✕</td>
</tr>
<tr>
<td align="center">5</td>
<td align="center">PVD</td>
<td align="center" nowrap>0.6 %</td>
<td align="center"></td>
<td align="center">AlScN</td>
<td align="center">

Doko et al. [[26](#ref-26)]

</td>
<td align="center">2027</td>
<td align="center">✕</td>
</tr>
<tr>
<td align="center">6</td>
<td align="center">RTCVD</td>
<td align="center" nowrap>&lt; 0.55 %</td>
<td align="center"></td>
<td align="center">Si<sub>3</sub>N<sub>4</sub></td>
<td align="center">

Senzaki et al. [[27](#ref-27)]

</td>
<td align="center">2001</td>
<td align="center">△</td>
</tr>
</tbody>
</table>

Verified: ○ confirmed in the original, △ confirmed only in an abstract or an excerpt shown in search results, ✕ not confirmed.<br>
NU Eq.: "Same" means the definition of Eq. (9), and a blank means that the formula could not be confirmed.<br>
Year: the year of publication, and a blank means that no year could be confirmed for the source.

- **Gumpher et al.**: 0.79 % is a long-term overall thickness uniformity over seven weeks, so it covers more than the variation within one wafer.
- **Harvard CNS**: 0.9 % is the average over 13 wafers from 5 depositions.

The following applies when reading both tables:

- $\sigma$ and $\mu$ are the standard deviation and the mean of the film thickness within a wafer.
- A blank NU Eq. means that the formula could not be confirmed directly in that source.
- Industry requirements, equipment specifications and achieved process values are kept apart.
- NU requirements vary with deposition method, film material, thickness, wafer size, measurement sites and edge exclusion.
- No single official NU target specification common to PVD, CVD and ALD was found.
- The two ITRS tables and the Tokyo Electron material do not state whether the value covers one wafer only or also the variation between wafers, so these values serve only as a reference.
- The Verified column shows whether the value was confirmed in the source: ○ confirmed in the original, △ confirmed only in an abstract or an excerpt shown in search results, ✕ not confirmed.
