# NU Prediction Model Improvement: Case Study of Within-Wafer Improvement
Version 11 | Created: 2026-12-24 | Updated: 2026-12-24 19:28 UTC<br>
291 lines | Reading: ~20 min | Understanding: ~1.5 h (senior science and engineering undergraduate)

- [1. Purpose](#1-purpose)
- [2. Conclusion](#2-conclusion)
- [3. Notation](#3-notation)
- [4. Assumptions](#4-assumptions)
- [5. Standard Deviation Prediction Error Reduction](#5-standard-deviation-prediction-error-reduction)
- [6. NU APE as a Function of the Reduction Rate](#6-nu-ape-as-a-function-of-the-reduction-rate)
- [7. Reduction Rate Minimizing the NU APE Quantile](#7-reduction-rate-minimizing-the-nu-ape-quantile)
- [8. NU Upper Bound at the Target Standard Deviation Ratio](#8-nu-upper-bound-at-the-target-standard-deviation-ratio)
- [9. Worked Example](#9-worked-example)
    - [9.1 NU APE Quantile over the Reduction Rate](#91-nu-ape-quantile-over-the-reduction-rate)
    - [9.2 Minimizing Reduction Rate](#92-minimizing-reduction-rate)
    - [9.3 NU Upper Bound](#93-nu-upper-bound)
- [References](#references)
- [Appendix A. Terminology](#appendix-a-terminology)
    - [A.1 Glossary](#a1-glossary)
    - [A.2 Abbreviations](#a2-abbreviations)
    - [A.3 Symbol Pronunciation](#a3-symbol-pronunciation)

## 1. Purpose

**Problem Statement**:

- When only the Within-Wafer prediction of an NU prediction model is improved, it is not known whether reducing the standard deviation RPE further always reduces the $q$ quantile of the NU APEs.

**Goal**:

1. In a virtual scenario where only the Within-Wafer prediction is improved, decide whether reducing the standard deviation RPE further always reduces the $q$ quantile of the NU APEs.
2. In the same scenario, determine the reduction rate of the standard deviation RPE that gives the smallest $q$ quantile of the NU APEs.
3. For NU Accuracy Improvement, compute the NU Upper Bound at each target standard deviation ratio.

**Non-Goal**:

- Improving the prediction of the mean thickness.
- Judging an NU prediction improvement and splitting it into factors, which NU Prediction Model Improvement [[1](#ref-1)] covers.
- Validating an actual model.

## 2. Conclusion

1. Reducing the standard deviation RPE further does not always reduce the $q$ quantile of the NU APEs ([Section 7](#7-reduction-rate-minimizing-the-nu-ape-quantile)).
    - On data from assumed distributions, the 95 % quantile of the NU APEs is 0.2322 %p at a reduction rate of 91.6 % and rises to 0.2529 %p at 100 % ([Fig 1](#fig-1)).
2. The reduction rate that gives the smallest $q$ quantile of the NU APEs may depend on $q$, and a grid search approximates it ([Eq. (8)](#eq-8)).
    - On data from assumed distributions, a reduction rate of 91.6 % gives the smallest 95 % quantile of the NU APEs ([Fig 1](#fig-1)).
3. The NU Upper Bound at a target standard deviation ratio is $T(\kappa)$, and reducing the ratio does not always reduce it ([Eq. (11)](#eq-11)).
    - On data from assumed distributions, the Proposed Model at a reduction rate of 91.6 % has its smallest NU Upper Bound, 0.2898 %p, at the current standard deviation ratio of 0.9919, and the bound rises to 0.415 %p at a ratio of 0.8 and 0.5652 %p at 0.6 ([Table 2](#table-2)).

## 3. Notation

Table 1. Symbols

| Symbol                       | Meaning                                                                                         |
| :--------------------------: | :---------------------------------------------------------------------------------------------: |
| $M$                          | number of sample wafers                                                                         |
| $i$                          | wafer index, $1 \le i \le M$                                                                    |
| $m \in \lbrace b, p \rbrace$ | Baseline or Proposed Model                                                                      |
| $NU_{i,\mathrm{true}}$       | true NU of wafer $i$, $NU_{i,\mathrm{true}} \gt 0$                                              |
| $e_{\mu,i}^{(m)}$            | mean thickness RPE of wafer $i$, $e_{\mu,i}^{(m)} \gt -1$                                       |
| $e_{\sigma,i}^{(m)}$         | standard deviation RPE of wafer $i$, $e_{\sigma,i}^{(m)} \ge -1$                                |
| $e_{\mu,i}$                  | mean thickness RPE of wafer $i$ (common to both models)                                         |
| $E_i^{(m)}$                  | NU APE of wafer $i$                                                                             |
| $Q_q$                        | $q$ quantile operator, $0 \le q \le 1$, linear interpolation (Hyndman–Fan type 7 [[2](#ref-2)]) |
| $D^{(m)}$                    | $q$ quantile of the NU APEs                                                                     |
| $R_\sigma$                   | reduction rate of the standard deviation RPE (common to all wafers)                             |
| $k_i$                        | error ratio $e_{\mu,i} / e_{\sigma,i}^{(b)}$ of wafer $i$, $e_{\sigma,i}^{(b)} \ne 0$           |
| $R_{\sigma,i}^{\ast}$        | $R_\sigma$ that minimizes the NU APE of wafer $i$                                               |
| $R_{\sigma,q}^{\ast}$        | $R_\sigma$ that minimizes $D^{(p)}$                                                             |
| $m_\mu$                      | mean of the distribution of $e_{\mu,i}$ of the Baseline Model                                   |
| $s_\mu$                      | standard deviation of the distribution of $e_{\mu,i}$ of the Baseline Model                     |
| $m_\sigma$                   | mean of the distribution of $e_{\sigma,i}^{(b)}$ of the Baseline Model                          |
| $s_\sigma$                   | standard deviation of the distribution of $e_{\sigma,i}^{(b)}$ of the Baseline Model            |
| $\sigma_i$                   | true thickness standard deviation of wafer $i$, $\sigma_i \gt 0$                                |
| $\bar{\sigma}$               | mean of $\sigma_i$ over the wafers                                                              |
| $`\hat{\sigma}_i^{(p)}`$     | predicted thickness standard deviation of wafer $i$, $`\sigma_i ( 1 + e_{\sigma,i}^{(p)} )`$    |
| $`\bar{\hat{\sigma}}^{(p)}`$ | mean of $`\hat{\sigma}_i^{(p)}`$ over the wafers                                                |
| $\kappa^{(p)}$               | current standard deviation ratio, $\kappa^{(p)} \gt 0$                                          |
| $\kappa$                     | target standard deviation ratio, $0 \le \kappa \le \kappa^{(p)}$                                |
| $e_{\sigma,i}(\kappa)$       | standard deviation RPE of wafer $i$ at the ratio $\kappa$                                       |
| $T(\kappa)$                  | NU Upper Bound at the standard deviation ratio $\kappa$, $T(\kappa) \ge 0$                      |

The equations use NU and errors as fractions; figures and numbers are multiplied by 100 and written in % and %p. [Appendix A.3](#a3-symbol-pronunciation) gives the pronunciation of the special symbols.

## 4. Assumptions

- An improvement scenario with a fixed mean thickness RPE is assumed.

<a id="eq-1"></a>

```math
e_{\mu,i}^{(p)} = e_{\mu,i}^{(b)} = e_{\mu,i} \hspace{19em} (1)
```

- The same $R_\sigma$ applies to every wafer; this is a virtual scenario, not guaranteed to hold for an actual model.
- The standard deviation RPE does not switch to the opposite sign ($0 \le R_\sigma \le 1$).
- Every wafer has the same true mean thickness. $\sigma_i$ is then proportional to $NU_{i,\mathrm{true}}$, so the standard deviation ratio and the NU Upper Bound can be computed from the true NU, without the true thickness.
- When the standard deviation ratio is reduced, every $`\hat{\sigma}_i^{(p)}`$ moves toward their mean by the same factor $`\kappa / \kappa^{(p)}`$, while that mean and the mean thickness RPEs do not change. This virtual condition is taken from 6.8 of [[1](#ref-1)] and is not a method of improving a model.

## 5. Standard Deviation Prediction Error Reduction

On a wafer with $e_{\sigma,i}^{(b)} \ne 0$, $R_\sigma$ is the reduction rate below.

<a id="eq-2"></a>

```math
R_\sigma := 1 - \frac{\left| e_{\sigma,i}^{(p)} \right|}{\left| e_{\sigma,i}^{(b)} \right|} \hspace{19em} (2)
```

The sign of the standard deviation RPE does not change ([Section 4](#4-assumptions)), so solving Eq. (2) for $e_{\sigma,i}^{(p)}$ gives the equation below. The improvement scenario uses it on wafers with $e_{\sigma,i}^{(b)} = 0$ as well.

<a id="eq-3"></a>

```math
e_{\sigma,i}^{(p)} = (1 - R_\sigma)\, e_{\sigma,i}^{(b)}, \quad R_\sigma \in [0, 1] \hspace{19em} (3)
```

## 6. NU APE as a Function of the Reduction Rate

Eq. (4) writes the NU APE in the two RPEs. Its derivation is in Appendix B.1 of [[1](#ref-1)].

<a id="eq-4"></a>

```math
E_i^{(m)} = NU_{i,\mathrm{true}} \left| \frac{e_{\sigma,i}^{(m)} - e_{\mu,i}^{(m)}}{1 + e_{\mu,i}^{(m)}} \right| \hspace{19em} (4)
```

Substituting Eqs. (1) and (3) into Eq. (4) makes the NU APE of wafer $i$ a function of $R_\sigma$.

<a id="eq-5"></a>

```math
E_i(R_\sigma) = NU_{i,\mathrm{true}} \left| \frac{(1 - R_\sigma)\, e_{\sigma,i}^{(b)} - e_{\mu,i}}{1 + e_{\mu,i}} \right| \hspace{19em} (5)
```

$E_i^{(b)} = E_i(0)$ and $E_i^{(p)} = E_i(R_\sigma)$, and wafers with $e_{\sigma,i}^{(b)} = 0$ are included. $D^{(b)}$ and $D^{(p)}$ follow from putting these two values into Eq. (6).

<a id="eq-6"></a>

```math
D^{(m)} := Q_q \left( {\lbrace E_i^{(m)} \rbrace}_{i=1}^{M} \right) \hspace{19em} (6)
```

## 7. Reduction Rate Minimizing the NU APE Quantile

**Reducing the standard deviation RPE further does not always reduce the $q$ quantile of the NU APEs**, because in Eq. (5) the NU APE of a wafer with $k_i \gt 0$ rises once $R_\sigma$ exceeds $\max(0, 1 - k_i)$. $R_\sigma$ lies in $[0, 1]$, so the $R_\sigma$ that minimizes the NU APE of a wafer $i$ with $e_{\sigma,i}^{(b)} \ne 0$ is below.

<a id="eq-7"></a>

```math
R_{\sigma,i}^{\ast} := \min\left( 1, \max(0, 1 - k_i) \right) \hspace{19em} (7)
```

The smallest NU APE is 0 only on wafers with $1 - k_i \in [0, 1]$. Then $D^{(p)}$ may not reach 0, and the minimizer may depend on $q$ because a change of $q$ changes the wafer that sets $Q_q$. A general single closed form is hard to write, so the minimizer is defined below and approximated by a grid search over $R_\sigma$.

<a id="eq-8"></a>

```math
R_{\sigma,q}^{\ast} := \underset{0 \le R_\sigma \le 1}{\mathrm{arg\,min}}\; D^{(p)} \hspace{19em} (8)
```

## 8. NU Upper Bound at the Target Standard Deviation Ratio

**When the standard deviation ratio of the Proposed Model is reduced to $\kappa$, the NU Upper Bound is $T(\kappa)$ of Eq. (11).** The calculation follows 6.8, Eqs. (39) to (41), of [[1](#ref-1)]. The standard deviation ratio is the standard deviation of $`\hat{\sigma}_i^{(p)}`$ over the $M$ wafers divided by that of $\sigma_i$, and its current value is below. To keep the numerator and the denominator of Eq. (9) from being 0, neither the $\sigma_i$ nor the $`\hat{\sigma}_i^{(p)}`$ are taken to be all equal.

<a id="eq-9"></a>

```math
\kappa^{(p)} := \sqrt{\frac{\sum_{i=1}^{M} \left( \hat{\sigma}_i^{(p)} - \bar{\hat{\sigma}}^{(p)} \right)^2}{\sum_{i=1}^{M} \left( \sigma_i - \bar{\sigma} \right)^2}} \hspace{19em} (9)
```

Scaling the distance of $`\hat{\sigma}_i^{(p)}`$ from their mean by $`\kappa / \kappa^{(p)}`$ gives the standard deviation RPE below.

<a id="eq-10"></a>

```math
e_{\sigma,i}(\kappa) := \frac{1}{\sigma_i} \left[ \bar{\hat{\sigma}}^{(p)} + \frac{\kappa}{\kappa^{(p)}} \left( \hat{\sigma}_i^{(p)} - \bar{\hat{\sigma}}^{(p)} \right) \right] - 1 \hspace{19em} (10)
```

$T(\kappa)$ is the $q$ quantile of the wafer-wise NU APE bounds. Each bound applies the triangle inequality to the numerator of Eq. (4) and $`1 + e_{\mu,i} \ge 1 - \lvert e_{\mu,i} \rvert`$ to its denominator, and is defined for $`\lvert e_{\mu,i} \rvert \lt 1`$.

<a id="eq-11"></a>

```math
T(\kappa) := Q_q \left( {\left\lbrace NU_{i,\mathrm{true}}\, \frac{\left| e_{\sigma,i}(\kappa) \right| + \left| e_{\mu,i} \right|}{1 - \left| e_{\mu,i} \right|} \right\rbrace}_{i=1}^{M} \right) \hspace{19em} (11)
```

The GMI is $D^{(b)} - T(\kappa)$. A smaller $\kappa$ does not always give a smaller $T(\kappa)$, because on a wafer whose $\sigma_i$ differs from $`\bar{\hat{\sigma}}^{(p)}`$, moving $`\hat{\sigma}_i^{(p)}`$ toward the mean can increase the size of the standard deviation RPE.

## 9. Worked Example

On data from assumed distributions, the answers to Goals 1, 2 and 3 are in [9.1](#91-nu-ape-quantile-over-the-reduction-rate), [9.2](#92-minimizing-reduction-rate) and [9.3](#93-nu-upper-bound), in that order. All three calculations use the test dataset below, with $q = 0.95$.

- The test dataset is wafers $i = 1, \dots, M$ ($M = 100$), with true NU drawn from the uniform distribution from 2 % to 4 %. The random seed is 1.
- The Baseline Model's RPEs are drawn from $e_{\mu,i} \sim N(m_\mu, s_\mu^2)$ and $e_{\sigma,i}^{(b)} \sim N(m_\sigma, s_\sigma^2)$, where $m_\mu$ is -3 %, $s_\mu$ is 3 %, $m_\sigma$ is -10 % and $s_\sigma$ is 10 %.
- The normal distributions are assumptions for illustration, with no measured basis. An RPE of -1 or less is redrawn to keep the predicted mean thickness and the predicted standard deviation positive; no value in this test dataset was redrawn.
- The Proposed Model's RPEs follow Eqs. (1) and (3), so the results below are numerical results of the assumed improvement scenario, not a validation of an actual model.
- Fig 1, Fig 2 and Table 2 are computed by [src/within_wafer_improvement_case_study_figure.py](src/within_wafer_improvement_case_study_figure.py) in the same folder. Run it as `python3 src/within_wafer_improvement_case_study_figure.py --output-folder within-wafer-improvement-case-study_fig`; it needs numpy and matplotlib.

### 9.1 NU APE Quantile over the Reduction Rate

Raising the reduction rate from 91.6 % to 100 % increases $D^{(p)}$ from 0.2322 %p to 0.2529 %p. Plotting $D^{(p)}$ over $R_\sigma$ gives Fig 1 below.

<a id="fig-1"></a>

<img src="within-wafer-improvement-case-study_fig/within-wafer-improvement.svg" width="700" style="max-width: 100%;" alt="Fig 1">

Fig 1. $q$ quantile of the NU APEs of the Proposed Model over the reduction rate $R_\sigma$

The interactive chart is [within-wafer-improvement-case-study](https://ykim2718.github.io/Math/Statistical%20Process%20Control/NU-Prediction-Model-Improvement/within-wafer-improvement-case-study.html), which shows $D^{(p)}$ while sliders change $q$, $M$, the error distributions and $R_\sigma$. It draws its own random sample, so its values differ from Fig 1 for the same settings.

### 9.2 Minimizing Reduction Rate

The reduction rate $R_{\sigma,q}^{\ast}$ that gives the smallest $D^{(p)}$ is 91.6 %. It is the approximation of Eq. (8) by a search over $R_\sigma$ in steps of 0.1 %, and the arrow head in Fig 1 touches it.

### 9.3 NU Upper Bound

$T(\kappa)$ is smallest, 0.2898 %p, at the current standard deviation ratio of 0.9919 and rises to 0.415 %p at a ratio of 0.8 and 0.5652 %p at 0.6. Computing Eq. (11) at several ratios for the Proposed Model at the reduction rate of 91.6 % found in [9.2](#92-minimizing-reduction-rate) gives Table 2 below.

<a id="table-2"></a>

Table 2. $T(\kappa)$ and GMI at $R_\sigma = 91.6$ % ($D^{(b)} = 0.7919$ %p)

| $\kappa$         | $T(\kappa)$ (%p) | GMI (%p) |
| :--------------: | :--------------: | :------: |
| 0.9919 (current) | 0.2898           | 0.5021   |
| 0.8              | 0.415            | 0.3769   |
| 0.6              | 0.5652           | 0.2267   |

- The current standard deviation ratio is $`\kappa^{(p)}`$ of Eq. (9). It is below 1, so there is no over-dispersion to reduce.
- Reducing $\kappa$ leaves the true standard deviations $\sigma_i$ unchanged and changes only the predicted standard deviations $`\hat{\sigma}_i^{(p)}`$. $\kappa \lt 1$ means that the predicted standard deviations spread less over the wafers than the true ones, not that the prediction has improved.
- Computing $T(\kappa)$ from 0 to $`\kappa^{(p)}`$ in steps of 0.001 also gives the smallest value at $`\kappa^{(p)}`$.

Reducing the standard deviation ratio raises $T(\kappa)$ and lowers the GMI in the steps below.

1. The current $`\hat{\sigma}_i^{(p)}`$ are already close to $\sigma_i$. The largest size of the standard deviation RPE on any wafer is 0.02904.
2. A smaller ratio moves $`\hat{\sigma}_i^{(p)}`$ toward $`\bar{\hat{\sigma}}^{(p)}`$, not toward $\sigma_i$. The prediction of the wafer with the largest true NU therefore falls further, and that of the wafer with the smallest true NU rises.
3. The size of the standard deviation RPE therefore exceeds its current value on 80 of the 100 wafers at $\kappa = 0.8$ and on 88 at $\kappa = 0.6$. Its mean over the wafers is 0.01089 at the current ratio, 0.0348 at $\kappa = 0.8$ and 0.06942 at $\kappa = 0.6$.
4. In Eq. (11), $`\lvert e_{\mu,i} \rvert`$ stays the same and only $`\lvert e_{\sigma,i}(\kappa) \rvert`$ changes. The NU APE bound grows on the wafers where this size grows, and its 95 % quantile $T(\kappa)$ rises from its current value by 0.1252 %p at $\kappa = 0.8$ and by 0.2754 %p at $\kappa = 0.6$.
5. $D^{(b)}$ does not depend on $\kappa$, so the GMI falls by as much as $T(\kappa)$ rises.

**The predictions get worse at both ends because, when the standard deviation ratio is reduced, a prediction moves farther on a wafer farther from the mean $`\bar{\hat{\sigma}}^{(p)}`$ of the predicted standard deviations.** The two ends are the wafers with the smallest and the largest true NU. Reducing $\kappa$ from the current 0.9919 to 0.8 and 0.6 gives Fig 2 below.

<a id="fig-2"></a>

<img src="within-wafer-improvement-case-study_fig/standard-deviation-ratio-shift.svg" width="900" style="max-width: 100%;" alt="Fig 2">

Fig 2. Move of the predicted standard deviations toward their mean and the resulting RPE sizes at $R_\sigma = 91.6$ %

- (a) Each gray vertical line is how far the prediction moves from its current value to its value at $\kappa = 0.6$. Eq. (10) multiplies the difference between $`\hat{\sigma}_i^{(p)}`$ and the mean by the same factor $`\kappa / \kappa^{(p)}`$ on every wafer, so the move is 19.34 % ($\kappa = 0.8$) and 39.51 % ($\kappa = 0.6$) of that difference and grows with the distance from the mean.
- (b) At $\kappa = 0.8$ and $\kappa = 0.6$, the size of the standard deviation RPE is larger at both ends than in the middle. It is largest on the wafer with the smallest true NU, 0.0889 and 0.1891 respectively.

## References

<a id="ref-1"></a>
[1] yRocket. [NU Prediction Model Improvement](https://github.com/ykim2718/Math/blob/main/Statistical%20Process%20Control/NU-Prediction-Model-Improvement/nu-prediction-model-improvement.md) ([Korean](https://github.com/ykim2718/Math/blob/main/Statistical%20Process%20Control/NU-Prediction-Model-Improvement/nu-prediction-model-improvement-ko.md)). GitHub.<br>
<a id="ref-2"></a>
[2] Hyndman, R. J., & Fan, Y. (1996). [Sample Quantiles in Statistical Packages](https://doi.org/10.1080/00031305.1996.10473566). *The American Statistician*, 50(4), 361–365.

---

## Appendix A. Terminology

### A.1 Glossary

- **%p**: the plain difference of two percentage (%) values.
- **APE**: the absolute value of the predicted value minus the measured value.
- **Baseline Model**: the prediction model fixed as the reference of the comparison.
- **GMI**: $D^{(b)} - T(\kappa)$. It is the lower bound on the reduction of the $q$ quantile of the NU APEs guaranteed by a Proposed Model whose RPE sizes do not exceed those used in Eq. (11).
- **NU**: the thickness standard deviation of a wafer divided by its mean thickness, multiplied by 100 when written in percent.
- **NU Upper Bound**: the upper bound of the $q$ quantile of the NU APEs. In this document it is $T(\kappa)$ of Eq. (11).
- **over-dispersion**: the state in which the standard deviation ratio is above 1.
- **Proposed Model**: the prediction model compared with the Baseline Model.
- **RPE**: the difference of the predicted value minus the measured value, divided by the measured value.
- **Within-Wafer**: variation within a wafer. The spatial variation component that changes with the measurement site.

### A.2 Abbreviations

- **APE**: absolute prediction error
- **GMI**: Guaranteed Minimum Improvement
- **NU**: Non-Uniformity
- **RPE**: relative prediction error

### A.3 Symbol Pronunciation

- $R_{\sigma,q}^{\ast}$: read "R sigma q star".
- $\kappa$: read "kappa".
- $\bar{\sigma}$: read "sigma bar".
- $\in$: read "element of".
- $\sim$: read "is distributed as".
- $:=$: read "is defined as".
