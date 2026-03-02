# Security Policy

## Reporting Vulnerabilities

Please report security vulnerabilities by opening a private security advisory in this repository.

## Security Controls

| Control | Tool | Integration |
|---------|------|------------|
| Terraform scanning | tfsec, Checkov | CI/CD pipeline |
| Container image scanning | Trivy | Docker build pipeline |
| Policy-as-Code | OPA/Rego | Admission controller + CI |
| Secret management | HashiCorp Vault | K8s injector |
| SAST | Semgrep | CI/CD pipeline |
| Network segmentation | K8s NetworkPolicy | Cluster |
| Pod security | PSA (restricted) | Namespace labels |
| IAM | Least privilege IRSA | Terraform |
| Encryption at rest | KMS | AWS/GCP/Azure |
| Encryption in transit | TLS | Kafka, K8s, ALB |

## Compliance

Infrastructure follows CIS benchmarks for:

- AWS CIS Benchmark 1.5
- Kubernetes CIS Benchmark 1.8
- Docker CIS Benchmark 1.5
