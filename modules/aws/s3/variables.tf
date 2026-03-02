variable "project_name" {
  description = "Project name for resource naming"
  type        = string
}

variable "account_id" {
  description = "AWS account ID for unique bucket naming"
  type        = string
}

variable "tags" {
  description = "Tags to apply to all resources"
  type        = map(string)
  default     = {}
}
