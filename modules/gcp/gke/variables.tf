variable "cluster_name" { type = string }
variable "gcp_project_id" { type = string }
variable "region" { type = string; default = "us-central1" }
variable "network_id" { type = string }
variable "subnet_id" { type = string }
variable "enable_private_endpoint" { type = bool; default = false }
variable "master_cidr" { type = string; default = "172.16.0.0/28" }
variable "release_channel" { type = string; default = "REGULAR" }

variable "node_pools" {
  type = map(object({
    machine_type = string
    min_size     = number
    max_size     = number
    desired_size = number
    disk_size_gb = optional(number, 100)
    labels       = optional(map(string), {})
    taints = optional(list(object({
      key    = string
      value  = string
      effect = string
    })), [])
  }))
  default = {
    system = {
      machine_type = "e2-standard-4"
      min_size     = 1
      max_size     = 3
      desired_size = 2
    }
  }
}

variable "tags" { type = map(string); default = {} }
