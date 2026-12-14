# AI models: releases, openness and training compute

An analysis of 3,719 AI models published up to December 2026, using Epoch AI's open catalogue. It asks three questions: how fast is the compute used to train models growing, who builds them, and how many are released with open weights? The 58-column source file is cleaned in Python, normalised into SQL tables, and reported in Excel and Power BI.

![Compute trend](docs/images/compute_trend.png)

## What the data says

- Training compute has doubled about every **6 months** since 2012 (95% interval 5.6 to 6.3 months), a fourfold rise each year. For frontier models it is 5.5 months, and for language models 4.8 months.
- The largest published run grew from under 10^18 FLOP in 2012 to 9.4 x 10^26 FLOP in 2026.
- Releases took off after 2022: 940 models in 2024 against 233 in 2022.
- Among models with a known release status, the share with open weights rose from about a third in 2018-2019 to nearly 60% in 2023-2025.
- Since 2023, 48% of models come from US organisations and 34% from Chinese ones.

Only 38% of models have a training compute estimate and 6% a cost estimate, so the compute trend describes the models that were measured, not every model.

![Models per year](docs/images/models_per_year.png)

## Cleaning

`python/01_clean.py` logs each step to `docs/data_quality_log.csv`:

- Two model names appeared twice; the most recently updated record is kept.
- 13 models with no publication date are dropped.
- Multi-value fields ("Language,Vision,Multimodal", repeated countries) are split into bridge tables (`model_domains`, `model_countries`) and also simplified to one primary domain, one country (or "Multinational") and one organisation type per model.
- Accessibility is grouped into open weights, API or hosted, unreleased, and not recorded.

## Power BI dashboard

The report is in [`powerbi/AIModelsTrends.pbix`](powerbi/AIModelsTrends.pbix) (also saved as a Power BI project, `.pbip`, in the same folder).

**Releases and openness**

![Releases and openness](powerbi/screens/page1-releases-and-openness.png)

**Training compute**

![Training compute](powerbi/screens/page2-training-compute.png)

To refresh, open the .pbix, go to Transform data > Edit parameters, and set DataFolder to the data\clean folder wherever you cloned this repo, ending with a backslash. It ships set to `C:\PortfolioData\ai-models-trends-analytics\data\clean\`.

## How it is built

| Step | Tool | Files |
|---|---|---|
| Clean and normalise | Python (pandas) | `python/01_clean.py` |
| Query | SQL (SQLite, PostgreSQL-compatible) | `sql/01_schema.sql`, `sql/02_views.sql`, `sql/03_analysis_queries.sql` |
| Trend analysis | Python (numpy, matplotlib) | `python/03_trends.py` |
| Visualise | Excel | `excel/ai_models_dashboard.xlsx` |
| Visualise | Power BI | `powerbi/AIModelsTrends.pbip` |

SQL uses a three-table schema with foreign keys, `ROW_NUMBER` to find the largest training run each year, joins through the bridge tables so multi-domain models count in every domain, and a completeness check on the measured fields.

The doubling time comes from a least-squares fit of log2(compute) on publication date, with a 95% interval from the slope's standard error.

The Excel dashboard filters by domain, organisation type and release type. The Power BI project has 10 DAX measures (including median log compute and open-weights share) over two pages.

To open the Power BI project: open the `.pbip` file in Power BI Desktop, set the `DataFolder` parameter to your local `data\clean\` folder ending with a backslash, then Refresh.

## Run it yourself

```bash
pip install -r requirements.txt
python run_all.py
```

## Source and licence

Epoch AI, "Data on AI models", retrieved December 2026 from [epoch.ai/data/ai-models](https://epoch.ai/data/ai-models). The data is published under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/); the raw file and Epoch's citation note are in `data/raw/`. Code in this repo is MIT licensed.

## How AI was used

I used Claude to draft parts of the Python and SQL. I checked the trend fit, the counts and the dashboard figures against the SQL results.

## Author

Simon Mbaya James, MEAL and data analyst. [LinkedIn](https://www.linkedin.com/in/ismbaya) | [Portfolio](https://linktr.ee/ismbaya)
