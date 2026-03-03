# 🚀 AI DevOps Framework

> **LLM-Powered Infrastructure Generator** — Ask anything, get production-ready code.

[![Terraform](https://img.shields.io/badge/Terraform-%3E%3D1.5-7B42BC?style=flat&logo=terraform)](https://terraform.io)
[![Kubernetes](https://img.shields.io/badge/Kubernetes-1.29-326CE5?style=flat&logo=kubernetes)](https://kubernetes.io)
[![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=flat&logo=python)](https://python.org)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

---

## What Is This?

An AI-powered DevOps platform that generates **production-ready infrastructure code** from natural language prompts. Powered by **OpenAI GPT** or **Google Gemini**, it can:

- **Answer any DevOps question** with concrete, expert-level responses
- **Generate Terraform** for AWS, GCP, and Azure
- **Generate Kubernetes** manifests, Helm values, and operator CRs
- **Generate CI/CD pipelines** for Jenkins, GitHub Actions, and GitLab CI
- **Analyze existing infrastructure** and suggest improvements
- **Interactive chat mode** for multi-turn DevOps conversations

## Quick Demo

```bash
# Ask a question and get a real answer
python devops_engine.py ask --prompt "How do I set up HA Redis on Kubernetes?"

# Generate infrastructure from a prompt
python devops_engine.py generate --prompt "Create a Kafka cluster on AWS with EKS, monitoring, and GitHub Actions"

# Interactive chat mode
python devops_engine.py chat

# Analyze existing infrastructure
python devops_engine.py explain --dir ./infra/aws
```

## Architecture

```
  ┌──────────────────────────────────────────────────────────────┐
  │                    AI DevOps Engine v2                        │
  │                                                              │
  │  ┌────────┐   ┌──────────────┐   ┌──────────────────────┐  │
  │  │ Prompt │──▶│ Intent Parser│──▶│  LLM Provider        │  │
  │  │ Input  │   │ (NLP + KW)   │   │  ┌────────────────┐  │  │
  │  └────────┘   └──────────────┘   │  │ OpenAI GPT-4o  │  │  │
  │                                   │  │ Google Gemini  │  │  │
  │  ┌────────┐   ┌──────────────┐   │  └────────────────┘  │  │
  │  │  Chat  │──▶│ Expert System│──▶│  ┌────────────────┐  │  │
  │  │  Mode  │   │ Prompts (5)  │   │  │ Code Extractor │  │  │
  │  └────────┘   └──────────────┘   │  └────────────────┘  │  │
  │                                   └──────────┬───────────┘  │
  │  ┌────────┐                                  │              │
  │  │Explain │──▶ Analyze existing code ────────┘              │
  │  └────────┘                                                 │
  └──────────────────────────────┬───────────────────────────────┘
                                 │ Generates / Answers
                                 ▼
  ┌──────────────────────────────────────────────────────────────┐
  │  Output: Code Files OR Direct Expert Answers                 │
  │                                                              │
  │  Terraform │ K8s │ CI/CD │ Security │ Monitoring │ Answers  │
  └──────────────────────────────────────────────────────────────┘
```

## CLI Commands

| Command | Description |
|---------|-------------|
| `generate` | Generate infrastructure from a prompt (LLM or templates) |
| `chat` | Interactive DevOps chat — ask anything |
| `ask` | Single question → direct expert answer |
| `explain` | Analyze existing infrastructure code |
| `validate` | Validate generated infrastructure |
| `analyze` | Preview what would be generated from a prompt |

## Pre-Built Service Templates

Even without an LLM API key, the framework includes **100+ production-ready template files**:

### Infrastructure (Terraform)

| Service | AWS | GCP | Azure |
|---------|-----|-----|-------|
| Networking | VPC ✅ | VPC ✅ | VNet ✅ |
| Kubernetes | EKS ✅ | GKE ✅ | AKS ✅ |
| Kafka | MSK ✅ | Strimzi ✅ | Strimzi ✅ |
| PostgreSQL | RDS ✅ | — | — |
| Redis | ElastiCache ✅ | — | — |
| Queues | SQS ✅ | — | — |
| IAM | IRSA ✅ | Workload ID ✅ | Managed ID ✅ |
| Storage | S3 ✅ | — | — |

### Kubernetes Services

| Service | Config Type |
|---------|------------|
| Kafka (Strimzi) | Operator + 6 CRs (cluster, topics, users, connect, mirror) |
| Redis | Bitnami Helm (HA + Sentinel + TLS) |
| PostgreSQL | CloudNativePG Operator (3-node, backup to S3) |
| RabbitMQ | Cluster Operator (3-node, TLS, plugins) |
| Nginx Ingress | Helm (HPA, NLB, HSTS, metrics) |

### CI/CD Pipelines

| Platform | Pipelines |
|----------|----------|
| Jenkins | Jenkinsfile (lint → scan → plan → approve → apply → deploy) |
| GitHub Actions | 3 workflows: Terraform, Docker build, K8s deploy |
| GitLab CI | Full 6-stage pipeline with SAST reporting |

### DevSecOps

| Tool | Integration |
|------|------------|
| tfsec | Terraform scanning in CI |
| Checkov | CIS benchmark validation |
| Trivy | Container + IaC scanning |
| OPA/Rego | 4 policies (resource limits, no-privileged, registries, TF security) |
| Vault | K8s Auth + Agent Injector |

### Monitoring & Observability

| Component | Config |
|-----------|--------|
| Prometheus | HA values + Kafka rules + Infra rules |
| Grafana | 2 dashboards (Kafka overview, K8s cluster) |
| Alertmanager | Slack + PagerDuty routing |
| ELK | Elasticsearch + Kibana + Fluent Bit |

## Setup

```bash
# Clone
git clone https://github.com/ramcreddy-ch/ai-devops-framework.git
cd ai-devops-framework

# Install dependencies
pip install -r requirements.txt

# Configure LLM (choose one)
export OPENAI_API_KEY="sk-..."       # For OpenAI GPT
export GOOGLE_API_KEY="AI..."        # For Google Gemini

# Start chatting!
python devops_engine.py chat
```

## Example Prompts

```bash
# Generate
"Create a Kafka cluster on AWS with EKS, monitoring, and GitHub Actions CI/CD"
"Deploy Redis and PostgreSQL on Kubernetes with HA and backups"
"Set up a complete DevSecOps pipeline with security scanning"

# Ask questions
"How do I troubleshoot Kafka consumer lag?"
"Compare EKS vs GKE vs AKS for production workloads"
"What's the best way to handle secrets in Kubernetes?"

# Analyze
python devops_engine.py explain --dir ./my-infra  # Analyze any infrastructure
```

## Repository Structure

```
ai-devops-framework/
├── devops_engine.py          ← Main CLI (v2 — LLM-powered)
├── engine/                   ← LLM integration
│   ├── llm_provider.py       ← OpenAI + Gemini abstraction
│   └── prompts/              ← Expert system prompts (5 domains)
├── config/defaults.yaml      ← All tunable parameters
├── modules/                  ← Terraform modules
│   ├── aws/ (vpc, eks, msk, iam, s3, rds, elasticache, sqs)
│   ├── gcp/ (vpc, gke, iam)
│   └── azure/ (vnet, aks, iam)
├── infra/                    ← Root compositions + env configs
├── k8s/                      ← Kubernetes manifests
│   ├── kafka/strimzi/        ← 6 Strimzi CRs
│   ├── services/             ← Redis, PostgreSQL, RabbitMQ, Nginx
│   ├── namespaces/ │ rbac/ │ network-policies/ │ pod-security/
├── pipelines/                ← CI/CD (Jenkins, GitHub Actions, GitLab)
├── security/                 ← OPA, Vault, scanning configs
├── monitoring/               ← Prometheus, Grafana, ELK, alerting
└── docs/                     ← Architecture, quickstart, reference
```

## License

MIT License — see [LICENSE](LICENSE)
