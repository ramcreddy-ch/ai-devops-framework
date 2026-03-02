output "platform_admin_role_arn" {
  description = "Platform admin role ARN"
  value       = aws_iam_role.platform_admin.arn
}

output "cicd_pipeline_role_arn" {
  description = "CI/CD pipeline role ARN"
  value       = aws_iam_role.cicd_pipeline.arn
}

output "monitoring_role_arn" {
  description = "Monitoring role ARN"
  value       = aws_iam_role.monitoring.arn
}

output "kafka_client_role_arn" {
  description = "Kafka client role ARN"
  value       = aws_iam_role.kafka_client.arn
}
