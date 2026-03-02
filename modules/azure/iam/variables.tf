variable "project_name" { type = string }
variable "location" { type = string; default = "East US" }
variable "resource_group_name" { type = string }
variable "resource_group_id" { type = string }
variable "acr_id" { type = string; default = "" }
variable "tags" { type = map(string); default = {} }
