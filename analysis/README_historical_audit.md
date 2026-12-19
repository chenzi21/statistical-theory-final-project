# Historical coverage and sample-size decision (2026-12-19)

## Recommendation
Use **25 usable seasons (1992–93 to 2022–23; six gaps)** as the primary window if the intended historical reach is approximately 30 years. Compare with the 30 usable season window (1987–88 to 2022–23), 20 usable seasons (2000–01 to 2022–23), and the original modern 10 seasons. If 30 independent season units is the overriding goal, the 30-season dataset is equally eligible under the audit: the oldest five seasons have no observed box-score or bracket failures. These are design choices based on history/coverage, not a search for low p-values. The actual last 30 calendar seasons have 24 valid seasons.

## Source and validation
`NBA_Data_Part_1.zip` from Downloads, member `game.csv`, SHA256 `ae3b37ed89219b4c6c0aad4a3db7916b6d9cf64ad99a0adcd769d860ab052a36`. It contains 65,698 rows, 60,192 regular-season and 3,842 playoff rows (others not relevant). Audited every calendar season 1946–47 through 2022–23 inclusive; 32 passed. Earliest passing season 1985–86. The last 30 calendar seasons have 5 entire playoff phases missing and one regular phase missing:

| Season | Regular games | Playoff games | Reason |
|---|---:|---:|---|
|1993–94|1107|0|Playoffs absent|
|1995–96|1189|0|Playoffs absent|
|1999–00|1189|0|Playoffs absent|
|2001–02|1189|0|Playoffs absent|
|2005–06|1230|0|Playoffs absent|
|2012–13|0|85|Regular season absent|

Also scanned game_summary.csv, line_score.csv, other_stats.csv, and game_info.csv in the same ZIP for game IDs with prefixes 00493, 00495, 00499, 00401, 00405, 00212. None contained matching records. Recovery would need a different source. This does not mean the games did not happen.

Hard gates: both phases available; no missing required box scores on either side; no duplicate within-phase game IDs; integer nonnegative counts; score arithmetic, shooting attempts, game winner and possession consistency; regular team count and scheduled game count with known historical expansion/shortened-season exceptions; playoff qualifier subset, 15 series reconstructed by matchup and chronological advancement, 8/4/2/1 series by round, best-of-five first rounds before 2002–03 and best-of-seven thereafter, full series and unique champion. Pre-16-team playoff format excluded for comparability. The 2019–20 irregular schedule uses total 1059, 30 teams, range 64–75 games; it was not independently reconciled against individual external team schedules. Audit checks internal consistency and expected totals, not independent agreement with every official box score. No imputation. Data before 1985–86 has missing required fields/coverage; all eligible seasons are free of the listed audit failures.

Possessions use game-level mean of two estimates `FGA + .44 FTA - OREB + TOV`; ratings use aggregate points / aggregate estimated possessions ×100. Original conference loser ranking by series wins then regular win percentage retained (3/4 are a tie-break convention, not official league placing). Original 10-season construction reproduced exactly: all 300 rows compared equal, including six-decimal ratings and playoff status. Existing CSV was not modified.

## Actual analysis
The underlying unit for paired hypothesis tests is the season. RQ1 compares champion standardized offense/defense relative to one another and to the remaining playoff teams (regular-season scores standardized against all teams in the season using population SD). RQ5 aggregates per-team playoff-minus-regular raw efficiency changes across the 16 playoff qualifiers; rising defensive rating means worsening defense. Tests are two-sided sign, signed-rank and paired t on differences (exploratory sensitivity; sign is primary for the paired analyses); Holm applied separately to three RQ1 sign tests and two RQ5 sign tests, not across nested sensitivity windows. Sign exactness requires independent fair signs under null; t and Wilcoxon assumptions differ. Shapiro–Wilk and sample skewness are diagnostics, not proof of symmetric or normal differences. Adjacent Pearson correlation uses only pairs separated by one calendar year, not across missing years; sign-magnitude Spearman is descriptive and undefined when all signs are identical.

RQ2 logistic series model: deterministic Team A by sorted team ID, intercept, regular-season standardized offense and defensive advantage; one-sided contrast beta_D > beta_O. RQ3 uses difference in strength and absolute imbalance; one-sided imbalance coefficient <0. RQ4 exploratory interactions of offense and defense with calendar time in decades, centered; two-sided difference of trends. Season-cluster sandwich covariance with finite sample correction and t reference df=n-1 gives approximate inference; clusters still may not be independent across seasons. No causal interpretation. Inference across repeated seasons may violate assumptions, especially adjacent changes in raw ORtg (r=-.45 at n=25). No p-value determines eligibility or the recommended window. Missing seasons could be nonrandom; temporal comparisons and generalization need caveats. These regressions are exploratory re-runs of the handoff models, not a final confirmatory protocol.

Results in `analysis/results/`: window coverage, per-season differences, diagnostics (including raw and adjusted sign p-values, signed-rank and t-test, median/mean, Shapiro/skew, adjacent correlations), logistic coefficient contrasts and CIs, and exact hypothetical sign-test powers (p is true positive probability, not estimated from data). The exact test is discrete; n=30 can have a different attainable alpha than n=25. Comparison of windows is a sensitivity check, not independent replication. No model was selected based on p-values.

## Reproduce
From repository root, using a new output directory (source is not changed):

```
python3 analysis/audit_historical_nba.py /path/NBA_Data_Part_1.zip results_new
python3 -m pip install numpy pandas scipy
python3 analysis/compare_sample_windows.py results_new
```

Both scripts refuse to overwrite existing outputs. `data/` holds the immutable v2 candidate snapshots and audit. `analysis/results/` holds the derived metrics. The raw ZIP is not bundled. Python validation must run without `-O` so assertions remain enabled. No files were pushed to GitHub in this turn.
