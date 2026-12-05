"""
03_trends.py - estimate how fast training compute has grown and chart it.

Fits log2(training compute) on publication date (decimal year) for models published
since 2012, for all models with an estimate and for frontier models only. The slope
gives doublings per year; 12 / slope is the doubling time in months.
Outputs: outputs/compute_trend_summary.csv, outputs/charts/*.png
"""
from pathlib import Path
import warnings
warnings.filterwarnings("ignore", category=UserWarning)
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs"
(OUT / "charts").mkdir(parents=True, exist_ok=True)
df = pd.read_csv(ROOT / "data" / "clean" / "models_clean.csv", parse_dates=["publication_date"])
df["t"] = df["publication_date"].dt.year + (df["publication_date"].dt.dayofyear - 1) / 365.25
c = df[df["training_compute_flop"].notna() & (df["year"] >= 2012)].copy()


def fit(sub, label):
    x, y = sub["t"].to_numpy(), np.log2(sub["training_compute_flop"].to_numpy())
    slope, intercept = np.polyfit(x, y, 1)
    resid = y - (slope * x + intercept)
    se = np.sqrt(resid.var(ddof=2) / ((x - x.mean()) ** 2).sum())
    return {"group": label, "models": len(sub), "doublings_per_year": round(slope, 2),
            "doubling_time_months": round(12 / slope, 1),
            "doubling_time_months_95ci": f"{12 / (slope + 1.96 * se):.1f} to {12 / (slope - 1.96 * se):.1f}",
            "growth_per_year_x": round(2 ** slope, 1)}, (slope, intercept)


rows, lines = [], {}
for label, sub in [("All models with a compute estimate", c), ("Frontier models", c[c.is_frontier == "Yes"]),
                   ("Language models", c[c.primary_domain == "Language"])]:
    r, line = fit(sub, label)
    rows.append(r)
    lines[label] = line
summary = pd.DataFrame(rows)
summary.to_csv(OUT / "compute_trend_summary.csv", index=False)
print(summary.to_string(index=False))

fig, ax = plt.subplots(figsize=(9, 5))
other = c[c.is_frontier == "No"]
ax.scatter(other["t"], other["training_compute_flop"], s=9, alpha=.35, color="#7f8c8d", label="Other models")
fr = c[c.is_frontier == "Yes"]
ax.scatter(fr["t"], fr["training_compute_flop"], s=18, alpha=.9, color="#e07a2e", label="Frontier models")
xs = np.linspace(2012, c["t"].max(), 50)
s, i = lines["All models with a compute estimate"]
ax.plot(xs, 2 ** (s * xs + i), color="#1f6e8c", lw=2,
        label=f"Trend, all models: doubles every {12 / s:.1f} months")
ax.set_yscale("log")
ax.set_ylabel("Training compute (FLOP, log scale)")
ax.set_title("Training compute of published AI models, 2012 onwards", fontsize=12, loc="left")
ax.legend(frameon=False, fontsize=9)
ax.spines[["top", "right"]].set_visible(False)
ax.text(0, -0.13, "Data: Epoch AI, 'Data on AI models' (CC BY 4.0). Models without a compute estimate are not shown.",
        transform=ax.transAxes, fontsize=8, color="#666")
fig.tight_layout()
fig.savefig(OUT / "charts" / "compute_trend.png", dpi=150)

per_year = df[df.year.between(2012, 2026)].groupby(["year", "access_group"]).size().unstack(fill_value=0)
order = [k for k in ["Open weights", "API or hosted", "Unreleased", "Not recorded"] if k in per_year]
fig, ax = plt.subplots(figsize=(9, 4.6))
bottom = np.zeros(len(per_year))
for k, col in zip(order, ["#2e8b57", "#1f6e8c", "#8e5ea2", "#c9d1d6"]):
    ax.bar(per_year.index, per_year[k], bottom=bottom, color=col, label=k, width=.75)
    bottom += per_year[k].to_numpy()
ax.set_title("Models published per year, by how they were released (2026 is part-year)", fontsize=12, loc="left")
ax.legend(frameon=False, fontsize=9, ncol=4, loc="upper left")
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout()
fig.savefig(OUT / "charts" / "models_per_year.png", dpi=150)
print("charts saved")
