# Major Data Transformations & Data Contracts

**Copyright © 2026 Dinesan Salimkumar. All rights reserved.**

This document explains everything happening inside the **Real-Time Payment Fraud & Customer Risk Data Platform** (`fraud-risk-platform-dev-517017`, `europe-west2`)—from raw event simulation and GCS landing to BigQuery transformations, window feature engineering, weighted risk scoring, and automated data contracts.

---

## 1. End-to-End Pipeline & Data Flow

```mermaid
flowchart TD
    A["ingestion/generator.py<br/>Synthetic Payment Event Generator"] -->|"200 events/batch<br/>normal, high_value, burst_velocity, geo_mismatch"| B["warehouse/load_raw_payments.py<br/>NDJSON Serializer & GCS/BQ Loader"]
    B -->|"Immutable Partitioned Blob<br/>raw/payments/dt=YYYY-MM-DD/payments_<ts>.ndjson"| C[("GCS Raw Bucket<br/>gs://fraud-raw-payments-517017-20261207")]
    C -->|"WRITE_APPEND<br/>NEWLINE_DELIMITED_JSON"| D[("raw_fraud.payments_raw<br/>(Bronze Raw Table)")]
    D -->|"Null Guard, Type Cast, Trim,<br/>Deduplicate ROW_NUMBER(), Geo Flag"| E["stg_fraud.stg_payments<br/>(Silver Staging View)"]
    E -->|"dbt test Gate"| F{"Schema Data Contracts<br/>unique / not_null / accepted_values"}
    F -->|"PASS"| G["int_fraud.int_customer_payment_features<br/>(Silver Feature View: RANGE & ROWS Windows)"]
    G -->|"Weighted Rule Engine<br/>LEAST(100, raw_risk_score)"| H[("mart_fraud.fct_fraud_risk_payments<br/>(Gold Serving Table: Score & Risk Tier)")]
    H -->|"Cached Query (ttl=60s)"| I["dashboard/app.py<br/>Streamlit Risk Monitoring UI"]