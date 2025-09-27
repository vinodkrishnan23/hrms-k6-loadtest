# HRMS Load Testing: Atlas vs DocumentDB Performance Comparison

A comprehensive stress testing framework to compare MongoDB Atlas and Amazon DocumentDB performance using realistic HRMS (Human Resource Management System) workloads at scale.

## 📋 Table of Contents

- [Overview](#overview)
- [Architecture](#architecture)
- [Prerequisites](#prerequisites)
- [Repository Structure](#repository-structure)
- [Step-by-Step Setup Guide](#step-by-step-setup-guide)
- [Running Performance Tests](#running-performance-tests)
- [Test Scenarios](#test-scenarios)
- [Performance Analysis](#performance-analysis)

## 🎯 Overview

This project provides a complete testing framework to:

- **Deploy Infrastructure**: Terraform-based setup of MongoDB Atlas (M50), Amazon DocumentDB (db.r6g.large), and load generation EC2 instances (c5a.8xlarge)
- **Generate Massive Test Data**: **100 Million employee records** with realistic HRMS data for employees, attendance, and profiles
- **Run Load Tests**: k6-based stress tests with 1000+ concurrent virtual users across multiple endpoints
- **Compare Performance**: Side-by-side analysis of Atlas vs DocumentDB under identical high-load conditions
- **Monitor Results**: Detailed performance metrics and manual analysis

### Key Features

- ✅ **Infrastructure as Code**: Terraform-based deployment for Atlas, DocumentDB, and EC2
- ✅ **Large-Scale Testing**: 100M employee dataset with realistic HRMS operations
- ✅ **High Concurrency**: Support for 1000+ virtual users with weighted workload distribution
- ✅ **Multi-Database Support**: Test both Atlas and DocumentDB with identical datasets
- ✅ **Comprehensive Metrics**: Detailed latency, throughput, and error tracking
- ✅ **Manual Control**: Step-by-step process for precise performance comparison

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                     Load Testing Architecture                   │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│  ┌─────────────┐    ┌──────────────────┐    ┌─────────────────┐ │
│  │             │    │                  │    │                 │ │
│  │   k6 Load   │◄──►│   HRMS API       │◄──►│  MongoDB Atlas  │ │
│  │  Generator  │    │  Endpoints       │    │    Cluster      │ │
│  │             │    │                  │    │                 │ │
│  │ (EC2 c5a.8x)│    │ • Employee       │    │   (choose tier) │ │
│  │             │    │ • Attendance     │    │                 │ │
│  └─────────────┘    │ • Profiles       │    └─────────────────┘ │
│                     │                  │                        │
│                     │                  │    ┌─────────────────┐ │
│                     │                  │◄──►│  Amazon         │ │
│                     │                  │    │  DocumentDB     │ │
│                     └──────────────────┘    │                 │ │
│                                             │ (choose machine)│ │
│                                             │                 │ │
│                                             └─────────────────┘ │
└─────────────────────────────────────────────────────────────────┘
```

## 🔧 Prerequisites

### Required Tools
- **Terraform** >= 1.0
- **AWS CLI** configured with appropriate permissions
- **MongoDB Atlas Account** with API keys
- **Git** for repository management
- **SSH Key Pair** for EC2 access

### Required AWS Resources
- **VPC** with public and private subnets
- **DocumentDB Subnet Group** spanning multiple AZs
- **Security Groups** allowing MongoDB traffic (port 27017)
- **EC2 Key Pair** for SSH access

### Required Atlas Resources
- **MongoDB Atlas Project** with network access configured
- **API Keys** with project-level permissions

## 📁 Repository Structure

```
hrms-k6-loadtest/
├── infra/                          # Terraform infrastructure
│   ├── atlas/                      # MongoDB Atlas M50 cluster
│   │   ├── main.tf
│   │   ├── variables.tf
│   │   ├── outputs.tf
│   │   └── terraform.tfvars.sample
│   ├── docdb/                      # DocumentDB cluster
│   │   ├── main.tf
│   │   ├── variables.tf
│   │   ├── outputs.tf
│   │   └── terraform.tfvars.sample
│   └── load_generator/             # EC2 c5a.8xlarge instance
│       ├── main.tf
│       ├── variables.tf
│       ├── outputs.tf
│       └── terraform.tfvars.sample
├── data/                         # Data generation scripts
│   ├── employees.py              # 100M employee records generator
│   ├── finalAllOtherData.py      # Attendance data generator
│   ├── profile_large.py          # Profile data generator
│   ├── updateDepartmentHeadcount.py
│   └── requirements.txt
├── k6-endpoints/                   # API endpoint services
│   ├── employee/                   # Employee CRUD API (port 3001)
│   │   ├── app.js
│   │   ├── package.json
│   │   └── triggerApp.sh
│   ├── attendance/                 # Attendance API (port 3002)
│   │   ├── app.js
│   │   ├── package.json
│   │   └── triggerApp.sh
│   ├── profiles_large/             # Profiles API (port 3003)
│   │   ├── app.js
│   │   ├── package.json
│   │   └── triggerApp.sh
│   ├── start-all-endpoints.sh      # Start all API services
│   ├── stop-all-endpoints.sh       # Stop all API services
│   └── status-all-endpoints.sh     # Check service status
├── aggquery/                       # Aggregation pipeline queries
│   ├── attendance_complex.mongodb
│   ├── employee_complex.mongodb
│   ├── employee_join.mongodb
│   └── profile_esrquery.mongodb
├── testsetMixedWeighted.js         # Main k6 load test script
├── testsetMixedWeighted.sh         # Test execution wrapper
└── README.md
```

## 🚀 Quick Start

### 1. Clone and Setup
```bash
# Clone the repository
git clone https://github.com/vinodkrishnan23/hrms-k6-loadtest.git
cd hrms-k6-loadtest

# Copy sample configuration files
find infra -name "*.tfvars.sample" -exec sh -c 'cp "$1" "${1%.sample}"' _ {} \;
```

### 2. Configure Atlas
```bash
# Edit Atlas configuration
vi infra/atlas/terraform.tfvars

# Required changes:
# - atlas_public_key: Your Atlas Public API Key
# - atlas_private_key: Your Atlas Private API Key  
# - atlas_project_id: Your Atlas Project ID
# - admin_password: Strong password for database access
```

### 3. Configure DocumentDB
```bash
# Edit DocumentDB configuration
vi infra/docdb/terraform.tfvars

# Required changes:
# - vpc_id: Your VPC ID (must exist)
# - docdb_subnet_group_name: Your DocumentDB subnet group (must exist)
# - security_group_ids: Security group IDs allowing port 27017 (must exist)
# - master_password: Strong password for database access
```

### 4. Configure Load Generator
```bash
# Edit load generator configuration
vi infra/load_generator/terraform.tfvars

# Required changes:
# - vpc_name: Your VPC name tag (must exist)
# - security_group_name: Security group for EC2 instance (must exist)
# - ssh_key_name: Your EC2 key pair name (must exist)
```

### 5. Deploy Infrastructure (Manual Process)
```bash
# Deploy Atlas cluster (M50)
cd infra/atlas
terraform init
terraform apply

# Deploy DocumentDB cluster (db.r6g.large)
cd ../docdb
terraform init
terraform apply

# Deploy Load Generator (c5a.8xlarge)
cd ../load_generator
terraform init
terraform apply
```

## 📖 Step-by-Step Setup Guide

### Step 1: Infrastructure Deployment

#### Deploy MongoDB Atlas Cluster
```bash
cd infra/atlas
terraform init
terraform validate
terraform plan
terraform apply

# Note the connection strings from output
terraform output cluster_srv_connection_string
```

#### Deploy DocumentDB Cluster  
```bash
cd ../docdb
terraform init
terraform validate
terraform plan
terraform apply

# Note the connection details from output
terraform output connection_string
```

#### Deploy Load Generator EC2
```bash
cd ../load_generator
terraform init
terraform validate
terraform plan
terraform apply

# Get SSH command and instance IP
terraform output ssh_command
terraform output instance_public_ip
```

### Step 2: Environment Setup on Load Generator

#### SSH into Load Generator
```bash
# Use the SSH command from terraform output
ssh -i ~/.ssh/your-key.pem ubuntu@<instance-ip>

# The repository is auto-cloned during EC2 setup via user_data
cd hrms-k6-loadtest
```

#### Install Dependencies
```bash
# Install Python dependencies for data generation
cd data
pip install -r requirements.txt

# Install Node.js dependencies for each API endpoint
cd ../k6-endpoints/employee
npm install

cd ../attendance  
npm install

cd ../profiles_large
npm install

cd ../..
```

### Step 3: Generate Test Data (100 Million Records)

#### Generate Data for Atlas
```bash
# Set Atlas connection string from terraform output
export ATLAS_URI="mongodb+srv://adminroot:your-password@cluster.mongodb.net/hrms"

# Generate 100M employee records (takes several hours)
cd data
python employees.py  # Generates 100,000,000 employees

# Generate attendance and other supporting data
python finalAllOtherData.py  # Generates attendance records

# Generate profile data  
python profile_large.py  # Generates profile records

# Verify data count
mongosh "$ATLAS_URI" --eval "db.employees.countDocuments()"
```

#### Replicate Data to DocumentDB
```bash
# Set DocumentDB connection string from terraform output
export DOCDB_URI="mongodb://docdbadmin:your-password@docdb-cluster.cluster-xyz.us-east-1.docdb.amazonaws.com:27017/hrms?ssl=true&replicaSet=rs0"

# Manual data migration (no automated script available)
# Use MongoDB tools to dump from Atlas and restore to DocumentDB
mongodump --uri="$ATLAS_URI" --out=/tmp/atlas-dump
mongorestore --uri="$DOCDB_URI" /tmp/atlas-dump

# Verify data consistency
mongosh "$DOCDB_URI" --eval "db.employees.countDocuments()"
```

### Step 4: Configure and Start API Endpoints

#### Configure Connection Strings
```bash
# Edit each endpoint's triggerApp.sh with actual connection strings
cd k6-endpoints/employee
vi triggerApp.sh  # Replace placeholder with actual MONGO_URI

cd ../attendance
vi triggerApp.sh  # Replace placeholder with actual MONGO_URI

cd ../profiles_large  
vi triggerApp.sh  # Replace placeholder with actual MONGO_URI
```

#### Start Atlas Endpoints
```bash
cd ..
export MONGO_URI="$ATLAS_URI"
./start-all-endpoints.sh "$MONGO_URI"

# Verify all endpoints are running
./status-all-endpoints.sh
```

**API Endpoints Started:**
- **Employee Service**: Port 3001 (CRUD operations)
- **Attendance Service**: Port 3002 (Time tracking)  
- **Profiles Service**: Port 3003 (User profiles)

## 🧪 Running Performance Tests

### Test Configuration

The framework can be used for several test scenarios:

1. **Baseline Test**: Single user, sequential operations
2. **Ramp-up Test**: Gradual increase from 1 to 100 users
3. **Sustained Load**: Constant 50 users for 10 minutes
4. **Spike Test**: Sudden spike to 200 users
5. **Mixed Workload**: Realistic HRMS usage patterns

### Run Atlas Performance Tests

```bash
# Ensure Atlas endpoints are running
cd k6-endpoints
./status-all-endpoints.sh

# HELP section from shell script
cd ..
./testsetMixedWeighted.sh -h

# Run mixed workload test against Atlas (default: 1000 VUs, 5 min duration)
./testsetMixedWeighted.sh -w 25 -P 2 -B 3 -U 2 -e 28 -p 5 -s 15 -r 3 -n 11 -j 5 -c 0 -a 0 -d 5m -v 1000

# some are aggregation pipelines and others are find API's
-w  is employee-writes
-P  is profiles-writes
-B  is Employees-BulkWrites
-U  is Employees-BulkUpdates 
-e  is PointRead-employee
-p  is PointRead-profile_large
-s  is ESR-employee
-r  is ESR-profiles_large
-n  is ESR-attendence
-j  is Join-employee
-c  is Complex-employee
-a  is Complex-attendence
-v  is Virtual Users / Number of concurrent users
-d  is duration of test run

```

### Run DocumentDB Performance Tests

```bash
# Stop Atlas endpoints
cd k6-endpoints
./stop-all-endpoints.sh

# Update connection strings for DocumentDB in triggerApp.sh files
cd employee && vi triggerApp.sh  # Update MONGO_URI to DocumentDB
cd ../attendance && vi triggerApp.sh  # Update MONGO_URI to DocumentDB  
cd ../profiles_large && vi triggerApp.sh  # Update MONGO_URI to DocumentDB

# Start DocumentDB endpoints
cd ..
export MONGO_URI="$DOCDB_URI"  
./start-all-endpoints.sh "$MONGO_URI"

# Verify endpoints are connected to DocumentDB
./status-all-endpoints.sh

# Run identical tests against DocumentDB
cd ..
./testsetMixedWeighted.sh -w 25 -P 2 -B 3 -U 2 -e 28 -p 5 -s 15 -r 3 -n 11 -j 5 -c 0 -a 0 -d 5m -v 1000

```

### Manual Test Execution Process

**Important**: There are no automated comparison scripts. Follow this manual process:

```bash
# 1. Test Atlas
cd k6-endpoints && ./start-all-endpoints.sh "$ATLAS_URI"
cd .. && ./testsetMixedWeighted.sh -w 25 -P 2 -B 3 -U 2 -e 28 -p 5 -s 15 -r 3 -n 11 -j 5 -c 0 -a 0 -d 5m -v 1000

# 2. Switch to DocumentDB  
cd k6-endpoints && ./stop-all-endpoints.sh
# Update triggerApp.sh files with DocumentDB connection strings
cd k6-endpoints && ./start-all-endpoints.sh "$DOCDB_URI"
cd .. && ./testsetMixedWeighted.sh -w 25 -P 2 -B 3 -U 2 -e 28 -p 5 -s 15 -r 3 -n 11 -j 5 -c 0 -a 0 -d 5m -v 1000

# 3. Manual comparison of results files
```

## 📊 Test Scenarios

The `testsetMixedWeighted.js` script implements a comprehensive mixed workload with the following operations:

### 1. READ Operations (8 types with configurable weights)
```javascript
// Employee read operations
- Employee ESR queries (complex searches)
- Employee join aggregations (department data)
- Employee complex aggregations (analytics)
- Basic employee reads

// Attendance read operations  
- Attendance ESR reads (time tracking queries)
- Attendance complex aggregations (reporting)

// Profile read operations
- Profile reads (basic lookups)
- Profile ESR aggregation queries (advanced searches)
```

### 2. WRITE Operations (4 types with configurable weights)
```javascript
// Employee write operations
- Individual employee writes (INSERT/UPDATE)
- Bulk employee writes (batch operations)
- Bulk employee updates (mass changes)

// Profile write operations
- Profile writes (user data updates)
```

### 3. Default Test Configuration
```javascript
// From testsetMixedWeighted.js
VUS = 1000              // Virtual users (concurrent connections)
DURATION = "300s"       // 5-minute test duration
BATCH_SIZE = 10         // Operations per batch

// Default operation weights (can be customized)
WEIGHT_EMPREADTEST = 10
WEIGHT_PROFILEREADTEST = 10
WEIGHT_EMPESRQUERYTEST = 15
// ... and more
```

### 4. High-Scale Performance Testing
```javascript
// Testing against 100 Million employee records
- Realistic data distribution across departments
- Complex aggregation pipelines
- High concurrency (1000+ virtual users)
- Mixed read/write workloads simulating real HRMS usage
- Connection pooling optimization (up to 3000 connections per endpoint)
```

## 📈 Performance Analysis

### Key Performance Indicators (KPIs)

1. **Response Time Metrics**
   - Average response time
   - 95th percentile response time
   - 99th percentile response time
   - Maximum response time

2. **Throughput Metrics**
   - Requests per second (RPS)
   - Operations per second
   - Data transfer rate

3. **Error Metrics**
   - Error rate percentage
   - Error types and frequency
   - Failed operations count


### Key Metrics to Compare

```bash
# Look for these metrics in k6 output:
✓ empread_latency................: avg=45ms min=12ms med=38ms max=2.1s p(90)=72ms p(95)=98ms
✓ emp_write_latency..............: avg=82ms min=15ms med=71ms max=3.2s p(90)=132ms p(95)=187ms
✓ http_req_duration..............: avg=156ms min=10ms med=89ms max=30s p(90)=245ms p(95)=387ms
✓ http_req_failed................: 0.12% ✓ 1205 ✗ 998795
✓ http_reqs......................: 1000000 3333.33/s
✓ vus............................: 1000 min=1000 max=1000
```

### Expected Performance Comparison Framework

| Metric | MongoDB Atlas (M50) | DocumentDB (r6g.large) | Analysis |
|--------|---------------------|-------------------------|----------|
| Avg Response Time | _Your Results_ ms | _Your Results_ ms | Compare |
| 95th Percentile | _Your Results_ ms | _Your Results_ ms | Compare |
| 99th Percentile | _Your Results_ ms | _Your Results_ ms | Compare |
| Max Throughput | _Your Results_ RPS | _Your Results_ RPS | Compare |
| Error Rate | _Your Results_ % | _Your Results_ % | Compare |

**Create your own comparison table based on actual test results from both platforms.**


## 📋 Testing Checklist

### Pre-Test Checklist
- [ ] All infrastructure deployed successfully (Atlas M50, DocumentDB r6g.large, EC2 c5a.8xlarge)
- [ ] Both databases contain identical 100M employee dataset
- [ ] All three API endpoints (3001, 3002, 3003) responding to health checks
- [ ] Load generator has sufficient resources (32 vCPU, 64GB RAM)
- [ ] Connection strings configured in triggerApp.sh files
- [ ] PM2 process manager installed and working
- [ ] k6 load testing tool installed

### During Test Checklist
- [ ] Monitor EC2 system resources (CPU, memory, network)
- [ ] Check database performance metrics (Atlas UI / CloudWatch)
- [ ] Verify all API endpoints maintain healthy response times
- [ ] Monitor error rates in k6 output (should be <1%)
- [ ] Confirm virtual user count reaches target (1000)
- [ ] Document any connection timeouts or failures
- [ ] Save test output to files for comparison

### Post-Test Checklist
- [ ] Collect and backup k6 test results from both databases
- [ ] Create manual performance comparison table
- [ ] Document key findings and performance differences
- [ ] **CRITICAL**: Run `terraform destroy` on all infrastructure
- [ ] Verify all AWS resources are terminated
- [ ] Archive test results and methodology notes


### Cleanup Commands
```bash
# ALWAYS destroy resources after testing to avoid ongoing costs
cd infra/load_generator && terraform destroy -auto-approve
cd ../docdb && terraform destroy -auto-approve  
cd ../atlas && terraform destroy -auto-approve

# Verify no resources remain
aws ec2 describe-instances --query 'Reservations[*].Instances[?State.Name==`running`]'
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Add your test scenarios or improvements
4. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 📞 Support

- **Issues**: Create GitHub issues for bugs or feature requests
- **Documentation**: Check the `README.md`  for detailed guides

## 🎯 Expected Timeline

**Complete end-to-end testing timeline:**

- **Infrastructure Setup**: 30-45 minutes
- **Data Generation (100M records)**: upto 24 hours 
- **API Endpoint Setup**: 15-30 minutes
- **Atlas Testing**: 5-10 minutes per test
- **DocumentDB Switch & Testing**: 15-20 minutes (including endpoint restart)
- **Results Analysis**: 30-60 minutes
- **Infrastructure Cleanup**: 10-15 minutes

## ⚠️ Important Notes

1. **Data Scale**: This framework tests at enterprise scale (100M records) - expect significant storage costs
2. **Manual Process**: No automated comparison scripts exist - all analysis is manual
3. **Prerequisites**: Requires existing AWS VPC infrastructure (not created by Terraform)
4. **Cost Management**: Always destroy resources after testing to avoid ongoing charges

---

**Happy Load Testing! 🚀**

Compare Atlas vs DocumentDB performance with confidence using this realistic, large-scale testing framework.
