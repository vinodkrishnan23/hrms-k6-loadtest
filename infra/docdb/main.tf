# AWS DocumentDB Cluster Terraform Configuration
# Creates DocumentDB cluster using existing VPC, subnet group, and security groups
# - Memory optimized instance (configurable via variable, default: db.r6g.large)  
# - Configurable replica instances (0-15, default: 0)
# - Amazon DocumentDB Standard storage
# - Self-managed authentication (no AWS Secrets Manager)
# - 1-day backup retention

terraform {
  required_version = ">= 1.0"
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
    random = {
      source  = "hashicorp/random"
      version = "~> 3.1"
    }
  }
}

provider "aws" {
  region = var.aws_region
}

# Data source for existing VPC
data "aws_vpc" "existing" {
  id = var.vpc_id
}

# Data source for existing security groups
data "aws_security_group" "existing" {
  count = length(var.security_group_ids)
  id    = var.security_group_ids[count.index]
}

# Local values
locals {
  vpc_id            = var.vpc_id
  security_group_ids = var.security_group_ids
}

# No new security groups - using existing ones provided by user

# DocumentDB Cluster
resource "aws_docdb_cluster" "main" {
  cluster_identifier     = var.cluster_name
  engine                = "docdb"
  master_username       = var.master_username
  master_password       = var.master_password
  
  # Backup Configuration - 1 day retention
  backup_retention_period = 1
  preferred_backup_window = "07:00-09:00"
  skip_final_snapshot    = true
  
  # Network Configuration - Using existing resources
  db_subnet_group_name   = var.docdb_subnet_group_name
  vpc_security_group_ids = local.security_group_ids
  
  # Storage Configuration - Amazon DocumentDB Standard
  storage_encrypted = true
  storage_type     = "standard"
  
  # Authentication - Self managed (default)
  
  tags = {
    Name       = var.cluster_name
    owner      = var.owner
    expire-on  = var.expire_on
    purpose    = var.purpose
  }
}

# DocumentDB Primary Instance
resource "aws_docdb_cluster_instance" "primary" {
  identifier         = "${var.cluster_name}-primary"
  cluster_identifier = aws_docdb_cluster.main.cluster_identifier
  instance_class     = var.instance_class

  tags = {
    Name       = "${var.cluster_name}-primary"
    owner      = var.owner
    expire-on  = var.expire_on
    purpose    = var.purpose
  }
}

# DocumentDB Replica Instances
resource "aws_docdb_cluster_instance" "replica" {
  count              = var.replica_count
  identifier         = "${var.cluster_name}-replica-${count.index + 1}"
  cluster_identifier = aws_docdb_cluster.main.cluster_identifier
  instance_class     = var.instance_class

  tags = {
    Name       = "${var.cluster_name}-replica-${count.index + 1}"
    owner      = var.owner
    expire-on  = var.expire_on
    purpose    = var.purpose
  }
}