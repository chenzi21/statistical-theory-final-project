# Supplementary methodological robustness

These post-analysis investigations address three methodological concerns raised during academic feedback on the [Playoff Era-Shift Hypothesis](../ERA_SHIFT.md). They retain the frozen 30-season sample (1996–97 to 2025–26), 2013–14 era boundary and 450 playoff series. The primary model, variable definitions and statistical result are unchanged. These supplementary checks are exploratory; they are not preregistered hypotheses, independent replications, or evidence of formal journal peer review.

The three questions are:

1. Has regular-season defensive advantage become a less stable measure of team strength?
2. Could increased three-point conversion variability alone explain the decline in the defensive association with playoff success?
3. Does significance persist under empirical bootstrap calibration rather than relying only on a normal reference distribution?

## 1. Split-half reliability of offensive and defensive advantage

**Concern.** A weaker regression coefficient can reflect a noisier strength proxy rather than a weaker underlying association. This motivates examining how consistently team strength is measured across different samples of regular-season games.

**Method.** In each season, divide the league's regular-season games into two disjoint halves, retaining both teams' observations together for each game. Recalculate each team's opponent-adjusted, possession-weighted offensive and defensive advantage separately in each half, using opponent baselines estimated only from that half and excluding the game being measured. Across the league's teams, calculate the Pearson correlation between the two separately calculated values for each metric. The halves are disjoint, not necessarily statistically independent.

First split games chronologically near the midpoint of the league schedule. Then randomly assign the games to two approximately equal-sized sets. Repeat the randomized split 1,000 times per season (30,000 splits total), average the correlations within each season and then average the resulting season-level values within each era. Inference uses the 30 season-level observations, not 30,000 independent experiments: an intercept-and-era linear regression with season-level Bartlett HAC standard errors, lag 3, and two-sided normal Wald calibration. The relative reliability contrast is the modern-minus-traditional change in the difference between defensive and offensive correlations.

![Randomized split-half reliability and convergence](../graphs/methodological_reliability_v1.svg)

### What the correlation measures

Split-half methods originate in classical test theory (see the discussion of parallel measurements and the Spearman–Brown correction in [Ofqual, *Conceptualising and interpreting reliability*](https://assets.publishing.service.gov.uk/media/5a814e92ed915d74e33fd7c7/2010-02-05-conceptualising-and-interpreting-reliability.pdf)). Here we use the uncorrected split-half Pearson correlation as an operational measure of consistency, not an estimate of the reliability of the entire season's metric.

In the illustrative measurement model $D_1=T+\varepsilon_1$, $D_2=T+\varepsilon_2$, if the latent true strength $T$ is stable, errors are uncorrelated with $T$, and the two error variances are equal, the half-score correlation is

$$
\operatorname{Corr}(D_1,D_2)=\frac{\operatorname{Var}(T)+\operatorname{Cov}(\varepsilon_1,\varepsilon_2)}{\operatorname{Var}(T)+\operatorname{Var}(\varepsilon)}.
$$

Only with zero error covariance does this become the usual true-score variance fraction. Neither uncorrelated errors nor a stable latent strength has been established for NBA game samples: persistent measurement limitations, shared opponents, schedule effects, and real changes in team strength may affect both halves. Reduced true-strength dispersion can also lower the correlation without increased error variance. Random splitting and averaging reduce Monte Carlo sensitivity to the choice of split; they do not establish the classical measurement assumptions. We therefore interpret the observed change as a change in consistency, not as direct identification of increasing measurement error.

### Principal randomized results

| Metric | Traditional (17 seasons) | Modern (13 seasons) | Modern − traditional | Two-sided p |
|---|---:|---:|---:|---:|
| Offensive correlation | 0.76383 | 0.75554 | −0.00828 | 0.681653 |
| Defensive correlation | 0.75952 | 0.67920 | −0.08031 | 0.000340 |
| Defensive − offensive correlation | −0.00431 | −0.07634 | **−0.07203** | **0.000250** |

For the relative reliability contrast, HAC SE = 0.01967; two-sided normal 95% CI [−0.11058, −0.03348]. Student t(29) sensitivity p = 0.000993. The simulation standard error of the contrast due solely to the randomized splits is approximately 0.00097. Increasing the iteration count changes the estimate only slightly:

| Random splits per season | Relative reliability change |
|---:|---:|
| 20 | −0.07205 |
| 100 | −0.07481 |
| 250 | −0.07451 |
| 500 | −0.07348 |
| 1,000 | −0.07203 |

Checkpoints use a fixed season-specific seed and nested draws. They are not additional independent tests.

### Additional diagnostics

The initial chronological and 20-random-split investigation used a separate fixed random seed and also examined eventual playoff qualifiers (using only their regular-season games). Those results are preserved rather than discarded:

| Split / evaluation population | Offensive r: traditional → modern | Defensive r: traditional → modern | Relative change | Nominal two-sided p |
|---|---|---|---:|---:|
| Chronological, all teams | 0.685 → 0.625 | 0.730 → 0.554 | −0.116 | 0.004434 |
| Random (20), all teams | 0.769 → 0.752 | 0.755 → 0.679 | −0.059 | 0.004517 |
| Chronological, eventual playoff teams | 0.617 → 0.456 | 0.660 → 0.487 | −0.011 | 0.906716 |
| Random (20), eventual playoff teams | 0.679 → 0.595 | 0.646 → 0.577 | +0.015 | 0.793075 |

We also reran the eventual-playoff-qualifier diagnostic with the same 1,000 randomized game splits and opponent benchmarks as the principal league-wide analysis, restricting only the teams included in the correlation:

| Metric (eventual playoff qualifiers) | Traditional | Modern | Change | Two-sided p |
|---|---:|---:|---:|---:|
| Offensive correlation | 0.67708 | 0.59892 | −0.07816 | 0.243261 |
| Defensive correlation | 0.65379 | 0.57906 | −0.07473 | 0.026958 |
| Defensive − offensive correlation | −0.02328 | −0.01986 | +0.00343 | 0.948015 |

The relative effect remains close to zero (95% CI [−0.09962, 0.10648]); this does not establish equivalence. The estimates show comparable declines for offense and defense, rather than evidence that the relative decline in defensive reliability extends to the playoff-caliber subset. Separate significance of the defensive change does not establish a difference between the changes.

The league-wide analysis is the main reliability investigation because the concern concerns measuring NBA team strength generally. The playoff-qualifier diagnostic shows no evidence of a *relative* defensive reliability decline; selecting teams that qualify for the playoffs can also restrict the range of strength and affect correlations. No playoff games enter these calculations.

Across all league teams, mean season-level raw defensive advantage dispersion declined (SD 3.130 → 2.697 points per 100 possessions); offensive dispersion was almost unchanged (3.187 → 3.182). Mean within-season offensive/defensive correlation increased (0.107 → 0.289). Among playoff qualifiers the mean correlation was −0.416 → −0.289. These are additional descriptive diagnostics, not causal explanations.

**Interpretation.** Defensive advantage is less stable across game samples in the modern NBA, particularly relative to offense when evaluated league-wide. Randomization reduces sensitivity to systematic first-half/second-half changes, but does not eliminate genuine fluctuations in defensive strategy, changes in rosters, schedule composition, or changes in strength dispersion. Split-half correlation does not directly identify measurement error in an unobserved true defensive ability, and it does not establish that declining reliability caused the playoff coefficient change.

## 2. Three-point volume and conversion decomposition

**Concern.** Three-point attempts have become more prevalent: in our sample the season-averaged attempts per 100 possessions increased from 17.04 to 30.73. A defensive rating may therefore be more affected by shooting conversion variability. If that alone explained the finding, removing the conversion component could substantially weaken the relative era shift.

**Method.** Let `p3` denote the possession-independent, league-wide regular-season three-point success proportion (total makes divided by total attempts for the season). For a team's opponent in a game, define three additive components of points conceded:

- Volume: `3 × p3 × 3PA`, expected three-point scoring at league-average conversion.
- Conversion: `3 × (3PM − p3 × 3PA)`, scoring above or below that expectation.
- Remaining: total conceded points minus `3 × 3PM` (two-point and free-throw scoring).

Their sum equals total points conceded. Apply the same common game possession denominator and opponent-baseline adjustment as in the primary study separately to each component; for regular-season opponent baselines, leave the current game out. Aggregate with possession weights. The resulting defensive advantages satisfy $D=D_V+D_C+D_R$ exactly up to floating-point precision. Positive advantages mean fewer component points conceded than the opponent's benchmark. The offensive metric remains unchanged.

We first fit the era/stage model with offense and the three defensive components as separate predictors, omitting their sum to avoid exact multicollinearity. Each predictor is standardized within season, as in the main analysis; a separate raw-scale fit retains common points-per-100-possession units. Then refit the original two-strength model with $D^*=D_V+D_R$, leaving the conversion component entirely out. The alternative defensive metric is standardized independently of the original metric.

![Defensive component coefficients and conversion exclusion](../graphs/methodological_defense_components_v1.svg)

### Separate components model

Stage-weighted coefficients (80% early, 20% late), conditional on the other predictors in the same model:

| Predictor | Traditional | Modern | Era change | Two-sided p |
|---|---:|---:|---:|---:|
| Offense | 1.174 | 1.139 | −0.0357 | 0.91194 |
| Three-point volume defense | 0.564 | 0.371 | −0.1924 | 0.25121 |
| Three-point conversion defense | 0.726 | 0.270 | −0.4561 | 0.00057 |
| Remaining defense | 1.088 | 0.555 | −0.5331 | 0.02788 |

Volume defense has no statistically distinguishable era change in this standardized decomposition; this is not a demonstration of equivalence. Conversion and remaining defense both show negative coefficient changes. The common-raw-unit decomposition also gives negative changes for each component (volume −0.1710, nominal p = 0.04042; conversion −0.7114, p = 3.94e−8; remaining −0.2083, p = 0.00795). The conditional coefficients and their p-values depend on predictor scales and correlations.

### Excluding conversion entirely

| Model | Relative era contrast | One-sided HAC p |
|---|---:|---:|
| Original, standardized | 0.75549 | 0.000857 |
| Excluding conversion, standardized | 0.70136 | **0.000445** |
| Original, common raw units | 0.22917 | 0.000423 |
| Excluding conversion, common raw units | 0.22162 | **0.0000444** |

For the standardized exclusion, the stage-weighted offensive coefficient changes from 0.988 to 1.124, and the modified defensive coefficient from 0.998 to 0.433. These are associations under an alternative predictor definition, not identical estimands. Full results also preserve the two-defensive-component specification (conversion versus all remaining defense) and a volume-only defense specification in both scales. The latter omits important aspects of defense and is not a preferred model.

**Interpretation.** The relative shift persists even after removing conversion variability. This is evidence against three-point conversion variability being the sole explanation for the observed pattern. It does not rule out measurement error more generally. Conversion is not pure luck: shot contests, shot quality and defensive strategy can genuinely affect accuracy; conversely, limiting three-point attempts alone need not be an unambiguous measure of defensive skill. We therefore retain the original defense definition as primary.

## 3. Bootstrap calibration of the era-shift test

**Concern.** The original one-sided Wald test uses a large-sample normal approximation and 30 season clusters. Is the result sensitive to empirical calibration of the statistic's null reference distribution?

**Method.** Use the frozen six-coefficient logistic model. Perturb the season-aggregated likelihood scores with shared random weights, so the 15 series within a season are not independently resampled. A one-step, score-based bootstrap approximates the coefficient perturbation using the inverse observed information matrix. The contrast perturbation is centered at zero for the Wald bootstrap, and its standard error is recalculated from the perturbed season scores after a first-order re-estimation adjustment. This is not 50,000 full nonlinear MLE refits.

- Independent wild score bootstrap: independent Rademacher weights (−1 or +1 with equal probability), season-clustered standard errors (lag 0).
- Dependent wild score bootstrap: moving averages of four consecutive independent Rademacher innovations, divided by two. The multiplier covariance at season gaps 1, 2 and 3 is 3/4, 1/2 and 1/4, respectively, matching the Bartlett lag-3 pattern. Recompute the lag-3 HAC standard error. Gaussian innovations are an additional sensitivity.
- Repeat 50,000 times for each specification, using fixed seeds. Estimate the upper-tail probability with the plus-one Monte Carlo convention, `(1 + exceedances) / (1 + valid draws)`. Use the same original contrast and appropriate observed statistic under each covariance choice.

The score-perturbation approach is motivated by Kline and Santos, [A Score Based Approach to Wild Bootstrap Inference](https://www.nber.org/papers/w16127), 2012. Extending it here with dependent weights is a custom exploratory implementation, not an assertion that the published independent-cluster theory establishes finite-sample validity for our particular procedure.

![Empirical independent and dependent bootstrap Wald distributions](../graphs/methodological_bootstrap_v1.svg)

| Calibration | Observed statistic | Bootstrap exceedances / draws | One-sided p |
|---|---:|---:|---:|
| Original HAC Wald, normal reference | 3.13592 | — | 0.000857 |
| Original HAC Wald, Student t(29) | 3.13592 | — | 0.001953 |
| Independent wild score bootstrap | 2.65306 | 451 / 50,000 | 0.009040 |
| Dependent wild score bootstrap, Rademacher | 3.13592 | 140 / 50,000 | 0.002820 |
| Dependent wild score bootstrap, Gaussian | 3.13592 | 123 / 50,000 | 0.002480 |

The empirical means of the independent and dependent Rademacher Wald distributions are 0.0034 and 0.0020; their SDs are 1.090 and 1.138, respectively. The dependent observed statistic is larger because the HAC covariance differs from the lag-0 clustered covariance, not because the point estimate changes. The histogram bars use actual simulated counts and a common bin width and scale; exact exceedances, not histogram areas, determine p.

### Additional restricted-null score check

As another sensitivity, fit the constrained model at the null boundary $C=0$ (common era-change coefficient), center its season score vectors, and use a one-step nuisance re-estimation adjustment restricted to that model. This gives:

| Bootstrap score calibration | Observed statistic | Exceedances / draws | One-sided p |
|---|---:|---:|---:|
| Independent, Rademacher | 2.40476 | 289 / 50,000 | 0.005800 |
| Dependent, Rademacher | 1.91448 | 478 / 50,000 | 0.009580 |
| Dependent, Gaussian | 1.91448 | 414 / 50,000 | 0.008300 |

Implementation note: a preliminary diagnostic used an unrestricted re-estimation step to studentize the constrained-null score statistic, producing borderline dependent p-values (about 0.054 and 0.051). It was replaced by the matching restricted nuisance adjustment; the former is not treated as a valid result for the restricted procedure. The distinction is important in evaluating calibration and should be independently audited.

**Interpretation.** Every reported, internally consistent bootstrap sensitivity rejects at the nominal 5% level, including the more conservative independent calibration. The dependent implementation models short-range dependence; it cannot guarantee that longer-range dependence, finite-cluster distortions, or retrospective era selection are resolved. The restricted-score and dependent bootstrap calculations merit methodological review before publication. These are additional uncertainty checks, not independent confirmation of an exploratory hypothesis.

## Overall assessment

The checks support a league-wide decline in the stability of the defensive proxy, show that the playoff era-shift association persists when three-point conversion is removed, and provide supportive alternative calibration of the original contrast. They strengthen the empirical characterization of the finding without establishing causality, resolving all measurement questions, or converting exploratory results into confirmatory inference. Nominal p-values are reported in full, including unfavorable diagnostics; multiple specifications are not independent tests.

## Reproduce

From the repository root, using Python 3.10+ and the standard library only:

```bash
python3 analysis/build_dataset.py
python3 analysis/methodological_components_v1.py
python3 analysis/methodological_reliability_v1.py
python3 analysis/methodological_bootstrap_v1.py
python3 analysis/make_methodological_figures_v1.py
```

The versioned outputs are:

- [Measurement diagnostics and decomposition results](../results/methodological_components_v1.json)
- [1,000-split reliability results, per-season summaries and convergence](../results/methodological_reliability_v1.json)
- [Bootstrap results, simulated histogram counts, quantiles and tail counts](../results/methodological_bootstrap_v1.json)

None of these scripts rewrites the frozen datasets or primary results. The supplementary scripts produce versioned outputs separate from the frozen analysis.
