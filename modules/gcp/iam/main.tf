# ============================================================
# GCP IAM Module
# ============================================================

resource "google_service_account" "platform" {
  account_id   = "${var.project_name}-platform"
  display_name = "Platform Service Account"
  project      = var.gcp_project_id
}

resource "google_service_account" "cicd" {
  account_id   = "${var.project_name}-cicd"
  display_name = "CI/CD Pipeline Service Account"
  project      = var.gcp_project_id
}

resource "google_project_iam_member" "cicd_roles" {
  for_each = toset([
    "roles/container.developer",
    "roles/storage.objectAdmin",
    "roles/artifactregistry.writer",
  ])

  project = var.gcp_project_id
  role    = each.value
  member  = "serviceAccount:${google_service_account.cicd.email}"
}

resource "google_service_account" "monitoring" {
  account_id   = "${var.project_name}-monitoring"
  display_name = "Monitoring Service Account"
  project      = var.gcp_project_id
}

resource "google_project_iam_member" "monitoring_roles" {
  for_each = toset([
    "roles/monitoring.viewer",
    "roles/logging.viewer",
  ])

  project = var.gcp_project_id
  role    = each.value
  member  = "serviceAccount:${google_service_account.monitoring.email}"
}
