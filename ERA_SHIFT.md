# The Playoff Era-Shift Hypothesis

**Research question:** Has offensive strength become relatively more important than defensive strength for winning NBA playoff series in the modern era?

The outcome is playoff series victory. The earlier playoff-stage hypothesis and continuous-time model are documented separately in [EXPLORATORY_ANALYSES.md](archive/EXPLORATORY_ANALYSES.md). The optional regular-season extension is separately archived in [REGULAR_SEASON_EXTENSION.md](archive/REGULAR_SEASON_EXTENSION.md) and is not part of the main claim.

## Reproduction

The initial reproducibility audit used historical revision `0fca8006a14ea514bfe6f20241cdddcd99103f6f` (recorded in the result JSON as provenance only). All required inputs and code are included in the current tree; the old revision is not required. All 450 series and 30 seasons are unchanged. Verify the input hashes in the [SHA-256 manifest](results/era_shift_input_sha256_v1.txt).

```bash
python3 analysis/era_shift_robustness_v1.py
python3 analysis/make_era_shift_figure.py
```

The analysis reproduces the frozen model to numerical precision and writes [complete results](results/era_shift_robustness_v1.json).

## Frozen scientific question and specification

The continuous calendar-time slope was an earlier specification (see [Exploratory analyses](archive/EXPLORATORY_ANALYSES.md)); it is retained as an alternative, not as the primary estimate. We froze the two-era model with a 2013–14 boundary after examining historical changes. The breakpoint has external substantive support, but it was chosen during the exploratory research process rather than prospectively registered. The 30-season window is unchanged.

- Traditional NBA: 1996–97 through 2012–13 (17 seasons, 255 series).
- Modern NBA: 2013–14 through 2025–26 (13 seasons, 195 series).
- L=0 in rounds 1–2, L=1 in rounds 3–4; E=0 before 2013–14, E=1 thereafter.

$$
P(A=\mathrm{wins})=\sigma\left[(\beta_O+L\gamma_O+E\theta_O)\Delta_O+
(\beta_D+L\gamma_D+E\theta_D)\Delta_D\right].
$$

$$
C=\theta_O-\theta_D,\qquad H_0:C\leq 0,\quad H_1:C>0.
$$

The coefficients are unpenalized logistic MLEs. Here theta is the change in each log-odds coefficient from the traditional to the modern era, not change per decade. E is a known indicator, not an estimated parameter. Stage effects are shared across eras; the main contrast therefore measures an era shift conditional on playoff stage. There is no intercept so exchanging A and B complements the probability. The standardized advantages, season score aggregation, calendar HAC Bartlett lag 3, normal Wald reference, and t sensitivity are described in [METHODS.md](METHODS.md).

| Parameter | Offense | Defense |
|---|---:|---:|
| β (early, traditional) | 1.287961 | 1.399199 |
| γ (late-stage change) | −0.460586 | −0.233850 |
| θ (modern-era change) | −0.053653 | −0.809140 |

C = 0.755487; HAC SE = 0.240914; Z = 3.135922; one-sided normal p = 0.000856573; t(29) sensitivity p = 0.001953177; two-sided normal 95% CI [0.283305, 1.227670]. The historical two-test Bonferroni calculation (p = 0.001713147) is recorded in the [exploratory archive](archive/EXPLORATORY_ANALYSES.md#historical-multiplicity-comparison-for-the-frozen-era-model); it is not retrospective study-wide error control. Separate two-sided tests of θO and θD are p = 0.861408 and p = 0.000020055 respectively. A nonsignificant offensive shift does not establish equality or equivalence. The estimate suggests a substantial defensive decline, rather than a demonstrated absolute offensive increase.

For the playoff figure we average stage-specific coefficients using 80% early and 20% late, matching the series counts. Traditional offense = 1.195844; defense = 1.352429. Modern offense = 1.142191; defense = 0.543289. The relative gap moves from −0.156585 to +0.598902.

### Why 2013–14?

The NBA announced on [5 September 2013](https://pr.nba.com/nba-stats-llc-partnership/) that SportVU player tracking would be deployed in every NBA arena starting in 2013–14. Silva and Rodrigues (2021), [The three Eras of the NBA regular seasons](https://doi.org/10.3233/JSA-200525), independently identify a modern era starting in season-ending year 2014. These are historically meaningful anchors, not causal proof that tracking or any rule caused the shift. Earlier analysis also showed that three-point attempt share grew dramatically; its independent association could not be isolated from calendar time. Nearby breakpoint sensitivity is reported in the result JSON, not used to select a new boundary.


## Common-scale sensitivity

Standardization divides each advantage by its own season-level dispersion. To investigate whether this alone explains the relative shift, refit using a common raw scale (points per 100 possessions).

| Scale | C | HAC SE | One-sided p | Two-sided 95% CI |
|---|---:|---:|---:|---|
| Standardized | 0.755487 | 0.240914 | 0.000856573 | [0.283305, 1.227670] |
| Common raw points/100 | 0.229173 | 0.068673 | 0.000423171 | [0.094577, 0.363769] |

For raw units the estimated era changes are θO = −0.015856 (two-sided p = 0.862424), θD = −0.245029 (two-sided p = 0.000393). The positive relative association is not solely a consequence of separate season standardization. This does not identify a causal effect.

## Sensitivity and robustness

Every estimated contrast is positive across the listed checks, including the single nonsignificant raw alternative breakpoint. Counts below refer to nominal one-sided p < 0.05.

| Test | Standardized | Common raw |
|---|---:|---:|
| Leave one season out | 30/30 | 30/30 |
| Exclude contiguous three-season blocks | 28/28 | 28/28 |
| Omit two seasons per decade (five refits) | 5/5 | 5/5 |
| Nearby breakpoints (2011–12 to 2015–16) | 5/5 | 4/5 |
| HAC lags 0–5 | 6/6 | 6/6 |

The only nonsignificant common-scale breakpoint is 2011–12 (p=0.073493). No reoptimization of the frozen boundary is performed. The largest single-season omission p-values are 0.007452 (standardized) and 0.003676 (raw); the largest contiguous-three-year omission p-values are 0.013122 and 0.009547. All individual estimates, SEs and p-values are in the versioned JSON.

### Five block refits

Each refit omits two consecutive seasons per decade; every season is omitted exactly once across the five sets. All estimates remain positive. Holm values across the five refits are descriptive, not independent replications or retrospective study-wide error control.

| Omitted starting years | Standardized p | Raw p | Standardized Holm p | Raw Holm p |
|---|---:|---:|---:|---:|
| 1996, 1997, 2006, 2007, 2016, 2017 | 0.0059929 | 0.0038001 | 0.016269 | 0.011400 |
| 1998, 1999, 2008, 2009, 2018, 2019 | 0.010324 | 0.0057212 | 0.016269 | 0.011442 |
| 2000, 2001, 2010, 2011, 2020, 2021 | 0.000010972 | 0.0000073861 | 0.000054861 | 0.000036931 |
| 2002, 2003, 2012, 2013, 2022, 2023 | 0.0040672 | 0.016290 | 0.016269 | 0.016290 |
| 2004, 2005, 2014, 2015, 2024, 2025 | 0.0042767 | 0.0012775 | 0.016269 | 0.0051099 |

All five playoff refits survive Holm in both scales. The largest adjusted p is below 0.017 in each.

### Interpretation and scope

The results support a decline in relative defensive association in historical NBA playoff series after 2013–14. No causal claim is made. The offensive shift is imprecisely estimated, not established to be zero. The three-decade same-source sample, 30 clusters, dependence assumptions, and exploratory origin remain relevant. The earlier mixed-source 41-season continuous-time result was nonsignificant; that is not a test of the present frozen era model on older seasons.

The regular-season extension is a distinct supplementary investigation and is weaker under some exclusions. See [LITERATURE_REVIEW.md](LITERATURE_REVIEW.md) for prior work and outstanding publication-priority checks.
