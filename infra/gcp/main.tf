# ============================================================
# GCP Root Composition
# ============================================================

terraform {
  required_version = ">= 1.5.0"
  required_providers {
    google = {
      source  = "hashicorp/google"
      version = "~> 5.0"
    }
  }
  backend "gcs" {
    bucket = "ai-devops-platform-tf-state"
    prefix = "gcp/terraform/state"
  }
}

provider "google" {
  project = var.gcp_project_id
  region  = var.region
}

module "vpc" {
  source             = "../../modules/gcp/vpc"
  project_name       = var.project_name
  gcp_project_id     = var.gcp_project_id
  region             = var.region
  private_subnet_cidrs = var.private_subnet_cidrs
  tags               = var.tags
}

module "gke" {
  source         = "../../modules/gcp/gke"
  cluster_name   = "${var.project_name}-${var.environment}"
  gcp_project_id = var.gcp_project_id
  region         = var.region
  network_id     = module.vpc.network_id
  subnet_id      = module.vpc.subnet_ids[0]
  node_pools     = var.node_pools
  tags           = var.tags
}

module "iam" {
  source         = "../../modules/gcp/iam"
  project_name   = var.project_name
  gcp_project_id = var.gcp_project_id
  tags           = var.tags
}
