"""
01_clean.py - clean the AI models catalogue (Epoch AI, CC BY 4.0).

Input : data/raw/all_ai_models.csv  (3,734 models, 58 columns, multi-value fields)
Output: data/clean/models_clean.csv       one row per model, typed and simplified
        data/clean/model_domains.csv      bridge table, one row per model x domain
        data/clean/model_countries.csv    bridge table, one row per model x country
        docs/data_quality_log.csv
"""
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
CLEAN = ROOT / "data" / "clean"
CLEAN.mkdir(parents=True, exist_ok=True)
log = []

raw = pd.read_csv(ROOT / "data" / "raw" / "all_ai_models.csv", low_memory=False)
log.append(("Rows in raw file", len(raw), ""))
df = raw.rename(columns=lambda c: c.strip())

# Duplicated model names: keep the most recently modified record
df["Last modified"] = pd.to_datetime(df["Last modified"], errors="coerce", utc=True)
dups = df["Model"].duplicated(keep=False)
log.append(("Model names listed twice", int(dups.sum()), "Kept the most recently modified record"))
df = df.sort_values("Last modified").drop_duplicates("Model", keep="last")

df["publication_date"] = pd.to_datetime(df["Publication date"], errors="coerce")
nodate = df["publication_date"].isna()
log.append(("Missing publication date", int(nodate.sum()), "Dropped (cannot place on the timeline)"))
df = df[~nodate].copy()


def split_unique(s):
    if pd.isna(s):
        return []
    out = []
    for part in str(s).split(","):
        p = part.strip()
        if p and p not in out:
            out.append(p)
    return out


df["domains"] = df["Domain"].map(split_unique)
df["countries"] = df["Country (of organization)"].map(split_unique)
df["org_types"] = df["Organization categorization"].map(split_unique)

df["primary_domain"] = df["domains"].map(lambda d: "Multimodal" if "Multimodal" in d or len(d) > 2
                                         else (d[0] if d else "Not recorded"))
df["country"] = df["countries"].map(lambda c: c[0] if len(c) == 1 else ("Multinational" if c else "Not recorded"))
df["country"] = df["country"].replace({"United States of America": "United States", "Korea (Republic of)": "South Korea"})
df["org_type"] = df["org_types"].map(lambda t: "Not recorded" if not t else (t[0] if len(t) == 1 else
                                     ("Industry-academia collaboration" if set(t) == {"Industry", "Academia"} else "Mixed collaboration")))

access = {"Open weights (unrestricted)": "Open weights", "Open weights (restricted use)": "Open weights",
          "Open weights (non-commercial)": "Open weights", "API access": "API or hosted",
          "Hosted access (no API)": "API or hosted", "Limited access": "API or hosted", "Unreleased": "Unreleased"}
df["access_group"] = df["Model accessibility"].map(access).fillna("Not recorded")
log.append(("Missing accessibility", int(df["Model accessibility"].isna().sum()), "Labelled 'Not recorded'"))

num = {"Parameters": "parameters", "Training compute (FLOP)": "training_compute_flop",
       "Training compute cost (2023 USD)": "training_cost_2023_usd", "Training time (hours)": "training_time_hours",
       "Hardware quantity": "hardware_quantity", "Citations": "citations"}
for src, dst in num.items():
    df[dst] = pd.to_numeric(df[src], errors="coerce")
    bad = (df[dst] < 0) if dst == "citations" else (df[dst] <= 0)
    if bad.any():
        log.append((f"Non-positive {dst}", int(bad.sum()), "Set to missing"))
        df.loc[bad, dst] = np.nan
df["log10_parameters"] = np.log10(df["parameters"]).round(3)
df["log10_training_compute"] = np.log10(df["training_compute_flop"]).round(3)
log.append(("Models with a training compute estimate", int(df["training_compute_flop"].notna().sum()), "Used for compute trends"))

df["year"] = df["publication_date"].dt.year
df["is_frontier"] = np.where(df["Frontier model"] == True, "Yes", "No")  # noqa: E712
df["is_notable"] = np.where(df["Notability criteria"].notna(), "Yes", "No")
df["confidence"] = df["Confidence"].fillna("Not recorded")
df = df.sort_values("publication_date").reset_index(drop=True)
df["model_id"] = [f"M{i:05d}" for i in range(1, len(df) + 1)]

out = df[["model_id", "Model", "Organization", "publication_date", "year", "primary_domain", "country", "org_type",
          "access_group", "Model accessibility", "is_frontier", "is_notable", "confidence", "parameters",
          "log10_parameters", "training_compute_flop", "log10_training_compute", "training_cost_2023_usd",
          "training_time_hours", "hardware_quantity", "Training hardware", "citations", "Link"]].rename(columns={
    "Model": "model", "Organization": "organisation", "Model accessibility": "accessibility",
    "Training hardware": "training_hardware", "Link": "link"})
out["organisation"] = out["organisation"].fillna("Not recorded")
out["accessibility"] = out["accessibility"].fillna("Not recorded")
out["publication_date"] = out["publication_date"].dt.strftime("%Y-%m-%d")
out.to_csv(CLEAN / "models_clean.csv", index=False)

df[["model_id", "domains"]].explode("domains").dropna().rename(columns={"domains": "domain"}).to_csv(
    CLEAN / "model_domains.csv", index=False)
mc = df[["model_id", "countries"]].explode("countries").dropna().rename(columns={"countries": "country"})
mc["country"] = mc["country"].replace({"United States of America": "United States", "Korea (Republic of)": "South Korea"})
mc.to_csv(CLEAN / "model_countries.csv", index=False)

log.append(("Rows in clean file", len(out), ""))
pd.DataFrame(log, columns=["check", "records", "action"]).to_csv(ROOT / "docs" / "data_quality_log.csv", index=False)
print(pd.DataFrame(log, columns=["check", "records", "action"]).to_string(index=False))
print(out.primary_domain.value_counts().head(8).to_dict()); print(out.country.value_counts().head(8).to_dict())
print(out.org_type.value_counts().to_dict()); print(out.access_group.value_counts().to_dict())
