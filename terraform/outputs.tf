output "cloud_run_service_url" {
  description = "Public HTTPS URL of the deployed Google Cloud Run service"
  value       = google_cloud_run_v2_service.api_service.uri
}

output "cloud_run_service_name" {
  description = "Name of the deployed Cloud Run service"
  value       = google_cloud_run_v2_service.api_service.name
}

output "artifact_registry_repository_url" {
  description = "Full Docker registry path in Google Artifact Registry"
  value       = "${var.region}-docker.pkg.dev/${var.project_id}/${google_artifact_registry_repository.docker_repo.repository_id}"
}

output "runtime_service_account_email" {
  description = "Email of the dedicated least-privilege Service Account running Cloud Run"
  value       = google_service_account.cloud_run_sa.email
}
