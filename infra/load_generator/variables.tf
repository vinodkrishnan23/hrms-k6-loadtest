# AWS Region Configuration
variable "aws_region" {
  description = "AWS region for the EC2 instance"
  type        = string
  default     = "ap-south-1"
}

# Network Configuration
variable "vpc_name" {
  description = "Name tag of the VPC to use for EC2 instance"
  type        = string
  default     = "vk-vpc"
}

variable "subnet_availability_zone" {
  description = "Availability zone for the subnet selection"
  type        = string
  default     = "ap-south-1a"
}

variable "security_group_name" {
  description = "Name of the existing security group"
  type        = string
  default     = "vk-ec2-sg"
}

# EC2 Instance Configuration
variable "instance_type" {
  description = "EC2 instance type for the stress test server"
  type        = string
  default     = "c5a.16xlarge"
  
  validation {
    condition = contains([
      "c5.large", "c5.xlarge", "c5.2xlarge", "c5.4xlarge", "c5.9xlarge", "c5.12xlarge", "c5.18xlarge", "c5.24xlarge",
      "c5a.large", "c5a.xlarge", "c5a.2xlarge", "c5a.4xlarge", "c5a.8xlarge", "c5a.12xlarge", "c5a.16xlarge", "c5a.24xlarge",
      "c5n.large", "c5n.xlarge", "c5n.2xlarge", "c5n.4xlarge", "c5n.9xlarge", "c5n.18xlarge",
      "m5.large", "m5.xlarge", "m5.2xlarge", "m5.4xlarge", "m5.8xlarge", "m5.12xlarge", "m5.16xlarge", "m5.24xlarge"
    ], var.instance_type)
    error_message = "Instance type must be a valid compute-optimized or general-purpose instance type."
  }
}

variable "ssh_key_name" {
  description = "The name of the EC2 Key Pair to use for SSH access."
  type        = string
  # No default value - must be provided via terraform.tfvars or -var flag
}

variable "ssh_private_key_path" {
  description = "Path to the private key file for SSH access"
  type        = string
  default     = "~/.ssh/id_rsa" # <-- IMPORTANT: Change this to your private key path
}

variable "volume_size" {
  description = "Root volume size in GB"
  type        = number
  default     = 200
  
  validation {
    condition     = var.volume_size >= 20 && var.volume_size <= 1000
    error_message = "Volume size must be between 20 GB and 1000 GB."
  }
}

variable "volume_type" {
  description = "EBS volume type"
  type        = string
  default     = "gp3"
  
  validation {
    condition = contains([
      "gp2", "gp3", "io1", "io2", "sc1", "st1"
    ], var.volume_type)
    error_message = "Volume type must be one of: gp2, gp3, io1, io2, sc1, st1."
  }
}

# Tags Configuration
variable "purpose" {
  description = "Purpose tag for the EC2 instance"
  type        = string
  default     = "opportunity"
}

variable "expire_on" {
  description = "Expiration date tag (YYYY-MM-DD format)"
  type        = string
  default     = "2025-12-31"
}

variable "owner" {
  description = "Owner tag for the EC2 instance"
  type        = string
  default     = "vinod.krishnan"
}

variable "instance_name" {
  description = "Name tag for the EC2 instance"
  type        = string
  default     = "vk-indmoney-k6"
}