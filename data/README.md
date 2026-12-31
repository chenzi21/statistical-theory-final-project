# Data and provenance

## Primary sample

30 complete consecutive NBA seasons, 1996–97 through 2025–26 inclusive. A completed season is indexed by its starting calendar year. There are 892 team-season rows and 450 series (15 per season, with 8/4/2/1 series by round).

Upstream: official NBA Stats `leaguegamelog`, team mode (`PlayerOrTeam=T`), as redistributed in the public [SportsDataverse team game logs release](https://github.com/sportsdataverse/sportsdataverse-data/releases/tag/nba_stats_team_game_logs). The archive was used because direct requests to the NBA Stats endpoint repeatedly timed out. We do not claim that these files were retrieved directly from the NBA API. [Release metadata](https://api.github.com/repos/sportsdataverse/sportsdataverse-data/releases/tags/nba_stats_team_game_logs) identifies the source and assets. The names of the assets use the ending year (1997 means 1996–97).

- `raw/team_game_logs_<ending year>.csv.gz`: exact archived CSV bytes compressed losslessly for storage, one per completed season. Decompressed hashes and sizes are verified against `source_manifest_v1.json`. NBA Stats and SportsDataverse are the source of these statistics; we make no claim to ownership of the original source data.
- `source_manifest_v1.json`: archived provenance, exact original asset URLs, SHA-256 hashes, size, season coverage and game-count/bracket audits.
- `nba_team_seasons_1996_2026_v1.csv`: derived, possession-weighted team-level raw ratings and opponent-adjusted advantages per phase.
- `nba_playoff_series_1996_2026_v1.csv`: one row per completed series.

Each completed game must have two team rows and consistent score/winner and box-score arithmetic. Each season must have complete regular-season game counts and a consistent 16-team, four-round playoff bracket. The canceled Boston–Indiana game in 2012–13 had two zero-stat placeholder rows. Neither represents a played game. The archival builder excludes both after checking their exact identity and stats, leaving 1229 played regular-season games. See the [NBA announcement](https://pr.nba.com/pacers-celtics-game-canceled/). No played game is discarded or imputed.

On the 26 common seasons in the preliminary historical dataset and this archive, the eight raw/adjusted ratings match at the six-decimal precision of the published team tables and all series identifiers, outcomes and game counts agree. The substantive change in the [preliminary stage hypothesis](../archive/EXPLORATORY_ANALYSES.md) accompanies changed season composition.

## Data dictionary

Team-season table:

| Field | Definition |
|---|---|
| team_name, team_id, season | Team identity and season label |
| regular_season_offensive_rating | Points scored per 100 estimated possessions during regular season |
| regular_season_defensive_rating | Points conceded per 100 estimated possessions during regular season (lower is better) |
| playoff_offensive_rating, playoff_defensive_rating | Corresponding playoff ratings; blank when team did not make playoffs |
| playoff_status | First/second-round elimination, rank 1–4, or missed playoffs |
| regular_season_adjusted_offensive_advantage | Possession-weighted RS offensive advantage relative to each opponent's leave-one-game-out RS defense |
| regular_season_adjusted_defensive_advantage | Possession-weighted RS defensive advantage relative to each opponent's leave-one-game-out RS offense (higher is better) |
| playoffs_adjusted_offensive_advantage, playoffs_adjusted_defensive_advantage | Corresponding playoff advantages relative to opponents' full regular-season baselines; blank for non-playoff teams |

Series table:

| Field | Definition |
|---|---|
| season | Season label |
| round | 1 = first round, 2 = conference semifinals, 3 = conference finals, 4 = Finals |
| team_a, team_b, team_a_id, team_b_id | Deterministic orientation by increasing numeric team ID (independent of outcome) |
| team_a_won | 1 if A won the series, else 0 |
| games | Number of games played in that series |

The model standardizes the two RS advantages using the mean and population standard deviation across **all** league teams separately in each season. It uses the difference A minus B in each standardized advantage. The playoff ratings are retained in the data dictionary for transparency and are **not predictors** or used to construct the outcome.

## Historical context, not part of the primary sample

[`archive/data/historical_series_deltas_v1.csv`](../archive/data/historical_series_deltas_v1.csv) contains only 165 older series (1985–86 through 1995–96) and their standardized RS differences to reproduce the chronology and the 41-season sensitivity analysis. The rows for starting years 1985–92 come from the original historical game dataset (legacy Kaggle NBA database export); the rows for 1993–95 are derived from the archived [NBA Stats team boxscores release](https://github.com/sportsdataverse/sportsdataverse-data/releases/tag/nba_stats_team_boxscores). The latter uses game-ID sequence as an ordering key for bracket checking since its CSVs lack dates. These historical context rows are frozen model inputs, not a claim that older raw sources are included or completely independently validated. They have the same `delta_o`, `delta_d`, round and outcome convention. `original_sample` identifies membership in the preliminary 33-season analysis. Overlapping archive years reproduce the prior data exactly at its stored precision.

The 41-season sensitivity combines the 11 historical seasons with the 30 primary seasons. Team-game logs and traditional boxscores can report turnovers differently (a 1996–97 overlap check found 1078 regular-season team rows with different turnover counts). Consequently the 30 consecutive game-log seasons provide the common-source primary analysis; the longer historical comparison is an important qualification. The narrower window was chosen during exploratory work, not prospectively registered.

Never modify a published data CSV. Publish a new version if the source or derivation changes.
