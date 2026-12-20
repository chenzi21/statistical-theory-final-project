# Frozen out-of-sample test protocol — relative defensive importance in later NBA playoff rounds

**Frozen:** 2026-12-20, before constructing or scoring the 2023–24 to 2025–26 test dataset. This is a prospective analysis plan for those data, not a claim that the historical outcomes themselves are secret. No new-season box scores, feature vectors, fitted coefficients, or test metrics were used to set this protocol. Public outcomes may already be known. Preserve this version; any subsequent deviations must be separately documented and labelled exploratory.

## 1. Question and hypotheses

Does defense gain predictive importance relative to offense in later playoff rounds, among teams reaching those rounds, conditional on their regular-season opponent-adjusted efficiencies?

Let L = I(r >= 3), with early rounds 1–2 and late rounds 3–4. Set:

    logit P(A wins) = alpha_r + (beta_O + gamma_O L) DeltaO
                              + (beta_D + gamma_D L) DeltaD

Define theta = gamma_D - gamma_O, the late-minus-early change in the defensive-minus-offensive coefficient difference.

- H0: theta <= 0.
- H1: theta > 0.
- Directional significance level: 0.05, for eventual adequately powered confirmatory inference.

This is a relative shift, not a claim that defense's absolute coefficient increases, that its coefficient exceeds offense's in every late round, or that tactics causally improve winning. Grouped early/late is the designated primary operationalization for new data because the discovery-data unrestricted round-slope diagnostic rejected linearity. The older linear trend is secondary context; no model selection will be performed on test results.

## 2. Frozen discovery dataset

30 audited seasons, 1987–88 through 2022–23 (excluded starting years 1993, 1995, 1999, 2001, 2005, 2012). 867 team-seasons; 450 series; 30 clusters.

| Input | SHA-256 |
|---|---|
| data/nba_team_seasons_n30_v3.csv | 0e9a9bfa26cd947d761d360c8aceb514505e1276a003200cb54abd5ab8ae060a |
| data/nba_playoff_series_n30_v2.csv | 46cecbad99f9ffcdab2e076bfd8bcbd6fc67b7175355e0ccad1d322bc0ab9a2d |

Discovery grouped contrast = +0.5573801479032454. The model was exploratory on discovery data; do not reinterpret its nominal p-value as independent confirmation.

## 3. Locked feature construction

Use official NBA game-level box scores and official playoff bracket/series records. Obtain all 30 teams' regular-season games; exclude play-in, preseason and NBA Cup championship games that do not count toward the regular season. Include official NBA Cup games that do count. Require 82 regular-season games per team and all four playoff rounds, 16 qualifiers and 15 series per complete season. Validate unique game IDs, mirrored participants, complete required statistics, positive possessions, team IDs, scoring and bracket progression. Do not drop a season based on results. If material data are missing, report the blocker; no substitution or imputation without a documented protocol amendment made without examining analytic results.

For each game estimate shared possessions as the arithmetic mean of the two teams' (FGA + 0.44 FTA - OREB + TOV). Compute each team's game ORTG = 100 * points scored / possessions and DRTG = 100 * points conceded / possessions. Opponent regular-season ratings aggregate points and shared possessions while excluding the particular regular-season game being evaluated. Compute AO = game ORTG - opponent baseline DRTG; AD = opponent baseline ORTG - game DRTG. Aggregate AO and AD by possession-weighted means across the regular season. Match the v3 feature precision (six decimal places). Validate pipeline against at least one overlap discovery season before test scoring. No playoff performance is used as a predictor.

Within each season, standardize AO and AD separately across all 30 teams with population SD (ddof=0); this is prespecified pre-playoff feature construction, not fitting to test outcomes. For each playoff series order teams by ascending NBA team ID as in training and compute DeltaO = O_A - O_B, DeltaD = D_A - D_B, outcome y = 1 if A wins. Round r = 1, 2, 3, 4.

## 4. Frozen predictive models

The primary model M1 and boundary comparator M0 were fit by unpenalized logistic MLE to the original 450 series only, using the existing SciPy implementation in analysis/compare_sample_windows.py. The comparator constrains gamma_D = gamma_O but permits a common change in importance, so it targets the relative-shift question rather than simply whether rounds matter.

M1 feature order: [1, I(r=2), I(r=3), I(r=4), DeltaO, DeltaD, L*DeltaO, L*DeltaD].

    [-0.05065483872688821, 0.4556306180752644, 0.1400746678833045,
     0.6111287228481632, 1.327083910441583, 0.9964119180557858,
     -0.7562334816035409, -0.1988533337002954]

M0 feature order: [1, I(r=2), I(r=3), I(r=4), DeltaO, DeltaD, L*(DeltaO+DeltaD)].

    [-0.03790023079747184, 0.4437608747861349, 0.041157917288037485,
     0.522569686433384, 1.236814964120681, 1.0435518305539346,
     -0.4178214506215083]

For either model predict p = sigmoid(X b). No refitting, recalibration, predictor selection, threshold tuning or changes to round grouping on the holdout. The frozen full-model positive theta is a training result, not evidence of replication by itself.

## 5. Test dataset and evaluation

Hold out all three completed seasons 2023–24, 2024–25, 2025–26 (expected 90 team-seasons, 45 playoff series: 24 first round, 12 conference semifinals, 6 conference finals, 3 Finals). The ongoing 2026–27 season is excluded until completed; it may serve as a separate future prospective check without modifying this test.

Primary predictive metric: per-series paired log-loss improvement d = loss(M0)-loss(M1), with loss = logaddexp(0, eta)-y*eta. Report mean d across all 45 series and separately within each season and early/late phase. Each season has equal series counts. Positive values favor the relative-shift model; negative values favor the boundary model. Prespecified descriptive criterion for consistent predictive support: pooled mean improvement > 0 and positive season mean improvement in at least two of three seasons. This is an operational criterion, NOT a hypothesis test or significance claim. If not met, report the failure to obtain consistent predictive support without modifying the model. Report all season effects even when inconsistent.

Secondary metrics (report regardless of direction): each model's mean log loss, Brier score, accuracy at fixed p >= 0.5 threshold, and ROC AUC (pooled and early/late where both outcomes present). Report series counts and model predictions for audit. Any difference in these secondary metrics is descriptive, not an alternative success criterion.

For transparency, an independently estimated grouped contrast on the test data may be reported as a secondary descriptive effect if unpenalized MLE converges with full rank and no separation. Do not use it to update frozen predictions. No confirmatory cluster Wald p-value or CI is warranted with just three season clusters. An exact one-sided sign test of season-level score improvement is at best p = 1/8 even if all three signs are positive (assuming independent, equiprobable signs under its null); that test is about predictive score improvement, not directly theta. Accordingly do not claim we rejected H0 on the holdout or confirmed the causal hypothesis.

## 6. Governance

Keep the original discovery CSVs unchanged. Store test team-seasons, series, raw acquisition provenance, quality audit, and prediction/results tables separately and version them. Record source URLs, extraction dates, checksums and any unavoidable deviations. No access to model-scored test results before this freeze; no iterative changes based on results. All outcomes are reported, including contrary evidence. Future seasons can be appended to a prespecified follow-up study before examining them, with a separately justified sample size and inference plan.

