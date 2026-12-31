# Supplementary analysis — Regular-season era shift

This exploratory extension checks whether the directional trend in the primary playoff analysis also appears in regular-season games. It is not part of the primary Playoff Era-Shift Hypothesis or an independent historical replication.

## Regular-season supplementary analysis

To test whether the same directional shift extends beyond playoff selection, calculate opponent-adjusted advantages using only the first chronological half of each regular season and use second-half game outcomes as the binary response. No second-half outcome contributes to its predictor values. Use the same season-specific standardization, era boundary and season HAC, with a signed home-court indicator H and its interaction with E. H is +1 if A is home, −1 if B is home, and 0 if the source does not uniquely designate a home team.

$$
P(A=\mathrm{wins})=\sigma\left[(\beta_O+E\theta_O)\Delta_O+
(\beta_D+E\theta_D)\Delta_D+(\alpha+E\eta)H\right].
$$

| Parameter | Offense | Defense |
|---|---:|---:|
| Traditional | 0.425981 | 0.449310 |
| Modern | 0.420675 | 0.324777 |
| Change | −0.005305 | −0.124533 |

C = 0.119228; SE = 0.049209; Z = 2.422871; one-sided p = 0.007699201; t sensitivity p = 0.010936218. θO and θD separately have two-sided p = 0.903326 and p = 0.000021269. The decline is again concentrated in the defensive coefficient. This is supplementary evidence from the same historical seasons, not an independent replication. Only the [playoff era contrast](../ERA_SHIFT.md) is the primary result.


## Reproduction

Requires NumPy and SciPy. Use the same archived season logs and input hashes.

```bash
OPENBLAS_NUM_THREADS=1 python3 archive/analysis/regular_season_era_robustness_v1.py
```

All fits are in [results/regular_season_era_robustness_v1.json](results/regular_season_era_robustness_v1.json). 17,891 games supply ratings and 17,655 supply outcomes. Three outcome games have no unique home designation (H=0).

| Scale | C | HAC SE | One-sided p | Two-sided 95% CI |
|---|---:|---:|---:|---|
| Standardized | 0.119228 | 0.049209 | 0.007699201 | [0.022779, 0.215677] |
| Common raw units | 0.029331 | 0.013376 | 0.014159413 | [0.003115, 0.055547] |

| Sensitivity (number nominally significant) | Standardized | Raw |
|---|---:|---:|
| Leave one season out | 29/30 | 29/30 |
| 28 contiguous three-season blocks | 26/28 | 25/28 |
| 5 blocks omitting two seasons per decade | 4/5 | 4/5 |
| 5 nearby breakpoints | 5/5 | 5/5 |
| HAC lags 0–5 | 6/6 | 6/6 |

Every contrast is positive, but this extension is weaker than the primary playoff result. Dropping 2020–21 gives standardized p=0.05844 and raw p=0.05042; dropping 2023–24 to 2025–26 gives standardized p=0.06187 and raw p=0.10579.

| Omitted starting years | Standardized p | Raw p | Standardized Holm p | Raw Holm p |
|---|---:|---:|---:|---:|
| 1996, 1997, 2006, 2007, 2016, 2017 | 0.036254 | 0.028261 | 0.074491 | 0.099424 |
| 1998, 1999, 2008, 2009, 2018, 2019 | 0.024830 | 0.041132 | 0.074491 | 0.099424 |
| 2000, 2001, 2010, 2011, 2020, 2021 | 0.013053 | 0.024856 | 0.052212 | 0.099424 |
| 2002, 2003, 2012, 2013, 2022, 2023 | 0.0000033269 | 0.00099235 | 0.000016635 | 0.0049617 |
| 2004, 2005, 2014, 2015, 2024, 2025 | 0.10576 | 0.13972 | 0.10576 | 0.13972 |

Only one of the five block checks survives Holm in each scale. The directional generalization is suggestive, not part of the primary conclusion.
