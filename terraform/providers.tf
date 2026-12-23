terraform {
  required_version = ">= 1.5.0"

  required_providers {
    google = {
      source  = "hashicorp/google"
      version = "~> 5.40"
    }
  }

  # Optional: uncomment for shared state and pass the bucket to terraform init.
  # backend "gcs" {
  #   prefix = "cloud-devops-pipeline/state"
  # }
}

provider "google" {
  project = var.project_id
  region  = var.region
}
