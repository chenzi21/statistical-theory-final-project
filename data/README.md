# Dataset versioning

Datasets are immutable, cumulative snapshots. **Never edit, overwrite, or delete a published versioned CSV on GitHub.** Preserve every historical version in this directory so that analyses can be reproduced against the exact data used.

## Naming convention

Use `<dataset_name>_v<N>.csv`, with sequential integer versions starting at `v1`. For example:
- `nba_team_seasons_2013_2023_v1.csv`
- `nba_team_seasons_2013_2023_v2.csv`

Each version is a complete snapshot, not just a delta. Do not create an unversioned or mutable `latest.csv` copy.

## Publishing a new version

1. Start from the newest published version and make a separate local copy.
2. Make additive changes locally only (e.g., append observations or add new feature columns). Preserve existing observations, columns, and values. Discuss any proposed non-additive change before proceeding; never silently correct or remove historical data.
3. Validate the new snapshot against the previous version: check schema, unique keys, row counts, missing values, and that all prior observations and their existing values are preserved. For the NBA team-season dataset, the key is `(team_name, season)`.
4. Save the full snapshot with the next unused version number and commit it as a **new file** under `data/`. Do not include any changes to prior CSV files.
5. Update the version history below with the new version, date, and description of additions; update the latest-version link. Commit the new CSV and README together.
6. In analyses and reports, reference the exact versioned filename used rather than an implicit latest file.

## Latest version

[NBA team-season dataset — v1](nba_team_seasons_2013_2023_v1.csv)

## Version history

| Version | Published | Changes |
| --- | --- | --- |
| [v1](nba_team_seasons_2013_2023_v1.csv) | 2026-12-19 | Initial snapshot: 300 team-season observations, 2013–14 through 2022–23; regular-season and playoff offensive/defensive ratings and playoff status. Existing CSV moved into the versioned layout without changing its contents. |
