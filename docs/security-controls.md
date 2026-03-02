# Security Controls Documentation

## Defense-in-Depth Strategy

This framework implements security at every layer:

```
  ┌──────────────────────────────────────────────┐
  │          CI/CD Pipeline Security              │
  │   tfsec │ Checkov │ Trivy │ Semgrep          │
  ├──────────────────────────────────────────────┤
  │          Infrastructure Security              │
  │   KMS Encryption │ VPC Isolation │ IAM       │
  ├──────────────────────────────────────────────┤
  │          Kubernetes Security                  │
  │   RBAC │ NetworkPolicy │ PSA │ OPA           │
  ├──────────────────────────────────────────────┤
  │          Application Security                 │
  │   TLS │ Vault Secrets │ ACLs │ mTLS          │
  ├──────────────────────────────────────────────┤
  │          Monitoring & Detection               │
  │   Prometheus │ Grafana │ ELK │ Alerts        │
  └──────────────────────────────────────────────┘
```

## Pre-Deploy Controls

| Tool | What it Checks | Integration |
|------|---------------|-------------|
| **tfsec** | Terraform misconfigurations | CI pipeline, `make security-scan` |
| **Checkov** | CIS benchmarks, best practices | CI pipeline |
| **Trivy** | Container vulnerabilities, IaC misconfigs | Docker build, CI pipeline |
| **OPA/Rego** | Custom Terraform plan policies | `conftest test` in CI |

## Runtime Controls

| Control | Implementation |
|---------|---------------|
| **Pod Security** | PSA labels (restricted) on namespaces |
| **RBAC** | Least-privilege ClusterRoles and RoleBindings |
| **Network Segmentation** | Default-deny NetworkPolicies with selective allow |
| **Secret Management** | Vault Agent Injector, IRSA-based auth |
| **Image Policy** | OPA policy restricting to approved registries |
| **Resource Limits** | OPA policy + LimitRange/ResourceQuota |

## OPA Policies

| Policy | File | Purpose |
|--------|------|---------|
| Resource Limits | `require-resource-limits.rego` | All containers must have CPU/memory limits |
| No Privileged | `deny-privileged.rego` | Block privileged, root, and escalation |
| Registry Allowlist | `approved-registries.rego` | Only approved registries |
| Terraform Security | `terraform-security.rego` | S3 encryption, SG rules, EKS logging |

## Vault Integration

Secrets are injected via Vault Agent sidecar:

1. Vault authenticates via Kubernetes auth method
2. Policies grant access to specific secret paths
3. Secrets rendered as files in pod containers
4. Automatic rotation via Vault CSI driver

## Encryption

| Layer | At Rest | In Transit |
|-------|---------|-----------|
| Terraform State | S3 SSE-KMS | HTTPS |
| EKS Secrets | KMS | TLS |
| Kafka Data | EBS encryption | TLS listeners |
| Elasticsearch | Volume encryption | TLS |
