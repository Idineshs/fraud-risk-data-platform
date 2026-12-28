# © 2026 Dinesan Salimkumar. All rights reserved for original contributions.
variable "project_id" {
  description = "GCP project ID for the fraud data platform"
  type        = string
}

variable "region" {
  description = "GCP region for GCS bucket and BigQuery datasets"
  type        = string
  default     = "europe-west2"
}

variable "raw_bucket_name" {
  description = "Globally unique GCS bucket name for raw payment events"
  type        = string
}
