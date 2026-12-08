"""
Copyright (c) 2026 Dinesan Salimkumar. All rights reserved.
"""

import json
import os
from datetime import datetime, timezone
from dotenv import load_dotenv
from google.cloud import bigquery, storage
from ingestion.generator import generate_transaction


def upload_ndjson_to_gcs(bucket_name: str, blob_path: str, records: list[dict], project_id: str) -> str:
    client = storage.Client(project=project_id)
    bucket = client.bucket(bucket_name)
    blob = bucket.blob(blob_path)
    ndjson_payload = "\n".join(json.dumps(row) for row in records) + "\n"
    blob.upload_from_string(ndjson_payload, content_type="application/x-ndjson")
    return f"gs://{bucket_name}/{blob_path}"


def load_gcs_ndjson_to_bq(gcs_uri: str, table_fqn: str, location: str, project_id: str) -> int:
    client = bigquery.Client(project=project_id, location=location)
    job_config = bigquery.LoadJobConfig(
        source_format=bigquery.SourceFormat.NEWLINE_DELIMITED_JSON,
        autodetect=True,
        write_disposition=bigquery.WriteDisposition.WRITE_APPEND,
    )
    load_job = client.load_table_from_uri(gcs_uri, table_fqn, job_config=job_config)
    load_job.result()
    table = client.get_table(table_fqn)
    return table.num_rows


def main(num_records: int = 200) -> None:
    load_dotenv()
    project_id = os.environ["GCP_PROJECT_ID"]
    location = os.environ.get("GCP_REGION", "europe-west2")
    bucket_name = os.environ["GCS_RAW_BUCKET"]
    raw_dataset = os.environ.get("BQ_RAW_DATASET", "raw_fraud")
    raw_table = os.environ.get("BQ_RAW_TABLE", "payments_raw")

    now = datetime.now(timezone.utc)
    date_partition = now.strftime("%Y-%m-%d")
    stamp = now.strftime("%Y%m%dT%H%M%SZ")
    blob_path = f"raw/payments/dt={date_partition}/payments_{stamp}.ndjson"
    table_fqn = f"{project_id}.{raw_dataset}.{raw_table}"

    records = [generate_transaction() for _ in range(num_records)]
    gcs_uri = upload_ndjson_to_gcs(bucket_name, blob_path, records, project_id)
    total_rows = load_gcs_ndjson_to_bq(gcs_uri, table_fqn, location, project_id)

    print(f"Uploaded {len(records)} records to {gcs_uri}")
    print(f"Loaded into {table_fqn} (total rows in table: {total_rows})")


if __name__ == "__main__":
    main(200)
