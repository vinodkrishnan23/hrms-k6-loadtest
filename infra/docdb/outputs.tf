# DocumentDB cluster outputs
output "docdb_cluster_endpoint" {
  description = "DocumentDB cluster endpoint"
  value       = aws_docdb_cluster.main.endpoint
}

output "docdb_cluster_port" {
  description = "DocumentDB cluster port"
  value       = aws_docdb_cluster.main.port
}

output "docdb_master_username" {
  description = "DocumentDB master username"
  value       = aws_docdb_cluster.main.master_username
  sensitive   = true
}

output "vpc_id" {
  description = "VPC ID"
  value       = var.vpc_id
}

output "security_group_ids" {
  description = "Security Group IDs"
  value       = var.security_group_ids
}

output "docdb_subnet_group_name" {
  description = "DocumentDB subnet group name"
  value       = var.docdb_subnet_group_name
}

output "primary_instance_id" {
  description = "Primary DocumentDB instance identifier"
  value       = aws_docdb_cluster_instance.primary.id
}

output "replica_instance_ids" {
  description = "Replica DocumentDB instance identifiers"
  value       = aws_docdb_cluster_instance.replica[*].id
}

output "total_instances" {
  description = "Total number of DocumentDB instances (primary + replicas)"
  value       = 1 + var.replica_count
}

output "connection_string" {
  description = "DocumentDB connection string (without password)"
  value       = "mongodb://${var.master_username}@${aws_docdb_cluster.main.endpoint}:${aws_docdb_cluster.main.port}/?ssl=true&ssl_ca_certs=rds-ca-2019-root.pem&replicaSet=rs0&readPreference=secondaryPreferred&retryWrites=false"
  sensitive   = true
}