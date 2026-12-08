variable "project_id" {
  description = "GCP project ID for the fraud data platform"
  type        = string
  default     = "fraud-risk-platform-dev"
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
