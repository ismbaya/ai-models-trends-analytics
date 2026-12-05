-- 03_analysis_queries.sql  (named queries -> outputs/sql_results/)

-- name: models_per_year
SELECT * FROM v_models_per_year WHERE year >= 2010 ORDER BY year;

-- name: largest_run_per_year
SELECT * FROM v_largest_run_per_year WHERE year >= 2010 ORDER BY year;

-- name: open_weights_share_by_year
-- Share of models with a known access status that released open weights.
SELECT year,
       SUM(CASE WHEN access_group <> 'Not recorded' THEN 1 ELSE 0 END) AS models_with_status,
       ROUND(100.0 * SUM(CASE WHEN access_group = 'Open weights' THEN 1 ELSE 0 END)
             / NULLIF(SUM(CASE WHEN access_group <> 'Not recorded' THEN 1 ELSE 0 END), 0), 1) AS pct_open_weights
FROM models
WHERE year >= 2018
GROUP BY year
ORDER BY year;

-- name: domain_counts_bridge
-- Uses the bridge table, so a model tagged Language and Vision counts in both.
SELECT d.domain, COUNT(*) AS models,
       SUM(CASE WHEN m.year >= 2023 THEN 1 ELSE 0 END) AS models_since_2023
FROM model_domains d
JOIN models m ON m.model_id = d.model_id
GROUP BY d.domain
ORDER BY models DESC
LIMIT 15;

-- name: country_share_since_2023
SELECT c.country, COUNT(DISTINCT c.model_id) AS models,
       ROUND(100.0 * COUNT(DISTINCT c.model_id) / (SELECT COUNT(*) FROM models WHERE year >= 2023), 1) AS pct_of_models
FROM model_countries c
JOIN models m ON m.model_id = c.model_id
WHERE m.year >= 2023
GROUP BY c.country
ORDER BY models DESC
LIMIT 12;

-- name: org_type_by_period
SELECT CASE WHEN year < 2015 THEN '2014 or earlier' WHEN year < 2020 THEN '2015-2019'
            WHEN year < 2023 THEN '2020-2022' ELSE '2023 onwards' END AS period,
       org_type, COUNT(*) AS models
FROM models
GROUP BY 1, org_type
ORDER BY 1, models DESC;

-- name: top_organisations_frontier
SELECT organisation, COUNT(*) AS frontier_models,
       MIN(publication_date) AS first_frontier, MAX(publication_date) AS latest_frontier
FROM models
WHERE is_frontier = 'Yes'
GROUP BY organisation
ORDER BY frontier_models DESC
LIMIT 15;

-- name: compute_cost_by_year
SELECT year, COUNT(training_cost_2023_usd) AS models_with_cost,
       ROUND(MAX(training_cost_2023_usd), 0) AS max_cost_usd,
       ROUND(AVG(training_cost_2023_usd), 0) AS avg_cost_usd
FROM models
WHERE training_cost_2023_usd IS NOT NULL AND year >= 2016
GROUP BY year
ORDER BY year;

-- name: data_completeness
SELECT 'Training compute' AS field, ROUND(100.0 * COUNT(training_compute_flop) / COUNT(*), 1) AS pct_complete FROM models
UNION ALL SELECT 'Parameters', ROUND(100.0 * COUNT(parameters) / COUNT(*), 1) FROM models
UNION ALL SELECT 'Training cost', ROUND(100.0 * COUNT(training_cost_2023_usd) / COUNT(*), 1) FROM models
UNION ALL SELECT 'Access status', ROUND(100.0 * SUM(CASE WHEN access_group <> 'Not recorded' THEN 1 ELSE 0 END) / COUNT(*), 1) FROM models;
