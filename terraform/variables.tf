variable "project_id" {
  description = "Google Cloud Platform (GCP) Project ID"
  type        = string
}

variable "region" {
  description = "Default GCP region for Artifact Registry and Cloud Run resources"
  type        = string
  default     = "europe-west1"
}

variable "service_name" {
  description = "Name of the Google Cloud Run service"
  type        = string
  default     = "cloud-devops-pipeline"
}

variable "artifact_repo_name" {
  description = "Name of the Google Artifact Registry Docker repository"
  type        = string
  default     = "cloud-devops-repo"
}

variable "image_tag" {
  description = "Docker image tag to deploy to Cloud Run"
  type        = string
  default     = "latest"
}

variable "environment" {
  description = "Deployment environment label (production, staging, development)"
  type        = string
  default     = "production"
}

variable "min_instances" {
  description = "Minimum number of Cloud Run container instances (0 enables scale-to-zero)"
  type        = number
  default     = 0
}

variable "max_instances" {
  description = "Maximum number of Cloud Run container instances for autoscaling"
  type        = number
  default     = 5
}

variable "cpu_limit" {
  description = "CPU allocation per Cloud Run instance"
  type        = string
  default     = "1000m"
}

variable "memory_limit" {
  description = "Memory allocation per Cloud Run instance"
  type        = string
  default     = "512Mi"
}

variable "allow_public_access" {
  description = "Whether to allow unauthenticated public HTTP invocations (allUsers)"
  type        = bool
  default     = true
}
