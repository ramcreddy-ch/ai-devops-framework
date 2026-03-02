# Architecture Overview

## System Architecture

```
┌──────────────────────────────────────────────────────────────────────────────┐
│                        AI DevOps Engine (Python CLI)                        │
│                                                                              │
│  ┌──────────┐   ┌──────────────┐   ┌────────────┐   ┌──────────────────┐   │
│  │  Prompt   │──▶│    Parser    │──▶│  Template   │──▶│    Validator     │   │
│  │  Input    │   │  (NLP/KW)   │   │   Engine    │   │  (TF/YAML/JSON) │   │
│  └──────────┘   └──────────────┘   └────────────┘   └──────────────────┘   │
└─────────────────────────────┬────────────────────────────────────────────────┘
                              │
                              │  Generates
                              ▼
    ┌─────────────────────────────────────────────────────────────────────┐
    │                    Generated DevOps Repository                      │
    │                                                                     │
    │  ┌─────────┐  ┌──────────┐  ┌──────────┐  ┌────────┐  ┌────────┐ │
    │  │  Infra   │  │   K8s    │  │  Kafka   │  │ CI/CD  │  │  Sec   │ │
    │  │ (Terra-  │  │ Manifests│  │ Strimzi  │  │Pipelines│  │(OPA/   │ │
    │  │  form)   │  │ & RBAC   │  │  CRs     │  │        │  │Vault)  │ │
    │  └────┬─────┘  └────┬─────┘  └────┬─────┘  └───┬────┘  └───┬────┘ │
    │       │             │             │             │            │      │
    │       ▼             ▼             ▼             ▼            ▼      │
    │   ┌───────┐    ┌────────┐   ┌────────┐   ┌─────────┐  ┌────────┐ │
    │   │Monitor│    │ AWS /  │   │  EKS / │   │ Jenkins │  │Trivy / │ │
    │   │(Prom/ │    │ GCP /  │   │  GKE / │   │ GitHub  │  │tfsec / │ │
    │   │Grafana│    │ Azure  │   │  AKS   │   │ GitLab  │  │Checkov │ │
    │   └───────┘    └────────┘   └────────┘   └─────────┘  └────────┘ │
    └─────────────────────────────────────────────────────────────────────┘
```

## Component Architecture

### Infrastructure Layer

| Component | AWS | GCP | Azure |
|-----------|-----|-----|-------|
| **Network** | VPC + multi-AZ subnets | VPC + subnets | VNet + subnets |
| **Kubernetes** | EKS + managed nodes | GKE + node pools | AKS + node pools |
| **Kafka** | MSK (managed) / Strimzi | Strimzi on GKE | Strimzi on AKS |
| **IAM** | IRSA + roles | Workload Identity | Managed Identity |
| **Storage** | S3 + DynamoDB | GCS | Azure Blob |
| **State** | S3 backend | GCS backend | Azure Blob backend |

### Data Flow

```
  Producer App                                     Consumer App
       │                                                ▲
       │  Produce                                       │  Consume
       ▼                                                │
  ┌─────────────────────────────────────────────────────────┐
  │                    Kafka Cluster                         │
  │  ┌─────────┐  ┌─────────┐  ┌─────────┐                │
  │  │Broker 0 │  │Broker 1 │  │Broker 2 │   KRaft Mode   │
  │  │(Zone-a) │  │(Zone-b) │  │(Zone-c) │                │
  │  └─────────┘  └─────────┘  └─────────┘                │
  │                                                         │
  │  Topics: events(12p) | commands(6p) | audit-log(6p)    │
  │  Replication: 3 | Min ISR: 2 | Retention: 7d          │
  └────────────────────────┬────────────────────────────────┘
                           │  JMX Metrics
                           ▼
  ┌─────────────────────────────────────────────────────────┐
  │                Monitoring Stack                          │
  │  Prometheus ──▶ Grafana Dashboards                      │
  │  Fluent Bit ──▶ Elasticsearch ──▶ Kibana               │
  │  AlertManager ──▶ Slack / PagerDuty                    │
  └─────────────────────────────────────────────────────────┘
```

### CI/CD Pipeline Flow

```
  Code Push
      │
      ▼
  ┌──────────┐    ┌──────────┐    ┌──────────┐    ┌──────────┐
  │  Lint &   │──▶│ Security │──▶│ Terraform│──▶│  Manual  │
  │ Validate  │   │   Scan   │   │   Plan   │   │ Approval │
  │           │   │(tfsec/   │   │          │   │ (prod)   │
  │           │   │Checkov/  │   │          │   │          │
  │           │   │Trivy)    │   │          │   │          │
  └──────────┘    └──────────┘   └──────────┘   └────┬─────┘
                                                      │
      ┌───────────────────────────────────────────────┘
      ▼
  ┌──────────┐    ┌──────────┐    ┌──────────┐
  │ Terraform│──▶│  Deploy  │──▶│  Smoke   │
  │  Apply   │   │ K8s/Kafka│   │   Test   │
  │          │   │Monitoring│   │          │
  └──────────┘   └──────────┘   └──────────┘
```

## Security Architecture

- **Network**: Default-deny NetworkPolicies, private subnets, NAT egress
- **Identity**: IRSA (AWS), Workload Identity (GCP), Managed Identity (Azure)
- **Encryption**: KMS at rest, TLS in transit, Kafka TLS listeners
- **Access**: RBAC with least privilege, Pod Security Standards (restricted)
- **Secrets**: HashiCorp Vault with K8s auth injector
- **Policy**: OPA/Rego for K8s admission + Terraform plan validation
- **Scanning**: tfsec, Checkov, Trivy in every pipeline run
