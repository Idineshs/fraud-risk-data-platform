# © 2026 Dinesan Salimkumar. All rights reserved for original contributions.
"""Run the three dbt SELECTs in memory against synthetic events."""
from pathlib import Path
import re
import duckdb
import pandas as pd
from ingestion.generator import batch


def score(rows):
    models = Path(__file__).parent / "dbt_fraud_platform/models"
    with duckdb.connect() as db:
        db.register("payments_raw", pd.DataFrame(rows))
        db.execute("create macro unix_micros(t) as epoch_us(t)")
        db.execute("create macro safe_divide(a,b) as a/nullif(b,0)")
        for layer in ("staging", "intermediate", "marts"):
            path, = (models / layer).glob("*.sql")
            sql = re.sub(r"{{ source.*?}}", "payments_raw", path.read_text())
            sql = re.sub(r"{{ ref\('([a-z_]+)'\) }}", r"\1", sql)
            sql = sql.replace("as float64", "as double").replace("as numeric", "as decimal(38,9)")
            sql = sql.replace("as timestamp)", "as timestamptz)")
            db.execute(f"create view {path.stem} as {sql}")
        return db.sql("select * from fct_fraud_risk_payments order by event_timestamp desc").df()


if __name__ == "__main__":
    print(score(batch()).groupby(["currency", "risk_tier"]).size())
