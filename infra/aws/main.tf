# ============================================================
# AWS Root Composition
# ============================================================
# Orchestrates all AWS modules into a complete platform.
# ============================================================

terraform {
  required_version = ">= 1.5.0"

  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
  }

  backend "s3" {
    bucket         = "ai-devops-platform-terraform-state"
    key            = "aws/terraform.tfstate"
    region         = "us-east-1"
    dynamodb_table = "ai-devops-platform-terraform-lock"
    encrypt        = true
  }
}

provider "aws" {
  region = var.region

  default_tags {
    tags = var.tags
  }
}

data "aws_caller_identity" "current" {}

# --- Networking ---
module "vpc" {
  source = "../../modules/aws/vpc"

  project_name         = var.project_name
  vpc_cidr             = var.vpc_cidr
  public_subnet_cidrs  = var.public_subnet_cidrs
  private_subnet_cidrs = var.private_subnet_cidrs
  cluster_name         = "${var.project_name}-${var.environment}"
  single_nat_gateway   = var.environment == "dev" ? true : false
  enable_flow_logs     = true
  tags                 = var.tags
}

# --- S3 State & Logs ---
module "s3" {
  source = "../../modules/aws/s3"

  project_name = var.project_name
  account_id   = data.aws_caller_identity.current.account_id
  tags         = var.tags
}

# --- EKS Cluster ---
module "eks" {
  source = "../../modules/aws/eks"

  cluster_name           = "${var.project_name}-${var.environment}"
  kubernetes_version     = var.kubernetes_version
  vpc_id                 = module.vpc.vpc_id
  public_subnet_ids      = module.vpc.public_subnet_ids
  private_subnet_ids     = module.vpc.private_subnet_ids
  endpoint_public_access = var.environment == "prod" ? false : true
  node_groups            = var.node_groups
  tags                   = var.tags
}

# --- IAM Roles ---
module "iam" {
  source = "../../modules/aws/iam"

  project_name         = var.project_name
  trusted_account_arns = var.trusted_account_arns
  oidc_provider_arn    = module.eks.oidc_provider_arn
  oidc_provider_url    = module.eks.oidc_provider_url
  tags                 = var.tags
}

# --- MSK Kafka (if using managed Kafka) ---
module "msk" {
  source = "../../modules/aws/msk"
  count  = var.enable_msk ? 1 : 0

  cluster_name              = "${var.project_name}-kafka-${var.environment}"
  kafka_version             = var.kafka_version
  broker_count              = var.kafka_broker_count
  broker_instance_type      = var.kafka_broker_instance_type
  broker_ebs_volume_size    = var.kafka_ebs_volume_size
  vpc_id                    = module.vpc.vpc_id
  private_subnet_ids        = module.vpc.private_subnet_ids
  client_security_group_ids = [module.eks.cluster_security_group_id]
  default_partitions        = var.kafka_default_partitions
  replication_factor        = var.kafka_replication_factor
  min_insync_replicas       = var.kafka_min_insync_replicas
  log_retention_hours       = var.kafka_log_retention_hours
  tags                      = var.tags
}
