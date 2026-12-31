# Exploratory and supplementary research

This directory preserves work leading to and supporting the [primary Playoff Era-Shift Hypothesis](../ERA_SHIFT.md). Nothing here is a second primary finding.

- [Preliminary playoff-stage hypothesis and alternative historical models](EXPLORATORY_ANALYSES.md)
- [Supplementary regular-season investigation](REGULAR_SEASON_EXTENSION.md)
- [Course presentation handoff](PRESENTATION_HANDOFF.md)
- [Archived figures](graphs/README.md)
- `data/`: older historical inputs used only in the exploratory 41-season comparison.
- `results/`: full machine-readable archived results.
- `analysis/`: reproducible archived scripts. They import the unchanged primary data builder/model and use the original common-source dataset in the repository root.

To reproduce from the repository root:

```bash
python3 archive/analysis/verify_results.py
python3 archive/analysis/calendar_unit_sensitivity.py
python3 archive/analysis/make_figures.py
# The optional regular-season extension requires NumPy and SciPy.
OPENBLAS_NUM_THREADS=1 python3 archive/analysis/regular_season_era_robustness_v1.py
```

The primary study remains in the root-level `analysis/`, `data/`, `graphs/` and `results/` directories. All numerical results and historical inputs are preserved; files were relocated rather than deleted.
