# ============================================================
# OPA/Rego Policy — Terraform Security Policies
# ============================================================
package terraform.security

# Deny S3 buckets without encryption
deny[msg] {
  resource := input.resource_changes[_]
  resource.type == "aws_s3_bucket"
  not has_encryption(resource)
  msg := sprintf("S3 bucket '%s' must have encryption enabled", [resource.name])
}

has_encryption(resource) {
  resource.change.after.server_side_encryption_configuration
}

# Deny security groups with 0.0.0.0/0 ingress
deny[msg] {
  resource := input.resource_changes[_]
  resource.type == "aws_security_group"
  ingress := resource.change.after.ingress[_]
  cidr := ingress.cidr_blocks[_]
  cidr == "0.0.0.0/0"
  ingress.from_port != 443
  msg := sprintf("Security group '%s' has open ingress (0.0.0.0/0) on non-HTTPS port", [resource.name])
}

# Deny unencrypted RDS instances
deny[msg] {
  resource := input.resource_changes[_]
  resource.type == "aws_db_instance"
  not resource.change.after.storage_encrypted
  msg := sprintf("RDS instance '%s' must have storage encryption enabled", [resource.name])
}

# Deny EKS clusters without logging
deny[msg] {
  resource := input.resource_changes[_]
  resource.type == "aws_eks_cluster"
  count(resource.change.after.enabled_cluster_log_types) == 0
  msg := sprintf("EKS cluster '%s' must have logging enabled", [resource.name])
}
