# ============================================================
# Production Environment Variables
# ============================================================

project_name = "ai-devops-platform"
environment  = "prod"
region       = "us-east-1"

vpc_cidr             = "10.2.0.0/16"
public_subnet_cidrs  = ["10.2.1.0/24", "10.2.2.0/24", "10.2.3.0/24"]
private_subnet_cidrs = ["10.2.11.0/24", "10.2.12.0/24", "10.2.13.0/24"]

kubernetes_version = "1.29"

node_groups = {
  system = {
    instance_type = "t3.xlarge"
    min_size      = 3
    max_size      = 6
    desired_size  = 3
  }
  kafka = {
    instance_type = "r5.2xlarge"
    min_size      = 3
    max_size      = 9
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
  monitoring = {
    instance_type = "t3.xlarge"
    min_size      = 2
    max_size      = 4
    desired_size  = 2
    labels = {
      workload = "monitoring"
    }
    taints = []
  }
}

enable_msk                = false
kafka_broker_count        = 6
kafka_default_partitions  = 12
kafka_replication_factor  = 3
kafka_min_insync_replicas = 2

tags = {
  Environment = "prod"
  ManagedBy   = "terraform"
  Project     = "ai-devops-platform"
  Team        = "platform-engineering"
  CostCenter  = "engineering"
}
