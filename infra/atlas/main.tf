# MongoDB Atlas Terraform Configuration
# This script creates an M50 cluster in an existing MongoDB Atlas project
# Assumes VPC Peering is enabled in the Atlas project (no IP whitelisting)

terraform {
  required_version = ">= 1.0"
  required_providers {
    mongodbatlas = {
      source  = "mongodb/mongodbatlas"
      version = "~> 1.0"
    }
    null = {
      source  = "hashicorp/null"
      version = "~> 3.0"
    }
  }
}

# Configure the MongoDB Atlas Provider
provider "mongodbatlas" {
  public_key  = var.atlas_public_key
  private_key = var.atlas_private_key
}

# Use direct project ID instead of data source lookup to avoid timeout issues
locals {
  project_id = var.atlas_project_id != "" ? var.atlas_project_id : null
}

# Create M50 MongoDB Atlas Cluster
resource "mongodbatlas_cluster" "m50_cluster" {
  count      = local.project_id != null ? 1 : 0
  project_id = local.project_id
  name       = var.cluster_name

  # Cluster Configuration
  cluster_type   = "REPLICASET"
  cloud_backup   = true
  mongo_db_major_version = var.mongo_db_major_version
  
  # Storage Configuration
  disk_size_gb = var.disk_size_gb

  # Provider Settings - AWS
  provider_name               = "AWS"
  provider_instance_size_name = var.provider_instance_size_name
  provider_region_name        = var.region

  # Auto-scaling Configuration
  auto_scaling_disk_gb_enabled = var.auto_scaling_disk_gb_enabled
  auto_scaling_compute_enabled = var.auto_scaling_compute_enabled
  auto_scaling_compute_scale_down_enabled = var.auto_scaling_compute_scale_down_enabled
  
  # Compute Auto-scaling Bounds
  provider_auto_scaling_compute_min_instance_size = var.provider_auto_scaling_compute_min_instance_size
  provider_auto_scaling_compute_max_instance_size = var.provider_auto_scaling_compute_max_instance_size

  # Tags
  tags {
    key   = "pauseFrom"
    value = var.pause_from_date
  }

  # Advanced Configuration
  advanced_configuration {
    javascript_enabled                   = var.javascript_enabled
    minimum_enabled_tls_protocol         = var.minimum_enabled_tls_protocol
    no_table_scan                       = var.no_table_scan
    oplog_size_mb                       = var.oplog_size_mb
    # Note: Oplog retention hours may need to be configured via Atlas UI or API
    # as it's not directly supported in current Terraform provider version
  }

  # Lifecycle management - Remove disk_size_gb from ignore_changes since we want to manage it
  lifecycle {
    ignore_changes = [
      # disk_size_gb removed from ignore_changes so we can set it explicitly
    ]
  }
}

# Configure oplog retention via Atlas API (workaround for Terraform provider limitation)
resource "null_resource" "set_oplog_retention" {
  count = local.project_id != null ? 1 : 0
  
  provisioner "local-exec" {
    command = <<-EOT
      curl -u "${var.atlas_public_key}:${var.atlas_private_key}" \
        -X PATCH \
        -H "Content-Type: application/json" \
        -d '{"processArgs": {"minimumOplogRetentionHours": 2}}' \
        "https://cloud.mongodb.com/api/atlas/v1.0/groups/${local.project_id}/clusters/${var.cluster_name}/processArgs"
    EOT
  }

  depends_on = [mongodbatlas_cluster.m50_cluster]
}

# Database User for the cluster
resource "mongodbatlas_database_user" "admin_user" {
  count              = local.project_id != null ? 1 : 0
  username           = var.admin_username
  password           = var.admin_password
  project_id         = local.project_id
  auth_database_name = "admin"

  roles {
    role_name     = "atlasAdmin"
    database_name = "admin"
  }

  depends_on = [mongodbatlas_cluster.m50_cluster]
}

