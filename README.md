# Real-Time Payment Fraud & Customer Risk Data Platform

**Copyright (c) 2026 Dinesan Salimkumar. All rights reserved.**

An end-to-end cloud data engineering platform built on **Google Cloud Platform (GCP)** using **Python**, **Google Cloud Storage (GCS)**, **BigQuery**, **dbt Core**, and **Streamlit**. The pipeline ingests synthetic payment events, lands raw NDJSON blobs in GCS, transforms records across `raw_fraud`, `stg_fraud`, `int_fraud`, and `mart_fraud` in `europe-west2`, computes leakage-free customer risk features with SQL window functions, and serves live fraud monitoring metrics.

---

## Architecture & Data Flow Diagram

subgraph Warehouse["2. BigQuery Warehouse (europe-west2)"]
        RAW[("raw_fraud.payments_raw<br/>(Append-Only Raw Table)")]
        STG["stg_fraud.stg_payments<br/>(View: Cast, Deduplicate, Geo Flag)"]
        INT["int_fraud.int_customer_payment_features<br/>(View: 10m Velocity, Prior Baseline, Spike Ratio)"]
        MART[("mart_fraud.fct_fraud_risk_payments<br/>(Table: 0-100 Risk Score & Tier)")]
    end

    subgraph Quality["3. Data Contracts"]
        TESTS["dbt Data Quality Tests<br/>(unique, not_null, accepted_values)"]
    end

    subgraph Serving["4. Monitoring UI"]
        UI["Streamlit Dashboard<br/>(dashboard/app.py)"]
    end

    GEN --> LOAD --> GCS --> RAW --> STG --> INT --> MART --> UI
    STG -.-> TESTS

*(See `docs/transformations_and_contracts.md` for full transformation logic, SQL window frames, risk scoring rules, and mart schema.)*

---

## Quickstart

1. Create and activate `.venv`, install `requirements.txt`, copy `.env.example` to `.env`, and run `gcloud auth application-default login`.
2. Run `PYTHONPATH=. python warehouse/load_raw_payments.py`.
3. Run `dbt run --project-dir dbt_fraud_platform --profiles-dir dbt_fraud_platform` and `dbt test --project-dir dbt_fraud_platform --profiles-dir dbt_fraud_platform`.
4. Run `streamlit run dashboard/app.py`.

---

## Copyright

**Dinesan Salimkumar**  
Copyright (c) 2026 Dinesan Salimkumar. All rights reserved.
---

## Live Dashboard Preview & Project Report

* **Project Report (PDF):** [Real-Time Payment Fraud & Customer Risk Monitor](dashboard/assets/Real-Time%20Payment%20Fraud%20%26%20Customer%20Risk%20Monitor.pdf)

### Fraud Risk Overview & KPIs
![Fraud Risk Dashboard 1](dashboard/assets/fraud-dashboard1.png)

### Risk Tiers & Transaction Monitoring
![Fraud Risk Dashboard 2](dashboard/assets/fraud-dashboard2.png)
