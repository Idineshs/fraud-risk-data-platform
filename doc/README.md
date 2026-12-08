# Real-Time Payment Fraud & Customer Risk Data Platform

**Copyright © 2026 Dinesan Salimkumar. All rights reserved.**

An end-to-end cloud data engineering platform built on **Google Cloud Platform (GCP)** using **Python**, **Google Cloud Storage (GCS)**, **BigQuery**, **dbt Core**, and **Streamlit**. The pipeline ingests synthetic payment events, lands immutable raw NDJSON files in GCS, validates and transforms records through a multi-layer dbt warehouse (`raw` -> `staging` -> `intermediate` -> `mart`), engineers leakage-free behavioral risk features using SQL window functions, and serves live fraud alerts to an interactive risk monitoring dashboard.

---

## Key Engineering Highlights

* **Immutable Bronze Landing & Replayability:** Raw events land as date-partitioned NDJSON blobs in GCS (`raw/payments/dt=YYYY-MM-DD/`) before loading into BigQuery, enabling full historical backfills and audit trails.
* **Exact Dataset Routing in dbt:** Implements a custom `generate_schema_name` macro so dbt materializes models cleanly into `stg_fraud`, `int_fraud`, and `mart_fraud` in `europe-west2` without default target-prefix collisions.
* **Leakage-Free Window Feature Engineering:** Separates time-bounded `RANGE` windows (10-minute transaction burst velocity) from strictly preceding `ROWS` windows (`UNBOUNDED PRECEDING AND 1 PRECEDING`) so current transactions never contaminate their own historical spend baselines.
* **Automated Data Quality Gates:** Enforces schema integrity via `dbt test` (`unique`, `not_null`, and `accepted_values` checks) between raw ingestion and downstream risk scoring.
* **Auditable Risk Scoring Engine:** Replaces black-box thresholds with transparent, weighted risk signals (`0-100` score and `HIGH` / `MEDIUM` / `LOW` tiers) for compliance and fraud analyst review.

---

## Architecture & Data Flow Diagram

```mermaid
flowchart LR
    subgraph Ingestion["1. Ingestion & Raw Landing"]
        GEN["Python Synthetic Generator<br/>(ingestion/generator.py)"]
        LOAD["GCS & BigQuery Loader<br/>(warehouse/load_raw_payments.py)"]
        GCS[("GCS Raw Bucket<br/>gs://fraud-raw-payments-517017-20261207<br/>raw/payments/dt=YYYY-MM-DD/*.ndjson")]
    end

    subgraph Warehouse["2. BigQuery Multi-Layer Warehouse (europe-west2)"]
        RAW[("raw_fraud.payments_raw<br/>(Append-Only Raw Table)")]
        STG["stg_fraud.stg_payments<br/>(View: Type Casting, Deduplication,<br/>Geo-Mismatch Flag)"]
        INT["int_fraud.int_customer_payment_features<br/>(View: 10m Velocity, Prior Baseline,<br/>Spend Spike Ratio)"]
        MART[("mart_fraud.fct_fraud_risk_payments<br/>(Table: 0-100 Risk Score & Tier)")]
    end

    subgraph Quality["3. Governance & Testing"]
        TESTS["dbt Data Quality Tests<br/>(unique, not_null, accepted_values)"]
    end

    subgraph Serving["4. Analytics & Monitoring"]
        UI["Streamlit Risk Monitor<br/>(dashboard/app.py)"]
    end

    GEN --> LOAD
    LOAD --> GCS
    GCS --> RAW
    RAW --> STG
    STG --> INT
    INT --> MART
    STG -.-> TESTS
    MART --> UI