# Held-out test result: relative defense importance in later playoff rounds

2026-12-20. Protocol frozen at commit 70df89abe44bafcbb9bc934bb8d365eb0af20a30 in [ROUND_IMPORTANCE_TEST_PROTOCOL_v1.md](ROUND_IMPORTANCE_TEST_PROTOCOL_v1.md). This is an untouched predictive holdout, not a separate sufficiently powered coefficient significance test.

## Data and reproducibility

- [Test team-seasons](../data/nba_team_seasons_test_2024_2026_v1.csv): 90 rows, 2023–24 through 2025–26; filename years are season ending years.
- [Test playoff series](../data/nba_playoff_series_test_2024_2026_v1.csv): 45 rows, 24/12/6/3 by round.
- [Per-series frozen predictions](results/round_importance_test_predictions_v1.csv), [all metric tables](results/round_importance_test_metrics_v1.csv), [data audit and source checksums](results/round_importance_test_audit_v1.json).
- NBA Stats team game-log CSVs from SportsDataverse's published archive, acquired December 20, 2026. Direct stats.nba.com endpoint timed out; archive is a redistribution of official game logs, not a direct NBA download. Each input URL/hash is recorded in the audit. Retrieve the four CSV files from https://github.com/sportsdataverse/sportsdataverse-data/releases/download/nba_stats_team_game_logs/team_game_logs_{YEAR}.csv for ending years 2023–2026 into data/test_raw_v1/. Run python analysis/run_round_importance_holdout_v1.py from root in a fresh copy (outputs are exclusive-create; no overwrite). Requires numpy, scipy, pandas.
- 2022–23 overlap exactly matches all eight original rating columns at the original six-decimal precision (blank values included) and all 15 series outcomes/rounds/game counts. The overlap is excluded from the holdout.
- Each test season: 1,230 regular-season games, all 30 teams play 82 games; 82, 84 and 85 playoff games respectively. All 45 series' winner, opponent, round and series length match NBA.com official schedules. Ten neutral-site games had both sides coded away; reciprocal team identities, scores and all relevant statistics were validated, and home/away is not used in the frozen specification. No games dropped based on scores or model results.
- Official series reference pages: https://www.nba.com/news/2024-nba-playoffs-schedule ; https://www.nba.com/news/2025-nba-playoffs-schedule ; https://www.nba.com/news/2026-nba-playoffs-schedule.

## Primary result (lower is better)

| Season | Series | M0 log loss | M1 log loss | M0−M1 |
|---|---:|---:|---:|---:|
| 2023–24 | 15 | 0.589246 | 0.603047 | -0.013802 |
| 2024–25 | 15 | 0.701519 | 0.693572 | +0.007947 |
| 2025–26 | 15 | 0.653359 | 0.665844 | -0.012485 |
| All | 45 | 0.648041 | 0.654155 | -0.006113 |
| Early | 36 | 0.674946 | 0.669394 | +0.005551 |
| Late | 9 | 0.540424 | 0.593196 | -0.052772 |

M0 is the equality-boundary model (common round change; no relative shift). M1 is the frozen early/late model with positive training contrast. Both models are estimated on discovery data only. The predeclared descriptive criterion (positive pooled improvement and positive improvement in at least two seasons) is NOT met. Both models predict 30/45 winners correctly; pooled Brier 0.222742 vs 0.223641 and ROC AUC 0.741107 vs 0.735178 (M0 vs M1).

A secondary descriptive fit on the holdout (full rank and no complete/quasi-complete separation) estimates theta = -6.058936; magnitude should not be interpreted as stable given nine late series and three clusters. It did not feed into predictions. No confirmatory p-value or CI is reported. The holdout does not provide consistent predictive support for the original discovery hypothesis; it does not prove the null, or establish the opposite hypothesis. Do not retune using these results and call them independent test evidence. Original discovery results remain exploratory; Omer's reproduction remains numerical reproducibility only.
