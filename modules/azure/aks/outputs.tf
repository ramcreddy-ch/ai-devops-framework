output "cluster_id" { value = azurerm_kubernetes_cluster.main.id }
output "cluster_name" { value = azurerm_kubernetes_cluster.main.name }
output "kube_config" { value = azurerm_kubernetes_cluster.main.kube_config_raw; sensitive = true }
output "client_certificate" { value = azurerm_kubernetes_cluster.main.kube_config[0].client_certificate; sensitive = true }
output "cluster_fqdn" { value = azurerm_kubernetes_cluster.main.fqdn }
output "kubelet_identity" { value = azurerm_kubernetes_cluster.main.kubelet_identity[0].object_id }
