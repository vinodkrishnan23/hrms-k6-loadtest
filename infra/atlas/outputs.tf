# MongoDB Atlas Cluster Outputs

output "project_id" {
  description = "The MongoDB Atlas Project ID"
  value       = local.project_id
}

output "cluster_name" {
  description = "Name of the created cluster"
  value       = local.project_id != null ? mongodbatlas_cluster.m50_cluster[0].name : "Project not found"
}

output "cluster_connection_string" {
  description = "Standard connection string for the cluster"
  value       = local.project_id != null ? mongodbatlas_cluster.m50_cluster[0].connection_strings[0].standard : "Project not found"
  sensitive   = true
}

output "cluster_srv_connection_string" {
  description = "SRV connection string for the cluster"
  value       = local.project_id != null ? mongodbatlas_cluster.m50_cluster[0].connection_strings[0].standard_srv : "Project not found"
  sensitive   = true
}

output "cluster_state" {
  description = "Current state of the cluster"
  value       = local.project_id != null ? mongodbatlas_cluster.m50_cluster[0].state_name : "Project not found"
}

output "mongo_uri" {
  description = "MongoDB URI for applications (with credentials)"
  value       = local.project_id != null ? replace(mongodbatlas_cluster.m50_cluster[0].connection_strings[0].standard_srv, "mongodb+srv://", "mongodb+srv://${var.admin_username}:${var.admin_password}@") : "Project not found"
  sensitive   = true
}

output "mongo_uri_standard" {
  description = "MongoDB standard URI for applications (with credentials)"
  value       = local.project_id != null ? replace(mongodbatlas_cluster.m50_cluster[0].connection_strings[0].standard, "mongodb://", "mongodb://${var.admin_username}:${var.admin_password}@") : "Project not found"
  sensitive   = true
}

output "cluster_endpoint" {
  description = "MongoDB Atlas cluster endpoint"
  value       = local.project_id != null ? mongodbatlas_cluster.m50_cluster[0].connection_strings[0].standard : "Project not found"
  sensitive   = true
}

output "cluster_id" {
  description = "MongoDB Atlas cluster ID"
  value       = local.project_id != null ? mongodbatlas_cluster.m50_cluster[0].cluster_id : "Project not found"
}

output "instance_size" {
  description = "MongoDB Atlas instance size"
  value       = local.project_id != null ? mongodbatlas_cluster.m50_cluster[0].provider_instance_size_name : "Project not found"
}

output "disk_size_gb" {
  description = "MongoDB Atlas disk size in GB"
  value       = local.project_id != null ? mongodbatlas_cluster.m50_cluster[0].disk_size_gb : 0
}

output "mongo_db_version" {
  description = "MongoDB version"
  value       = local.project_id != null ? mongodbatlas_cluster.m50_cluster[0].mongo_db_version : "Project not found"
}

output "admin_username" {
  description = "Admin username for database access"
  value       = var.admin_username
}

output "cluster_region" {
  description = "MongoDB Atlas cluster region"
  value       = var.region
}