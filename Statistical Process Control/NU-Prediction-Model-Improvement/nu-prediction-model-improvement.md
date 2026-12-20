# NU Prediction Model Improvement
Version 6 | Created: 2026-12-19 | Updated: 2026-12-19 23:30 CST

- [1. Purpose](#1-purpose)
- [2. Summary](#2-summary)
- [3. Notation](#3-notation)
    - [3.1 Symbols](#31-symbols)
    - [3.2 Assumptions](#32-assumptions)
- [4. Taxonomy and its Hierarchy](#4-taxonomy-and-its-hierarchy)
    - [4.1 Comparison](#41-comparison)
- [5. Principle](#5-principle)
    - [5.1 Thickness Decomposition](#51-thickness-decomposition)
    - [5.2 Wafer-Level NU Prediction Error](#52-wafer-level-nu-prediction-error)
    - [5.3 Representative NU Prediction Error and Model Improvement](#53-representative-nu-prediction-error-and-model-improvement)
    - [5.4 Improvement Factor Decomposition](#54-improvement-factor-decomposition)
    - [5.5 Sensitivity](#55-sensitivity)
- [6. Worked Example](#6-worked-example)
- [7. Application](#7-application)
- [References](#references)
- [Appendix A. Terminology](#appendix-a-terminology)
- [Appendix B. Derivation](#appendix-b-derivation)
    - [B.1 NU Prediction Error in the Relative Errors](#b1-nu-prediction-error-in-the-relative-errors)
    - [B.2 Combined Effect and Model Improvement](#b2-combined-effect-and-model-improvement)
    - [B.3 Sensitivity](#b3-sensitivity)
- [Appendix C. Model Improvement Optimization](#appendix-c-model-improvement-optimization)
    - [C.1 Objective Function](#c1-objective-function)
    - [C.2 Constraints](#c2-constraints)
    - [C.3 Constrained Optimization](#c3-constrained-optimization)
- [Appendix D. Within-Wafer Improvement and NU Improvement](#appendix-d-within-wafer-improvement-and-nu-improvement)
    - [D.1 Notation and Assumptions](#d1-notation-and-assumptions)
    - [D.2 Standard Deviation Prediction Error Reduction](#d2-standard-deviation-prediction-error-reduction)
    - [D.3 Wafer-Level and Representative NU Prediction Error](#d3-wafer-level-and-representative-nu-prediction-error)
    - [D.4 Common Error Ratio](#d4-common-error-ratio)
    - [D.5 Wafer-Dependent Error Ratio](#d5-wafer-dependent-error-ratio)
- [Appendix E. Representative NU of Multiple Wafers](#appendix-e-representative-nu-of-multiple-wafers)
    - [E.1 Definition](#e1-definition)
    - [E.2 Relationship with the NU Arithmetic Mean](#e2-relationship-with-the-nu-arithmetic-mean)
    - [E.3 Application to Model Evaluation](#e3-application-to-model-evaluation)
- [Appendix F. Relative and Absolute Error Improvement Rates](#appendix-f-relative-and-absolute-error-improvement-rates)
    - [F.1 Definition](#f1-definition)
    - [F.2 Wafer Weighting](#f2-wafer-weighting)
    - [F.3 Relationship between the Two Rates](#f3-relationship-between-the-two-rates)

## 1. Purpose

**Problem Statement**:

- There is no guide for comparing and improving models that predict wafer site-level deposition thickness from the Non-Uniformity (NU) perspective.

**Goal**:

1. Judge the NU prediction improvement of the Proposed Model over the Baseline Model by a single representative NU prediction error that pairs each wafer with itself.
2. Split that improvement into the effect of the Between-Wafer factor, the effect of the Within-Wafer factor and their interaction, to decide which factor to improve.
3. Set the improvement conditions under which neither the Between-Wafer nor the Within-Wafer prediction loss exceeds that of the Baseline Model.

**Non-Goal**:

- NU improvement and process control (APC) of the actual deposition process.
- Development of general model performance metrics unrelated to NU prediction.
- Selection and implementation of a specific AI/ML model or algorithm.
- Analysis of site-level deposition thickness prediction errors not directly related to NU prediction.

## 2. Summary

1. The NU prediction improvement of a model is judged by the change and the reduction rate of the representative NU prediction error, which is the $q$th quantile of the NU absolute prediction errors computed wafer by wafer.
    - The two metrics that summarize the wafers without pairing them let over-prediction on one wafer cancel under-prediction on another, so they are not used to judge an improvement.
2. The NU prediction error is proportional to the difference between the relative prediction errors of the mean thickness and of the standard deviation, so the improvement splits exactly into a Between-Wafer effect, a Within-Wafer effect and an interaction effect.
    - On a wafer where the two relative prediction errors are equal, the NU prediction error is 0 and the two errors cancel each other.
    - The magnitude of the sensitivity to the standard deviation relative prediction error divided by that of the sensitivity to the mean thickness relative prediction error equals the true NU divided by the predicted NU.
    - When only the Within-Wafer factor is improved, reducing the standard deviation relative prediction error further does not always reduce the representative NU prediction error.
3. The Proposed Model is the candidate with the smallest representative NU prediction error among those whose Between-Wafer and Within-Wafer prediction losses are both no larger than those of the Baseline Model.

## 3. Notation

### 3.1 Symbols

Table 1. Symbols

| Symbol                       | Meaning                                 | Unit   | Symbol                       | Meaning                                                         | Unit |
| :--------------------------: | :-------------------------------------: | :----: | :--------------------------: | :-------------------------------------------------------------: | :--: |
| $M$                          | number of sample wafers                 | -      | $NU_{i,\mathrm{pred}}^{(m)}$ | predicted NU                                                    | %    |
| $N$                          | number of measurement sites per wafer   | -      | $E_{\mathrm{NU},i}^{(m)}$    | NU absolute prediction error                                    | %p   |
| $i$                          | wafer index, $1 \le i \le M$            | -      | $q$                          | probability of the quantile, $0 \le q \le 1$                    | -    |
| $j$                          | measurement site index, $1 \le j \le N$ | -      | $Q_q$                        | $q$th quantile                                                  | -    |
| $m \in \lbrace b, p \rbrace$ | Baseline or Proposed Model              | -      | $D_{\mathrm{NU}}^{(m)}$      | representative NU prediction error                              | %p   |
| $y_{ij}$                     | measured deposition thickness           | length | $\Delta D_{\mathrm{NU}}$     | change of the representative NU prediction error                | %p   |
| $\hat{y}_{ij}^{(m)}$         | predicted deposition thickness          | length | $R_{\mathrm{NU}}$            | reduction rate of the representative NU prediction error        | -    |
| $\mu_i$                      | measured mean thickness                 | length | $e_{\mu,i}^{(m)}$            | mean thickness relative prediction error                        | -    |
| $\hat{\mu}_i^{(m)}$          | predicted mean thickness                | length | $e_{\sigma,i}^{(m)}$         | standard deviation relative prediction error                    | -    |
| $s_{ij}$                     | measured spatial variation component    | length | $I_\mu$                      | Between-Wafer improvement effect                                | %p   |
| $\hat{s}_{ij}^{(m)}$         | predicted spatial variation component   | length | $I_\sigma$                   | Within-Wafer improvement effect                                 | %p   |
| $\sigma_i$                   | measured thickness standard deviation   | length | $S_{\mu,i}$                  | sensitivity to the mean thickness relative prediction error     | %p   |
| $\hat{\sigma}_i^{(m)}$       | predicted thickness standard deviation  | length | $S_{\sigma,i}$               | sensitivity to the standard deviation relative prediction error | %p   |
| $NU_{i,\mathrm{true}}$       | true NU                                 | %      |                              |                                                                 |      |

Every symbol is a scalar. A symbol with a hat or with the superscript $(m)$ is computed from the predictions of model $m$. How to read the special symbols is in [Appendix A](#appendix-a-terminology).

### 3.2 Assumptions

- The Baseline Model and the Proposed Model are compared at the same measurement sites of the same sample wafers.
- The measured and predicted mean thicknesses are positive, so $`1 + e_{\mu,i}^{(m)} = \hat{\mu}_i^{(m)} / \mu_i \gt 0`$.
- The measured thickness standard deviation is positive. The standard deviation relative prediction error is defined by dividing by it.
- The representative NU prediction error is defined as the $q$th quantile $Q_q$. The equations are the same for every $q$, and the calculation examples of this document use $q = 0.95$ (P95).
- The reduction rate of the representative NU prediction error is defined when $D_{\mathrm{NU}}^{(b)} \gt 0$.
- The improvement effects of the factor combinations are this document's own proposal, computed from virtual combinations that mix the relative prediction errors of the two models, and they do not guarantee the effect of actually improving a model one factor at a time.

## 4. Taxonomy and its Hierarchy

The NU prediction error divides along two axes, the error component and the way the wafers are summarized, and this document uses the representative NU prediction error that keeps both components and summarizes paired wafers. The first axis has two categories. Deposition thickness splits exactly into the wafer mean and the spatial variation component around it, and NU is set by only two quantities, the mean thickness and the standard deviation of the spatial variation component, so the cause of an NU prediction error splits without overlap into the error of the mean thickness (Between-Wafer) and the error of the standard deviation (Within-Wafer). The second axis also has two categories. Before the two models are compared, the wafers are either paired with themselves or not, so every way of summarizing falls into one of the two.

The two axes are in Fig 1 below.

```text
Axis 1. Error component
  ├─ Between-Wafer : e_mu,i     relative prediction error of the wafer mean thickness
  └─ Within-Wafer  : e_sigma,i  relative prediction error of the wafer thickness std. dev.

Axis 2. Wafer aggregation
  ├─ Paired   : compare the two NU values of each wafer, then summarize the M errors
  └─ Unpaired : summarize the M values of each model, then compare the two summaries
```

<a id="fig-1"></a>
Fig 1. Two axes of the NU prediction error

- The first axis separates the thickness component an error comes from; the second separates the order in which the $M$ wafers are reduced to one number.

The hierarchy from the NU prediction error to the improvement judgment is in Fig 2 below.

```text
Wafer-level NU absolute prediction error   E_NU,i                       one value per wafer
  └─ Representative NU prediction error    D_NU = Q_q                   drops which wafer gave the value
       └─ Model improvement                Delta D_NU, R_NU             drops the scale of D_NU in R_NU
            └─ Factor decomposition        I_mu, I_sigma, I_interaction drops the causal effect of each factor
```

<a id="fig-2"></a>
Fig 2. Hierarchy from the wafer-level error to the factor decomposition

- Each step down reduces the number of values and loses the information in the right column.
- The effects of the last step come from virtual combinations, so they are not the effects of changing a model one factor at a time ([3.2](#32-assumptions)).

### 4.1 Comparison

The three representative metrics compare as in Table 2 below.

Table 2. Representative metrics over multiple wafers

| Metric                                                    | Wafer pairing | Over/under cancellation | Error                                                                                             | Required data                              |
| :-------------------------------------------------------: | :-----------: | :---------------------: | :-----------------------------------------------------------------------------------------------: | :----------------------------------------: |
| $`D_{\mathrm{NU}} = Q_q\lbrace E_{\mathrm{NU},i}\rbrace`$ | yes           | none                    | $`Q_q\lbrace \lvert NU_{i,\mathrm{pred}} - NU_{i,\mathrm{true}} \rvert\rbrace`$                   | true and predicted NU of each wafer        |
| $`Q_q\lbrace NU_i\rbrace`$                                | no            | occurs                  | $`\lvert Q_q\lbrace NU_{i,\mathrm{pred}}\rbrace - Q_q\lbrace NU_{i,\mathrm{true}}\rbrace \rvert`$ | true and predicted NU of each wafer        |
| $NU_{\mathrm{rep}} = \bar\sigma / \bar\mu$                | no            | occurs                  | $\lvert NU_{\mathrm{rep,pred}} - NU_{\mathrm{rep,true}} \rvert$                                   | mean thickness and std. dev. of each wafer |

- Only $D_{\mathrm{NU}}$ compares the true and predicted NU of the same wafer before summarizing, so over-prediction on one wafer does not cancel under-prediction on another.
- The two quantiles of $Q_q\lbrace NU_i\rbrace$ can come from different wafers, so its error can be 0 even when the NU of every wafer is predicted wrongly.
- $NU_{\mathrm{rep}}$ is the NU average weighted by mean thickness; it cannot be computed from the wafer NU values alone and also needs the mean thicknesses. Its definition is in [Appendix E](#appendix-e-representative-nu-of-multiple-wafers).
- This document therefore judges a model improvement by $D_{\mathrm{NU}}$.

## 5. Principle

### 5.1 Thickness Decomposition

Measured and predicted deposition thickness are split into the wafer mean and the spatial variation component.

```math
y_{ij} = \mu_i + s_{ij} \hspace{19em} (1)
```

```math
\hat{y}_{ij}^{(m)} = \hat{\mu}_i^{(m)} + \hat{s}_{ij}^{(m)} \hspace{19em} (2)
```

The Between-Wafer component is the wafer mean thickness.

```math
\mu_i := \frac{1}{N} \sum_{j=1}^{N} y_{ij} \hspace{19em} (3)
```

```math
\hat{\mu}_i^{(m)} := \frac{1}{N} \sum_{j=1}^{N} \hat{y}_{ij}^{(m)} \hspace{19em} (4)
```

The Within-Wafer component is the deviation from the wafer mean and its standard deviation.

```math
s_{ij} := y_{ij} - \mu_i \hspace{19em} (5)
```

```math
\hat{s}_{ij}^{(m)} := \hat{y}_{ij}^{(m)} - \hat{\mu}_i^{(m)} \hspace{19em} (6)
```

```math
\sigma_i := \sqrt{\frac{1}{N} \sum_{j=1}^{N} s_{ij}^2} \hspace{19em} (7)
```

```math
\hat{\sigma}_i^{(m)} := \sqrt{\frac{1}{N} \sum_{j=1}^{N} \left( \hat{s}_{ij}^{(m)} \right)^2} \hspace{19em} (8)
```

The standard deviation is the population standard deviation divided by $N$. Measurement and prediction use the same equation, so dividing by $N - 1$ instead leaves the ratio of the two values and the NU comparison unchanged.

### 5.2 Wafer-Level NU Prediction Error

> **Definition: NU**<br>
> The true NU and the NU predicted by model $m$ are the thickness standard deviation of wafer $i$ divided by its mean thickness.
> ```math
> NU_{i,\mathrm{true}} := \frac{\sigma_i}{\mu_i} \hspace{19em} (9)
> ```
> ```math
> NU_{i,\mathrm{pred}}^{(m)} := \frac{\hat{\sigma}_i^{(m)}}{\hat{\mu}_i^{(m)}} \hspace{19em} (10)
> ```

> **Definition: NU absolute prediction error**<br>
> The NU absolute prediction error of model $m$ on wafer $i$ is the absolute difference between the predicted NU and the true NU.
> ```math
> E_{\mathrm{NU},i}^{(m)} := \left| NU_{i,\mathrm{pred}}^{(m)} - NU_{i,\mathrm{true}} \right| \hspace{19em} (11)
> ```

The change of the NU absolute prediction error on each wafer is below.

```math
\Delta E_{\mathrm{NU},i} := E_{\mathrm{NU},i}^{(p)} - E_{\mathrm{NU},i}^{(b)} \hspace{19em} (12)
```

When NU is written in percent (%), $E_{\mathrm{NU},i}^{(m)}$ is in %p.

### 5.3 Representative NU Prediction Error and Model Improvement

#### What

The NU absolute prediction errors of the $M$ wafers are summarized into one number, and the reduction of that number from the Baseline Model to the Proposed Model is checked. The two NU values of the same wafer are compared first, so no cancellation between wafers occurs ([4.1](#41-comparison)).

#### How

> **Definition: Representative NU prediction error**<br>
> The representative NU prediction error of model $m$ is the $q$th quantile of the NU absolute prediction errors of the $M$ wafers. $Q_q$ is the Hyndman–Fan type 7 linearly interpolated quantile [[1](#ref-1)].
> ```math
> D_{\mathrm{NU}}^{(m)} := Q_q \left( {\lbrace E_{\mathrm{NU},i}^{(m)} \rbrace}_{i=1}^{M} \right) \hspace{19em} (13)
> ```

The change and the reduction rate are below.

```math
\Delta D_{\mathrm{NU}} := D_{\mathrm{NU}}^{(p)} - D_{\mathrm{NU}}^{(b)} \hspace{19em} (14)
```

```math
R_{\mathrm{NU}} := 1 - \frac{D_{\mathrm{NU}}^{(p)}}{D_{\mathrm{NU}}^{(b)}} \hspace{19em} (15)
```

1. Compute $E_{\mathrm{NU},i}^{(m)}$ of Eq. (11) on every wafer for both models.
2. Compute $D_{\mathrm{NU}}^{(b)}$ and $D_{\mathrm{NU}}^{(p)}$ with Eq. (13). In Python, the default `method="linear"` of `numpy.quantile(errors, q)` is type 7.
3. Compute $\Delta D_{\mathrm{NU}}$ and $R_{\mathrm{NU}}$ with Eqs. (14) and (15).

#### Interpretation

Table 3. Model performance

| Model performance | $\Delta D_{\mathrm{NU}}$ | $R_{\mathrm{NU}}$ |
| :---------------: | :----------------------: | :---------------: |
| improved          | $\lt 0$                  | $\gt 0$           |
| unchanged         | $= 0$                    | $= 0$             |
| degraded          | $\gt 0$                  | $\lt 0$           |

- $R_{\mathrm{NU}}$ depends on $q$. It is independent of $q$ when the Proposed Model's error on every wafer is the Baseline Model's error times one common number ([Appendix D.4](#d4-common-error-ratio)).
- When $D_{\mathrm{NU}}^{(b)} = 0$, $R_{\mathrm{NU}}$ cannot be computed and only $\Delta D_{\mathrm{NU}}$ is used.

### 5.4 Improvement Factor Decomposition

#### What

The improvement of the representative NU prediction error is split into the effects of the Between-Wafer factor and the Within-Wafer factor. The two factors are the relative prediction errors of the wafer mean thickness and of the thickness standard deviation.

```math
e_{\mu,i}^{(m)} := \frac{\hat{\mu}_i^{(m)} - \mu_i}{\mu_i} \hspace{19em} (16)
```

```math
e_{\sigma,i}^{(m)} := \frac{\hat{\sigma}_i^{(m)} - \sigma_i}{\sigma_i} \hspace{19em} (17)
```

In the two relative prediction errors, the NU absolute prediction error is written as below. The derivation is in [Appendix B.1](#b1-nu-prediction-error-in-the-relative-errors).

```math
E_{\mathrm{NU},i}^{(m)} = NU_{i,\mathrm{true}} \left| \frac{e_{\sigma,i}^{(m)} - e_{\mu,i}^{(m)}}{1 + e_{\mu,i}^{(m)}} \right| \hspace{19em} (18)
```

#### How

The right side of Eq. (18) is taken as a function of the two relative prediction errors, where $a$ is the value put in for the mean thickness relative prediction error and $c$ the value put in for the standard deviation relative prediction error.

```math
F_i(a, c) := NU_{i,\mathrm{true}} \left| \frac{c - a}{1 + a} \right| \hspace{19em} (19)
```

Mixing the relative prediction errors of the two models gives the NU absolute prediction errors of four combinations.

Table 4. Improvement factor combinations

| Case | Between-Wafer factor | Within-Wafer factor | NU prediction error                                   |
| :--: | :------------------: | :-----------------: | :---------------------------------------------------: |
| 00   | Baseline             | Baseline            | $E_{00,i} = F_i(e_{\mu,i}^{(b)}, e_{\sigma,i}^{(b)})$ |
| 10   | Proposed             | Baseline            | $E_{10,i} = F_i(e_{\mu,i}^{(p)}, e_{\sigma,i}^{(b)})$ |
| 01   | Baseline             | Proposed            | $E_{01,i} = F_i(e_{\mu,i}^{(b)}, e_{\sigma,i}^{(p)})$ |
| 11   | Proposed             | Proposed            | $E_{11,i} = F_i(e_{\mu,i}^{(p)}, e_{\sigma,i}^{(p)})$ |

The representative NU prediction error of each combination is below, where $u$ and $v$ are the two digits of the Case in Table 4, each 0 or 1.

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

```math
I_{\mathrm{combined}} = I_\mu + I_\sigma + I_{\mathrm{interaction}} \hspace{19em} (21)
```

Case 00 and Case 11 are the Baseline Model and the Proposed Model themselves, so the combined improvement effect is the change of the representative NU prediction error with its sign reversed. The proof is in [Appendix B.2](#b2-combined-effect-and-model-improvement).

```math
I_{\mathrm{combined}} = -\Delta D_{\mathrm{NU}} \hspace{19em} (22)
```

#### Interpretation

Table 6. Interaction effect

| Condition                        | Meaning                                         |
| :------------------------------: | :---------------------------------------------: |
| $I_{\mathrm{interaction}} \gt 0$ | combined effect larger than the sum of the two  |
| $I_{\mathrm{interaction}} = 0$   | combined effect equal to the sum of the two     |
| $I_{\mathrm{interaction}} \lt 0$ | combined effect smaller than the sum of the two |

- Compare $I_\mu$ and $I_\sigma$, and improve the factor with the larger value first.
- The numerator of Eq. (18) is the difference of the two relative prediction errors, so on a wafer where the two are equal the NU absolute prediction error is 0.

```math
e_{\sigma,i}^{(m)} = e_{\mu,i}^{(m)} \quad \Rightarrow \quad E_{\mathrm{NU},i}^{(m)} = 0 \hspace{19em} (23)
```

- The cancellation of Eq. (23) also occurs when both the mean thickness and the standard deviation are predicted wrongly, so a small $D_{\mathrm{NU}}$ does not mean that the two components are predicted accurately. The prediction losses of the two components are checked separately by the constraints of [Appendix C](#appendix-c-model-improvement-optimization).

### 5.5 Sensitivity

#### What

How strongly the NU absolute prediction error of wafer $i$ responds to changes in the two relative prediction errors is checked.

```math
S_{\mu,i} := \frac{\partial E_{\mathrm{NU},i}}{\partial e_{\mu,i}} \hspace{19em} (24)
```

```math
S_{\sigma,i} := \frac{\partial E_{\mathrm{NU},i}}{\partial e_{\sigma,i}} \hspace{19em} (25)
```

#### How

When $e_{\sigma,i} \ne e_{\mu,i}$, differentiating Eq. (18) gives the following. The derivation is in [Appendix B.3](#b3-sensitivity).

```math
S_{\mu,i} = -NU_{i,\mathrm{true}}\, \mathrm{sgn}(e_{\sigma,i} - e_{\mu,i})\, \frac{1 + e_{\sigma,i}}{(1 + e_{\mu,i})^2} \hspace{19em} (26)
```

```math
S_{\sigma,i} = NU_{i,\mathrm{true}}\, \mathrm{sgn}(e_{\sigma,i} - e_{\mu,i})\, \frac{1}{1 + e_{\mu,i}} \hspace{19em} (27)
```

At $e_{\sigma,i} = e_{\mu,i}$ the absolute value is not differentiable. There $E_{\mathrm{NU},i} = 0$ is the minimum, so the sensitivity is written as a subgradient. The interval obtained by putting every value of $[-1, 1]$ in place of $\mathrm{sgn}$ in Eqs. (26) and (27) is the subgradient of each sensitivity.

#### Interpretation

The ratio of the magnitudes of the two sensitivities is the true NU divided by the predicted NU. It follows from dividing the magnitudes of Eqs. (26) and (27) and substituting $`1 + e_{\mu,i} = \hat{\mu}_i / \mu_i`$ and $`1 + e_{\sigma,i} = \hat{\sigma}_i / \sigma_i`$.

```math
\frac{\lvert S_{\sigma,i} \rvert}{\lvert S_{\mu,i} \rvert} = \frac{1 + e_{\mu,i}}{1 + e_{\sigma,i}} = \frac{NU_{i,\mathrm{true}}}{NU_{i,\mathrm{pred}}} \hspace{19em} (28)
```

- On a wafer whose NU is over-predicted ($NU_{i,\mathrm{pred}} \gt NU_{i,\mathrm{true}}$), the error is more sensitive to the mean thickness relative prediction error.
- On a wafer whose NU is under-predicted, the error is more sensitive to the standard deviation relative prediction error.

## 6. Worked Example

Five wafers ($M = 5$) and $q = 0.95$ follow the calculation of Section 5. The relative prediction errors are values chosen to show the calculation.

Table 7. Example wafers

| $i$ | $NU_{i,\mathrm{true}}$ (%) | $e_{\mu,i}^{(b)}$ | $e_{\sigma,i}^{(b)}$ | $e_{\mu,i}^{(p)}$ | $e_{\sigma,i}^{(p)}$ |
| :-: | :------------------------: | :---------------: | :------------------: | :---------------: | :------------------: |
| 1   | 3.0                        | 0.02              | 0.20                 | 0.01              | 0.05                 |
| 2   | 2.5                        | -0.01             | -0.15                | 0.00              | -0.04                |
| 3   | 4.0                        | 0.03              | 0.10                 | 0.02              | 0.06                 |
| 4   | 3.5                        | 0.00              | 0.25                 | 0.01              | 0.08                 |
| 5   | 2.0                        | -0.02             | -0.10                | -0.01             | 0.02                 |

Eq. (19) gives the NU absolute prediction errors of the four combinations in Table 8 below. The last row is $D_{uv}$ of Eq. (20).

Table 8. NU absolute prediction errors of the four cases (%p)

| $i$      | $E_{00,i}$ | $E_{10,i}$ | $E_{01,i}$ | $E_{11,i}$ |
| :------: | :--------: | :--------: | :--------: | :--------: |
| 1        | 0.5294     | 0.5644     | 0.0882     | 0.1188     |
| 2        | 0.3535     | 0.3750     | 0.0758     | 0.1000     |
| 3        | 0.2718     | 0.3137     | 0.1165     | 0.1569     |
| 4        | 0.8750     | 0.8317     | 0.2800     | 0.2426     |
| 5        | 0.1633     | 0.1818     | 0.0816     | 0.0606     |
| $D_{uv}$ | 0.8059     | 0.7782     | 0.2473     | 0.2254     |

- For $Q_{0.95}$, the equation of [Appendix A](#appendix-a-terminology) gives $h = (5 - 1) \times 0.95 + 1 = 4.8$, so the quantile interpolates 0.8 of the way from the fourth to the fifth sorted value: $D_{00} = 0.5294 + 0.8 \times (0.8750 - 0.5294) = 0.8059$ %p.
- $E_{00,1}$ is $3.0 \times \lvert 0.20 - 0.02 \rvert / 1.02 = 0.5294$ %p.

The last row of Table 8 gives the quantities of Sections 5.3 and 5.4 in Table 9 below.

Table 9. Model improvement of the example (%p except $R_{\mathrm{NU}}$)

| Quantity                 | Value   | Quantity                   | Value   |
| :----------------------: | :-----: | :------------------------: | :-----: |
| $D_{\mathrm{NU}}^{(b)}$  | 0.8059  | $I_\mu$                    | 0.0277  |
| $D_{\mathrm{NU}}^{(p)}$  | 0.2254  | $I_\sigma$                 | 0.5586  |
| $\Delta D_{\mathrm{NU}}$ | -0.5805 | $I_{\mathrm{combined}}$    | 0.5805  |
| $R_{\mathrm{NU}}$ (%)    | 72.0    | $I_{\mathrm{interaction}}$ | -0.0058 |

- $\Delta D_{\mathrm{NU}} \lt 0$, so by Table 3 the Proposed Model is improved.
- $I_{\mathrm{combined}} = -\Delta D_{\mathrm{NU}}$, so Eq. (22) holds.
- $I_\sigma$ is about 20 times $I_\mu$, so most of the improvement on these data is the effect of the Within-Wafer factor.
- Wafer 4's error drops from 0.8750 to 0.8317 %p in Case 10, where only the Between-Wafer factor changes, while those of wafers 1, 2, 3 and 5 rise. Wafer 1 has $e_{\sigma,1} - e_{\mu,1} = 0.18$ in the Baseline, and in Case 10, where $e_{\mu,1}$ drops from 0.02 to 0.01, that difference grows to 0.19.

The sensitivities of wafer 1 for the Baseline Model follow from Eqs. (26), (27) and (28) below. Its predicted NU is $3.0 \times 1.20 / 1.02 = 3.529$ % by Eq. (B3).

Table 10. Sensitivity of wafer 1 for the Baseline Model (%p per unit relative error)

| $S_{\mu,1}$ | $S_{\sigma,1}$ | $\lvert S_{\sigma,1} \rvert / \lvert S_{\mu,1} \rvert$ | $NU_{1,\mathrm{true}} / NU_{1,\mathrm{pred}}^{(b)}$ |
| :---------: | :------------: | :----------------------------------------------------: | :-------------------------------------------------: |
| -3.460      | 2.941          | 0.850                                                  | 0.850                                               |

- Wafer 1 over-predicts NU, so its error is more sensitive to the mean thickness relative prediction error.

## 7. Application

- Use this method when the predictions of both models are available at the same measurement sites of the same sample wafers ([3.2](#32-assumptions)).
- With several Proposed Model candidates, pick the one with the smallest $D_{\mathrm{NU}}^{(p)}$ among those whose Between-Wafer and Within-Wafer prediction losses are both no larger than those of the Baseline Model. The definitions of the two losses and the optimization are in [Appendix C](#appendix-c-model-improvement-optimization).
- When only the Within-Wafer factor is improved, there is a reduction rate of the standard deviation relative prediction error that minimizes $D_{\mathrm{NU}}^{(p)}$, and it depends on $q$. The calculation is in [Appendix D](#appendix-d-within-wafer-improvement-and-nu-improvement).
- The effects of the factor combinations come from virtual combinations, so before fixing the direction of an actual improvement, retrain a model with that factor changed and check its $D_{\mathrm{NU}}$.
- The comparison of $R_{\mathrm{NU}}$ with the relative error improvement rate is in [Appendix F](#appendix-f-relative-and-absolute-error-improvement-rates).

## References

<a id="ref-1"></a>
[1] Hyndman, R. J., & Fan, Y. (1996). [Sample Quantiles in Statistical Packages](https://doi.org/10.1080/00031305.1996.10473566). *The American Statistician*, 50(4), 361–365.

---

## Appendix A. Terminology

- **$Q_q$**: $q$th quantile ($0 \le q \le 1$). With the $M$ values sorted as $x_{(1)} \le \cdots \le x_{(M)}$ and $h = (M - 1)\, q + 1$, the linearly interpolated value $Q_q = x_{(\lfloor h \rfloor)} + (h - \lfloor h \rfloor) \left( x_{(\lfloor h \rfloor + 1)} - x_{(\lfloor h \rfloor)} \right)$ (Hyndman–Fan type 7). If $h = M$, $Q_q = x_{(M)}$. $q = 0$ gives the minimum and $q = 1$ the maximum.
- **%p**: percentage point. The plain difference of two percentage (%) values.
- **APC**: advanced process control. Process control that adjusts the conditions of the next process from measurements.
- **Baseline Model**: the prediction model fixed as the reference of the comparison. $m = b$.
- **Between-Wafer**: variation between wafers. The component in which the mean thickness $\mu_i$ of each wafer changes with $i$.
- **NU**: Non-Uniformity. The thickness standard deviation of a wafer divided by its mean thickness, multiplied by 100 when written in percent.
- **P95**: $Q_q$ with $q = 0.95$.
- **Proposed Model**: the prediction model compared with the Baseline Model. $m = p$.
- **sgn**: sign function. The function that gives 1 for a positive number, 0 for 0 and -1 for a negative number.
- **subgradient**: a slope $g$ of a convex function $f$ at a point $x_0$ that satisfies $f(x) \ge f(x_0) + g\,(x - x_0)$ for every $x$. At a differentiable point it is the single derivative.
- **Within-Wafer**: variation within a wafer. The spatial variation component $s_{ij}$ that changes with the measurement site $j$.

The special symbols are read as follows.

- $\hat{y}$: read "y hat" in English and "와이 햇" in Korean.
- $\sum$: read "sum" in English and "시그마" in Korean.
- $\partial$: read "partial" in English and "편미분" in Korean.
- $\lvert x \rvert$: read "absolute value of x" in English and "x 의 절대값" in Korean.
- $\in$: read "element of" in English and "속한다" in Korean.
- $\Rightarrow$: read "implies" in English and "이면" in Korean.
- $\iff$: read "if and only if" in English and "동치" in Korean.
- $:=$: read "is defined as" in English and "로 정의한다" in Korean.

## Appendix B. Derivation

### B.1 NU Prediction Error in the Relative Errors

Solving Eqs. (16) and (17) for the predictions gives the following.

```math
\hat{\mu}_i^{(m)} = \mu_i \left( 1 + e_{\mu,i}^{(m)} \right) \hspace{19em} (B1)
```

```math
\hat{\sigma}_i^{(m)} = \sigma_i \left( 1 + e_{\sigma,i}^{(m)} \right) \hspace{19em} (B2)
```

Substituting the two into Eq. (10) and using Eq. (9), the predicted NU is the true NU times the ratio of the two factors.

```math
NU_{i,\mathrm{pred}}^{(m)} = NU_{i,\mathrm{true}}\, \frac{1 + e_{\sigma,i}^{(m)}}{1 + e_{\mu,i}^{(m)}} \hspace{19em} (B3)
```

Subtracting $NU_{i,\mathrm{true}}$ from Eq. (B3) leaves $(1 + e_{\sigma,i}^{(m)} - 1 - e_{\mu,i}^{(m)}) / (1 + e_{\mu,i}^{(m)})$ in the parentheses, and since $NU_{i,\mathrm{true}} \gt 0$, taking the absolute value gives Eq. (18).

### B.2 Combined Effect and Model Improvement

In Case 00 of Table 4, $E_{00,i} = F_i(e_{\mu,i}^{(b)}, e_{\sigma,i}^{(b)})$, which by Eq. (18) is $E_{\mathrm{NU},i}^{(b)}$. Eqs. (13) and (20) then give $D_{00} = D_{\mathrm{NU}}^{(b)}$, and for the same reason $D_{11} = D_{\mathrm{NU}}^{(p)}$. In Table 5, $I_{\mathrm{combined}} = D_{00} - D_{11} = D_{\mathrm{NU}}^{(b)} - D_{\mathrm{NU}}^{(p)}$, which is $-\Delta D_{\mathrm{NU}}$ by Eq. (14), so Eq. (22) holds.

### B.3 Sensitivity

When $e_{\sigma,i} \ne e_{\mu,i}$, the derivative of $\lvert x \rvert$ is $\mathrm{sgn}(x)$, so the inside of the absolute value in Eq. (18) is differentiated and multiplied by $\mathrm{sgn}(e_{\sigma,i} - e_{\mu,i})$. The assumption of [3.2](#32-assumptions) gives $1 + e_{\mu,i} \gt 0$, so the sign of the denominator does not change. Differentiating the inside of the absolute value by the two relative prediction errors gives the following.

```math
\frac{\partial}{\partial e_{\mu,i}} \frac{e_{\sigma,i} - e_{\mu,i}}{1 + e_{\mu,i}} = \frac{-(1 + e_{\mu,i}) - (e_{\sigma,i} - e_{\mu,i})}{(1 + e_{\mu,i})^2} = -\frac{1 + e_{\sigma,i}}{(1 + e_{\mu,i})^2} \hspace{19em} (B4)
```

```math
\frac{\partial}{\partial e_{\sigma,i}} \frac{e_{\sigma,i} - e_{\mu,i}}{1 + e_{\mu,i}} = \frac{1}{1 + e_{\mu,i}} \hspace{19em} (B5)
```

Multiplying Eqs. (B4) and (B5) by $NU_{i,\mathrm{true}}\, \mathrm{sgn}(e_{\sigma,i} - e_{\mu,i})$ gives Eqs. (26) and (27).

## Appendix C. Model Improvement Optimization

### C.1 Objective Function

The Baseline Model is fixed, so $D_{\mathrm{NU}}^{(b)}$ is a constant, and minimizing $\Delta D_{\mathrm{NU}}$ of Eq. (14) is the same as minimizing $D_{\mathrm{NU}}^{(p)}$.

```math
\min \Delta D_{\mathrm{NU}} \iff \min D_{\mathrm{NU}}^{(p)} \hspace{19em} (C1)
```

### C.2 Constraints

Because of the cancellation of Eq. (23), a model that predicts both thickness components worse can still have a small $D_{\mathrm{NU}}^{(p)}$. The prediction losses of the two components are defined separately so that such a model is not picked.

```math
L_{\mathrm{between}}^{(m)} := \frac{1}{M} \sum_{i=1}^{M} \left( \hat{\mu}_i^{(m)} - \mu_i \right)^2 \hspace{19em} (C2)
```

```math
L_{\mathrm{within}}^{(m)} := \frac{1}{MN} \sum_{i=1}^{M} \sum_{j=1}^{N} \left( \hat{s}_{ij}^{(m)} - s_{ij} \right)^2 \hspace{19em} (C3)
```

### C.3 Constrained Optimization

```math
\begin{array}{ll}
\min & D_{\mathrm{NU}}^{(p)} \\
\mathrm{subject\ to} & L_{\mathrm{between}}^{(p)} \le L_{\mathrm{between}}^{(b)} \\
& L_{\mathrm{within}}^{(p)} \le L_{\mathrm{within}}^{(b)}
\end{array}
\hspace{19em} (C4)
```

The minimization runs over the set of Proposed Model candidates. For each candidate, do the following in order.

1. Compute $L_{\mathrm{between}}^{(p)}$ and $L_{\mathrm{within}}^{(p)}$ with Eqs. (C2) and (C3).
2. Drop the candidate if either value exceeds that of the Baseline Model.
3. Compute $D_{\mathrm{NU}}^{(p)}$ of every remaining candidate with Eq. (13) and pick the smallest.

If no candidate remains, no candidate reduced $D_{\mathrm{NU}}$ without worsening either component, so the Baseline Model is kept.

## Appendix D. Within-Wafer Improvement and NU Improvement

When only the Within-Wafer prediction is improved, this appendix sets the relation between the reduction rate of the standard deviation relative prediction error and the improvement of the representative NU prediction error $D_{\mathrm{NU}} = Q_q$.

### D.1 Notation and Assumptions

Table D1. Symbols of Appendix D

| Symbol                | Meaning                                                                                   |
| :-------------------: | :---------------------------------------------------------------------------------------: |
| $e_{\mu,i}$           | mean thickness relative prediction error of wafer $i$ (common to both models)             |
| $e_{\sigma,i}^{(b)}$  | Baseline standard deviation relative prediction error of wafer $i$                        |
| $e_{\sigma,i}^{(p)}$  | Proposed standard deviation relative prediction error of wafer $i$                        |
| $R_\sigma$            | reduction rate of the standard deviation relative prediction error (common to all wafers) |
| $k_i$                 | error ratio $e_{\mu,i} / e_{\sigma,i}^{(b)}$ of wafer $i$                                 |
| $R_{\sigma,q}^{\ast}$ | $R_\sigma$ that minimizes $D_{\mathrm{NU}}^{(p)}$                                         |
| $m_\mu$               | mean of the distribution of $e_{\mu,i}$ of the Baseline model                             |
| $s_\mu$               | standard deviation of the distribution of $e_{\mu,i}$ of the Baseline model               |
| $m_\sigma$            | mean of the distribution of $e_{\sigma,i}^{(b)}$ of the Baseline model                    |
| $s_\sigma$            | standard deviation of the distribution of $e_{\sigma,i}^{(b)}$ of the Baseline model      |

- Only the Within-Wafer prediction is improved, so the mean thickness relative prediction error is the same in both models.

```math
e_{\mu,i}^{(p)} = e_{\mu,i}^{(b)} = e_{\mu,i} \hspace{19em} (D1)
```

- The same $R_\sigma$ applies to every wafer. If the reduction rate differs by wafer, put the wafer-level rates into Eq. (D5) and compute $Q_q$.
- The sign of the standard deviation relative prediction error does not change ($0 \le R_\sigma \le 1$).
- $e_{\sigma,i}^{(b)} \ne 0$ and $D_{\mathrm{NU}}^{(b)} \gt 0$.
- A better prediction of the standard deviation does not guarantee a better prediction of the whole Within-Wafer spatial variation component.

### D.2 Standard Deviation Prediction Error Reduction

```math
R_\sigma := 1 - \frac{\left| e_{\sigma,i}^{(p)} \right|}{\left| e_{\sigma,i}^{(b)} \right|} \hspace{19em} (D2)
```

The sign does not change, so solving Eq. (D2) for the Proposed relative prediction error gives the following.

```math
e_{\sigma,i}^{(p)} = (1 - R_\sigma)\, e_{\sigma,i}^{(b)} \hspace{19em} (D3)
```

At $R_\sigma = 0$, $e_{\sigma,i}^{(p)} = e_{\sigma,i}^{(b)}$, and by Eq. (D1) the mean thickness relative prediction error is also the same, so the Proposed Model equals the Baseline Model.

### D.3 Wafer-Level and Representative NU Prediction Error

Substituting Eqs. (D1) and (D3) into Eq. (18) gives the NU absolute prediction error of wafer $i$.

```math
E_{\mathrm{NU},i}^{(b)} = NU_{i,\mathrm{true}} \left| \frac{e_{\sigma,i}^{(b)} - e_{\mu,i}}{1 + e_{\mu,i}} \right| \hspace{19em} (D4)
```

```math
E_{\mathrm{NU},i}^{(p)} = NU_{i,\mathrm{true}} \left| \frac{(1 - R_\sigma)\, e_{\sigma,i}^{(b)} - e_{\mu,i}}{1 + e_{\mu,i}} \right| \hspace{19em} (D5)
```

Eq. (D5) with $R_\sigma = 0$ equals Eq. (D4). Summarizing with Eq. (13) gives the following.

```math
D_{\mathrm{NU}}^{(b)} = Q_q \left( {\lbrace E_{\mathrm{NU},i}^{(b)} \rbrace}_{i=1}^{M} \right) \hspace{19em} (D6)
```

```math
D_{\mathrm{NU}}^{(p)} = Q_q \left( {\lbrace E_{\mathrm{NU},i}^{(p)} \rbrace}_{i=1}^{M} \right) \hspace{19em} (D7)
```

$\Delta D_{\mathrm{NU}}$ and $R_{\mathrm{NU}}$ are Eqs. (14) and (15), and $D_{\mathrm{NU}}^{(p)}$ changes with $R_\sigma$ through Eq. (D5).

### D.4 Common Error Ratio

If $k_i = k$ ($k \ne 1$) on every wafer, then $e_{\mu,i} = k\, e_{\sigma,i}^{(b)}$. Substituting this into Eqs. (D4) and (D5) and dividing the two cancels the common factor $NU_{i,\mathrm{true}}\, \lvert e_{\sigma,i}^{(b)} \rvert / (1 + e_{\mu,i})$.

```math
E_{\mathrm{NU},i}^{(p)} = \frac{\left| 1 - R_\sigma - k \right|}{\left| 1 - k \right|}\, E_{\mathrm{NU},i}^{(b)} \hspace{19em} (D8)
```

Every wafer error is multiplied by the same number, so the positive homogeneity of $Q_q$, $Q_q(cX) = c\, Q_q(X)$ ($c \ge 0$), gives the following.

```math
D_{\mathrm{NU}}^{(p)} = \frac{\left| 1 - R_\sigma - k \right|}{\left| 1 - k \right|}\, D_{\mathrm{NU}}^{(b)} \hspace{19em} (D9)
```

```math
R_{\mathrm{NU}} = 1 - \frac{\left| 1 - R_\sigma - k \right|}{\left| 1 - k \right|} \hspace{19em} (D10)
```

Eq. (D10) has no $q$, so $R_{\mathrm{NU}}$ is independent of $q$. The numerator of Eq. (D9) is 0 at $R_\sigma = 1 - k$, so the reduction rate that minimizes $D_{\mathrm{NU}}^{(p)}$ is below.

```math
R_{\sigma,q}^{\ast} = 1 - k \hspace{19em} (D11)
```

If the value of Eq. (D11) lies outside $[0, 1]$, $D_{\mathrm{NU}}^{(p)}$ is the absolute value of a linear function of $R_\sigma$, so the nearer bound, 0 or 1, is the minimizer. In particular, if $e_{\mu,i} = 0$ ($k = 0$) on every wafer, the following holds.

```math
\Delta D_{\mathrm{NU}} = -R_\sigma\, D_{\mathrm{NU}}^{(b)} \hspace{19em} (D12)
```

```math
R_{\mathrm{NU}} = R_\sigma \hspace{19em} (D13)
```

The reduction rate of the standard deviation relative prediction error then equals the reduction rate of the representative NU prediction error.

### D.5 Wafer-Dependent Error Ratio

If $k_i$ differs by wafer, the error of wafer $i$ in Eq. (D5) reaches 0 at $R_\sigma = 1 - k_i$, so each wafer has a different minimizer. Then $D_{\mathrm{NU}}^{(p)}$ does not reach 0, $R_{\mathrm{NU}} \ne R_\sigma$, and $R_{\mathrm{NU}}$ and the minimizer depend on $q$. The minimizer has no closed form, so it is the grid value of $R_\sigma$ with the smallest $D_{\mathrm{NU}}^{(p)}$.

```math
R_{\sigma,q}^{\ast} = \underset{0 \le R_\sigma \le 1}{\mathrm{arg\,min}}\; D_{\mathrm{NU}}^{(p)} \hspace{19em} (D14)
```

Reducing the standard deviation relative prediction error further therefore does not always reduce the representative NU prediction error. An example that compares the two models on a test dataset is in Fig D1 below.

<img src="nu-prediction-model-improvement_fig/test-dataset-validation-flow.svg" width="680" style="max-width: 100%;" alt="Fig D1">

Fig D1. Validation example of the Baseline and Proposed models on a test dataset

- The test dataset is wafers $i = 1, \dots, M$ ($M = 100$), with true NU drawn from $NU_{i,\mathrm{true}} \sim U[2, 4]$ % (seed 1).
- The Baseline model's relative prediction errors are drawn from $e_{\mu,i} \sim N(m_\mu, s_\mu^2)$ and $e_{\sigma,i}^{(b)} \sim N(m_\sigma, s_\sigma^2)$. $X_i \sim$ distribution means that each wafer draws its own value from the same distribution.
- The Proposed model's relative prediction errors follow Eqs. (D1) and (D3).

Plotting $D_{\mathrm{NU}}^{(p)}$ over $R_\sigma$ for the wafers of Fig D1 gives Fig D2 below.

<img src="nu-prediction-model-improvement_fig/within-wafer-improvement.svg" width="700" style="max-width: 100%;" alt="Fig D2">

Fig D2. Representative NU prediction error of the Proposed model over the reduction rate $R_\sigma$

- The dashed line is $D_{\mathrm{NU}}^{(b)}$, and the arrow head touches the Proposed minimum at $R_{\sigma,q}^{\ast}$ of Eq. (D14).
- $R_{\sigma,q}^{\ast}$ changes with $q$. The $k_i$ differ by wafer, so when $q$ changes, the wafer that sets $Q_q$ changes.
- The values of Fig D1 and Fig D2 are computed by [src/within_wafer_improvement_figure.py](src/within_wafer_improvement_figure.py) in the same folder. Run it as `python3 src/within_wafer_improvement_figure.py --output-folder nu-prediction-model-improvement_fig`; it needs numpy and matplotlib. $R_{\sigma,q}^{\ast}$ is searched over $R_\sigma$ in steps of 0.1 %.
- The interactive chart that shows $D_{\mathrm{NU}}$ while sliders change $q$, $M$, the error distributions and $R_\sigma$ is [within-wafer-improvement.html](within-wafer-improvement.html) in the same folder. It draws its own random sample, so its values differ from Fig D1 and Fig D2 for the same settings.

## Appendix E. Representative NU of Multiple Wafers

$NU_{\mathrm{rep}}$ of [4.1](#41-comparison) is the NU computed after first averaging the mean thicknesses and the thickness standard deviations.

### E.1 Definition

The averages of the mean thickness $\mu_i$ and the thickness standard deviation $\sigma_i$ over $M$ wafers are below.

```math
\bar{\mu} = \frac{1}{M} \sum_{i=1}^{M} \mu_i \hspace{19em} (E1)
```

```math
\bar{\sigma} = \frac{1}{M} \sum_{i=1}^{M} \sigma_i \hspace{19em} (E2)
```

> **Definition: Representative NU**<br>
> The representative NU of $M$ wafers is the average thickness standard deviation divided by the average mean thickness.
> ```math
> NU_{\mathrm{rep}} := \frac{\bar{\sigma}}{\bar{\mu}} = \frac{\sum_{i=1}^{M} \sigma_i}{\sum_{i=1}^{M} \mu_i} \hspace{19em} (E3)
> ```

### E.2 Relationship with the NU Arithmetic Mean

The arithmetic mean of the wafer NU values $NU_i = \sigma_i / \mu_i$ is below.

```math
NU_{\mathrm{avg}} = \frac{1}{M} \sum_{i=1}^{M} \frac{\sigma_i}{\mu_i} \hspace{19em} (E4)
```

Substituting $\sigma_i = \mu_i\, NU_i$ into Eq. (E3) shows that the representative NU is the NU average weighted by mean thickness.

```math
NU_{\mathrm{rep}} = \sum_{i=1}^{M} w_i\, NU_i \hspace{19em} (E5)
```

```math
w_i = \frac{\mu_i}{\sum_{k=1}^{M} \mu_k} \hspace{19em} (E6)
```

If every wafer has the same mean thickness, $w_i = 1/M$ and so $NU_{\mathrm{rep}} = NU_{\mathrm{avg}}$.

### E.3 Application to Model Evaluation

Applying the same equations to the Baseline Model and the Proposed Model gives the following, where $\overline{\hat{\sigma}}^{(m)}$ and $\overline{\hat{\mu}}^{(m)}$ are Eqs. (E2) and (E1) computed from the predictions.

```math
NU_{\mathrm{rep,true}} = \frac{\bar{\sigma}}{\bar{\mu}} \hspace{19em} (E7)
```

```math
NU_{\mathrm{rep,pred}}^{(m)} = \frac{\overline{\hat{\sigma}}^{(m)}}{\overline{\hat{\mu}}^{(m)}} \hspace{19em} (E8)
```

```math
E_{\mathrm{NU,rep}}^{(m)} = \left| NU_{\mathrm{rep,pred}}^{(m)} - NU_{\mathrm{rep,true}} \right| \hspace{19em} (E9)
```

- The representative NU writes the NU prediction error with only two values, the mean thickness and the standard deviation over all wafers.
- It compares after summing, so over-prediction and under-prediction cancel between wafers, and it is a different metric from $D_{\mathrm{NU}}$ of Eq. (13) (Table 2).

## Appendix F. Relative and Absolute Error Improvement Rates

$D_{\mathrm{NU}}$, the purpose of this document, is the $q$ quantile of the NU absolute prediction errors. $R_{\mathrm{NU}}$ of Eq. (15) is therefore an absolute error improvement rate. This appendix compares $R_{\mathrm{NU}}$ with a relative error improvement rate.

### F.1 Definition

> **Definition: NU relative prediction error**<br>
> The NU relative prediction error of model $m$ on wafer $i$ is the NU absolute prediction error divided by the measured NU.
> ```math
> E_{\mathrm{rel},i}^{(m)} := \frac{E_{\mathrm{NU},i}^{(m)}}{NU_{i,\mathrm{true}}} \hspace{19em} (F1)
> ```

> **Definition: Relative error improvement rate**<br>
> The relative error improvement rate is the fraction by which the $q$ quantile of the NU relative prediction errors of $M$ wafers falls from the Baseline Model to the Proposed Model.
> ```math
> R_{\mathrm{rel}} := 1 - \frac{Q_q \left( {\lbrace E_{\mathrm{rel},i}^{(p)} \rbrace}_{i=1}^{M} \right)}{Q_q \left( {\lbrace E_{\mathrm{rel},i}^{(b)} \rbrace}_{i=1}^{M} \right)} \hspace{19em} (F2)
> ```

Substituting Eq. (18) into Eq. (F1) writes the NU relative prediction error in the two relative prediction errors alone.

```math
E_{\mathrm{rel},i}^{(m)} = \left| \frac{e_{\sigma,i}^{(m)} - e_{\mu,i}^{(m)}}{1 + e_{\mu,i}^{(m)}} \right| \hspace{19em} (F3)
```

The absolute error improvement rate in the comparison is $R_{\mathrm{NU}}$ of Eq. (15).

### F.2 Wafer Weighting

Solving Eq. (F1) gives the NU absolute prediction error as the NU relative prediction error multiplied by the measured NU.

```math
E_{\mathrm{NU},i}^{(m)} = NU_{i,\mathrm{true}}\, E_{\mathrm{rel},i}^{(m)} \hspace{19em} (F4)
```

Table F1 compares the two rates.

Table F1. Relative and absolute error improvement rates

| Aspect                                                 | $R_{\mathrm{rel}}$                                             | $R_{\mathrm{NU}}$                                    |
| :----------------------------------------------------: | :------------------------------------------------------------: | :--------------------------------------------------: |
| Wafer error                                            | $E_{\mathrm{rel},i}$                                           | $E_{\mathrm{NU},i}$                                  |
| Unit                                                   | -                                                              | %p                                                   |
| Weight on $E_{\mathrm{rel},i}$                         | 1                                                              | $NU_{i,\mathrm{true}}$                               |
| Signed error ($\hat{\sigma}_i = 5$)                    | -0.5                                                           | -1                                                   |
| Signed error ($\hat{\sigma}_i = 15$)                   | 0.5                                                            | 1                                                    |
| Signed error ($\hat{\sigma}_i = 20$)                   | 1.0                                                            | 2                                                    |
| Lower bound of the signed error ($\hat{\sigma}_i = 0$) | -1                                                             | $-NU_{i,\mathrm{true}}$                              |
| Use                                                    | Comparison across products and processes of different NU scale | Judgment in the same %p unit as the NU control limit |

- The signed error rows are for a wafer with $\mu_i = 500$, $\sigma_i = 10$ and $`e_{\mu,i} = 0`$, whose $NU_{i,\mathrm{true}}$ is 2 %.
- The signed error is $`NU_{i,\mathrm{pred}} / NU_{i,\mathrm{true}} - 1`$ in the $R_{\mathrm{rel}}$ column and $`NU_{i,\mathrm{pred}} - NU_{i,\mathrm{true}}`$ in the $R_{\mathrm{NU}}$ column.
- At $\hat{\sigma}_i = 5$ and 15, the two errors have the same size in both columns. Both values differ from $\sigma_i$ by 5.
- At $\hat{\sigma}_i = 5$ and 20, the two errors differ in size in both columns. The two values are 1/2 and 2 times $\sigma_i$.
- An under-prediction error has a lower bound, while an over-prediction error has no upper bound.

### F.3 Relationship between the Two Rates

The two rates are equal when $NU_{i,\mathrm{true}}$ is the same on every wafer. If $NU_{i,\mathrm{true}}$ in Eq. (F4) is the same positive number on every wafer, the positive homogeneity of $Q_q$ ([D.4](#d4-common-error-ratio)) scales $D_{\mathrm{NU}}$ of both models by the same factor.

```math
R_{\mathrm{NU}} = R_{\mathrm{rel}} \hspace{19em} (F5)
```

- When $NU_{i,\mathrm{true}}$ differs across wafers, the two rates differ. In $R_{\mathrm{NU}}$, the errors of wafers with large $NU_{i,\mathrm{true}}$ tend to set $Q_q$.
- For a wafer whose mean thickness is predicted exactly ($`e_{\mu,i} = 0`$), Eq. (F3) and Eq. (F4) become $`E_{\mathrm{rel},i} = \lvert e_{\sigma,i} \rvert`$ and $`E_{\mathrm{NU},i} = \lvert \hat{\sigma}_i - \sigma_i \rvert / \mu_i`$.

Table F2 gives the NU relative prediction errors of the wafers in Table 7.

Table F2. NU relative prediction errors of the example

| $i$        | $E_{\mathrm{rel},i}^{(b)}$ | $E_{\mathrm{rel},i}^{(p)}$ |
| :--------: | :------------------------: | :------------------------: |
| 1          | 0.1765                     | 0.0396                     |
| 2          | 0.1414                     | 0.0400                     |
| 3          | 0.0680                     | 0.0392                     |
| 4          | 0.2500                     | 0.0693                     |
| 5          | 0.0816                     | 0.0303                     |
| $Q_{0.95}$ | 0.2353                     | 0.0634                     |

- $R_{\mathrm{rel}} = 1 - 0.0634 / 0.2353 = 73.0$ %, while $R_{\mathrm{NU}}$ in Table 9 is 72.0 %.
- $NU_{i,\mathrm{true}}$ in Table 7 lies between 2.0 % and 4.0 %, and the two rates differ by 1.0 %p.
- Wafer 4 has the largest value of both errors for both models.
