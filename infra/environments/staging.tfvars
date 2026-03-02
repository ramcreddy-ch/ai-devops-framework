# ============================================================
# Staging Environment Variables
# ============================================================

project_name = "ai-devops-platform"
environment  = "staging"
region       = "us-east-1"

vpc_cidr             = "10.1.0.0/16"
public_subnet_cidrs  = ["10.1.1.0/24", "10.1.2.0/24", "10.1.3.0/24"]
private_subnet_cidrs = ["10.1.11.0/24", "10.1.12.0/24", "10.1.13.0/24"]

kubernetes_version = "1.29"

node_groups = {
  system = {
    instance_type = "t3.large"
    min_size      = 2
    max_size      = 4
    desired_size  = 2
  }
  kafka = {
    instance_type = "r5.xlarge"
    min_size      = 3
    max_size      = 6
    desired_size  = 3
    labels = {
      workload = "kafka"
    }
    taints = [{
      key    = "dedicated"
      value  = "kafka"
      effect = "NoSchedule"
    }]
  }
}

enable_msk                = false
kafka_broker_count        = 3
kafka_default_partitions  = 12
kafka_replication_factor  = 3

tags = {
  Environment = "staging"
  ManagedBy   = "terraform"
  Project     = "ai-devops-platform"
  Team        = "platform-engineering"
}
