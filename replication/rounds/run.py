"""Run from repository root with Python assertions enabled."""

import hashlib, platform, sys
from pathlib import Path
import numpy as np
import pandas as pd
import scipy
from scipy import stats, optimize
import statsmodels.api as sm
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

if not __debug__:
    raise RuntimeError("Enable assertions")
out = Path(sys.argv[1] if len(sys.argv) > 1 else "round_outputs")
out.mkdir(exist_ok=True, parents=True)
packages = [np, pd, scipy, sm, matplotlib]
versions = [f"{m.__name__.split('.')[0]}=={m.__version__}" for m in packages]
(out / "requirements.txt").write_text(
    "# Python " + platform.python_version() + "\n" + "\n".join(versions) + "\n"
)


def read(name, sha):
    path = Path("data") / name
    b = path.read_bytes()
    assert hashlib.sha1(f"blob {len(b)}\0".encode() + b).hexdigest() == sha
    return pd.read_csv(path)


t = read("nba_team_seasons_n30_v3.csv", "a73aa229884da8fe5cc7c813351e036f7c13aa52")
s = read("nba_playoff_series_n30_v2.csv", "974fb8db5e25016261c75fe344e015cc3ae94f81")
assert len(t) == 867 and not t.duplicated(["season", "team_name"]).any()
assert len(s) == 450 and not s.duplicated(["season", "team_a", "team_b"]).any()
assert (s.team_a_id < s.team_b_id).all() and set(s.team_a_won) == {0, 1}
years = set(range(1987, 2023)) - {1993, 1995, 1999, 2001, 2005, 2012}
assert set(t.season) == set(s.season) == {f"{y}-{(y+1)%100:02}" for y in years}
assert s.groupby("round").size().to_dict() == {1: 240, 2: 120, 3: 60, 4: 30}
for season, block in s.groupby("season"):
    survivors = set(
        t.loc[
            (t.season == season) & (t.playoff_status != "missed_playoffs"), "team_name"
        ]
    )
    for r in range(1, 5):
        games = block[block["round"] == r]
        assert len(games) * 2 == len(survivors) == 2 ** (5 - r)
        assert set(games.team_a) | set(games.team_b) == survivors
        survivors = set(np.where(games.team_a_won, games.team_a, games.team_b))


def z(x):
    g = x.groupby(t.season)
    return (x - g.transform("mean")) / g.transform("std", ddof=0)


t["AO"] = t.regular_season_adjusted_offensive_advantage
t["AD"] = t.regular_season_adjusted_defensive_advantage
t["O"], t["D"] = z(t.AO), z(t.AD)
t["UO"], t["UD"] = z(t.regular_season_offensive_rating), z(
    -t.regular_season_defensive_rating
)
cols = ["AO", "AD", "O", "D", "UO", "UD"]
assert np.isfinite(t[cols]).all().all()
for a in "ab":
    lookup = t.set_index(["season", "team_name"])[cols].add_suffix(a)
    s = s.join(lookup, on=["season", "team_" + a], validate="many_to_one")
    assert len(s) == 450 and s[lookup.columns].notna().all().all()
for c in cols:
    s[c] = s[c + "a"] - s[c + "b"]
s["year"] = s.season.str[:4].astype(int)
spread = []
for r, g in s.groupby("round"):
    spread.append(
        dict(
            round=r,
            n=len(g),
            wins=g.team_a_won.sum(),
            corr=g.O.corr(g.D),
            **{
                c + "_" + m: getattr(g[c], m)()
                for c in "OD"
                for m in ["std", "min", "max"]
            },
        )
    )
pd.DataFrame(spread).to_csv(out / "spread.csv", index=False)

audit = []


def fit(name, data=s, prefix="", mode="linear"):
    r = data["round"].to_numpy()
    o, d = data[[prefix + "O", prefix + "D"]].to_numpy().T
    y = data.team_a_won.to_numpy()
    h = np.eye(4)[r - 1]
    tau = (r >= 3) if mode == "step" else r - 1
    X = (
        np.c_[h, h * o[:, None], h * d[:, None]]
        if mode == "free"
        else np.c_[np.ones(len(y)), h[:, 1:], o, d, tau * o, tau * d]
    )
    n, k = X.shape
    seasons, q = np.unique(data.year, return_inverse=True)
    G = len(seasons)
    assert np.linalg.matrix_rank(X) == k
    # Separation iff some direction has all signed margins >=0 and sum >=1.
    A = X * (2 * y - 1)[:, None]
    lp = optimize.linprog(
        np.zeros(k),
        A_ub=-np.vstack([A, A.sum(axis=0)]),
        b_ub=np.r_[np.zeros(n), -1],
        bounds=(None, None),
        method="highs",
    )
    assert lp.status == 2
    model = sm.Logit(y, X)
    result = model.fit(disp=False, tol=1e-11, maxiter=100)
    b = result.params
    score = np.max(np.abs(model.score(b)))
    assert result.mle_retvals["converged"] and score < 1e-7
    p = result.predict()
    B = np.linalg.inv(X.T @ ((p * (1 - p))[:, None] * X))
    U = np.eye(G)[q].T @ ((y - p)[:, None] * X)
    V = G / (G - 1) * (n - 1) / (n - k) * B @ U.T @ U @ B
    # Independent GLM optimizer and built-in clustered covariance cross-check.
    glm = sm.GLM(y, X, family=sm.families.Binomial()).fit(
        tol=1e-12, cov_type="cluster", cov_kwds={"groups": q, "use_correction": True}
    )
    np.testing.assert_allclose(b, glm.params, atol=1e-7)
    np.testing.assert_allclose(V, glm.cov_params(), atol=1e-7)
    audit.append(
        dict(
            model=name,
            N=n,
            G=G,
            rank=k,
            max_score=score,
            separated=False,
            converged=True,
        )
    )
    return b, V, G - 1


def contrast(name, model, L, tails=1):
    b, V, df = model
    est = L @ b
    se = np.sqrt(L @ V @ L)
    width = stats.t.ppf(0.975, df) * se
    val = est / se
    p = stats.t.sf(val, df) if tails == 1 else 2 * stats.t.sf(abs(val), df)
    return dict(
        name=name,
        estimate=est,
        se=se,
        low=est - width,
        high=est + width,
        t=val,
        df=df,
        tails=tails,
        p=p,
        reject=p <= 0.05,
    )


O, D = np.eye(8)[-2:]
L = D - O
main = fit("Primary")
rows = [contrast("Primary", main, L)]
for j, label in enumerate(["Even", "Odd"]):
    sub = s[s.year % 2 == j]
    assert len(sub) == [255, 195][j]
    rows.append(contrast(label, fit(label, sub), L))
for prefix, label in [("A", "Raw adjusted"), ("U", "Unadjusted Z")]:
    rows.append(contrast(label, fit(label, prefix=prefix), L))
rows.append(contrast("Grouped", fit("Grouped", mode="step"), L))
free = fit("Unrestricted", mode="free")
b, V, df = free
off, defn = np.eye(12)[4:8], np.eye(12)[8:]
delta = defn - off
rows.extend(
    [
        contrast("Equal weight", free, np.array([-0.5, -0.5, 0.5, 0.5]) @ delta),
        contrast("Defense", main, D),
        contrast("Offense", main, O, 2),
    ]
)
R = np.vstack([np.diff(a, n=2, axis=0) for a in (off, defn)])
F = (R @ b) @ np.linalg.solve(R @ V @ R.T, R @ b) / 4
pd.DataFrame([dict(F=F, df1=4, df2=df, p=stats.f.sf(F, 4, df))]).to_csv(
    out / "linearity.csv", index=False
)
pd.DataFrame(rows).to_csv(out / "tests.csv", index=False)
rounds = pd.DataFrame(
    [
        dict(round=i + 1, **contrast(label, free, a[i], 2))
        for i in range(4)
        for label, a in [("Offense", off), ("Defense", defn), ("Difference", delta)]
    ]
)
rounds.to_csv(out / "rounds.csv", index=False)
loo = [
    contrast(season, fit("Drop " + season, s[s.season != season]), L)
    for season in sorted(s.season.unique())
]
pd.DataFrame(loo).to_csv(out / "omitted.csv", index=False)
pd.DataFrame(audit).to_csv(out / "audit.csv", index=False)

ink = "#142e45"
muted = "#465e70"
blue = "#1166ad"
orange = "#b64915"
plt.rcParams.update(
    {
        "font.family": "DejaVu Sans",
        "text.color": ink,
        "axes.labelcolor": muted,
        "xtick.color": muted,
        "ytick.color": muted,
        "pdf.fonttype": 42,
    }
)


def plot(ax):
    for label, offset, color, marker in [
        ("Offense", -0.085, blue, "o"),
        ("Defense", 0.085, orange, "s"),
    ]:
        g = rounds[rounds.name == label]
        ax.errorbar(
            g["round"] + offset,
            g.estimate,
            yerr=g.high - g.estimate,
            fmt=marker,
            color=color,
            capsize=4,
            lw=1.7,
            ms=6,
            label=label,
        )
    ax.set_xticks(
        range(1, 5),
        [
            "First round\n240 series",
            "Conf. semifinals\n120 series",
            "Conf. finals\n60 series",
            "NBA Finals\n30 series",
        ],
    )
    ax.set_xlim(0.5, 4.5)
    ax.set_ylim(-0.5, 3.2)
    ax.axhline(0, color=muted, lw=0.9)
    ax.set_axisbelow(True)
    ax.grid(axis="y", color="#dce5ec")
    ax.spines[:].set_visible(False)
    ax.tick_params(length=0, pad=7, labelsize=9)
    ax.legend(loc="upper left", frameon=False, ncol=2)
    ax.set_ylabel("Log-odds per 1 SD advantage", fontsize=9)


fig, ax = plt.subplots(figsize=(8, 4.6))
plot(ax)
ax.set_title(
    "Predicting series wins from regular-season performance",
    loc="left",
    weight="bold",
    pad=14,
)
fig.text(
    0.11,
    0.025,
    "Separate slopes by round  •  95% confidence intervals clustered by season",
    fontsize=9,
)
fig.subplots_adjust(bottom=0.2, top=0.86)
fig.savefig(out / "rounds.png", dpi=200)
plt.close(fig)
