## Archived exploratory figures

The following charts are generated from `archive/results/study_results_v1.json` by running `python3 archive/analysis/make_figures.py` from the repository root.

- [Continuous-time alternative — offensive and defensive fitted coefficients over time (overall)](q2_coefficient_trends_overall_v1.svg) — each line shows the series-count-weighted average of early- and late-stage coefficients, using 80% / 20% weights (L=0.2 in the fitted linear coefficient formula). This is a visual summary, not a separately fitted model or a probability. At each time T, the orange line is βO + 0.2γO + TθO and the blue line is βD + 0.2γD + TθD. The two curves use identical coefficients and weights throughout. 
- [Continuous-time alternative — early and late stage coefficients](q2_coefficient_trends_v1.svg) — two panels using the actual model settings L=0 and L=1, on a common coefficient scale. At each time T, the two fitted associations are βO + LγO + TθO and βD + LγD + TθD.
- [Continuous-time chart-ready values](q2_fitted_coefficients_v1.csv) — 30 rows, one for each season. The curves are fitted model coefficients, not independent annual estimates.
- [Preliminary playoff-stage analysis — changes in the estimate with season coverage](q1_sample_progression_v1.svg) — effect estimates with two-sided normal 95% CIs and one-sided nominal p-values.
- [Three-point attempt share by decade](three_point_share_v1.svg) — descriptive regular-season statistics; no causal inference.

Colors: orange = offense, blue = defense. Subscripts and notation match the [archived analyses](../EXPLORATORY_ANALYSES.md). The earlier figures are retained for reproducibility; use the [primary era-shift figure](../../graphs/era_shift_coefficients_v1.svg) for the main finding.
