# statistical-theory-final-project

## Independence assumptions and sensitivity checks

The [analysis methods](analysis/README_opponent_adjusted.md) describe the current models. We treat independence **between seasons** as a working assumption. A franchise can retain players and coaches across seasons. Persistence in its observed ratings alone does not establish dependence in its prediction errors.

### What the current analysis assumes

- **Playoff series.** Each series enters the logistic regression once. The model conditions on regular-season offensive and defensive differences. Season-clustered standard errors allow errors to be correlated within a season, including when teams advance through multiple rounds. Inference still assumes independent season clusters.
- **Season-level comparisons.** The champion and regular-season versus playoff comparisons each use one contrast per eligible season. The sign test assumes independent signs and the paired t-test assumes independent seasonal differences. Existing even/odd season splits assess sensitivity to spacing. They cannot establish independence.

### Planned checks for the series model

1. **Check consecutive seasons.** For each team, calculate the observed win indicator minus its fitted win probability. The two opponents have opposite residuals. Use first-round series for this diagnostic so each team contributes once per playoff season. Match verified franchise IDs in consecutive calendar seasons only. Never bridge missing seasons or missed playoffs.
2. **Estimate residual correlation.** Report the number of matched pairs, the lag-one correlation, a confidence interval and a two-sided test against zero. Choose an inference method that accounts for shared matchups and overlapping season pairs before testing. A small, precisely estimated correlation would support the assumption for this subset. A nonsignificant result alone cannot establish independence or rule out dependence in later rounds.
3. **Refit on spaced samples.** Compare all seasons with every third season, using all three calendar offsets. Repeat the full-versus-spaced comparison using first rounds only to limit each team to one observation per selected season. Keep the model specification and season clustering consistent. Compare the offense and defense coefficients, their contrast (β_D − β_O), confidence intervals and sample sizes separately for raw and standardized models.
4. **Interpret changes.** Fewer seasons reduce precision. Distinguish wider intervals from a change in the estimated effect. If estimates shift materially or residual dependence remains plausible, report that limitation and qualify the conclusion.

These additional checks are planned. The existing even/odd comparisons and season-clustered results are documented separately above.
