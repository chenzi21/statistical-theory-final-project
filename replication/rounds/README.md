# Independent NBA series replication

Exploratory test of a positive change in the defensive minus offensive log-odds slope per round. The outcome is a series win for the lower team ID. The implementation uses only the two frozen project CSVs, with no other analysis dependencies. This is a same-data check, not a holdout study or an approved change to the project's main hypothesis.

From the repository root using Python 3.12.2, with the original Git line endings preserved:

```sh
python3 -m venv .venv-rounds
.venv-rounds/bin/python -m pip install -r replication/rounds/requirements.txt
.venv-rounds/bin/python replication/rounds/run.py round_outputs
```

The optional output path should be a fresh directory. No sampling or random seed. Source is the data directory at commit fd7d36e1d0e3cd39f9812779d27700243f7586a9 in chenzi21/statistical-theory-final-project. The script checks Git blob IDs for nba_team_seasons_n30_v3.csv and nba_playoff_series_n30_v2.csv. No raw data are redistributed here or additional license rights assumed. Upstream ratings are taken as supplied. The 30 seasons start in 1987–2022 except 1993, 1995, 1999, 2001, 2005 and 2012 with missing phase data.

Within each season use population SDs over all teams before A minus B joins. Fit unpenalized logistic models with four intercepts and season CR1 inference using G−1 degrees of freedom. A linear program checks separation. The direct sandwich is checked against a GLM implementation. Within-season dependence is allowed, between-season independence is approximate. Compare surviving teams conditionally, without causal interpretation.

- tests.csv gives the specified contrasts, nominal 5% decisions and two-sided 95% intervals. Positive alternatives except the two-sided offensive trend. Raw adjusted uses points per 100 possessions. Grouped and equal weight measure late minus early, not per-round changes.
- rounds.csv and rounds.png use independent slopes per round. Difference is defense minus offense. Auxiliary tests in rounds.csv are two-sided.
- linearity.csv tests the four second differences jointly. omitted.csv names the excluded season. spread.csv uses sample SDs for matchup differences. audit.csv records fit checks. requirements.txt records runtime versions.
