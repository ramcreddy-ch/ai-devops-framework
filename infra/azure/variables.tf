variable "project_name" { type = string; default = "ai-devops-platform" }
variable "environment" { type = string; default = "dev" }
variable "location" { type = string; default = "East US" }
variable "kubernetes_version" { type = string; default = "1.29" }
variable "vnet_cidr" { type = string; default = "10.0.0.0/16" }
variable "tags" { type = map(string); default = {} }
