variable "aws_region" {
  description = "AWS region"
  type        = string
  default     = "us-east-1"
}

variable "cluster_name" {
  description = "DocumentDB cluster name"
  type        = string
  default     = "hrms-docdb"
}

variable "master_username" {
  description = "Master username for DocumentDB"
  type        = string
  default     = "docdbadmin"
}

variable "master_password" {
  description = "Master password for DocumentDB cluster"
  type        = string
  sensitive   = true
}

variable "instance_class" {
  description = "DocumentDB instance class - Memory optimized"
  type        = string
  default     = "db.r6g.large"
  
  validation {
    condition = contains([
      "db.r6g.large",
      "db.r6g.xlarge", 
      "db.r6g.2xlarge",
      "db.r6g.4xlarge",
      "db.r6g.8xlarge",
      "db.r6g.12xlarge",
      "db.r6g.16xlarge"
    ], var.instance_class)
    error_message = "Instance class must be a memory optimized class (db.r6g.*)."
  }
}

variable "replica_count" {
  description = "Number of regular replica instances for DocumentDB cluster"
  type        = number
  default     = 0
  
  validation {
    condition     = var.replica_count >= 0 && var.replica_count <= 15
    error_message = "Replica count must be between 0 and 15."
  }
}

# Network Configuration - Using Existing Infrastructure
variable "vpc_id" {
  description = "Existing VPC ID to deploy DocumentDB in"
  type        = string
}

variable "docdb_subnet_group_name" {
  description = "Existing DocumentDB subnet group name"
  type        = string
}

variable "security_group_ids" {
  description = "List of existing security group IDs for DocumentDB"
  type        = list(string)
  
  validation {
    condition     = length(var.security_group_ids) >= 1
    error_message = "At least 1 security group ID is required."
  }
}

# Tags Configuration
variable "owner" {
  description = "Owner of the DocumentDB resources"
  type        = string
}

variable "expire_on" {
  description = "Expiration date for the DocumentDB resources (e.g., 2024-12-31)"
  type        = string
}

variable "purpose" {
  description = "Purpose of the DocumentDB resources"
  type        = string
}