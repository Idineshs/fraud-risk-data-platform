resource "google_storage_bucket" "raw_payments" {
  name                        = var.raw_bucket_name
  location                    = var.region
  uniform_bucket_level_access = true
  force_destroy               = true

  lifecycle_rule {
    condition {
      age = 30
    }
    action {
      type = "Delete"
    }
  }
}

resource "google_bigquery_dataset" "datasets" {
  for_each = toset([
    "raw_fraud",
    "stg_fraud",
    "int_fraud",
    "mart_fraud"
  ])

  dataset_id                 = each.key
  location                   = var.region
  delete_contents_on_destroy = true

  labels = {
    project = "fraud-risk-platform"
    layer   = each.key
  }
}

output "raw_bucket_url" {
  value = "gs://${google_storage_bucket.raw_payments.name}"
}

output "bigquery_datasets" {
  value = [for ds in google_bigquery_dataset.datasets : ds.dataset_id]
}
