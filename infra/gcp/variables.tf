variable "project_name" { type = string; default = "ai-devops-platform" }
variable "environment" { type = string; default = "dev" }
variable "gcp_project_id" { type = string }
variable "region" { type = string; default = "us-central1" }
variable "private_subnet_cidrs" { type = list(string); default = ["10.0.0.0/20", "10.0.16.0/20"] }
variable "node_pools" {
  type = map(object({
    machine_type = string
    min_size     = number
    max_size     = number
    desired_size = number
    labels       = optional(map(string), {})
    taints       = optional(list(object({ key = string; value = string; effect = string })), [])
  }))
  default = {
    system = { machine_type = "e2-standard-4"; min_size = 1; max_size = 3; desired_size = 2 }
  }
}
variable "tags" { type = map(string); default = {} }
