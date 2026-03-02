# ============================================================
# AI DevOps Framework — Makefile
# ============================================================
# Usage:
#   make generate PROMPT="Create Kafka on AWS"
#   make plan ENV=dev PROVIDER=aws
#   make apply ENV=dev PROVIDER=aws
# ============================================================

SHELL := /bin/bash
.DEFAULT_GOAL := help

# --- Variables ---
ENV ?= dev
PROVIDER ?= aws
OUTPUT_DIR ?= ./output
PROMPT ?= ""
TF_DIR := infra/$(PROVIDER)
TF_VARS := infra/environments/$(ENV).tfvars

# --- Colors ---
GREEN  := \033[0;32m
YELLOW := \033[0;33m
RED    := \033[0;31m
NC     := \033[0m

.PHONY: help
help: ## Show this help
	@echo ""
	@echo "  AI DevOps Framework Commands"
	@echo "  ============================"
	@echo ""
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | \
		awk 'BEGIN {FS = ":.*?## "}; {printf "  $(GREEN)%-20s$(NC) %s\n", $$1, $$2}'
	@echo ""

# ============================================================
# AI Engine
# ============================================================

.PHONY: generate
generate: ## Generate infrastructure from prompt (PROMPT="...")
	@echo "$(GREEN)🤖 Generating infrastructure from prompt...$(NC)"
	python devops_engine.py generate --prompt $(PROMPT) --output $(OUTPUT_DIR)

.PHONY: validate-output
validate-output: ## Validate generated output
	@echo "$(GREEN)✅ Validating generated output...$(NC)"
	python devops_engine.py validate --dir $(OUTPUT_DIR)

# ============================================================
# Terraform
# ============================================================

.PHONY: init
init: ## Initialize Terraform (ENV=dev PROVIDER=aws)
	@echo "$(GREEN)📦 Initializing Terraform for $(PROVIDER)/$(ENV)...$(NC)"
	cd $(TF_DIR) && terraform init

.PHONY: plan
plan: ## Terraform plan (ENV=dev PROVIDER=aws)
	@echo "$(GREEN)📋 Planning $(PROVIDER)/$(ENV)...$(NC)"
	cd $(TF_DIR) && terraform plan -var-file=../../$(TF_VARS) -out=tfplan

.PHONY: apply
apply: ## Terraform apply (ENV=dev PROVIDER=aws)
	@echo "$(YELLOW)🚀 Applying $(PROVIDER)/$(ENV)...$(NC)"
	cd $(TF_DIR) && terraform apply tfplan

.PHONY: destroy
destroy: ## Terraform destroy (ENV=dev PROVIDER=aws)
	@echo "$(RED)💥 Destroying $(PROVIDER)/$(ENV)...$(NC)"
	cd $(TF_DIR) && terraform destroy -var-file=../../$(TF_VARS) -auto-approve

.PHONY: fmt
fmt: ## Format all Terraform files
	@echo "$(GREEN)🎨 Formatting Terraform files...$(NC)"
	terraform fmt -recursive .

# ============================================================
# Kubernetes & Kafka
# ============================================================

.PHONY: deploy-kafka
deploy-kafka: ## Deploy Kafka via Strimzi on K8s
	@echo "$(GREEN)📡 Deploying Kafka...$(NC)"
	kubectl apply -f k8s/namespaces/kafka.yaml
	kubectl apply -f k8s/kafka/strimzi/operator.yaml
	@sleep 30
	kubectl apply -f k8s/kafka/strimzi/kafka-cluster.yaml
	kubectl apply -f k8s/kafka/strimzi/kafka-topics.yaml
	kubectl apply -f k8s/kafka/strimzi/kafka-users.yaml

.PHONY: deploy-rbac
deploy-rbac: ## Deploy RBAC policies
	@echo "$(GREEN)🔐 Deploying RBAC...$(NC)"
	kubectl apply -f k8s/rbac/

.PHONY: deploy-network-policies
deploy-network-policies: ## Deploy network policies
	@echo "$(GREEN)🌐 Deploying network policies...$(NC)"
	kubectl apply -f k8s/network-policies/

# ============================================================
# Monitoring
# ============================================================

.PHONY: deploy-monitoring
deploy-monitoring: ## Deploy full monitoring stack
	@echo "$(GREEN)📊 Deploying monitoring stack...$(NC)"
	helm repo add prometheus-community https://prometheus-community.github.io/helm-charts
	helm repo add grafana https://grafana.github.io/helm-charts
	helm repo update
	kubectl create namespace monitoring --dry-run=client -o yaml | kubectl apply -f -
	helm upgrade --install prometheus prometheus-community/kube-prometheus-stack \
		-n monitoring -f monitoring/prometheus/values.yaml
	kubectl apply -f monitoring/prometheus/kafka-rules.yaml
	kubectl apply -f monitoring/prometheus/infra-rules.yaml
	kubectl apply -f monitoring/alerting/

.PHONY: deploy-logging
deploy-logging: ## Deploy ELK logging stack
	@echo "$(GREEN)📝 Deploying logging stack...$(NC)"
	helm repo add elastic https://helm.elastic.co
	helm repo add fluent https://fluent.github.io/helm-charts
	helm repo update
	kubectl create namespace logging --dry-run=client -o yaml | kubectl apply -f -
	helm upgrade --install elasticsearch elastic/elasticsearch \
		-n logging -f monitoring/logging/elasticsearch-values.yaml
	helm upgrade --install kibana elastic/kibana \
		-n logging -f monitoring/logging/kibana-values.yaml
	helm upgrade --install fluent-bit fluent/fluent-bit \
		-n logging -f monitoring/logging/fluentbit-values.yaml

# ============================================================
# Security
# ============================================================

.PHONY: security-scan
security-scan: ## Run all security scans
	@echo "$(GREEN)🛡️  Running security scans...$(NC)"
	@echo "--- tfsec ---"
	tfsec $(TF_DIR) || true
	@echo "--- checkov ---"
	checkov -d $(TF_DIR) || true
	@echo "--- OPA ---"
	conftest test $(TF_DIR) -p security/opa-policies/ || true

.PHONY: trivy-scan
trivy-scan: ## Scan container images with Trivy
	@echo "$(GREEN)🔍 Scanning container images...$(NC)"
	trivy config $(TF_DIR)
	trivy config k8s/

# ============================================================
# Cleanup
# ============================================================

.PHONY: clean
clean: ## Clean generated files
	@echo "$(RED)🧹 Cleaning up...$(NC)"
	rm -rf $(OUTPUT_DIR)
	find . -name "*.tfplan" -delete
	find . -name ".terraform" -type d -exec rm -rf {} + 2>/dev/null || true
