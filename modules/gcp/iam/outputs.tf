output "platform_sa_email" { value = google_service_account.platform.email }
output "cicd_sa_email" { value = google_service_account.cicd.email }
output "monitoring_sa_email" { value = google_service_account.monitoring.email }
