# Dataset versioning

Datasets are immutable, cumulative snapshots. **Never edit, overwrite, or delete a published versioned CSV on GitHub.** Preserve every historical version in this directory so that analyses can be reproduced against the exact data used.

## Naming convention

Use `<dataset_name>_v<N>.csv`, with sequential integer versions starting at `v1`. Each version is a complete snapshot, not just a delta. Do not create an unversioned or mutable `latest.csv` copy.

## Publishing a new version

1. Start from the newest published version and make a separate local copy.
2. Make additive changes locally only (e.g., append observations or add new feature columns). Preserve existing observations, columns, and values. Discuss any proposed non-additive change before proceeding; never silently correct or remove historical data.
3. Validate the new snapshot against the previous version: check schema, unique keys, row counts, missing values, and that all prior observations and their existing values are preserved. For the NBA team-season dataset, the key is `(team_name, season)`.
4. Save the full snapshot with the next unused version number and commit it as a **new file** under `data/`. Do not include any changes to prior CSV files.
5. Update the version history and latest-version link. Commit the new CSV and README together.
6. In analyses and reports, reference the exact versioned filename used.

## Latest version

[NBA team-season dataset — v3](nba_team_seasons_n30_v3.csv) — 867 team-seasons, 30 usable seasons, 1987–88 through 2022–23 (six gaps).

## Version history

| Version | Published | Changes |
| --- | --- | --- |
| [v1](nba_team_seasons_2013_2023_v1.csv) | 2026-12-19 | Initial 300 team-seasons, 2013–14 through 2022–23; regular-season and playoff offensive/defensive ratings and playoff status. |
| [v2](nba_team_seasons_n30_v2.csv) | 2026-12-19 | Expanded to 30 audited usable seasons, 867 team-seasons. Original 300 rows preserved exactly. |
| [v3](nba_team_seasons_n30_v3.csv) | 2026-12-19 | Appended four opponent-adjusted metrics; every existing field and value unchanged. |

The separate [playoff team-round dataset (v1)](nba_team_playoff_rounds_n30_v1.csv) has 900 rows and key (season, team_id, round). It contains one row only for each round actually played. Raw and adjusted ratings are possession-weighted over that round. Do not fill unplayed rounds with zeros. The [playoff series dataset (v2)](nba_playoff_series_n30_v2.csv) supports series prediction.

## Opponent adjustment

For each team-game, using shared estimated possessions (mean of each side's FGA + 0.44 FTA − OREB + TOV):

- AO = game ORtg − opponent's regular-season DRtg.
- AD = opponent's regular-season ORtg − game DRtg.

Higher is better for both. For a regular-season game, exclude that game's points and possessions from the opponent's season reference sums. For a playoff game, use the full regular-season opponent baseline. Aggregate separately by phase using game possession weights. All adjusted metrics are points per 100 possessions; blank playoff fields indicate nonqualification. The full regular-season opponent baseline is retrospective and must not be used for prediction before completion of that season.

The v3 CSV appends only these columns: `regular_season_adjusted_offensive_advantage`, `regular_season_adjusted_defensive_advantage`, `playoffs_adjusted_offensive_advantage`, `playoffs_adjusted_defensive_advantage`. Orientation AO−AD and changes are derived from them rather than stored redundantly. Orientation contrasts scoring and prevention relative to opponent baselines; it is not a direct measurement of deliberate strategic choices.

Source: `NBA_Data_Part_1.zip`, member game.csv, SHA256 ae3b37ed89219b4c6c0aad4a3db7916b6d9cf64ad99a0adcd769d860ab052a36. Full data audit and methods under analysis/. Reproduce from the project root using `python analysis/build_opponent_adjusted_v3.py /path/to/NBA_Data_Part_1.zip` and `python analysis/analyze_opponent_adjusted_v3.py` after installing numpy, pandas, scipy; run in a fresh copy or move existing generated output files out of the target paths first. Scripts refuse overwrites.

## Untouched holdout test datasets (separate from discovery/training)

Season ending years 2024–2026 refer to 2023–24, 2024–25 and 2025–26. These are **test data**, not new versions of the 30-season discovery table. Do not add them to training for the frozen experiment.

- [nba_team_seasons_test_2024_2026_v1.csv](nba_team_seasons_test_2024_2026_v1.csv): 90 team-seasons, v3-compatible ratings and added team ID for reproducible joins.
- [nba_playoff_series_test_2024_2026_v1.csv](nba_playoff_series_test_2024_2026_v1.csv): 45 playoff series (15 per season), includes NBA series ID.
- [Source provenance, validation and frozen test results](../analysis/README_round_importance_test_v1.md).

Training latest v3 and all earlier training CSVs remain unchanged.
