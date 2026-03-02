variable "cluster_name" { type = string }
variable "location" { type = string; default = "East US" }
variable "resource_group_name" { type = string }
variable "kubernetes_version" { type = string; default = "1.29" }
variable "subnet_id" { type = string }
variable "log_analytics_workspace_id" { type = string; default = "" }
variable "system_vm_size" { type = string; default = "Standard_D4s_v5" }
variable "system_node_count" { type = number; default = 2 }
variable "system_min_count" { type = number; default = 2 }
variable "system_max_count" { type = number; default = 5 }
variable "kafka_vm_size" { type = string; default = "Standard_E8s_v5" }
variable "kafka_node_count" { type = number; default = 3 }
variable "kafka_min_count" { type = number; default = 3 }
variable "kafka_max_count" { type = number; default = 6 }
variable "monitoring_vm_size" { type = string; default = "Standard_D4s_v5" }
variable "monitoring_node_count" { type = number; default = 2 }
variable "tags" { type = map(string); default = {} }
