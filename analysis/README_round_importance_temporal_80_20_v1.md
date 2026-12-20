# Retrospective chronological 80/20 split — results

2026-12-20. See [protocol](ROUND_IMPORTANCE_TEMPORAL_80_20_PROTOCOL_v1.md), specified locally before this run. This is a retrospective robustness test rather than independent replication: four of the seven holdout seasons contributed to the original hypothesis generation, and three have already been scored in the previous holdout experiment. No model/hypothesis tuning was performed for this experiment. Neither original training nor prior test CSVs are changed.

First 26 eligible seasons (1987–88 to 2018–19), 390 series, used for fitting both unpenalized models from scratch. Last 7 (2019–20 to 2025–26), 105 series (84 early, 21 late), used for scoring frozen coefficients. Same grouped early/late hypothesis theta = gamma_D − gamma_O > 0.

| Estimate | Training (26 seasons) | Test-only descriptive (7 seasons) |
|---|---:|---:|
| theta | 0.536627 | -0.131455 |
| CR1 SE | 0.255906 | 0.491688 |
| 95% two-sided CI | [0.009580, 1.063675] | [-1.334572, 1.071663] |
| One-sided approximate cluster Wald p | 0.023137 | 0.600925 |

The seven-cluster inference is particularly unreliable and neither inference is confirmatory because of prior exploration and approximate season independence.

| Scope | M0 loss | M1 loss | Improvement M0−M1 |
|---|---:|---:|---:|
| All 105 series | 0.663307 | 0.661660 | +0.001648 |
| Early (84 series) | 0.662940 | 0.658589 | +0.004351 |
| Late (21 series) | 0.664777 | 0.673943 | -0.009166 |

M1 predicts 71/105 correctly vs M0 70/105; Brier 0.228153 vs 0.228863; AUC both 0.721857. Three of seven seasons show positive improvement, exact one-sided sign test p=0.7734375 conditional on independent signs with null probability <=0.5. The declared descriptive criterion (positive pooled improvement and four or more positive seasons) fails. The minor overall predictive improvement does not establish a relative shift, and the late-round performance is worse. The data do not support independent evidence of the hypothesized positive coefficient change.

Reproduce with python analysis/run_round_importance_temporal_80_20_v1.py (numpy, pandas, scipy; fresh copy, exclusive-create outputs). [Model coefficients](results/round_importance_temporal_80_20_model_v1.json), [predictions](results/round_importance_temporal_80_20_predictions_v1.csv), [metrics](results/round_importance_temporal_80_20_metrics_v1.csv), [summary](results/round_importance_temporal_80_20_summary_v1.json).
