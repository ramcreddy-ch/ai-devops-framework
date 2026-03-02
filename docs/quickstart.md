# Quickstart Guide

## Prerequisites

| Tool | Minimum Version | Install |
|------|----------------|---------|
| Python | 3.10+ | [python.org](https://www.python.org/downloads/) |
| Terraform | 1.5+ | [terraform.io](https://www.terraform.io/downloads) |
| kubectl | 1.27+ | [kubernetes.io](https://kubernetes.io/docs/tasks/tools/) |
| Helm | 3.0+ | [helm.sh](https://helm.sh/docs/intro/install/) |
| AWS CLI | 2.0+ | [aws.amazon.com](https://aws.amazon.com/cli/) |

## Step 1: Clone & Install

```bash
git clone https://github.com/ramcreddy-ch/ai-devops-framework.git
cd ai-devops-framework
pip install -r requirements.txt
```

## Step 2: Generate Infrastructure (Option A — Using CLI)

```bash
# Generate a Kafka platform on AWS with GitHub Actions
python devops_engine.py generate \
  --prompt "Create a Kafka cluster on AWS with EKS, monitoring, and GitHub Actions CI/CD" \
  --output ./my-platform

cd ./my-platform
```

## Step 2: Use Directly (Option B — Manual)

```bash
# Skip the generator, use the repo as-is
cd ai-devops-framework
```

## Step 3: Configure Variables

```bash
# Copy example vars and edit for your environment
cp infra/environments/dev.tfvars my-config.tfvars
```

Edit `my-config.tfvars`:

```hcl
project_name = "my-project"
environment  = "dev"
region       = "us-east-1"
# ... customize as needed
```

## Step 4: Deploy Infrastructure

```bash
# Initialize Terraform
make init ENV=dev PROVIDER=aws

# Preview changes
make plan ENV=dev PROVIDER=aws

# Apply infrastructure
make apply ENV=dev PROVIDER=aws
```

## Step 5: Configure kubectl

```bash
# The output will show the exact command
aws eks update-kubeconfig --name my-project-dev --region us-east-1
```

## Step 6: Deploy Kafka

```bash
make deploy-kafka
```

## Step 7: Deploy Monitoring

```bash
make deploy-monitoring
```

## Step 8: Verify

```bash
# Check Kafka
kubectl get kafka,kafkatopic,kafkauser -n kafka

# Check monitoring
kubectl get pods -n monitoring

# Access Grafana (port-forward)
kubectl port-forward svc/prometheus-grafana 3000:80 -n monitoring
# Open http://localhost:3000 (admin / CHANGE_ME)
```

## Using CI/CD Pipelines

### GitHub Actions

1. Set secret `AWS_ROLE_ARN` in your repository settings
2. Push to `main` to trigger the Terraform pipeline
3. Use manual dispatch for K8s deployment

### Jenkins

1. Configure Jenkins with Kubernetes plugin
2. Create a pipeline job pointing to `pipelines/jenkins/Jenkinsfile`
3. Set pipeline parameters and run

### GitLab CI

1. Copy `pipelines/gitlab-ci/.gitlab-ci.yml` to your repo root as `.gitlab-ci.yml`
2. Configure CI/CD variables
3. Pipeline runs on push to main

## Cleanup

```bash
make destroy ENV=dev PROVIDER=aws
```
