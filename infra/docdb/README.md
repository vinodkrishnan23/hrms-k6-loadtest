# DocumentDB Terraform Deployment

## Prerequisites
- Existing VPC
- Existing DocumentDB subnet group (with subnets in different AZs)
- Existing security group(s) allowing DocumentDB access
- Appropriate permissions to create DocumentDB resources

## Configuration

**Required**: Edit `terraform.tfvars` and specify your existing infrastructure:
```hcl
vpc_id                  = "vpc-0123456789abcdef0"        # Your VPC ID
docdb_subnet_group_name = "my-existing-subnet-group"     # Your DocumentDB subnet group
security_group_ids      = ["sg-abc123456"]               # Your security group IDs
instance_class          = "db.r6g.large"                 # Memory optimized (default)
```

## Quick Start

1. **Edit `terraform.tfvars` with your VPC and subnet IDs**
2. **Initialize Terraform:**
   ```bash
   terraform init
   ```
3. **Plan the deployment:**
   ```bash
   terraform plan
   ```
4. **Apply the configuration:**
   ```bash
   terraform apply
   ```

## What gets created:
- DocumentDB cluster with 1 memory optimized instance (db.r6g.large)
- Amazon DocumentDB Standard storage configuration
- Self-managed authentication
- 1-day backup retention
- Secrets Manager entry for credentials

## Configuration Details:
- **Instance Class**: Memory optimized (db.r6g.large by default)
- **Storage**: Amazon DocumentDB Standard (default)
- **Authentication**: Self-managed (default)
- **Backup**: Enabled with 1-day retention
- **Network**: Uses your existing VPC, subnet group, and security groups

## Requirements:
- VPC must have DNS hostnames and DNS resolution enabled
- DocumentDB subnet group must already exist with subnets in different AZs
- Security groups must allow DocumentDB access (port 27017)
- Subnets should be private (no direct internet access required)

## Get connection info:
```bash
terraform output
```

## Get password:
```bash
aws secretsmanager get-secret-value --secret-id hrms-docdb-credentials --query SecretString --output text | jq -r .password
```

## Connect to DocumentDB:
```bash
# Download certificate first
wget https://truststore.pki.rds.amazonaws.com/global/global-bundle.pem

# Connect
mongosh --host <endpoint>:27017 --username docdbadmin --authenticationDatabase admin --tls --tlsCAFile global-bundle.pem --tlsAllowInvalidHostnames
```

## Cleanup:
```bash
terraform destroy
```
