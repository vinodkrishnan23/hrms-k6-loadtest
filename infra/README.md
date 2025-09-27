# Terraform Configuration Samples

This directory contains sample Terraform variable files (`.tfvars.sample`) that can be safely committed to version control. These files serve as templates for creating your actual `terraform.tfvars` files.

## 🔧 How to Use Sample Files

### 1. Copy the Sample File
```bash
# For DocumentDB
cp infra/docdb/terraform.tfvars.sample infra/docdb/terraform.tfvars

# For Atlas
cp infra/atlas/terraform.tfvars.sample infra/atlas/terraform.tfvars

# For Load Generator
cp infra/load_generator/terraform.tfvars.sample infra/load_generator/terraform.tfvars
```

### 2. Customize Your Values
Edit the copied `terraform.tfvars` files and replace placeholder values with your actual configuration.

## 📁 Available Sample Configurations

### 🗄️ DocumentDB (`infra/docdb/terraform.tfvars.sample`)
Sample configuration for Amazon DocumentDB cluster setup:
- AWS region and VPC configuration
- DocumentDB cluster settings
- Security groups and networking
- Replica configuration
- Tags and metadata

**Key values to change:**
- `vpc_id`: Your actual VPC ID
- `docdb_subnet_group_name`: Your DocumentDB subnet group
- `security_group_ids`: Your security group IDs
- `master_password`: Your secure password

### 🍃 Atlas (`infra/atlas/terraform.tfvars.sample`)
Sample configuration for MongoDB Atlas cluster setup:
- Atlas API credentials
- Cluster configuration (size, region, version)
- Auto-scaling settings
- Database user configuration
- Advanced MongoDB settings

**Key values to change:**
- `atlas_public_key`: Your Atlas Public API Key
- `atlas_private_key`: Your Atlas Private API Key
- `atlas_project_id`: Your Atlas Project ID
- `admin_password`: Your secure password

### 🚀 Load Generator (`infra/load_generator/terraform.tfvars.sample`)
Sample configuration for EC2 load testing instance:
- AWS region and networking
- EC2 instance configuration
- Storage settings
- Tags and metadata

**Key values to change:**
- `vpc_name`: Your VPC name tag
- `security_group_name`: Your security group name
- `ssh_key_name`: Your EC2 key pair name
- `owner`: Your name/email

## 🔒 Security Notes

### ✅ Safe to Commit (Sample Files)
- `*.tfvars.sample` - Template files with placeholder values
- `*.tfvars.example` - Example configurations

### ❌ Never Commit (Actual Files)
- `terraform.tfvars` - Contains your actual credentials and configuration
- `*.tfvars` - May contain sensitive data
- `*.tfstate` - Contains infrastructure state and secrets

## 🛡️ Best Practices

### 1. **Use Strong Passwords**
```bash
# Generate a secure password
openssl rand -base64 32
```

### 2. **Validate Your Configuration**
```bash
# After copying and editing your terraform.tfvars
terraform validate
terraform plan
```

### 3. **Environment-Specific Files**
Consider creating environment-specific sample files:
- `terraform.tfvars.dev.sample`
- `terraform.tfvars.staging.sample`
- `terraform.tfvars.prod.sample`

### 4. **Required AWS Resources**
Before applying, ensure you have:
- **For DocumentDB**: VPC, DocumentDB subnet group, security groups
- **For Atlas**: MongoDB Atlas account and project
- **For Load Generator**: VPC, security group, EC2 key pair

## 🚀 Quick Start

1. **Copy sample files:**
   ```bash
   find infra -name "*.tfvars.sample" -exec sh -c 'cp "$1" "${1%.sample}"' _ {} \;
   ```

2. **Edit the copied files** with your actual values

3. **Validate and apply:**
   ```bash
   cd infra/[docdb|atlas|load_generator]
   terraform init
   terraform validate
   terraform plan
   terraform apply
   ```

## 📋 Checklist Before Apply

- [ ] Updated all placeholder values (search for "CHANGE" and "YOUR_")
- [ ] Verified AWS resources exist (VPC, subnets, security groups)
- [ ] Confirmed SSH key pair exists in AWS
- [ ] Set strong, unique passwords
- [ ] Reviewed and customized tags
- [ ] Ran `terraform validate` successfully
- [ ] Reviewed `terraform plan` output

## 🆘 Troubleshooting

### Issue: "No value for required variable"
**Solution:** Ensure all required variables are set in your `terraform.tfvars` file.

### Issue: "InvalidKeyPair.NotFound"
**Solution:** Verify your SSH key pair name exists in the specified AWS region.

### Issue: "InvalidGroup.NotFound"
**Solution:** Confirm your security group name/ID exists in the specified VPC.

### Issue: "InvalidSubnet.NotFound"
**Solution:** Check that your subnet group name exists for DocumentDB.