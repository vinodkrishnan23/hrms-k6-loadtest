# MongoDB Atlas Terraform Configuration

This directory contains Terraform configuration for creating and managing MongoDB Atlas clusters.

## File Structure

- **`main.tf`** - Main resource configurations (cluster, database user, network access)
- **`variables.tf`** - All input variables with descriptions, defaults, and validations
- **`outputs.tf`** - All output values including connection strings
- **`terraform.tfvars`** - Your specific configuration values (not committed to git)

## Key Features

- **M50 Cluster Configuration** - Configurable instance size with auto-scaling
- **Advanced Configuration** - Oplog size, TLS settings, JavaScript execution
- **Auto-scaling** - Compute and disk auto-scaling with configurable bounds
- **Network Access** - Configurable IP access list
- **Database User** - Admin user with configurable credentials
- **Multiple Connection Strings** - Standard, SRV, and URI formats with credentials

## Important Outputs

### Connection Strings
- `cluster_connection_string` - Standard MongoDB connection string
- `cluster_srv_connection_string` - SRV connection string 
- `mongo_uri` - Complete URI with credentials (SRV format)
- `mongo_uri_standard` - Complete URI with credentials (standard format)

### Cluster Information
- `cluster_name` - Name of the created cluster
- `cluster_state` - Current cluster state
- `instance_size` - Current instance size
- `disk_size_gb` - Current disk size in GB
- `mongo_db_version` - MongoDB version

## Usage

1. **Configure your values in `terraform.tfvars`:**
   ```hcl
   atlas_public_key  = "your-public-key"
   atlas_private_key = "your-private-key"
   atlas_project_id  = "your-project-id"
   cluster_name      = "your-cluster-name"
   admin_password    = "your-secure-password"
   ```

2. **Initialize and apply:**
   ```bash
   terraform init
   terraform plan
   terraform apply
   ```

3. **Get connection strings:**
   ```bash
   terraform output cluster_srv_connection_string
   terraform output mongo_uri
   ```

## Configuration Variables

### Required
- `atlas_public_key` - MongoDB Atlas Public API Key
- `atlas_private_key` - MongoDB Atlas Private API Key  
- `atlas_project_id` - MongoDB Atlas Project ID

### Optional (with defaults)
- `cluster_name` - Cluster name (default: "vinod-m50-cluster")
- `provider_instance_size_name` - Instance size (default: "M50")
- `region` - AWS region (default: "AP_SOUTH_1")
- `disk_size_gb` - Storage size (default: 4096 GB)
- `admin_username` - Admin username (default: "adminroot")
- `admin_password` - Admin password (default: "SecurePassword123!")

See `variables.tf` for all available configuration options.