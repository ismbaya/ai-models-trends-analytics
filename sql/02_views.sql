-- 02_views.sql

DROP VIEW IF EXISTS v_models_per_year;
CREATE VIEW v_models_per_year AS
SELECT year,
       COUNT(*) AS models,
       SUM(CASE WHEN access_group = 'Open weights' THEN 1 ELSE 0 END) AS open_weights,
       SUM(CASE WHEN is_frontier = 'Yes' THEN 1 ELSE 0 END)          AS frontier_models,
       ROUND(AVG(log10_training_compute), 2)                           AS avg_log10_compute
FROM models
GROUP BY year;

-- Largest training run published in each year (window function)
DROP VIEW IF EXISTS v_largest_run_per_year;
CREATE VIEW v_largest_run_per_year AS
SELECT year, model, organisation, training_compute_flop, log10_training_compute
FROM (SELECT year, model, organisation, training_compute_flop, log10_training_compute,
             ROW_NUMBER() OVER (PARTITION BY year ORDER BY training_compute_flop DESC) AS rn
      FROM models
      WHERE training_compute_flop IS NOT NULL)
WHERE rn = 1;
