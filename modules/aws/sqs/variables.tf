variable "project_name" { type = string }
variable "fifo_queue" { type = bool; default = false }
variable "visibility_timeout" { type = number; default = 30 }
variable "message_retention_seconds" { type = number; default = 345600 }
variable "max_message_size" { type = number; default = 262144 }
variable "delay_seconds" { type = number; default = 0 }
variable "receive_wait_time_seconds" { type = number; default = 10 }
variable "max_receive_count" { type = number; default = 5 }
variable "create_kms_key" { type = bool; default = true }
variable "allowed_account_ids" { type = list(string); default = ["*"] }
variable "tags" { type = map(string); default = {} }
