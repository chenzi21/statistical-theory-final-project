# The NBA Playoff Era Shift: Three Decades of Offense and Defense

Statistical Theory final project — Chen Zadik and Omer.

## The Playoff Era-Shift Hypothesis

**Has offensive strength become relatively more important than defensive strength for winning NBA playoff series in the modern era?**

We investigate whether the association between regular-season team strength and playoff success changed across 30 consecutive NBA seasons (1996–97 to 2025–26).

## Main finding

Beginning in the 2013–14 season, the estimated association between defense and playoff series victory declined substantially. The estimated offensive association changed much less.

![Traditional versus modern NBA playoff coefficients](graphs/era_shift_coefficients_v1.svg)

| Stage-weighted logistic coefficient | Traditional era | Modern era | Change |
|---|---:|---:|---:|
| Offense | 1.196 | 1.142 | −0.054 |
| Defense | 1.352 | 0.543 | −0.809 |

**Estimated relative shift: +0.75549; one-sided p = 0.0008566.**

The two-sided 95% confidence interval is [0.28331, 1.22767]. The result supports a relative shift in favor of offense, not a demonstrated absolute increase in the offensive coefficient. The offensive coefficient change alone is not statistically distinguishable from zero.

## Statistical model

We estimate an intercept-free logistic regression using season-standardized, opponent-adjusted offensive and defensive advantages. The model accounts for early versus late playoff rounds and allows both strength coefficients to change between eras.

$$
P(A=\mathrm{wins})=\sigma\left[
(\beta_O+L\gamma_O+E\theta_O)\Delta_O+
(\beta_D+L\gamma_D+E\theta_D)\Delta_D
\right].
$$

- $\Delta_O,\Delta_D$: regular-season strength advantages of team A over team B.
- $L$: late-stage indicator (conference finals and Finals).
- $E$: modern-era indicator (2013–14 onward).
- $\theta_O,\theta_D$: estimated changes in the offensive and defensive log-odds associations between eras.

The central hypothesis is

$$
C=\theta_O-\theta_D,\qquad H_0:C\leq0,\qquad H_1:C>0.
$$

We use a one-sided Wald test with season-aggregated Newey–West HAC standard errors (three-calendar-year Bartlett lag) and an approximate standard normal reference.

| Estimate | HAC SE | Wald Z | One-sided p |
|---:|---:|---:|---:|
| 0.75549 | 0.24091 | 3.13592 | 0.0008566 |

## Data and era definition

| | Traditional NBA | Modern NBA |
|---|---:|---:|
| Seasons | 1996–97 to 2012–13 | 2013–14 to 2025–26 |
| Number of seasons | 17 | 13 |
| Playoff series | 255 | 195 |

The sample comprises **30 seasons, 450 playoff series, and 892 team-seasons**, using official NBA Stats team game logs archived by SportsDataverse. Both strength features are calculated from regular-season data, before the corresponding playoff outcomes.

The 2013–14 boundary is supported by the NBA's [league-wide deployment of SportVU player tracking](https://pr.nba.com/nba-stats-llc-partnership/) and [prior research identifying NBA eras](https://doi.org/10.3233/JSA-200525). It was selected during exploratory research, not preregistered, and does not establish a causal mechanism.

## Robustness

The estimated era shift remains positive in every tested sensitivity specification.

| Sensitivity check | Standardized units | Common raw units |
|---|---:|---:|
| Leave one season out | 30/30 | 30/30 |
| Exclude three consecutive seasons | 28/28 | 28/28 |
| Omit two seasons per decade (Holm adjusted within the five refits) | 5/5 | 5/5 |
| Nearby era boundaries | 5/5 | 4/5 |
| HAC lags 0–5 | 6/6 | 6/6 |

Counts indicate significant results at the 5% level (nominal except for the explicitly Holm-adjusted row). Using a common raw scale of points per 100 possessions also yields a significant relative shift ($p=0.0004232$). All estimates, including the nonsignificant alternative breakpoint, are preserved.

The overlapping sensitivity checks are not independent replications. The historical boundary and model were refined during exploratory analysis; nominal inference and the reported multiple-comparison adjustments are not a guarantee of study-wide error control. The finding is associational and scoped to playoff series.

## Supplementary methodological robustness

Three post-analysis checks address measurement reliability, three-point shooting variability, and small-cluster statistical calibration. The frozen primary specification is unchanged.

| Concern | Key supplementary result |
|---|---|
| Strength measurement reliability | League-wide defense–offense split-half correlation gap declines by 0.072 (two-sided p = 0.000250; 1,000 random splits per season). The playoff-qualifier-only diagnostic shows nearly equal declines (relative change +0.0034, p = 0.948). |
| Three-point conversion variability | Removing the conversion component from defensive advantage retains the relative playoff era shift (one-sided p = 0.000445). |
| Normal reference approximation | Independent and dependent wild score bootstrap checks yield one-sided p = 0.009040 and 0.002820, respectively. |

See [Supplementary methodological robustness](supplementary/METHODOLOGICAL_ROBUSTNESS.md) for the full three investigations, figures, limitations, and reproducible code. These exploratory checks neither establish causality nor constitute independent confirmation of the era-shift hypothesis.

## Reproduce the primary study

From the repository root, using Python 3.10+ (standard library only):

```bash
python3 analysis/build_dataset.py
python3 analysis/era_shift_robustness_v1.py
python3 analysis/make_era_shift_figure.py
```

The data builder verifies source hashes and derived tables. The analysis writes the versioned result JSON without changing the original data.

## Documentation

- [Data dictionary and provenance](data/README.md)
- [Statistical methodology](METHODS.md)
- [Playoff Era-Shift Hypothesis: full results and robustness](ERA_SHIFT.md)
- [Machine-readable results](results/era_shift_robustness_v1.json)
- [Literature review and publication-priority assessment](LITERATURE_REVIEW.md)
- [Primary figure and archived exploratory figures](graphs/README.md)

### [Exploratory and supplementary analyses](archive/README.md)

Earlier playoff-stage and continuous-time hypotheses, their results, and alternative specifications are documented in [Exploratory analyses](archive/EXPLORATORY_ANALYSES.md). The [regular-season extension](archive/REGULAR_SEASON_EXTENSION.md) is separate and is not part of the primary claim. The [course presentation handoff](archive/PRESENTATION_HANDOFF.md) is retained separately.

Future revised datasets must use new versioned filenames.
