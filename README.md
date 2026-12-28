# Payment fraud and customer risk

**Dinesan Salimkumar** · [GitHub](https://github.com/Idineshs) · [LinkedIn](https://www.linkedin.com/in/idineshs/)

A customer makes three small payments and a fourth for £1,200 in three minutes. Why does the last payment reach the top of the review queue? This project traces the answer from synthetic events through three SQL models to a Streamlit dashboard.

![Synthetic GBP payments and risk tiers](screenshots/FRD_02_Dashboard_Overview.png)

## Local validation

In the first synthetic batch, the three currency views accounted for all 200 payments. Counts can be combined across currencies. Amounts stay in the original currency.

| Currency | Transactions | High | Medium | Low | High-risk amount |
|---|---:|---:|---:|---:|---:|
| GBP | 67 | 1 | 2 | 64 | £1,200 |
| EUR | 70 | 0 | 6 | 64 | €0 |
| USD | 63 | 0 | 4 | 59 | $0 |
| **Total** | **200** | **1** | **12** | **187** | — |

The [£1,200 alert](screenshots/FRD_03_High_Risk_Detection.png) scored 100. Both medium-risk GBP payments scored 35 for a mismatch between billing and IP countries. The risk-tier filter changes the charts and table while the cards retain the full currency totals.

[View validation evidence](screenshots/README.md) for the dashboard filters, regenerated batch and five automated checks. These results cover the local DuckDB demo. The Google Cloud workflow requires separate verification.

## Follow the money

```mermaid
flowchart LR
 A[Python generator] --> B[GCS NDJSON]
 B --> C[BigQuery raw]
 C --> D[dbt staging]
 D --> E[Customer windows]
 E --> F[Risk mart]
 F --> G[Streamlit]
 A --> H[DuckDB local SQL demo]
 H --> G
```

[Terraform](terraform/) defines one bucket and four datasets. The cloud pipeline processes batches. The dashboard reads the latest built mart and caches queries for 60 seconds. Refreshing the dashboard does not load new events.

## Run locally

Use Python 3.11 or 3.12 from the repository root. The default demo runs without credentials.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m unittest -v
python -m streamlit run dashboard/app.py
```

Select **GBP** and filter the table to **HIGH**. Each 200-event batch includes one dedicated four-payment sequence plus random events. The sequence has a £30 prior mean. The final payment is 40 times that mean. Other results vary.

| Signal | Rule | Points for the fourth event |
|---|---|---:|
| Billing and IP countries differ | Mismatch | 35 |
| Customer payments in ten minutes, including current event | 3 earns 15, 4 or more earns 30 | 30 |
| Amount in transaction currency | 500 earns 12, 1,000 earns 25 | 25 |
| Multiple of prior same-currency mean | 2× earns 10, 4× earns 20 | 20 |

The [mart](dbt_fraud_platform/models/marts/fct_fraud_risk_payments.sql) caps 110 at 100. Low scores are below 30, medium scores run from 30 to 59 and high scores start at 60. Simulation labels are excluded from scoring. Thresholds are illustrative and have no measured fraud detection accuracy. Volumes are separated by currency. Absolute thresholds have no FX adjustment.

## Validate the pipeline

[Local tests](test_demo.py) replay duplicate events, check the inclusive ten-minute boundary, isolate currency history and exercise the dashboard. [demo.py](demo.py) adapts the three dbt SELECT statements for DuckDB. Cloud execution uses BigQuery semantics and needs separate validation. The [dbt tests](dbt_fraud_platform/tests/) check score consistency and reconcile event IDs from staging to mart.

## Optional Google Cloud run

Use a dedicated development project with billing, Storage and BigQuery APIs, suitable permissions, Terraform 1.5+ and Google Cloud CLI. Storage and queries can incur charges. The bucket expires objects after 30 days. Use synthetic data only.

1. Copy `.env.example` to `.env` and enter your project ID and a globally unique bucket name. Keep the raw dataset and table defaults. Use a clean virtual environment for the cloud dependencies.
2. Review the plan before applying. The project creates fixed dataset names. Avoid sharing them with other workloads.

```bash
python -m pip install -r requirements-cloud.txt
gcloud auth application-default login
set -a
source .env
set +a
export TF_VAR_project_id="$GCP_PROJECT_ID" TF_VAR_region="$GCP_REGION" TF_VAR_raw_bucket_name="$GCS_RAW_BUCKET"
terraform -chdir=terraform init
terraform -chdir=terraform plan
terraform -chdir=terraform apply
python -m warehouse.load_raw_payments
(cd dbt_fraud_platform && dbt debug --profiles-dir . && dbt build --profiles-dir .)
python -m streamlit run dashboard/app.py
```

Choose **BigQuery** after the build succeeds. Each loader run appends a new batch. Replaying identical IDs is deduplicated at staging. The dashboard retrieves the whole mart, so keep demo volumes small.

## Authorship

© 2026 Dinesan Salimkumar. Please credit the original author and do not republish this project as your own. ChatGPT assisted with this revision and testing. Third-party components retain their respective terms.
