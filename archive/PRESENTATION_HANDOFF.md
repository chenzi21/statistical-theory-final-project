# Course presentation handoff — NBA playoff success

> This handoff preserves the original five-minute course presentation chronology. The repository's primary research focus is now the [Playoff Era-Shift Hypothesis](../ERA_SHIFT.md); earlier preliminary research is archived in [Exploratory analyses](EXPLORATORY_ANALYSES.md).

## Instructions for the presentation editor

Update **Chen's own Canva copy** of the existing Hebrew presentation. Do not modify Omer's original design. This handoff supersedes the earlier continuous-time Q2 narrative with the frozen 2013–14 era model; Q1 remains unchanged. The main presentation concerns playoffs only. The regular-season extension is supplementary and should not be included in the five-minute deck. The model, results and slide copy below are fixed. Do not rerun research or invent results.

Keep eight main slides for a five-minute presentation. Retain the existing visual style, but improve spacing and use charts as the primary evidence. Hebrew needs right alignment and correct RTL direction including question marks (visually on the left at the end of a Hebrew question). Put equations in separate left-to-right boxes with LaTeX-quality rendering. Use actual Greek letters and subscripts. Always use P(A = wins), not P(Y = 1). Use orange for offense and blue for defense consistently. Keep labels readable and leave a clear gap beneath all subtitles. Don't include model accuracy, old holdout results or the former significant 33-season conclusion. Chen presents the mathematically heavier slides 4–7 and Omer presents slides 1–3 and 8.

## Slide 1 — Two connected questions (Omer, 25s)

**Title:** האם חשיבות ההתקפה וההגנה השתנתה בפלייאוף ה־NBA?

**Subtitle:** מחקר סטטיסטי על 30 עונות, 1996/97–2025/26

1. האם ההגנה נעשית חשובה יותר ביחס להתקפה ככל שמתקדמים בפלייאוף?
2. האם חשיבות ההתקפה ביחס להגנה עלתה לאורך שלושת העשורים האחרונים?

Notes: the defense-wins-championships cliché is the starting motivation. The actual first question is relative defensive importance across playoff stages. The sensitivity of this finding to seasons including 2012–13 and 2023–26 prompted the second question about historical change.

## Slide 2 — Data (Omer, 25s)

**Title:** הנתונים

Large numbers: **30 עונות | 450 סדרות | 892 קבוצות־עונה**

Window: 1996/97–2025/26, consecutive complete seasons. Source: NBA Stats team game logs via SportsDataverse.

Visual pipeline: נתוני העונה הסדירה → יתרון התקפי והגנתי לכל קבוצה → תוצאת כל סדרת פלייאוף.

- שלבים מוקדמים (סיבוב ראשון וחצי גמר אזורי): 360 סדרות.
- שלבים מאוחרים (גמר אזורי וגמר הליגה): 90 סדרות.

Notes: NBA Stats official API requests timed out, so we used its SportsDataverse archive. The main dataset contains every completed season in that 30-year window, including the recent three seasons and 2012–13.

## Slide 3 — Define the variables (Omer, 35s)

**Title:** מה מודדת כל סדרה?

Two cards with properly typeset equations:
$$
AO_{i,g}=ORTG_{i,g}-DRTG_{j,RS}
$$
$$
AD_{i,g}=ORTG_{j,RS}-DRTG_{i,g}
$$

Under the cards: דירוגים ל־100 פוזשנים, שקלול לפי פוזשנים, תקנון בתוך כל עונה.

For each series:
$$
\Delta_O=Z_{O,A}-Z_{O,B},\qquad
\Delta_D=Z_{D,A}-Z_{D,B}.
$$
ערך חיובי מציין יתרון לקבוצה A.

Notes: Adjust ratings for pace with points per 100 estimated possessions. Adjust for the quality of each opponent using its regular-season rating, excluding the current game for RS comparisons. Average advantages using possessions as weights. Standardize offense and defense separately across all teams in each season and compare A minus B. Use RS advantages, not playoff performance, as model predictors. Outcome is series victory.

## Slide 4 — Q1 model and test (Chen, 50s)

**Title:** שאלה 1 — האם חשיבות ההגנה עולה בשלבים המאוחרים?

$$
P(A=\mathrm{wins})=\sigma\left(
(\beta_O+L\gamma_O)\Delta_O+
(\beta_D+L\gamma_D)\Delta_D
\right).
$$

Definitions:
- L=0: שלבים מוקדמים; L=1: שלבים מאוחרים.
- β: מקדם בשלב מוקדם.
- γ: שינוי במקדם בשלב מאוחר.
- σ: פונקציית הסיגמואיד.

$$
D=\gamma_O-\gamma_D,\qquad
H_{01}:D\geq0,\quad H_{11}:D<0.
$$

Notes: fit unpenalized logistic regression by maximizing the Bernoulli working likelihood (binary cross entropy minimization). No intercept preserves A/B symmetry. Coefficients are log-odds associations per standardized unit, holding the other advantage constant. A negative D means defense gains relative importance. Wald statistic = estimate divided by HAC standard error. Aggregate series score contributions within each season; Newey–West HAC lag 3 accounts approximately for short-range between-season dependence. Use a standard normal reference (approximate) and t only as sensitivity. Clustering does not make observations independent.

## Slide 5 — Q1 findings and transition (Chen, 40s)

**Title:** תוצאה 1 — שינוי במדגם הוביל לשאלה חדשה

Use the [Q1 progression figure](graphs/q1_sample_progression_v1.svg) or create an editable horizontal dot/interval plot with a vertical zero reference. Show these four fits (signed D; two-sided normal 95% intervals; raw one-sided p).

| Fit | D | CI low | CI high | p |
|---|---:|---:|---:|---:|
| Preliminary 30 through 2022–23 | −0.509 | −0.931 | −0.086 | 0.0091 |
| Added 2023–24 to 2025–26 (33) | −0.461 | −0.868 | −0.054 | 0.0133 |
| Added recovered 2012–13 (34) | −0.293 | −0.832 | 0.247 | 0.1438 |
| Complete NBA archive 30 (primary) | −0.261 | −0.878 | 0.357 | 0.2039 |

Callout: **במדגם המלא לא דוחים את השערת האפס.**

One short sentence: בעונת 2012/13 כל שלוש המנצחות בשלבים המאוחרים היו בעלות יתרון התקפי וחיסרון הגנתי ביחס ליריבותיהן.

Notes: the recent three seasons modestly weakened the preliminary signal; recovering the valid 2012–13 season weakened it substantially. These are regular-season advantages of late winners relative to their opponents. We retained these seasons in the primary window. The matched 26 original/archived seasons agree on all rating inputs and series outcomes. The sample sensitivity motivated exploring historical changes. Overlapping diagnostics are not independent replications. Do not claim the three recent seasons by themselves caused loss of significance.

## Slide 6 — Q2 era model and hypothesis (Chen, 45s)

**Title:** שאלה 2 — האם חשיבות ההתקפה היחסית עלתה בעידן המודרני?

$$
P(A=\mathrm{wins})=\sigma\left(
(\beta_O+L\gamma_O+E\theta_O)\Delta_O+
(\beta_D+L\gamma_D+E\theta_D)\Delta_D
\right).
$$

- E = 0: עונות 1996/97–2012/13.
- E = 1: עונות 2013/14–2025/26.
- θ: שינוי במקדם בין העידנים.

$$
C=\theta_O-\theta_D,\qquad H_{02}:C\leq0,\quad H_{12}:C>0.
$$

Notes: E is a known era indicator, not a fitted parameter. L and the previously defined variables are unchanged. The league introduced SportVU tracking league-wide in 2013–14; the same modern-era boundary appears in Silva and Rodrigues (2021). These support a meaningful historical comparison, not a causal conclusion or a preregistered choice. Fit the same intercept-free Bernoulli working likelihood; use the same one-sided normal Wald test and season HAC standard errors (lag 3). C is the change in the relative offensive-minus-defensive coefficient between eras.

## Slide 7 — Q2 results (Chen, 45s)

**Title:** תוצאה 2 — החשיבות היחסית של ההגנה ירדה בעידן המודרני

Use [the frozen era coefficient chart](../graphs/era_shift_coefficients_v1.svg) or rebuild it with editable chart elements and Hebrew labels. Stage-weighted coefficient values (80% early, 20% late):

| Era | Offense | Defense |
|---|---:|---:|
| Traditional | 1.196 | 1.352 |
| Modern | 1.142 | 0.543 |

Orange = offense, blue = defense. Directly label the changes: offense −0.054, defense −0.809. Show the contrast and primary significance prominently:

$$
\widehat C=0.7555,\qquad Z=3.136,\qquad p=0.000857.
$$

Bonferroni for the two named questions: 0.001713. Optional if space permits: 95% CI [0.2833, 1.2277]. The offense change estimate by itself is not significant; do not claim that offense is constant or that defense has become irrelevant.

## Slide 8 — Conclusion and robustness (Omer, 35s)

**Title:** מסקנות

- שאלה 1: לא נמצאה עדות מובהקת לעלייה בחשיבות ההגנה היחסית בשלבים המאוחרים.
- שאלה 2: בעידן המודרני נמצאה עדות מובהקת לעלייה בחשיבות ההתקפה ביחס להגנה בפלייאוף.

Use a compact visual with three checks:
- 30/30: השמטת עונה אחת.
- 28/28: השמטת שלוש עונות רצופות.
- 5/5: השמטת שתי עונות בכל עשור (כולן נותרו מובהקות גם לאחר תיקון Holm בחמש הבדיקות).

All counts are nominal significance for the playoff era model, on both standardized and raw units; the five block checks also survive Holm within the five-refit family. State that sensitivity checks are not independent replications. The scope is playoff series; do not include regular-season extension in the main presentation. No causal explanation is established.

## Presenter notes / optional appendix

- Q1: lower-tail p=0.20389; fail to reject.
- Q2: normal upper-tail p=0.000856573, t(29) upper-tail sensitivity p=0.001953177; two-test Bonferroni p=0.001713147.
- Q2 coefficients in the primary era model: βO=1.287961, βD=1.399199, γO=−0.460586, γD=−0.233850, θO=−0.053653, θD=−0.809140.
- Common-scale (points/100 possessions) contrast +0.229173; p=0.000423171. Thus the result is not solely an artifact of different standard deviations.
- 2011–12 to 2015–16 breakpoint robustness: all five standardized p-values below .05; four of five raw (2011–12 raw p=.07349). All contrasts positive. Do not optimize the boundary.
- Earlier continuous-time Q2 estimate +0.32264 per decade, p=.021655; 41-season mixed-source continuous-time result p=.28708. These are exploratory specifications, not a test of the present era model on the older sample.
- The model selection and hypotheses were refined during exploration. Two-question adjustment is not study-wide error control. Use causal-neutral wording.
- Sources and remaining novelty question: [ERA_SHIFT.md](../ERA_SHIFT.md), [LITERATURE_REVIEW.md](../LITERATURE_REVIEW.md). The optional regular-season extension is separately archived, not part of the main deck.

## Final visual QA

Verify Hebrew question-mark placement, all LTR mathematics, chart labels, readable fonts, consistent color, and no overlap (especially slide 7). Save only Chen's copy. Do not edit Omer's original Canva presentation.
