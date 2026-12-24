# SPC (Statistical Process Control)
Version 43 | Created: 2026-09-04 | Updated: 2026-12-24 18:49 UTC

> This folder covers the statistics that decide whether a running process is behaving, and whether
> its behaviour is good enough for the product.
> Its documents work outward from a single measurement on a stable process to the hundreds of sensor
> channels a tool leaves behind.

## 1. Scope

Statistical process control is the practice of separating two kinds of variation with statistics
computed from the process itself. Common cause variation is the sum of many small influences that
are always present, and it is a property of the process; special cause variation comes from an
identifiable event and can be found and removed. Confusing the two makes a process worse in either
direction, because adjusting for common cause variation adds to it, and dismissing a special cause
leaves it in place.

Every method here follows from that split. A control chart declares which of the two is present, and
a pair of charts separates the two things a distribution can do, move and widen. A capability index
asks a different question — whether the stable process meets its specification — and it is only
meaningful once the charts have settled the first one. A uniformity index is the same
dispersion statistic applied inside a single wafer rather than across a run. Multivariate methods
carry the whole idea over to the case where the measurement is not one number but a vector of
correlated sensor channels.

The material is written for semiconductor process and metrology data, so the worked examples are
film thickness, subgroup measurements across wafers, and equipment sensor traces.

## 2. Documents

Table 1. Documents in this folder

| Document | Language | Description |
|---|---|---|
| [Shewhart-Chart/shewhart-chart.md](Shewhart-Chart/shewhart-chart.md) | Korean | It covers the common and special cause split the chart is built on, why the limits sit at three sigma and what false alarm rate that buys, the chart types for variables and attributes, the average run length to a signal, the Western Electric run rules, and why being in control is not the same as being capable. |
| [S-Chart/s-chart.md](S-Chart/s-chart.md) | Korean | It covers the subgroup standard deviation as a chart statistic — why it is a biased estimator of sigma and how $c_4$ corrects it, where the $B_3$ and $B_4$ limits come from and why small subgroups have no lower limit, how the range loses efficiency as the subgroup grows, and the $A_3$ constant that ties the pair to the mean chart. |
| [Xbar-S-Chart/xbar-s-chart.md](Xbar-S-Chart/xbar-s-chart.md) | Korean | It reads the mean chart and the s chart as one pair: the constants that tie them together, why the s chart is read first, and the two paths by which the spread reaches the mean chart — inflating the scatter of the points while the limits are held, then widening the limits themselves once the new spread is accepted, which costs the mean chart an average run length of 4.5 against 33.4 on a one sigma shift. An appendix takes the case of a spread that jumps while the mean holds as a case study, calls it an excursion, and carries the defect rate that follows along with the four things to rule out before saying so. |
| [Process-Capability-Index/process-capability-index.md](Process-Capability-Index/process-capability-index.md) | English, [Korean](Process-Capability-Index/process-capability-index-ko.md) | It defines $C_p$, $k$ and $C_{pk}$, derives $C_{pk} = (1-k)C_p$, converts each index into a defect rate, and shows with three worked processes why the indices are read together: the same $C_p$ with different centring costs a factor of twenty in defect rate, and the same $C_{pk}$ can mean either a misaligned process or a wide one. It also sets out the priority graded requirement a fab attaches to each measured parameter, with a $C_{pk}$ minimum, a $k$ maximum and a disposition rule on each grade. |
| [Uniformity/wafer-uniformity-index.md](Uniformity/wafer-uniformity-index.md) | English, [Korean](Uniformity/wafer-uniformity-index-ko.md) | It gives the two standard formulas for within-wafer uniformity, the range method and the standard deviation method, what each measures physically, why neither can see the spatial signature that determines the corrective action, why the range index grows with the measurement point count, and how the index is used across deposition, etch, CMP, implant and lithography. |
| [Multivariate-SPC/multivariate-spc.md](Multivariate-SPC/multivariate-spc.md) | English, [Korean](Multivariate-SPC/multivariate-spc-ko.md) | It covers why one chart per sensor fails on a tool with many correlated channels, the Hotelling $T^2$ chart as a Mahalanobis distance with its $F$ based limit, PCA monitoring with the score space $T^2$ and the SPE residual statistic, what each of the two catches, contribution analysis and its smearing, and the fault detection use in a fab. |
| [Intervals/RMSE-Intervals/rmse-intervals-and-spc.md](Intervals/RMSE-Intervals/rmse-intervals-and-spc.md) | English, [Korean](Intervals/RMSE-Intervals/rmse-intervals-and-spc-ko.md) | It separates the four intervals drawn around a prediction from the RMSE (the RMSE, prediction, confidence and tolerance intervals) by what they cover and the multiplier they use; shows that plus or minus 1.96 times the RMSE holds a new error with a probability below 95 percent, 94 percent at 28 errors, and that the 97.5 percent point of Student's t restores it; and names the interval each SPC limit drawn on predicted values uses: the prediction interval for the error limit, the RMSE interval for the guard band, and the normal interval for the control limit. |
| [APC Performance Metrics/apc-performance-metrics-ko.md](APC%20Performance%20Metrics/apc-performance-metrics-ko.md) | Korean | It sets out the criteria an APC performance metric should meet — independence from the baseline and a measure of what the control algorithm contributes — and checks six candidates against them: target RMSE reduction, normalized target RMSE (equivalent to $C_{pm}$), control efficiency, the Harris index, standard deviation reduction and variance reduction rate (VRR). It derives the conversions $SDR = 1 - \sqrt{1 - VRR}$ and $C_{p,\mathrm{APC}}/C_{p0} = 1/\sqrt{1 - VRR}$, proposes VRR of at least 50 percent as the APC target, and records that no single metric meets both criteria at once. |
| [NU-Prediction-Model-Improvement/nu-prediction-model-improvement.md](NU-Prediction-Model-Improvement/nu-prediction-model-improvement.md) | English, [Korean](NU-Prediction-Model-Improvement/nu-prediction-model-improvement-ko.md) | It quantifies how much a proposed wafer thickness prediction model improves on a baseline in Non-Uniformity (NU, $1\sigma/\mu$) terms. Thickness is split into a between-wafer mean and a within-wafer spatial component; the wafer-level NU absolute prediction error is summarized by its $q$th percentile over the wafers (P95 in the examples), and the improvement is the change and the reduction rate of that percentile. The NU error is written in the relative prediction errors of the wafer mean and standard deviation, $E = NU_{\mathrm{true}} \lvert (e_\sigma - e_\mu)/(1 + e_\mu) \rvert$, which splits the improvement into between-wafer, within-wafer and interaction effects, and shows that the two errors cancel when $e_\sigma = e_\mu$; an upper bound on the change of that percentile from bounds on the mean and variance relative prediction errors of the proposed model follows, and a five-wafer worked example carries every step, including the bound after reducing the over-dispersion of the predicted standard deviation. Appendix C splits the percentile error of each model into the contributions of the mean and the standard deviation prediction with a Shapley decomposition against the true values, and the reduction rate into the decreases of those contributions. |
| [NU-Prediction-Model-Improvement/within-wafer-improvement-case-study.md](NU-Prediction-Model-Improvement/within-wafer-improvement-case-study.md) | English, [Korean](NU-Prediction-Model-Improvement/within-wafer-improvement-case-study-ko.md) | It treats a within-wafer-only improvement on the $q$ quantile of the NU absolute prediction errors of [nu-prediction-model-improvement.md](NU-Prediction-Model-Improvement/nu-prediction-model-improvement.md): with the mean error fixed and the standard deviation error reduced at a common rate $R_\sigma$, the minimizing rate can differ between wafers and with $q$ and is found by a grid search, so reducing the standard deviation error further can make the quantile larger. An interactive chart is [within-wafer-improvement-case-study](https://ykim2718.github.io/Math/Statistical%20Process%20Control/NU-Prediction-Model-Improvement/within-wafer-improvement-case-study.html). |
| [NU-Prediction-Model-Improvement/nu-prediction-model-improvement-case-study-ko.md](NU-Prediction-Model-Improvement/nu-prediction-model-improvement-case-study-ko.md) | Korean | It is the case study of [nu-prediction-model-improvement.md](NU-Prediction-Model-Improvement/nu-prediction-model-improvement.md), applying its percentile NU error framework to a measured test set of 44 wafers, against a baseline that predicts the median per-wafer train NU of 1.412 % for every wafer, to find which factors drive NU model accuracy, how to improve them, and how the proposed model differs from the baseline. It sets the accuracy target from the measured NU alone with two bounds: the NU Upper Bound (Eqs. (23) and (35) of the note) gives the relative prediction errors that keep the P95 error within a target (30.4 % in standard deviation and 3 % in mean for 1.5 %p), and the Guaranteed Minimum Improvement (the baseline error minus the bound of Eq. (35) of the note) gives those that guarantee an improvement over the baseline: with every wafer within 1 % in mean, a variance relative prediction error below 89.3 % on every wafer guarantees a P95 improvement. The proposed model misses this target because three wafers exceed 100 % in variance (at most 189.7 %), although its measured P95 error falls by 1.193 %p; after a linear recalibration of the predicted standard deviation the Guaranteed Minimum Improvement is +0.167 %p. A Shapley decomposition against the true values (Appendix C of the note) splits the $Q_q$ of the NU absolute prediction error of each model into the contributions of the standard deviation and the mean prediction, and the improvement rate into the decreases of those contributions; the standard deviation accounts for most of the error of both models and of the improvement (P95: 38.0 %p of the 40.5 % rate, against 2.4 %p for the mean); the paired bootstrap CI of the P95 and P99 rates includes 0. The small gain in the P95 tail is linked to the positive bias and over-dispersion of the predicted standard deviation on high-NU wafers, possibly from extrapolation, and a linear recalibration of the predicted standard deviation is shown to cut the P95 error by more than half under leave-one-out validation, still to be confirmed on independent data. It also shows that a perfect standard deviation prediction would raise the P95 rate from 40.5 % to 98.5 %. Appendices show that the Shapley contribution is invariant when the standard deviation is reparameterized as the variance, what is lost when the proportional error assumption of Eq. (E3) fails, and that the recalibration line shows no departure from linearity. |

Each subfolder also holds the script that produced its figure and the csv tables the document quotes,
so every number in the text can be traced to a run rather than to a table copied from elsewhere.

## 3. Order Of Use

1. Establish the subgroup first. A subgroup must contain only common cause variation, so wafers from
   different chambers do not belong in one, and getting this wrong widens the limits until the chart
   signals nothing.
2. Chart the dispersion before the location. The limits of a mean chart are computed from an
   estimate of the spread, so those limits mean nothing until the spread itself is in control.
3. Remove the special causes the charts find, and only then compute a capability index. An index
   estimated on an unstable process does not predict the next period.
4. Read the capability pair rather than one index. $C_p$ and $k$ separate a process that is too wide
   from one that is merely off centre, and the two call for different and differently priced work.
5. Track the within-wafer uniformity index as its own statistic. It is one term of the variance
   budget, not the whole of it, so it sits beside a chart of the wafer mean rather than replacing it.
6. Move to the multivariate statistics when the thing being watched is the tool rather than the
   product. They see the fault before the wafer is measured, at the cost of a model that has to be
   built on healthy data and rebuilt after maintenance.

The order is deliberate. Steps 1 to 3 have to be done in sequence because each one supplies what the
next assumes; steps 4 to 6 are independent of each other and can be adopted in any order.
