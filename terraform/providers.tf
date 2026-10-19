terraform {
  required_version = ">= 1.5.0"

  required_providers {
    google = {
      source  = "hashicorp/google"
      version = "~> 5.40"
    }
  }

  # Optional: Uncomment to store Terraform state remotely in a Google Cloud Storage (GCS) bucket
  # backend "gcs" {
  #   bucket = "your-terraform-state-bucket-name"
  #   prefix = "cloud-devops-pipeline/state"
  # }
}

provider "google" {
  project = var.project_id
  region  = var.region
}
