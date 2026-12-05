-- 01_schema.sql
-- AI models catalogue (Epoch AI data, CC BY 4.0), normalised into a model table plus two
-- bridge tables for the multi-value fields. SQLite and PostgreSQL
-- (use DOUBLE PRECISION for compute and parameters in PostgreSQL).

DROP TABLE IF EXISTS model_domains;
DROP TABLE IF EXISTS model_countries;
DROP TABLE IF EXISTS models;

CREATE TABLE models (
    model_id               VARCHAR(6) PRIMARY KEY,
    model                  TEXT NOT NULL,
    organisation           TEXT,
    publication_date       TEXT NOT NULL,
    year                   INTEGER NOT NULL,
    primary_domain         VARCHAR(30),
    country                VARCHAR(40),
    org_type               VARCHAR(40),
    access_group           VARCHAR(20),
    accessibility          VARCHAR(40),
    is_frontier            VARCHAR(3),
    is_notable             VARCHAR(3),
    confidence             VARCHAR(15),
    parameters             REAL,
    log10_parameters       REAL,
    training_compute_flop  REAL,
    log10_training_compute REAL,
    training_cost_2023_usd REAL,
    training_time_hours    REAL,
    hardware_quantity      REAL,
    training_hardware      TEXT,
    citations              REAL,
    link                   TEXT
);

CREATE TABLE model_domains (
    model_id VARCHAR(6) NOT NULL REFERENCES models (model_id),
    domain   VARCHAR(30) NOT NULL,
    PRIMARY KEY (model_id, domain)
);

CREATE TABLE model_countries (
    model_id VARCHAR(6) NOT NULL REFERENCES models (model_id),
    country  VARCHAR(40) NOT NULL,
    PRIMARY KEY (model_id, country)
);
