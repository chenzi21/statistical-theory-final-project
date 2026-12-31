# Exploratory analyses and alternatives considered

This archive preserves the research progression and numerical results preceding the frozen [Playoff Era-Shift Hypothesis](../ERA_SHIFT.md). The earlier playoff-stage hypothesis and continuous-time specification are not co-primary claims. The historical test-family arithmetic is retained for transparency.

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

## Preliminary hypothesis — Does defense become relatively more important in later rounds?

Let L=0 in rounds 1–2 and L=1 in rounds 3–4.

$$
P(A=\mathrm{wins})=\sigma\left[(\beta_O+L\gamma_O)\Delta_O+
(\beta_D+L\gamma_D)\Delta_D\right].
$$

The β coefficients describe early-round log-odds associations per one standardized unit of strength difference, holding the other strength constant. The γ coefficients give the change in those associations in later rounds.

$$
D=\gamma_O-\gamma_D,\qquad H_{01}:D\geq0,\quad H_{11}:D<0.
$$

The contrast is negative when defense gains importance relative to offense. It need not imply that defensive importance increases in absolute terms.

Initial and rebuilt data (same early/late model, calendar HAC lag 3 and normal reference):

| Sample | Seasons | D estimate | One-sided p |
|---|---:|---:|---:|
| Preliminary historical sample, before 2023–24 | 30 | −0.50893 | 0.00912 |
| Preliminary sample including 2023–24 to 2025–26 | 33 | −0.46072 | 0.01326 |
| That 33-season sample plus recovered 2012–13 | 34 | −0.29263 | 0.14382 |
| Matched years of preliminary and archive sources | 26 | −0.47043 | 0.01602 |
| Matched years plus 2012–13 | 27 | −0.26212 | 0.20181 |
| Complete archive, 1996–97 to 2022–23 | 27 | −0.29659 | 0.18880 |
| Complete archive, 1996–97 to 2025–26 (primary) | 30 | −0.26072 | 0.20389 |
| Full archive omitting 2012–13, diagnostic only | 29 | −0.45555 | 0.02712 |

The initial result was attenuated by the three recent seasons, while acquiring the 2012–13 season changed the evidence much more sharply. All three late-round winners in 2012–13 had positive standardized offensive and negative standardized defensive advantages over opponents. Early-round winners averaged approximately −0.023 offense and +0.860 defense; late-round winners averaged +1.713 offense and −1.111 defense. This was a valid basketball season, not a data error; its actual played games remain included. The omitted-season analysis is a diagnostic only.

The final 30-season estimate is −0.26072 (SE 0.31495, Z −0.82781, normal p 0.20389, t-approximation p 0.20727, two-sided 95% CI [−0.87801, 0.35657]). Coefficients βO=1.16925, βD=0.96612, γO=−0.57864, γD=−0.31792. We fail to reject H01. Unrestricted round coefficients yield p=0.15563 with an equal-weight early/late round contrast; the descriptive season-level sign comparison finds 16/30 positive changes. Neither alternative overturns the primary conclusion.

The season-composition sensitivity prompted a different research question about whether the relative association of offense and defense changed over historical time.

## Alternative historical specification — Continuous-time model

Extend the model with T=(season starting year − 2005)/10, measured in decades. The main specification allows separate early and late baseline coefficients while sharing calendar slopes.

$$
P(A=\mathrm{wins})=\sigma\left[(\beta_O+L\gamma_O+T\theta_O)\Delta_O+
(\beta_D+L\gamma_D+T\theta_D)\Delta_D\right].
$$

$$
C=\theta_O-\theta_D,\qquad H_{02}:C\leq0,\quad H_{12}:C>0.
$$

The direction of the alternative is opposite to the preliminary stage hypothesis because the continuous-time specification concerns a relative offensive gain across calendar time. C measures the growth per decade in the offensive-minus-defensive regression coefficient.

| Parameter | Offense | Defense |
|---|---:|---:|
| β (early stage, 2005–06) | 1.39560 | 1.36754 |
| γ (late-stage change) | −0.47990 | −0.24163 |
| θ (per decade) | −0.20517 | −0.52782 |

C = 0.32264, HAC SE = 0.15967, Z = 2.02071, normal one-sided p = 0.021655, t approximation p = 0.026315, two-sided normal 95% CI [0.00970, 0.63559]. Both coefficients decline; defense declines faster. They are conditional predictive associations in standardized units, with no causal claim.

The common-source 30-season data are the primary scope. Three decades alone do not ensure reliable finite-sample inference.

## Estimation and inference shared by the questions

Fit unpenalized logistic coefficients by maximizing the sum of the per-series Bernoulli log-likelihood contributions (equivalently minimizing binary cross entropy). Dependence between playoff series means this is a working likelihood; the covariance estimator accounts for correlations in the scores. The logistic likelihood supplies estimates; we use the fitted parameters for hypothesis testing rather than benchmarking classification accuracy.

For a contrast cᵀb, compute

$$
Z=\frac{c^T\widehat b}{\widehat{SE}(c^T\widehat b)}.
$$

Use a signed one-sided Wald test with the standard normal calibration as a large-sample approximation; a Student t reference with G−1 degrees of freedom is reported as a sensitivity approximation. For H01 reject in the lower tail; for H02 reject in the upper tail.

Series within a season are dependent (teams reappear and advance through the bracket). Seasons may also be dependent (rosters, franchises and league environment persist). Aggregate individual score contributions within each season, and compute a HAC sandwich covariance on the sequence of season scores. The Bartlett weights for calendar gaps 1, 2 and 3 are 3/4, 1/2 and 1/4, with zero weight beyond three years. Use actual calendar gaps, including in exclusion runs. Finite-sample covariance multiplier: G/(G−1) × (n−1)/(n−k), where G is included seasons, n series, k fitted coefficients. The estimate requires short-range dependence/weak dependence conditions and adequate clusters. It accounts approximately for dependence and does not make observations independent. Three-year lag is held fixed across main models, and bandwidth sensitivity is included.

## Multiple comparisons and sensitivity

At the earlier exploration stage the preliminary stage hypothesis and continuous-time hypothesis formed a stated two-test analysis. With α=0.05, the Bonferroni per-test threshold is 0.025. The adjusted p-value for the preliminary stage hypothesis is 0.40778 and for the continuous-time specification is 0.04331; Holm gives 0.20389 and 0.04331, respectively. Conditional on valid pre-specified tests, Bonferroni controls FWER without independence. Here the questions, model choices and sample window were developed after reviewing data. The nominal two-test adjustment does not retrospectively control all exploratory testing, including selection of the time window.

Alternative continuous-time specifications (one-sided p except for the separately estimated early-vs-late trend difference, which is two-sided):

| Specification | 30 seasons | Historical 41 |
|---|---:|---:|
| Pooled stages | 0.01784 | 0.27917 |
| Primary (stage baselines, shared time slopes) | 0.02166 | 0.28708 |
| Round-specific baselines | 0.02621 | 0.29313 |
| Separate early-round trend | 0.06430 | 0.42275 |
| Separate late-round trend | 0.02836 | 0.08471 |
| Difference between stage trends | 0.27665 | 0.32633 |
| Two eras, split at 2005–06 | 0.16068 | 0.27470 |
| Season-level winner advantage regression | 0.03100 | 0.26257 |

The alternative models check related but not identical quantities. Holm adjustment across all eight 30-season tests yields no rejections (smallest adjusted p=0.14275); across all sixteen tests it also yields none (smallest adjusted p=0.28549). Report these as exploratory sensitivity, without treating repeated analyses as independent replications.

For the earlier primary continuous-time specification, the effect is positive in 30/30 leave-one-season-out refits; 27/30 unadjusted p-values are below 0.05. Effects range from 0.23787 to 0.47567, and unadjusted p-values from 0.000668 to 0.078596. The three-year HAC specification is unchanged when refitting. Across HAC lags 0–5, raw p-values are 0.04718, 0.04581, 0.02816, 0.02166, 0.01671, 0.01284.

Five leave-six-season-out refits remove two adjacent seasons per decade each time, preserving eight seasons per decade and omitting every season exactly once. They have 24 seasons and 360 series each.

| Run | Excluded starting years | Effect | Raw p | Holm p (5 checks) |
|---|---|---:|---:|---:|
| 1 | 1996,97; 2006,07; 2016,17 | 0.21603 | 0.08245 | 0.16490 |
| 2 | 1998,99; 2008,09; 2018,19 | 0.18456 | 0.14818 | 0.16490 |
| 3 | 2000,01; 2010,11; 2020,21 | 0.54156 | 0.0000574 | 0.000287 |
| 4 | 2002,03; 2012,13; 2022,23 | 0.34194 | 0.03903 | 0.15612 |
| 5 | 2004,05; 2014,15; 2024,25 | 0.33870 | 0.04143 | 0.15612 |

All estimates are positive, three are nominally significant and one survives Holm among the five checks. The continuous-time estimate on the extended mixed-source 41-season sample (1985–86 to 2025–26) is +0.07017, SE 0.12488, p=0.28708. This is a meaningful historical-window limitation. The earlier seasons use a different source construction and may represent different basketball eras. We did not find a statistical explanation that isolates the cause of the discrepancy.

## Historical basketball context (descriptive)

Three-point attempts accounted for the following mean season-level shares of regular-season field-goal attempts. The offense/defense coefficient gaps come from separate early/late regressions per decade, averaging stage coefficients with 80% early and 20% late series-count weights. These are descriptive fits.

| Season window | Mean 3PA/FGA | Offense − defense |
|---|---:|---:|
| 1996–97 to 2005–06 | 18.25% | +0.04645 |
| 2006–07 to 2015–16 | 23.84% | −0.08435 |
| 2016–17 to 2025–26 | 38.06% | +0.61840 |

The NBA moved the three-point line back in 1997–98, and the league underwent sustained adoption of three-point shooting in the 2010s. See [NBA.com's review of the 2022–23 season](https://www.nba.com/news/10-numbers-to-know-from-2022-23). The league also changed its illegal-defense/zone rules in 2001–02 ([contemporary report](https://assets.espn.go.com/nba/news/2001/0412/1172176.html)).

Replacing calendar time with league 3PA share gives two-sided p=0.05893 for the relative coefficient shift; including both time and 3PA share gives p=0.63373 for the 3PA-share term. Calendar year and three-point share have correlation 0.94890. This is a plausible context for the temporal result, not evidence of a specific mechanism or causation.

## Reproduction and scope

Reproduce these earlier analyses with `python3 archive/analysis/run_analysis.py`, `python3 archive/analysis/verify_results.py`, `python3 archive/analysis/calendar_unit_sensitivity.py` and `python3 archive/analysis/make_figures.py`. All raw data, derived tables, earlier fits, contrasts, individual sensitivity outputs, versioned result JSON and figures are committed. Historical context rows are included to reproduce the preliminary comparisons without retaining obsolete project datasets or unrelated research questions. Results were compared against the earlier calculations to numerical precision. The existing course presentation handoff retains the earlier two-question research chronology.

### Additional continuous-time sensitivity: temporal coding

A continuous change of units from decades to five-, three- or one-year intervals is algebraically equivalent. The time slope and its SE scale in the same proportion, leaving the signed Wald statistic and p-value unchanged (p=0.021655). Each season already has its own continuous T value.

We also evaluated grouped time, T = floor((starting year − 1996)/block width), making the two strength coefficients constant within each block. Early/late effects and HAC lag are held fixed. The effect below is expressed in decade-equivalent units.

| Discrete block length | Relative change per decade | One-sided p | Bonferroni for the two named questions |
|---|---:|---:|---:|
| 10 years | +0.29556 | 0.04440 | 0.08880 |
| 5 years | +0.24851 | 0.07654 | 0.15308 |
| 3 years | +0.32568 | 0.01965 | 0.03931 |

The positive direction persists. Significance varies by coding, especially the five-year bins. At this exploration stage the continuous annual-resolution model was preferred to grouped time. Both are now earlier exploratory specifications; the frozen primary model is the Playoff Era-Shift Hypothesis in [ERA_SHIFT.md](../ERA_SHIFT.md). The per-specification Bonferroni column adjusts the two named tests, not the set of alternatives.

Reproduce with `python3 archive/analysis/calendar_unit_sensitivity.py`; complete results are in [results/calendar_unit_sensitivity_v1.json](results/calendar_unit_sensitivity_v1.json).

## Historical multiplicity comparison for the frozen era model

The frozen era contrast has nominal p = 0.000856573. Applying the same arithmetic Bonferroni adjustment for the two historically stated scientific questions gives 0.001713147. This calculation is retained for transparency, not a claim to retrospective study-wide FWER control after model and hypothesis refinement. The current main hypothesis is the Playoff Era-Shift Hypothesis.
