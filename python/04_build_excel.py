"""04_build_excel.py - formula-driven Excel dashboard: excel/ai_models_dashboard.xlsx"""
from pathlib import Path
import pandas as pd
from excel_dashboard import Dashboard

ROOT = Path(__file__).resolve().parents[1]
df = pd.read_csv(ROOT / "data" / "clean" / "models_clean.csv")
df = df[["model_id", "model", "organisation", "publication_date", "year", "primary_domain", "country", "org_type",
         "access_group", "is_frontier", "is_notable", "parameters", "log10_parameters", "training_compute_flop",
         "log10_training_compute", "training_cost_2023_usd"]]
df["year_label"] = df["year"].astype(str)

d = Dashboard("AI models catalogue | releases, openness and training compute",
              f"{len(df):,} AI models published 1950 to Dec 2026. Source: Epoch AI 'Data on AI models' (CC BY 4.0).",
              df, [("Primary domain", "primary_domain"), ("Organisation type", "org_type"), ("Release type", "access_group")])
d.kpis([
    ("Models", d.count(), "#,##0"),
    ("Frontier models", d.count(d.rng("is_frontier") + ',"Yes"'), "#,##0"),
    ("Open weights (of known status)", f'IFERROR({d.count(d.rng("access_group") + ",\"Open weights\"")}/'
                                       f'{d.count(d.rng("access_group") + ",\"<>Not recorded\"")},"")', "0.0%"),
    ("With compute estimate", f'IFERROR({d.count(d.rng("log10_training_compute") + ',"<>"')}/{d.count()},"")', "0.0%"),
    ("Largest run (log10 FLOP)", f'_xlfn.MAXIFS({d.rng("log10_training_compute")},{d.crit()})', "0.0"),
    ("Published since 2023", d.count(d.rng("year") + ',">=2023"'), "#,##0"),
])
years = [str(y) for y in range(2012, 2027)]
d.summary("Models published per year", "year_label", years, [
    ("Models", "count", None, None, None, "#,##0")], chart="bar")
d.summary("Average training compute by year (log10 FLOP)", "year_label", years, [
    ("Avg log10 compute", "avg", "log10_training_compute", None, None, "0.0")], chart="line")
d.summary("Release type", "access_group", ["Open weights", "API or hosted", "Unreleased", "Not recorded"], [
    ("Models", "count", None, None, None, "#,##0")], chart="doughnut")
top_c = df["country"].value_counts().head(8).index.tolist()
d.summary("Models by country of developer (top 8)", "country", top_c, [
    ("Models", "count", None, None, None, "#,##0")], chart="bar", horizontal=True)
d.add_notes([
    ("Source", "Epoch AI, 'Data on AI models', retrieved Dec 2026 from epoch.ai/data/ai-models. Licensed CC BY 4.0."),
    ("Cleaning", "Two duplicated model names resolved, 13 models without a publication date dropped, multi-value domain, country and "
                 "organisation fields simplified. See docs/data_quality_log.csv."),
    ("Primary domain", "The model's domain; models tagged with more than two domains, or with Multimodal, are counted as Multimodal."),
    ("Country", "Country of the developing organisation; models from organisations in more than one country are 'Multinational'."),
    ("Open weights", "Share of models with a known release status that published their weights (any licence)."),
    ("Training compute", "Estimated floating-point operations used to train the model, known for about 38% of models."),
    ("Filters", "Yellow cells on the Dashboard are drop-downs; 'All' removes the filter."),
])
d.save(ROOT / "excel" / "ai_models_dashboard.xlsx")
print("saved")
