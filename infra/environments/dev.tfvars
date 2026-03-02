# ============================================================
# Dev Environment Variables
# ============================================================

project_name = "ai-devops-platform"
environment  = "dev"
region       = "us-east-1"

vpc_cidr             = "10.0.0.0/16"
public_subnet_cidrs  = ["10.0.1.0/24", "10.0.2.0/24", "10.0.3.0/24"]
private_subnet_cidrs = ["10.0.11.0/24", "10.0.12.0/24", "10.0.13.0/24"]

kubernetes_version = "1.29"

node_groups = {
  system = {
    instance_type = "t3.medium"
    min_size      = 1
    max_size      = 3
    desired_size  = 2
  }
  kafka = {
    instance_type = "t3.xlarge"
    min_size      = 3
    max_size      = 3
    desired_size  = 3
    labels = {
      workload = "kafka"
    }
    taints = []
  }
}

enable_msk            = false
kafka_broker_count    = 3
kafka_default_partitions  = 6
kafka_replication_factor  = 2

tags = {
  Environment = "dev"
  ManagedBy   = "terraform"
  Project     = "ai-devops-platform"
  Team        = "platform-engineering"
}
