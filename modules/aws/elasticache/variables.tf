variable "project_name" { type = string }
variable "vpc_id" { type = string }
variable "subnet_ids" { type = list(string) }
variable "allowed_security_groups" { type = list(string); default = [] }
variable "node_type" { type = string; default = "cache.r6g.large" }
variable "num_cache_clusters" { type = number; default = 3 }
variable "engine_version" { type = string; default = "7.1" }
variable "maxmemory_policy" { type = string; default = "allkeys-lru" }
variable "auth_token" { type = string; sensitive = true; default = "" }
variable "snapshot_retention_days" { type = number; default = 7 }
variable "tags" { type = map(string); default = {} }
