variable "cluster_name" {
  description = "MSK cluster name"
  type        = string
}

variable "kafka_version" {
  description = "Kafka version"
  type        = string
  default     = "3.6.0"
}

variable "broker_count" {
  description = "Number of broker nodes"
  type        = number
  default     = 3
}

variable "broker_instance_type" {
  description = "Instance type for brokers"
  type        = string
  default     = "kafka.m5.large"
}

variable "broker_ebs_volume_size" {
  description = "EBS volume size in GB"
  type        = number
  default     = 500
}

variable "vpc_id" {
  description = "VPC ID"
  type        = string
}

variable "private_subnet_ids" {
  description = "Private subnet IDs"
  type        = list(string)
}

variable "client_security_group_ids" {
  description = "Security group IDs allowed to connect"
  type        = list(string)
  default     = []
}

variable "auto_create_topics" {
  description = "Allow automatic topic creation"
  type        = bool
  default     = false
}

variable "default_partitions" {
  description = "Default number of partitions"
  type        = number
  default     = 12
}

variable "replication_factor" {
  description = "Default replication factor"
  type        = number
  default     = 3
}

variable "min_insync_replicas" {
  description = "Minimum in-sync replicas"
  type        = number
  default     = 2
}

variable "log_retention_hours" {
  description = "Log retention in hours"
  type        = number
  default     = 168
}

variable "log_segment_bytes" {
  description = "Log segment size in bytes"
  type        = number
  default     = 1073741824
}

variable "create_kms_key" {
  description = "Create a KMS key for encryption"
  type        = bool
  default     = true
}

variable "tags" {
  description = "Tags to apply to all resources"
  type        = map(string)
  default     = {}
}
