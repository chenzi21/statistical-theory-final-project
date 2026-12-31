# Literature and preliminary publication-priority audit (30 December 2026)

Targeted public web searches performed December 30, 2026 across journal publishers, PubMed-indexed records, university repositories, relevant secondary analytics, citation/reference chains, and domain-targeted searches for Semantic Scholar, OpenAlex, Google Scholar, Scopus and Web of Science. Native query results from Scopus, WoS, PubMed search interface, OpenAlex API and Semantic Scholar were not retrievable through the available web interface. This is a targeted scoping search, not a completed systematic database review. No exhaustive novelty claim.

Closest literature:
- Teramoto & Cross (2010), Relative Importance of Performance Factors in Winning NBA Games in Regular Season versus Playoffs, https://doi.org/10.2202/1559-0410.1260 . Older playoff-round result; not the era contrast.
- Silva & Rodrigues (2021), The three Eras of the NBA regular seasons: Historical trend and success factors, https://doi.org/10.3233/JSA-200525 . Uses season-ending years; modern era starts 2014 (2013–14), same as our fixed breakpoint.
- Gómez Haro (2022), The History of Basketball Factors that Influence Perfomance Better. An Analysis Through 40 NBA Seasons, https://doi.org/10.25115/eea.v40i1.6581 . Five-year groups, team-season discriminant analysis for regular-season winners and conference-final participants; recommends game-level study.
- Buyukcelebi et al. (2024), Changes in Defensive Variables Determining Success in the NBA over the Last 10 Years, https://doi.org/10.3390/app14156696 . Individual defensive indicators, not the offensive-minus-defensive era contrast.
- **Chaturvedi (2025), Breaking Basketball: Using Logistic Regression and SVMs to Predict Basketball Game Outcomes, Princeton senior thesis**, https://theses-dissertations.princeton.edu/handle/88435/dsp01v405sd851 . Strong methodological overlap: rolling averages, complementary offensive/defensive metrics, era segmentation, L1 logistic regression, 40 seasons. Full text restricted explicitly on repository record; exact findings and tests unknown. Obtain via author or library before claiming priority. It would be inaccurate to say nobody studied era-based logistic weights.
- Uysal et al. (2026), Quantifying the Impact of basketball performance metrics on winning in professional and collegiate basketball, https://doi.org/10.55860/DHNF1439 . Univariate modern-era associations; not a direct comparison of historical changes.
- Pelton (2021), quoted by Tyler Cowen, https://marginalrevolution.com/marginalrevolution/2021/05/offense-vs-defense-in-the-current-nba.html . Descriptive widening gap in a particular season.
- NBAAnalytic (2026), https://nbaanalytic.com/articles/offensive-defensive-rating.html . Indexed result reports larger post-2015 offense/defense correlation gap and defensive spread shrinking; full page not accessible; non-academic.
- bignokh (2025), https://bignokh.com/2025/05/04/using-basketball-reference-to-practice-relational-database-building/ . Historical correlations; also notes late-1990s offense advantages.

Recommended Scopus query (translate to Web of Science TS= syntax; search all publication years, including theses/preprints by separate databases):
TITLE-ABS-KEY(("National Basketball Association" OR NBA) AND (offens* OR defens*) AND (win* OR playoff* OR "team success") AND (era* OR histor* OR longitudinal OR trend* OR "structural change" OR "feature importance"))
Also run a broader query removing the final temporal clause and screen references/citing papers of the six academic works. Record actual query dates, counts, titles, abstracts, full-text decisions, duplicates, and reasons for exclusions; export RIS/CSV from the institution's subscribed databases. The restricted thesis is a specific unresolved priority question.

## Follow-up: Princeton thesis and its original research code

The public repository [saarthakchats/nba-project](https://github.com/saarthakchats/nba-project) explicitly identifies the project as a Princeton senior thesis in its [research documentation](https://github.com/saarthakchats/nba-project/blob/main/docs/README.md). We examined the original research directory, not just the thesis abstract. The abstract describes L1 logistic regression, rolling averages, complementary feature engineering, and era segmentation for analysis of feature importance; the thesis reports approximately 70% predictive accuracy. These overlap materially with our general approach.

Direct code evidence:

- [Offense/defense rating script](https://github.com/saarthakchats/nba-project/blob/main/research/original_models/ortg_drtg.py#L30-L65) constructs offensive and defensive ratings but combines them into net-rating features for both teams; that specification does not identify independently estimated offensive and defensive coefficients. It uses penalized logistic regression and predictive validation.
- [Era plot script](https://github.com/saarthakchats/nba-project/blob/main/research/original_models/plot.py#L4-L65) divides years into 1985–2012 and 2013–2023 and marks 2013. Its subject is the three-point makes coefficient, and the values are explicitly hardcoded and described as arbitrary in comments. It is not empirical evidence of a coefficient break.
- [Rolling feature construction](https://github.com/saarthakchats/nba-project/blob/main/research/processing.py) computes lagged rolling summaries from previous games rather than season-half or full regular-season strengths.
- The original scripts examine game wins and predictive metrics; the public code we reviewed did not show a formal offensive-minus-defensive era contrast with coefficient covariance or season HAC inference. The repository contains a later [playoff predictor](https://github.com/saarthakchats/nba-project/blob/main/scripts/live_playoff_predictor.py) for simulated individual playoff games; it is not our historical playoff-series inferential analysis.

These are findings about the public code, not an exhaustive description of the complete thesis. The full thesis is [restricted in the repository metadata](https://theses-dissertations.princeton.edu/entities/publication/7618ff91-114d-4208-8170-a1a975ec9d68/full). An authorized copy may be requested through [Princeton University Library](https://library.princeton.edu/form/senior-thesis-order-form) or the author. Obtain it before making a definitive novelty claim.

## Publication assessment

The NBA's transition toward offense and the temporal evolution of performance factors are already established research topics. The narrower potentially original contribution is a direct estimated change in the offensive-minus-defensive coefficient, conditional on playoff stage, with season-aggregated HAC covariance, corroborating regular-season analysis using pre-outcome strengths, and common-unit and time-block robustness. We cannot claim priority from this targeted public search. The remaining checks include the complete Princeton thesis and a systematic bibliographic search using institutional access.

