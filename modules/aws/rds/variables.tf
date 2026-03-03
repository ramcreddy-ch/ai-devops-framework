variable "project_name" { type = string }
variable "vpc_id" { type = string }
variable "subnet_ids" { type = list(string) }
variable "allowed_security_groups" { type = list(string); default = [] }
variable "engine_version" { type = string; default = "16.1" }
variable "instance_class" { type = string; default = "db.r6g.large" }
variable "replica_instance_class" { type = string; default = "db.r6g.large" }
variable "allocated_storage" { type = number; default = 100 }
variable "max_allocated_storage" { type = number; default = 500 }
variable "database_name" { type = string; default = "appdb" }
variable "master_username" { type = string; default = "postgres" }
variable "master_password" { type = string; sensitive = true }
variable "multi_az" { type = bool; default = true }
variable "read_replica_count" { type = number; default = 0 }
variable "backup_retention_days" { type = number; default = 7 }
variable "deletion_protection" { type = bool; default = true }
variable "max_connections" { type = string; default = "200" }
variable "create_kms_key" { type = bool; default = true }
variable "tags" { type = map(string); default = {} }
