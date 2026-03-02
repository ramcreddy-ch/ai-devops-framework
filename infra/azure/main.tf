# ============================================================
# Azure Root Composition
# ============================================================

terraform {
  required_version = ">= 1.5.0"
  required_providers {
    azurerm = {
      source  = "hashicorp/azurerm"
      version = "~> 3.0"
    }
  }
  backend "azurerm" {
    resource_group_name  = "ai-devops-tf-state-rg"
    storage_account_name = "aidevopsplatformtfstate"
    container_name       = "tfstate"
    key                  = "azure/terraform.tfstate"
  }
}

provider "azurerm" {
  features {
    key_vault { purge_soft_delete_on_destroy = false }
  }
}

resource "azurerm_resource_group" "main" {
  name     = "${var.project_name}-${var.environment}-rg"
  location = var.location
  tags     = var.tags
}

module "vnet" {
  source              = "../../modules/azure/vnet"
  project_name        = var.project_name
  location            = var.location
  resource_group_name = azurerm_resource_group.main.name
  vnet_cidr           = var.vnet_cidr
  tags                = var.tags
}

module "aks" {
  source              = "../../modules/azure/aks"
  cluster_name        = "${var.project_name}-${var.environment}"
  location            = var.location
  resource_group_name = azurerm_resource_group.main.name
  kubernetes_version  = var.kubernetes_version
  subnet_id           = module.vnet.private_subnet_ids[0]
  tags                = var.tags
}
