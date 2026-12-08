# Major Data Transformations & Data Contracts

**Copyright (c) 2026 Dinesan Salimkumar. All rights reserved.**

## 1. Environment & Schema Routing
* **GCP Project:** `fraud-risk-platform-dev-517017`
* **Region:** `europe-west2`
* **GCS Bucket:** `gs://fraud-raw-payments-517017-20261207`
* **Schema Macro (`dbt_fraud_platform/macros/generate_schema_name.sql`):** Routes `+schema: stg_fraud`, `int_fraud`, and `mart_fraud` directly to those datasets without target-prefix concatenation.

## 2. Layer-by-Layer Transformations
1. **Raw Landing (`raw_fraud.payments_raw`):** `ingestion/generator.py` and `warehouse/load_raw_payments.py` generate `200` synthetic payment events per batch (`normal`, `high_value`, `burst_velocity`, `geo_mismatch`), write NDJSON to `raw/payments/dt=YYYY-MM-DD/`, and load into BigQuery (`WRITE_APPEND`).
2. **Staging (`stg_fraud.stg_payments` — View):** Filters null `event_id` or `transaction_id`, casts `amount` (`NUMERIC`) and `event_timestamp` (`TIMESTAMP`), normalizes string casing/whitespace, computes `is_geo_mismatch` (`billing_country != ip_country`), and deduplicates on `event_id` via `ROW_NUMBER() OVER (PARTITION BY event_id ORDER BY event_timestamp DESC)`.
3. **Intermediate Features (`int_fraud.int_customer_payment_features` — View):** Partitions by `customer_id` to compute:
   * `txn_count_10m`: `COUNT(*)` over `RANGE BETWEEN 600 PRECEDING AND CURRENT ROW` on `UNIX_SECONDS(event_timestamp)`.
   * `prior_avg_amount` and `prior_txn_count`: `AVG` and `COUNT(*)` over `ROWS BETWEEN UNBOUNDED PRECEDING AND 1 PRECEDING` (no current-row leakage).
   * `amount_to_prior_avg_ratio`: `ROUND(SAFE_DIVIDE(amount, NULLIF(prior_avg_amount, 0)), 2)`.
4. **Risk Scoring Mart (`mart_fraud.fct_fraud_risk_payments` — Table):** Adds points for `is_geo_mismatch` (`+35`), `txn_count_10m` (`+30` for 4 or more, `+15` for 3), `amount` (`+25` for 1000 or more, `+12` for 500 or more), and `amount_to_prior_avg_ratio` (`+20` for 4.0 or more, `+10` for 2.0 or more), caps at `100` with `LEAST(100, raw_risk_score)`, and assigns `HIGH` (60 or higher), `MEDIUM` (30 to 59), or `LOW` (below 30).

## 3. Data Contracts (`models/staging/schema.yml`)
* `event_id`: `unique`, `not_null`
* `transaction_id`, `customer_id`, `amount`, `is_geo_mismatch`: `not_null`
* `currency`: `accepted_values` (`["GBP", "EUR", "USD"]`)
