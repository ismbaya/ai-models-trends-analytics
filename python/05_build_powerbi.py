"""
05_build_powerbi.py - generate powerbi/AIModelsTrends.pbip.
Model: models (one row per model) and model_domains (one row per model x domain tag), joined on
model_id so the model slicers also filter the domain-tag chart. Set DataFolder to data/clean/ and Refresh.
"""
from pathlib import Path
import pbip_builder as pb

ROOT = Path(__file__).resolve().parents[1]
T, D = "models", "model_domains"
cols = [("model_id", "string"), ("model", "string"), ("organisation", "string"), ("publication_date", "dateTime"),
        ("year", "int64"), ("primary_domain", "string"), ("country", "string"), ("org_type", "string"),
        ("access_group", "string"), ("accessibility", "string"), ("is_frontier", "string"), ("is_notable", "string"),
        ("confidence", "string"), ("parameters", "double"), ("log10_parameters", "double"),
        ("training_compute_flop", "double"), ("log10_training_compute", "double"), ("training_cost_2023_usd", "double")]
dom_cols = [("model_id", "string"), ("domain", "string")]
M = [
    ("Model Count", f"COUNTROWS({T})", "#,0", "Counts", T),
    ("Frontier Models", f'CALCULATE([Model Count], {T}[is_frontier] = "Yes")', "#,0", "Counts", T),
    ("Open Weights %", f'DIVIDE(CALCULATE([Model Count], {T}[access_group] = "Open weights"), '
                       f'CALCULATE([Model Count], {T}[access_group] <> "Not recorded"))', "0.0%", "Openness", T),
    ("Compute Coverage %", f"DIVIDE(COUNT({T}[training_compute_flop]), [Model Count])", "0.0%", "Compute", T),
    ("Max Compute (log10 FLOP)", f"MAX({T}[log10_training_compute])", "0.0", "Compute", T),
    ("Median Compute (log10 FLOP)", f"MEDIAN({T}[log10_training_compute])", "0.0", "Compute", T),
    ("Median Parameters (log10)", f"MEDIAN({T}[log10_parameters])", "0.0", "Compute", T),
    ("Max Training Cost", f"MAX({T}[training_cost_2023_usd])", "$#,0", "Compute", T),
    ("Models Last Year", f"CALCULATE([Model Count], {T}[year] = MAX({T}[year]) - 1, REMOVEFILTERS({T}[year]))", "#,0", "Counts", T),
    ("Domain Tags", f"COUNTROWS({D})", "#,0", "Counts", D),
]
measures = [{"name": n, "dax": d, "format": f, "folder": g, "table": t} for n, d, f, g, t in M]
c = lambda col, t=T: ("column", t, col)
m = lambda name, t=T: ("measure", name, t)
slicers = [
    {"type": "slicer", "pos": (20, 10, 300, 70), "title": "Primary domain", "fields": {"Values": [c("primary_domain")]}},
    {"type": "slicer", "pos": (330, 10, 300, 70), "title": "Organisation type", "fields": {"Values": [c("org_type")]}},
    {"type": "slicer", "pos": (640, 10, 300, 70), "title": "Release type", "fields": {"Values": [c("access_group")]}},
    {"type": "slicer", "pos": (950, 10, 310, 70), "title": "Country", "fields": {"Values": [c("country")]}},
]
cards = lambda names, y: [dict(v, fields={"Values": [("measure", v["fields"]["Values"][0][1], T)]}) for v in pb.kpi_row(names, y=y)]
pages = [
    {"name": "Releases and openness", "visuals": slicers + cards(
        ["Model Count", "Frontier Models", "Open Weights %", "Compute Coverage %", "Max Compute (log10 FLOP)"], 90) + [
        {"type": "clusteredColumnChart", "pos": (20, 215, 820, 245), "title": "Models published per year by release type",
         "fields": {"Category": [c("year")], "Series": [c("access_group")], "Y": [m("Model Count")]}},
        {"type": "donutChart", "pos": (850, 215, 410, 245), "title": "Models by organisation type",
         "fields": {"Category": [c("org_type")], "Y": [m("Model Count")]}},
        {"type": "clusteredBarChart", "pos": (20, 470, 620, 240), "title": "Models by country of developer",
         "fields": {"Category": [c("country")], "Y": [m("Model Count")]}, "sort": m("Model Count")},
        {"type": "lineChart", "pos": (650, 470, 610, 240), "title": "Share released with open weights, by year",
         "fields": {"Category": [c("year")], "Y": [m("Open Weights %")]}},
    ]},
    {"name": "Training compute", "visuals": slicers + cards(
        ["Median Compute (log10 FLOP)", "Max Compute (log10 FLOP)", "Median Parameters (log10)", "Max Training Cost"], 90) + [
        {"type": "lineChart", "pos": (20, 215, 820, 260), "title": "Median and largest training compute by year (log10 FLOP)",
         "fields": {"Category": [c("year")], "Y": [m("Median Compute (log10 FLOP)"), m("Max Compute (log10 FLOP)")]}},
        {"type": "clusteredBarChart", "pos": (850, 215, 410, 260), "title": "Domain tags (a model can have several)",
         "fields": {"Category": [c("domain", D)], "Y": [m("Domain Tags", D)]}, "sort": m("Domain Tags", D)},
        {"type": "tableEx", "pos": (20, 485, 1240, 225), "title": "Frontier and notable models",
         "fields": {"Values": [c("model"), c("organisation"), c("publication_date"), c("primary_domain"), c("country"),
                               c("access_group"), c("log10_training_compute"), c("is_frontier")]}},
    ]},
]
tables = [{"name": T, "csv": "models_clean.csv", "columns": cols},
          {"name": D, "csv": "model_domains.csv", "columns": dom_cols}]
pb.build(ROOT / "powerbi", "AIModelsTrends", tables, measures, pages,
         relationships=[(D, "model_id", T, "model_id")],
         data_folder=r"C:\Users\Simon Mbaya James\Documents\GitHub\ai-models-trends-analytics\data\clean" + "\\")
print("Power BI project written")
