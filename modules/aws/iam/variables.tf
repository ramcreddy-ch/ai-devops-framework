variable "project_name" {
  description = "Project name for resource naming"
  type        = string
}

variable "trusted_account_arns" {
  description = "ARNs allowed to assume the admin role"
  type        = list(string)
  default     = []
}

variable "oidc_provider_arn" {
  description = "OIDC provider ARN from EKS"
  type        = string
  default     = ""
}

variable "oidc_provider_url" {
  description = "OIDC provider URL (without https://)"
  type        = string
  default     = ""
}

variable "tags" {
  description = "Tags to apply to all resources"
  type        = map(string)
  default     = {}
}
