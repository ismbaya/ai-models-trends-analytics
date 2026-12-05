"""02_run_sql.py - load the model table and bridge tables into SQLite and export query results."""
from pathlib import Path
import sql_runner

ROOT = Path(__file__).resolve().parents[1]
sql_runner.run(ROOT, "ai_models.db", {"models": "models_clean.csv", "model_domains": "model_domains.csv",
                                      "model_countries": "model_countries.csv"})
