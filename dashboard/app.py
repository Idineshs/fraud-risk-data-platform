"""
© 2026 Dinesan Salimkumar. All rights reserved.
GitHub: https://github.com/Idineshs
LinkedIn: https://www.linkedin.com/in/idineshs/
"""

import os
from dotenv import load_dotenv


import pandas as pd
import streamlit as st

load_dotenv()

st.set_page_config(
    page_title="Payment Fraud & Customer Risk Monitor",
    page_icon="🛡️",
    layout="wide",
)

project_id = os.environ.get("GCP_PROJECT_ID", "")
location = os.environ.get("GCP_REGION", "europe-west2")
mart_table = f"{project_id}.mart_fraud.fct_fraud_risk_payments"


@st.cache_data(ttl=60)
def load_fraud_payments(query_project: str, query_location: str, table_fqn: str) -> pd.DataFrame:
    from google.cloud import bigquery
    client = bigquery.Client(project=query_project, location=query_location)
    sql = f"""
    SELECT
        event_id,
        transaction_id,
        customer_id,
        merchant_id,
        CAST(amount AS FLOAT64) AS amount,
        currency,
        payment_method,
        billing_country,
        ip_country,
        device_id,
        event_timestamp,
        sim_scenario,
        is_geo_mismatch,
        txn_count_10m,
        prior_txn_count,
        CAST(prior_avg_amount AS FLOAT64) AS prior_avg_amount,
        CAST(amount_to_prior_avg_ratio AS FLOAT64) AS amount_to_prior_avg_ratio,
        fraud_risk_score,
        risk_tier
    FROM `{table_fqn}`
    ORDER BY event_timestamp DESC
    """
    return client.query(sql).to_dataframe()


st.title("Payment Fraud & Customer Risk Monitor")
st.caption(
    "© 2026 **Dinesan Salimkumar** · All rights reserved · "
    "[GitHub](https://github.com/Idineshs) · "
    "[LinkedIn](https://www.linkedin.com/in/idineshs/)"
)

if st.sidebar.radio("Data source", ["Synthetic demo", "BigQuery"]) == "Synthetic demo":
    from demo import batch, score
    if st.button("Generate new batch") or "sample" not in st.session_state:
        st.session_state.sample = score(batch())
    df = st.session_state.sample
    st.caption("Synthetic batch · Includes a four-payment burst. Scores flag events for review.")
else:
    if not project_id:
        st.warning("Configure GCP_PROJECT_ID in .env first.")
        st.stop()
    if st.button("Refresh data"):
        load_fraud_payments.clear()
    try:
        df = load_fraud_payments(project_id, location, mart_table)
    except Exception:
        st.error("Check the cloud dependencies, credentials, region and dbt mart.")
        st.stop()

if df.empty:
    st.warning("No rows found in `mart_fraud.fct_fraud_risk_payments`. Run the raw loader and dbt models first.")
    st.stop()

currency = st.selectbox("Currency for all panels", sorted(df.currency.unique()))
df = df[df.currency == currency]
col1, col2, col3, col4 = st.columns(4)
high_risk_count = int((df["risk_tier"] == "HIGH").sum())
med_risk_count = int((df["risk_tier"] == "MEDIUM").sum())
high_risk_volume = float(df.loc[df["risk_tier"] == "HIGH", "amount"].sum())

col1.metric("Total Transactions", f"{len(df):,}")
col2.metric("High Risk Alerts", f"{high_risk_count:,}")
col3.metric("Medium Risk Watchlist", f"{med_risk_count:,}")
col4.metric(f"High risk volume ({currency})", f"{high_risk_volume:,.2f}")

st.divider()

tier_filter = st.multiselect(
    "Filter charts and table by risk tier",
    options=["HIGH", "MEDIUM", "LOW"],
    default=["HIGH", "MEDIUM", "LOW"],
)

filtered_df = df[df["risk_tier"].isin(tier_filter)] if tier_filter else df.iloc[0:0]

left_col, right_col = st.columns(2)

with left_col:
    st.subheader("Transactions by Risk Tier")
    tier_counts = filtered_df["risk_tier"].value_counts().reindex(["HIGH", "MEDIUM", "LOW"], fill_value=0)
    st.bar_chart(tier_counts)

with right_col:
    st.subheader("Simulated Scenario Breakdown")
    scenario_counts = filtered_df["sim_scenario"].fillna("unknown").value_counts()
    st.bar_chart(scenario_counts)

st.subheader("Flagged & Recent Transactions")
display_cols = [
    "event_timestamp",
    "transaction_id",
    "customer_id",
    "amount",
    "currency",
    "billing_country",
    "ip_country",
    "is_geo_mismatch",
    "txn_count_10m",
    "amount_to_prior_avg_ratio",
    "fraud_risk_score",
    "risk_tier",
    "sim_scenario",
]
st.dataframe(filtered_df[display_cols], width='stretch', hide_index=True)

st.divider()
