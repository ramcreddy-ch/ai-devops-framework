# ============================================================
# AWS SQS — Standard + FIFO with Dead-Letter Queue
# ============================================================

resource "aws_kms_key" "sqs" {
  count               = var.create_kms_key ? 1 : 0
  description         = "KMS key for SQS — ${var.project_name}"
  enable_key_rotation = true
  tags                = var.tags
}

# --- Dead Letter Queue ---
resource "aws_sqs_queue" "dlq" {
  name = var.fifo_queue ? "${var.project_name}-dlq.fifo" : "${var.project_name}-dlq"

  fifo_queue                 = var.fifo_queue
  message_retention_seconds  = 1209600  # 14 days
  kms_master_key_id          = var.create_kms_key ? aws_kms_key.sqs[0].id : null
  kms_data_key_reuse_period_seconds = 300

  tags = merge(var.tags, { Name = "${var.project_name}-dlq" })
}

# --- Main Queue ---
resource "aws_sqs_queue" "main" {
  name = var.fifo_queue ? "${var.project_name}.fifo" : var.project_name

  fifo_queue                  = var.fifo_queue
  content_based_deduplication = var.fifo_queue
  visibility_timeout_seconds  = var.visibility_timeout
  message_retention_seconds   = var.message_retention_seconds
  max_message_size            = var.max_message_size
  delay_seconds               = var.delay_seconds
  receive_wait_time_seconds   = var.receive_wait_time_seconds

  kms_master_key_id          = var.create_kms_key ? aws_kms_key.sqs[0].id : null
  kms_data_key_reuse_period_seconds = 300

  redrive_policy = jsonencode({
    deadLetterTargetArn = aws_sqs_queue.dlq.arn
    maxReceiveCount     = var.max_receive_count
  })

  tags = merge(var.tags, { Name = var.project_name })
}

# --- Queue Policy ---
resource "aws_sqs_queue_policy" "main" {
  queue_url = aws_sqs_queue.main.id

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Sid       = "AllowSameAccountAccess"
        Effect    = "Allow"
        Principal = { AWS = var.allowed_account_ids }
        Action    = ["sqs:SendMessage", "sqs:ReceiveMessage", "sqs:DeleteMessage", "sqs:GetQueueAttributes"]
        Resource  = aws_sqs_queue.main.arn
      }
    ]
  })
}
