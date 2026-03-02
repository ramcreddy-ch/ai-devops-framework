# Modules Reference

## AWS Modules

### modules/aws/vpc

| Input | Type | Default | Description |
|-------|------|---------|-------------|
| `project_name` | string | — | Project name for resource naming |
| `vpc_cidr` | string | `10.0.0.0/16` | VPC CIDR block |
| `public_subnet_cidrs` | list(string) | 3 subnets | Public subnet CIDRs |
| `private_subnet_cidrs` | list(string) | 3 subnets | Private subnet CIDRs |
| `cluster_name` | string | `""` | EKS cluster name for tagging |
| `single_nat_gateway` | bool | `false` | Use single NAT (cost saving) |
| `enable_flow_logs` | bool | `true` | Enable VPC flow logs |

| Output | Description |
|--------|-------------|
| `vpc_id` | VPC identifier |
| `public_subnet_ids` | Public subnet identifiers |
| `private_subnet_ids` | Private subnet identifiers |
| `nat_gateway_ips` | NAT gateway elastic IPs |

### modules/aws/eks

| Input | Type | Default | Description |
|-------|------|---------|-------------|
| `cluster_name` | string | — | EKS cluster name |
| `kubernetes_version` | string | `1.29` | K8s version |
| `vpc_id` | string | — | VPC to deploy into |
| `node_groups` | map(object) | system pool | Node group definitions |

| Output | Description |
|--------|-------------|
| `cluster_endpoint` | API server endpoint |
| `cluster_ca_certificate` | CA cert (base64) |
| `oidc_provider_arn` | IRSA OIDC provider ARN |

### modules/aws/msk

| Input | Type | Default | Description |
|-------|------|---------|-------------|
| `cluster_name` | string | — | MSK cluster name |
| `kafka_version` | string | `3.6.0` | Kafka version |
| `broker_count` | number | `3` | Number of brokers |
| `broker_instance_type` | string | `kafka.m5.large` | Broker size |
| `broker_ebs_volume_size` | number | `500` | EBS volume GB |

| Output | Description |
|--------|-------------|
| `bootstrap_brokers_tls` | TLS broker endpoints |
| `zookeeper_connect_string` | ZK connection string |

### modules/aws/iam

Creates platform-admin, cicd-pipeline, monitoring, and kafka-client IAM roles.

### modules/aws/s3

Creates Terraform state bucket (versioned, encrypted), DynamoDB lock table, and logging bucket with lifecycle policies.

---

## GCP Modules

### modules/gcp/vpc

VPC with private subnets, secondary ranges for GKE pods/services, Cloud NAT, and firewall rules.

### modules/gcp/gke

GKE cluster with private nodes, Workload Identity, Calico, managed Prometheus, shielded nodes, and configurable node pools.

### modules/gcp/iam

Service accounts for platform, CI/CD, and monitoring with appropriate role bindings.

---

## Azure Modules

### modules/azure/vnet

VNet with private/public subnets, NSGs, NAT Gateway, and service endpoints.

### modules/azure/aks

AKS cluster with Azure AD RBAC, Calico CNI, Key Vault CSI driver, system/kafka/monitoring node pools, and maintenance windows.

### modules/azure/iam

User-assigned managed identities for platform and CI/CD with Contributor and AcrPush role assignments.
