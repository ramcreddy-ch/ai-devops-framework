# 🚀 AI-Driven DevOps Framework

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Terraform](https://img.shields.io/badge/Terraform-%3E%3D1.5-purple.svg)](https://www.terraform.io/)
[![Kubernetes](https://img.shields.io/badge/Kubernetes-%3E%3D1.27-blue.svg)](https://kubernetes.io/)
[![Python](https://img.shields.io/badge/Python-%3E%3D3.10-green.svg)](https://www.python.org/)

> **One prompt. Full infrastructure. Zero hassle.**
>
> An intelligent DevOps code generation engine that transforms high-level prompts into production-ready infrastructure, CI/CD pipelines, Kafka clusters, security controls, and observability stacks.

---

## 🏗️ Architecture

```
┌──────────────────────────────────────────────────────────────────┐
│                     AI DevOps Engine (CLI)                       │
│                                                                  │
│  Prompt ──► Parser ──► Template Engine ──► Validator ──► Output  │
└──────────────┬───────────────────────────────────────────────────┘
               │
    ┌──────────┼──────────────────────────────────────┐
    │          │          │          │         │       │
    ▼          ▼          ▼          ▼         ▼       ▼
 ┌──────┐ ┌──────┐ ┌──────┐ ┌────────┐ ┌─────┐ ┌────────┐
 │Infra │ │ K8s  │ │Kafka │ │Pipelines│ │ Sec │ │Monitor │
 │(TF)  │ │      │ │      │ │ CI/CD  │ │     │ │        │
 └──────┘ └──────┘ └──────┘ └────────┘ └─────┘ └────────┘
    │          │          │          │         │       │
    ▼          ▼          ▼          ▼         ▼       ▼
 AWS/GCP   Helm     Strimzi   Jenkins    OPA    Prometheus
  Azure    RBAC      MSK     GitHub CI  Trivy   Grafana
           NetPol   KRaft    GitLab CI  Vault   ELK Stack
```

---

## ✨ Features

| Category | Capabilities |
|----------|-------------|
| **Infrastructure** | Terraform modules for AWS, GCP, Azure • VPC/VNet • EKS/GKE/AKS • IAM • S3/GCS |
| **Kubernetes** | Namespaces • RBAC • Network Policies • Pod Security Standards |
| **Kafka** | Strimzi on K8s • AWS MSK • KRaft mode • Topics, Users, ACLs • MirrorMaker2 DR |
| **CI/CD** | Jenkins • GitHub Actions • GitLab CI • Multi-stage with security gates |
| **Security** | tfsec • Checkov • Trivy • OPA/Rego policies • Vault integration |
| **Observability** | Prometheus • Grafana dashboards • ELK logging • Alert rules |

---

## 📦 Repository Structure

```
ai-devops-framework/
├── devops_engine.py          # CLI entry point
├── config/
│   └── defaults.yaml         # Default configuration
├── templates/                # Jinja2 templates for all components
├── infra/                    # Terraform root compositions
│   ├── aws/                  # AWS infrastructure
│   ├── gcp/                  # GCP infrastructure
│   ├── azure/                # Azure infrastructure
│   └── environments/         # Environment-specific tfvars
├── modules/                  # Reusable Terraform modules
│   ├── aws/                  # VPC, EKS, MSK, IAM, S3
│   ├── gcp/                  # VPC, GKE, IAM
│   └── azure/                # VNet, AKS, IAM
├── k8s/                      # Kubernetes manifests
│   ├── namespaces/           # Namespace definitions
│   ├── rbac/                 # Roles and bindings
│   ├── network-policies/     # Network segmentation
│   ├── pod-security/         # Pod security standards
│   └── kafka/                # Strimzi operator & CRs
├── pipelines/                # CI/CD pipeline templates
│   ├── jenkins/              # Jenkinsfile
│   ├── github-actions/       # GitHub Actions workflows
│   └── gitlab-ci/            # GitLab CI config
├── security/                 # DevSecOps controls
│   ├── opa-policies/         # Rego policies
│   └── vault-config/         # Vault integration
├── monitoring/               # Observability stack
│   ├── prometheus/           # Prometheus config & rules
│   ├── grafana/dashboards/   # Grafana dashboard JSON
│   ├── alerting/             # Alert rules
│   └── logging/              # ELK stack configs
├── docs/                     # Documentation
├── Makefile                  # Common operations
└── requirements.txt          # Python dependencies
```

---

## 🚀 Quickstart

### Prerequisites

- Python 3.10+
- Terraform >= 1.5
- kubectl & Helm 3
- Cloud CLI (aws-cli / gcloud / az)

### 1. Clone & Install

```bash
git clone https://github.com/ramcreddy-ch/ai-devops-framework.git
cd ai-devops-framework
pip install -r requirements.txt
```

### 2. Generate Infrastructure

```bash
# Generate a complete Kafka platform on AWS with GitHub Actions CI/CD
python devops_engine.py generate \
  --prompt "Create a Kafka cluster on AWS with EKS, monitoring, and GitHub Actions CI/CD" \
  --output ./my-kafka-platform

# Generate Azure infrastructure with Jenkins
python devops_engine.py generate \
  --prompt "Deploy microservices on Azure AKS with Jenkins pipelines and full observability" \
  --output ./my-azure-platform
```

### 3. Configure & Deploy

```bash
cd ./my-kafka-platform

# Edit variables for your environment
cp infra/environments/dev.tfvars my-vars.tfvars
vim my-vars.tfvars

# Deploy infrastructure
make init ENV=dev
make plan ENV=dev
make apply ENV=dev

# Deploy Kafka on Kubernetes
make deploy-kafka

# Setup monitoring
make deploy-monitoring
```

---

## 🔧 Configuration

Edit `config/defaults.yaml` to customize defaults:

```yaml
cloud_provider: aws
region: us-east-1
environment: dev

kubernetes:
  version: "1.29"
  node_count: 3
  node_type: t3.xlarge

kafka:
  brokers: 3
  mode: kraft
  replication_factor: 3
  partitions: 12

monitoring:
  prometheus: true
  grafana: true
  elk: true
```

---

## 🛡️ Security Controls

| Control | Tool | Stage |
|---------|------|-------|
| Terraform scanning | tfsec, Checkov | Pre-deploy |
| Container scanning | Trivy | Build |
| Policy enforcement | OPA/Rego | Deploy gate |
| Secret management | HashiCorp Vault | Runtime |
| SAST analysis | Semgrep | CI pipeline |

---

## 📊 Monitoring Dashboards

Pre-configured Grafana dashboards for:

- **Kafka Cluster** — Broker health, consumer lag, partition distribution, throughput
- **Kubernetes Cluster** — Node health, pod status, resource utilization
- **CI/CD Pipelines** — Build duration, failure rates, deployment frequency

---

## 🤝 Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines.

## 📄 License

This project is licensed under the MIT License — see [LICENSE](LICENSE) for details.

---

> **Built by [Ram Chandra Chintala](https://github.com/ramcreddy-ch)** — Senior Platform & Streaming Engineer
