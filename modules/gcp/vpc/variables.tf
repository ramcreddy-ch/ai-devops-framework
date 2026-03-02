variable "project_name" {
  type = string
}

variable "gcp_project_id" {
  type = string
}

variable "region" {
  type    = string
  default = "us-central1"
}

variable "private_subnet_cidrs" {
  type    = list(string)
  default = ["10.0.0.0/20", "10.0.16.0/20"]
}

variable "subnet_regions" {
  type    = list(string)
  default = ["us-central1", "us-central1"]
}

variable "pod_cidr_ranges" {
  type    = list(string)
  default = ["10.4.0.0/14", "10.8.0.0/14"]
}

variable "service_cidr_ranges" {
  type    = list(string)
  default = ["10.0.32.0/20", "10.0.48.0/20"]
}

variable "tags" {
  type    = map(string)
  default = {}
}
