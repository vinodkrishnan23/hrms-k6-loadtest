# MongoDB Atlas API Configuration
variable "atlas_public_key" {
  description = "MongoDB Atlas Public API Key"
  type        = string
  sensitive   = true
}

variable "atlas_private_key" {
  description = "MongoDB Atlas Private API Key"
  type        = string
  sensitive   = true
}

variable "atlas_project_id" {
  description = "MongoDB Atlas Project ID (you can find this in Atlas console)"
  type        = string
  default     = ""
}

# Cluster Configuration
variable "cluster_name" {
  description = "Name of the MongoDB Atlas cluster"
  type        = string
  default     = "vinod-m50-cluster"
}

variable "region" {
  description = "AWS region for the cluster"
  type        = string
  default     = "AP_SOUTH_1"
}

variable "mongo_db_major_version" {
  description = "MongoDB major version"
  type        = string
  default     = "8.0"
}

variable "provider_instance_size_name" {
  description = "MongoDB Atlas instance size"
  type        = string
  default     = "M50"
  
  validation {
    condition = contains([
      "M10", "M20", "M30", "M40", "M50", "M60", "M80", "M140", "M200", "M300"
    ], var.provider_instance_size_name)
    error_message = "Instance size must be a valid MongoDB Atlas cluster tier."
  }
}

# Storage Configuration
variable "disk_size_gb" {
  description = "Storage size in GB"
  type        = number
  default     = 4096
  
  validation {
    condition     = var.disk_size_gb >= 10 && var.disk_size_gb <= 16384
    error_message = "Disk size must be between 10 GB and 16384 GB (16 TB)."
  }
}

# Auto-scaling Configuration
variable "auto_scaling_disk_gb_enabled" {
  description = "Enable disk auto-scaling"
  type        = bool
  default     = true
}

variable "auto_scaling_compute_enabled" {
  description = "Enable compute auto-scaling"
  type        = bool
  default     = true
}

variable "auto_scaling_compute_scale_down_enabled" {
  description = "Enable compute scale-down"
  type        = bool
  default     = true
}

variable "provider_auto_scaling_compute_min_instance_size" {
  description = "Minimum instance size for auto-scaling"
  type        = string
  default     = "M40"
}

variable "provider_auto_scaling_compute_max_instance_size" {
  description = "Maximum instance size for auto-scaling"
  type        = string
  default     = "M80"
}

# Advanced Configuration
variable "oplog_size_mb" {
  description = "Oplog size in MB"
  type        = number
  default     = 2048
  
  validation {
    condition     = var.oplog_size_mb >= 990
    error_message = "Oplog size must be at least 990 MB."
  }
}

variable "javascript_enabled" {
  description = "Enable JavaScript execution"
  type        = bool
  default     = true
}

variable "minimum_enabled_tls_protocol" {
  description = "Minimum enabled TLS protocol version"
  type        = string
  default     = "TLS1_2"
  
  validation {
    condition = contains([
      "TLS1_0", "TLS1_1", "TLS1_2", "TLS1_3"
    ], var.minimum_enabled_tls_protocol)
    error_message = "TLS protocol must be one of: TLS1_0, TLS1_1, TLS1_2, TLS1_3."
  }
}

variable "no_table_scan" {
  description = "Disable table scans"
  type        = bool
  default     = false
}

# Database User Configuration
variable "admin_username" {
  description = "Username for the admin database user"
  type        = string
  default     = "adminroot"
}

variable "admin_password" {
  description = "Password for the admin database user"
  type        = string
  sensitive   = true
  default     = "SecurePassword123!"
}

# Tags Configuration
variable "pause_from_date" {
  description = "Date to pause cluster from (YYYY-MM-DD format)"
  type        = string
  default     = "2025-12-31"
}