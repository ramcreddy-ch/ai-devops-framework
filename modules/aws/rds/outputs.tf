output "endpoint" { value = aws_db_instance.primary.endpoint }
output "address" { value = aws_db_instance.primary.address }
output "port" { value = aws_db_instance.primary.port }
output "database_name" { value = aws_db_instance.primary.db_name }
output "replica_endpoints" { value = aws_db_instance.replica[*].endpoint }
output "security_group_id" { value = aws_security_group.rds.id }
