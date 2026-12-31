# Statistical methodology — Playoff Era-Shift Hypothesis

This document describes the data construction and inferential methodology shared by the historical analyses. The frozen model specification, coefficients, hypothesis test and sensitivity results are in [ERA_SHIFT.md](ERA_SHIFT.md). Earlier hypotheses and alternative specifications are archived in [EXPLORATORY_ANALYSES.md](archive/EXPLORATORY_ANALYSES.md).

## Variables and construction

For a game between team i and opponent j, estimate each team's possessions as

```text
FGA + 0.44 FTA - OREB + TOV
```

Use the average of the two estimates as the common game possession count. Offensive rating (ORTG) is 100 times points scored divided by possessions; defensive rating (DRTG) is 100 times points conceded divided by possessions.

The game advantages are

- Offensive advantage: ORTG(i, game) − DRTG(j, regular-season baseline).
- Defensive advantage: ORTG(j, regular-season baseline) − DRTG(i, game).

For regular-season games exclude the current game from opponent baselines. This avoids using the performance being measured in its own benchmark. Aggregate by summing advantage × possessions and dividing by total possessions for that phase, so a game with more possessions carries proportionally greater weight. Use regular-season advantages as model inputs. Neither playoff ratings nor future series outcomes enter the features.

Standardize the offense and defense advantages separately across all teams within each season using population standard deviations. For series A vs B, ΔO and ΔD are standardized regular-season A-minus-B differences. Positive means A has an advantage. Y is a Bernoulli series outcome (1 for A winning, 0 otherwise). A is the lower team ID; the model excludes the intercept so swapping A/B negates the logit and complements the probability.

## Estimation and inference

Fit unpenalized logistic coefficients by maximizing the sum of the per-series Bernoulli log-likelihood contributions (equivalently minimizing binary cross entropy). Dependence between playoff series means this is a working likelihood; the covariance estimator accounts for correlations in the scores. The logistic likelihood supplies estimates; we use the fitted parameters for hypothesis testing rather than benchmarking classification accuracy.

For a contrast cᵀb, compute

$$
Z=\frac{c^T\widehat b}{\widehat{SE}(c^T\widehat b)}.
$$

Use a signed one-sided Wald test with the standard normal calibration as a large-sample approximation; a Student t reference with G−1 degrees of freedom is reported as a sensitivity approximation. For the Playoff Era-Shift Hypothesis, the alternative is positive, so reject in the upper tail.

Series within a season are dependent (teams reappear and advance through the bracket). Seasons may also be dependent (rosters, franchises and league environment persist). Aggregate individual score contributions within each season, and compute a HAC sandwich covariance on the sequence of season scores. The Bartlett weights for calendar gaps 1, 2 and 3 are 3/4, 1/2 and 1/4, with zero weight beyond three years. Use actual calendar gaps, including in exclusion runs. Finite-sample covariance multiplier: G/(G−1) × (n−1)/(n−k), where G is included seasons, n series, k fitted coefficients. The estimate requires short-range dependence/weak dependence conditions and adequate clusters. It accounts approximately for dependence and does not make observations independent. Three-year lag is held fixed in the primary model, and bandwidth sensitivity is included.

## Primary model and reproducibility

See [ERA_SHIFT.md](ERA_SHIFT.md) for the traditional-versus-modern model, the primary contrast, era boundary and all robustness results. Run the primary reproduction commands in [README.md](README.md). Neither the analysis nor the documentation revision changes historical data files.
