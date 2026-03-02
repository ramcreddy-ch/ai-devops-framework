# ============================================================
# Azure AKS Module
# ============================================================

resource "azurerm_kubernetes_cluster" "main" {
  name                = var.cluster_name
  location            = var.location
  resource_group_name = var.resource_group_name
  dns_prefix          = var.cluster_name
  kubernetes_version  = var.kubernetes_version

  default_node_pool {
    name                 = "system"
    node_count           = var.system_node_count
    vm_size              = var.system_vm_size
    vnet_subnet_id       = var.subnet_id
    os_disk_size_gb      = 128
    os_disk_type         = "Managed"
    type                 = "VirtualMachineScaleSets"
    enable_auto_scaling  = true
    min_count            = var.system_min_count
    max_count            = var.system_max_count
    max_pods             = 110
    zones                = ["1", "2", "3"]

    node_labels = {
      role = "system"
    }
  }

  identity {
    type = "SystemAssigned"
  }

  network_profile {
    network_plugin    = "azure"
    network_policy    = "calico"
    load_balancer_sku = "standard"
    outbound_type     = "loadBalancer"
    service_cidr      = "172.16.0.0/16"
    dns_service_ip    = "172.16.0.10"
  }

  azure_active_directory_role_based_access_control {
    managed                = true
    azure_rbac_enabled     = true
  }

  oms_agent {
    log_analytics_workspace_id = var.log_analytics_workspace_id
  }

  key_vault_secrets_provider {
    secret_rotation_enabled  = true
    secret_rotation_interval = "2m"
  }

  auto_scaler_profile {
    balance_similar_node_groups      = true
    max_graceful_termination_sec     = 600
    scale_down_delay_after_add       = "10m"
    scale_down_unneeded              = "10m"
    scan_interval                    = "10s"
  }

  maintenance_window {
    allowed {
      day   = "Saturday"
      hours = [4, 5, 6, 7]
    }
  }

  tags = var.tags
}

# --- Kafka Node Pool ---
resource "azurerm_kubernetes_cluster_node_pool" "kafka" {
  name                  = "kafka"
  kubernetes_cluster_id = azurerm_kubernetes_cluster.main.id
  vm_size               = var.kafka_vm_size
  node_count            = var.kafka_node_count
  enable_auto_scaling   = true
  min_count             = var.kafka_min_count
  max_count             = var.kafka_max_count
  os_disk_size_gb       = 256
  os_disk_type          = "Managed"
  vnet_subnet_id        = var.subnet_id
  zones                 = ["1", "2", "3"]
  max_pods              = 30

  node_labels = {
    workload = "kafka"
  }

  node_taints = ["dedicated=kafka:NoSchedule"]

  tags = var.tags
}

# --- Monitoring Node Pool ---
resource "azurerm_kubernetes_cluster_node_pool" "monitoring" {
  name                  = "monitoring"
  kubernetes_cluster_id = azurerm_kubernetes_cluster.main.id
  vm_size               = var.monitoring_vm_size
  node_count            = var.monitoring_node_count
  enable_auto_scaling   = true
  min_count             = 1
  max_count             = 3
  os_disk_size_gb       = 128
  vnet_subnet_id        = var.subnet_id
  zones                 = ["1", "2", "3"]

  node_labels = {
    workload = "monitoring"
  }

  tags = var.tags
}
