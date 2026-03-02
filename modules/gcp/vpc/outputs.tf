output "network_id" {
  value = google_compute_network.main.id
}

output "network_name" {
  value = google_compute_network.main.name
}

output "subnet_ids" {
  value = google_compute_subnetwork.private[*].id
}

output "subnet_names" {
  value = google_compute_subnetwork.private[*].name
}
