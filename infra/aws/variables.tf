# ============================================================
# AWS Root Variables
# ============================================================

variable "project_name" {
  description = "Project name for resource naming"
  type        = string
  default     = "ai-devops-platform"
}

variable "environment" {
  description = "Environment name"
  type        = string
  default     = "dev"
}

variable "region" {
  description = "AWS region"
  type        = string
  default     = "us-east-1"
}

# --- Networking ---
variable "vpc_cidr" {
  description = "VPC CIDR block"
  type        = string
  default     = "10.0.0.0/16"
}

variable "public_subnet_cidrs" {
  description = "Public subnet CIDR blocks"
  type        = list(string)
  default     = ["10.0.1.0/24", "10.0.2.0/24", "10.0.3.0/24"]
}

variable "private_subnet_cidrs" {
  description = "Private subnet CIDR blocks"
  type        = list(string)
  default     = ["10.0.11.0/24", "10.0.12.0/24", "10.0.13.0/24"]
}

# --- Kubernetes ---
variable "kubernetes_version" {
  description = "EKS Kubernetes version"
  type        = string
  default     = "1.29"
}

variable "node_groups" {
  description = "EKS node group configurations"
  type = map(object({
    instance_type = string
    min_size      = number
    max_size      = number
    desired_size  = number
    labels        = optional(map(string), {})
    taints = optional(list(object({
      key    = string
      value  = string
      effect = string
    })), [])
  }))
  default = {
    system = {
      instance_type = "t3.large"
      min_size      = 2
      max_size      = 4
      desired_size  = 2
    }
  }
}

variable "trusted_account_arns" {
  description = "AWS account ARNs trusted for IAM role assumption"
  type        = list(string)
  default     = []
}

# --- Kafka ---
variable "enable_msk" {
  description = "Deploy MSK (managed Kafka). Set to false if using Strimzi on EKS"
  type        = bool
  default     = false
}

variable "kafka_version" {
  description = "Kafka version for MSK"
  type        = string
  default     = "3.6.0"
}

variable "kafka_broker_count" {
  description = "Number of MSK broker nodes"
  type        = number
  default     = 3
}

variable "kafka_broker_instance_type" {
  description = "MSK broker instance type"
  type        = string
  default     = "kafka.m5.large"
}

variable "kafka_ebs_volume_size" {
  description = "MSK broker EBS volume size in GB"
  type        = number
  default     = 500
}

variable "kafka_default_partitions" {
  description = "Default number of partitions"
  type        = number
  default     = 12
}

variable "kafka_replication_factor" {
  description = "Default replication factor"
  type        = number
  default     = 3
}

variable "kafka_min_insync_replicas" {
  description = "Minimum in-sync replicas"
  type        = number
  default     = 2
}

variable "kafka_log_retention_hours" {
  description = "Kafka log retention in hours"
  type        = number
  default     = 168
}

# --- Tags ---
variable "tags" {
  description = "Default tags for all resources"
  type        = map(string)
  default = {
    ManagedBy = "terraform"
    Project   = "ai-devops-platform"
  }
}
