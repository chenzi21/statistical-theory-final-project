import matplotlib.pyplot as plt
import matplotlib.backends.backend_pdf as pdf
import pandas as pd
from pathlib import Path
import sys

p = Path(sys.argv[1] if len(sys.argv) > 1 else "round_outputs")
ink = "#142e45"
muted = "#425f73"
teal = "#007367"


def line(y, s, size=10, x=0.072, c=ink, w="normal"):
    fig.text(x, y, s, fontsize=size, color=c, weight=w, va="top", linespacing=1.42)


def page(n, title):
    global fig
    fig = plt.figure(figsize=(8.5, 11))
    line(
        0.95,
        "NBA   /   STATISTICAL THEORY                                    INDEPENDENT REPLICATION     0"
        + str(n),
        9,
        c=teal,
        w="bold",
    )
    line(0.906, title, 20, w="bold")
    line(
        0.045,
        "1987–88 to 2022–23   /   30 complete seasons   /   Team seasons v3 and playoff series v2",
        8,
        c=muted,
    )


def table(y, cols, labels, rows, step):
    for j, row in enumerate([labels] + rows):
        yy = y - j * step
        if j % 2 == 0:
            fig.add_artist(
                plt.Rectangle(
                    (0.063, yy - step * 0.69),
                    0.87,
                    step,
                    transform=fig.transFigure,
                    color="#edf4f6",
                    zorder=-1,
                )
            )
        for x, s in zip(cols, row):
            line(
                yy,
                s,
                9,
                x,
                teal if j == 0 else ink,
                "bold" if j == 0 or x == cols[0] else "normal",
            )


def ci(a):
    return f"[{a.low:.3f}, {a.high:.3f}]"


doc = pdf.PdfPages("NBA_round_replication.pdf")
page(1, "Defense gains ground relative to offense")
line(
    0.858,
    "Across 450 series, the defensive coefficient gained 0.241 log-odds units per round relative to\noffense (95% CI 0.037 to 0.445). The fitted offensive slope fell. The defensive slope showed\nno clear increase. The data favor an early versus late comparison over a steady progression.",
    10.5,
)
ax = fig.add_axes([0.065, 0.485, 0.87, 0.30])
ax.imshow(plt.imread(p / "rounds.png"), aspect="auto")
ax.axis("off")
line(
    0.465, "Round-specific estimates and 95% confidence intervals", 12, c=teal, w="bold"
)
a = pd.read_csv(p / "rounds.csv")
fmt = lambda x: f"{x.estimate:.3f}  {ci(x)}"
table(
    0.426,
    [0.073, 0.25, 0.474, 0.698],
    ["Round", "Offense", "Defense", "Defense − offense"],
    [
        [l] + [fmt(v) for v in a[a["round"] == i].itertuples()]
        for i, l in enumerate(
            ["First round", "Conf. semifinals", "Conf. finals", "NBA Finals"], 1
        )
    ],
    0.032,
)
line(0.243, "What the comparison tells us", 12, c=teal, w="bold")
line(
    0.208,
    "The gap favors offense in the first two rounds. It is close to zero in the conference finals and\nfavors defense in the Finals. Every round’s gap interval includes zero, so the evidence concerns\nthe change between stages. Only 30 Finals contribute to the largest, least precise estimate.\n\nEach coefficient measures the change in series-win log-odds for a one-standard-deviation\nregular-season advantage, holding the other advantage fixed. Later rounds select survivors.\nThese associations cannot establish that switching tactics would improve a team’s chances.",
    10,
)
doc.savefig(fig)
page(2, "Tests and sensitivity checks")
line(
    0.855,
    "The primary one-sided test rejects the null of no positive relative trend, t(29) = 2.418.\nThe joint test also rejects linearity of the two coefficient paths, F(4, 29) = 3.611, p = 0.0166.\nBoth late-minus-early contrasts remain positive when the linear restriction is relaxed.",
)
a = pd.read_csv(p / "tests.csv")
labels = [
    "Primary · 30 seasons",
    "Even years · 17",
    "Odd years · 13",
    "Raw adjusted",
    "Unadjusted Z",
    "Late − early · grouped",
    "Late − early · equal",
    "Defense trend",
    "Offense trend",
]
table(
    0.775,
    [0.073, 0.33, 0.43, 0.52, 0.733, 0.83],
    ["Contrast", "Estimate", "SE", "95% CI", "p", "Reject H₀"],
    [
        [
            l,
            f"{v.estimate:.3f}",
            f"{v.se:.3f}",
            ci(v),
            f"{v.p:.4f}",
            "Yes" if v.reject else "No",
        ]
        for l, v in zip(labels, a.itertuples())
    ],
    0.029,
)
line(
    0.478,
    "All intervals are two-sided. Tests use a positive alternative except the two-sided offense test. This explains\nwhy the even and odd tests reject at 5% despite intervals spanning zero. Raw units are points per 100\npossessions. Grouped slopes pool rounds 1–2 and 3–4. Equal weights average separate round gaps.",
    9,
    c=muted,
)
line(0.409, "Checks on the data and model", 12, c=teal, w="bold")
line(
    0.375,
    "All 867 team-seasons had unique keys. The 480 playoff teams matched the brackets, with no\nlost series. Every fit converged at full rank with no separation. A second GLM implementation\nmatched the coefficients and clustered covariance. Omitting each season in turn gave estimates\nfrom 0.194 to 0.282 and one-sided p-values from 0.0040 to 0.0219.",
    9.8,
)
a = pd.read_csv(p / "spread.csv")
table(
    0.287,
    [0.073, 0.24, 0.38, 0.55, 0.73],
    ["Round", "Series", "SD of ΔO", "SD of ΔD", "Correlation"],
    [
        [str(v.round), str(v.n), f"{v.O_std:.3f}", f"{v.D_std:.3f}", f"{v.corr:.3f}"]
        for v in a.itertuples()
    ],
    0.025,
)
line(
    0.15,
    "The models use league-wide population SDs within season, lower-ID team minus opponent, four round\nintercepts and season-clustered CR1 errors with G − 1 degrees of freedom. The table reports matchup\nsample SDs. Consecutive seasons may be dependent. Splitting by parity cannot guarantee independence.\nThe hypothesis arose during exploration. P-values are nominal, with no multiplicity adjustment. This\nsame-data replication checks computation. Confirmation requires new seasons.",
    9,
    c=muted,
)
doc.savefig(fig)
doc.close()
