# NU Prediction Model Improvement: Case Study of Within-Wafer Improvement
Version 6 | Created: 2026-12-24 | Updated: 2026-12-24 18:58 UTC<br>
217 lines | Reading: ~10 min | Understanding: ~1 h (senior science and engineering undergraduate)

- [1. Purpose](#1-purpose)
- [2. Conclusion](#2-conclusion)
- [3. Notation](#3-notation)
- [4. Assumptions](#4-assumptions)
- [5. Standard Deviation Prediction Error Reduction](#5-standard-deviation-prediction-error-reduction)
- [6. NU APE as a Function of the Reduction Rate](#6-nu-ape-as-a-function-of-the-reduction-rate)
- [7. Reduction Rate Minimizing the NU APE Quantile](#7-reduction-rate-minimizing-the-nu-ape-quantile)
- [8. Worked Example](#8-worked-example)
- [References](#references)
- [Appendix A. Terminology](#appendix-a-terminology)
    - [A.1 Glossary](#a1-glossary)
    - [A.2 Abbreviations](#a2-abbreviations)
    - [A.3 Symbol Pronunciation](#a3-symbol-pronunciation)

## 1. Purpose

**Problem Statement**:

- When only the Within-Wafer prediction of an NU prediction model is improved, it is not known whether the $q$ quantile of the NU APEs falls by as much as the standard deviation RPE does.

**Goal**:

1. In a virtual scenario where only the Within-Wafer prediction is improved, decide whether reducing the standard deviation RPE further always reduces the $q$ quantile of the NU APEs.
2. In the same scenario, determine the reduction rate of the standard deviation RPE that gives the smallest $q$ quantile of the NU APEs.

**Non-Goal**:

- Improving the prediction of the mean thickness.
- Judging, splitting and bounding an NU prediction improvement, which NU Prediction Model Improvement [[1](#ref-1)] covers.
- Validating an actual model.

## 2. Conclusion

1. Reducing the standard deviation RPE further does not always reduce the $q$ quantile of the NU APEs ([Section 7](#7-reduction-rate-minimizing-the-nu-ape-quantile)).
    - On data from assumed distributions, the 95 % quantile of the NU APEs is 0.2322 %p at a reduction rate of 91.6 % and rises to 0.2529 %p at 100 % ([Fig 1](#fig-1)).
2. The reduction rate that gives the smallest $q$ quantile of the NU APEs may depend on $q$, and a grid search approximates it ([Eq. (8)](#eq-8)).
    - On data from assumed distributions, a reduction rate of 91.6 % gives the smallest 95 % quantile of the NU APEs ([Fig 1](#fig-1)).

Table 1 below gives the input and output values used in the conclusions, and [Section 8](#8-worked-example) has the calculation.

Table 1. Input and output values of the conclusions

| Input                  | Value     | Output                                        | Value     |
| :--------------------: | :-------: | :-------------------------------------------: | :-------: |
| $q$                    | 0.95      | $D^{(b)}$                                     | 0.7919 %p |
| $M$                    | 100       | $R_{\sigma,q}^{\ast}$                         | 91.6 %    |
| $NU_{i,\mathrm{true}}$ | U[2, 4] % | $D^{(p)}$ at $R_\sigma = R_{\sigma,q}^{\ast}$ | 0.2322 %p |
| $m_\mu$                | -3 %      | $D^{(p)}$ at $R_\sigma = 100$ %               | 0.2529 %p |
| $s_\mu$                | 3 %       | -                                             | -         |
| $m_\sigma$             | -10 %     | -                                             | -         |
| $s_\sigma$             | 10 %      | -                                             | -         |

## 3. Notation

Table 2. Symbols

| Symbol                       | Meaning                                                                                        |
| :--------------------------: | :--------------------------------------------------------------------------------------------: |
| $M$                          | number of sample wafers                                                                        |
| $i$                          | wafer index, $1 \le i \le M$                                                                   |
| $m \in \lbrace b, p \rbrace$ | Baseline or Proposed Model                                                                     |
| $NU_{i,\mathrm{true}}$       | true NU of wafer $i$, $NU_{i,\mathrm{true}} \gt 0$                                             |
| $e_{\mu,i}^{(m)}$            | mean thickness RPE of wafer $i$, $e_{\mu,i}^{(m)} \gt -1$                                      |
| $e_{\sigma,i}^{(m)}$         | standard deviation RPE of wafer $i$, $e_{\sigma,i}^{(m)} \ge -1$                               |
| $e_{\mu,i}$                  | mean thickness RPE of wafer $i$ (common to both models)                                        |
| $E_i^{(m)}$                  | NU APE of wafer $i$                                                                            |
| $Q_q$                        | $q$ quantile operator, $0 \le q \le 1$, linear interpolation (Hyndman–Fan type 7 [[2](#ref-2)]) |
| $D^{(m)}$                    | $q$ quantile of the NU APEs                                                                    |
| $R$                          | reduction rate of the $q$ quantile of the NU APEs, $1 - D^{(p)} / D^{(b)}$                     |
| $R_\sigma$                   | reduction rate of the standard deviation RPE (common to all wafers)                            |
| $k_i$                        | error ratio $e_{\mu,i} / e_{\sigma,i}^{(b)}$ of wafer $i$                                      |
| $R_{\sigma,i}^{\ast}$        | $R_\sigma$ that minimizes the NU APE of wafer $i$                                              |
| $R_{\sigma,q}^{\ast}$        | $R_\sigma$ that minimizes $D^{(p)}$ under wafer-dependent $k_i$                                |
| $m_\mu$                      | mean of the distribution of $e_{\mu,i}$ of the Baseline Model                                  |
| $s_\mu$                      | standard deviation of the distribution of $e_{\mu,i}$ of the Baseline Model                    |
| $m_\sigma$                   | mean of the distribution of $e_{\sigma,i}^{(b)}$ of the Baseline Model                         |
| $s_\sigma$                   | standard deviation of the distribution of $e_{\sigma,i}^{(b)}$ of the Baseline Model           |

The equations use NU and errors as fractions; figures and numbers are multiplied by 100 and written in % and %p. [Appendix A.3](#a3-symbol-pronunciation) gives the pronunciation of the special symbols.

## 4. Assumptions

- An improvement scenario with a fixed mean thickness RPE is assumed.

<a id="eq-1"></a>

```math
e_{\mu,i}^{(p)} = e_{\mu,i}^{(b)} = e_{\mu,i} \hspace{19em} (1)
```

- The same $R_\sigma$ applies to every wafer; this is a virtual scenario, not guaranteed to hold for an actual model.
- The standard deviation RPE does not switch to the opposite sign ($0 \le R_\sigma \le 1$).
- $D^{(b)} \gt 0$. $k_i$ is defined when $e_{\sigma,i}^{(b)} \ne 0$.
- A better prediction of the standard deviation does not guarantee a better prediction of the whole Within-Wafer spatial variation component.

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

At $R_\sigma = 0$, $e_{\sigma,i}^{(p)} = e_{\sigma,i}^{(b)}$, and by Eq. (1) the mean thickness RPE is also the same, so the Proposed Model and the Baseline Model have the same wafer-level predictions of mean thickness, standard deviation and NU. The site-level thickness profiles need not be the same.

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

If the reduction rate differs by wafer, put the wafer-level rates into Eq. (5) and compute $Q_q$.

## 7. Reduction Rate Minimizing the NU APE Quantile

**Reducing the standard deviation RPE further does not always reduce the $q$ quantile of the NU APEs**, because wafers with different $k_i$ may have different minimizers. $R_\sigma$ lies in $[0, 1]$, so the $R_\sigma$ that minimizes the error of a wafer $i$ with $e_{\sigma,i}^{(b)} \ne 0$ in Eq. (5) is below.

<a id="eq-7"></a>

```math
R_{\sigma,i}^{\ast} := \min\left( 1, \max(0, 1 - k_i) \right) \hspace{19em} (7)
```

The smallest error is 0 only on wafers with $1 - k_i \in [0, 1]$. Then $D^{(p)}$ may not reach 0, $R$ generally differs from $R_\sigma$, and $R$ and the minimizer may depend on $q$ because a change of $q$ changes the wafer that sets $Q_q$. A general single closed form is hard to write, so the minimizer is defined below and approximated by a grid search over $R_\sigma$.

<a id="eq-8"></a>

```math
R_{\sigma,q}^{\ast} = \underset{0 \le R_\sigma \le 1}{\mathrm{arg\,min}}\; D^{(p)} \hspace{19em} (8)
```

## 8. Worked Example

The purpose of this example is to show the answers to the two Goals of [Section 1](#1-purpose) on data from assumed distributions. Plotting $D^{(p)}$ over $R_\sigma$ on a test dataset generated from those distributions gives Fig 1 below.

<a id="fig-1"></a>

<img src="within-wafer-improvement-case-study_fig/within-wafer-improvement.svg" width="700" style="max-width: 100%;" alt="Fig 1">

Fig 1. $q$ quantile of the NU APEs of the Proposed Model over the reduction rate $R_\sigma$

- The dashed line is $D^{(b)}$, and the arrow head touches the minimum of the Proposed Model at the approximation of $R_{\sigma,q}^{\ast}$ of Eq. (8).
- At $q = 0.95$, $R_{\sigma,q}^{\ast}$ is 91.6 %. $D^{(p)}$ is 0.7919 %p at $R_\sigma = 0$, 0.2322 %p at 91.6 % and 0.2529 %p at 100 %.
- The test dataset is wafers $i = 1, \dots, M$ ($M = 100$), with true NU drawn from the uniform distribution from 2 % to 4 % (seed 1).
- The Baseline Model's RPEs are drawn from $e_{\mu,i} \sim N(m_\mu, s_\mu^2)$ and $e_{\sigma,i}^{(b)} \sim N(m_\sigma, s_\sigma^2)$. $X_i \sim$ distribution means that each wafer draws its own value from the same distribution.
- The normal distributions are assumptions for illustration, with no measured basis. A normal distribution can give values of -1 or less, so an RPE of -1 or less is redrawn until it is greater than -1. This keeps the predicted mean thickness and the predicted standard deviation positive.
- The Proposed Model's RPEs follow Eqs. (1) and (3), so Fig 1 is a numerical result of the assumed improvement scenario, not a validation of an actual model.
- Fig 1 is computed by [src/within_wafer_improvement_case_study_figure.py](src/within_wafer_improvement_case_study_figure.py) in the same folder. Run it as `python3 src/within_wafer_improvement_case_study_figure.py --output-folder within-wafer-improvement-case-study_fig`; it needs numpy and matplotlib. $R_{\sigma,q}^{\ast}$ is approximated by a search over $R_\sigma$ in steps of 0.1 %.
- The interactive chart that shows $D^{(p)}$ while sliders change $q$, $M$, the error distributions and $R_\sigma$ is [within-wafer-improvement-case-study](https://ykim2718.github.io/Math/Statistical%20Process%20Control/NU-Prediction-Model-Improvement/within-wafer-improvement-case-study.html). It draws its own random sample, so its values differ from Fig 1 for the same settings.

## References

<a id="ref-1"></a>
[1] yRocket. [NU Prediction Model Improvement](https://github.com/ykim2718/Math/blob/main/Statistical%20Process%20Control/NU-Prediction-Model-Improvement/nu-prediction-model-improvement.md) ([Korean](https://github.com/ykim2718/Math/blob/main/Statistical%20Process%20Control/NU-Prediction-Model-Improvement/nu-prediction-model-improvement-ko.md)). GitHub.<br>
<a id="ref-2"></a>
[2] Hyndman, R. J., & Fan, Y. (1996). [Sample Quantiles in Statistical Packages](https://doi.org/10.1080/00031305.1996.10473566). *The American Statistician*, 50(4), 361–365.

---

## Appendix A. Terminology

### A.1 Glossary

- **%p**: the plain difference of two percentage (%) values.
- **APE**: the absolute difference between the predicted value and the measured value.
- **Baseline Model**: the prediction model fixed as the reference of the comparison.
- **NU**: the thickness standard deviation of a wafer divided by its mean thickness, multiplied by 100 when written in percent.
- **Proposed Model**: the prediction model compared with the Baseline Model.
- **RPE**: the difference of the predicted value minus the measured value, divided by the measured value.
- **Within-Wafer**: variation within a wafer. The spatial variation component that changes with the measurement site.

### A.2 Abbreviations

- **APE**: absolute prediction error
- **NU**: Non-Uniformity
- **RPE**: relative prediction error

### A.3 Symbol Pronunciation

- $R_{\sigma,q}^{\ast}$: read "R sigma q star".
- $\in$: read "element of".
- $\sim$: read "is distributed as".
- $:=$: read "is defined as".
