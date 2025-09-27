terraform {
  required_version = ">= 1.0"
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
  }
}

# Configure the AWS Provider
provider "aws" {
  region = var.aws_region
}

# --- Find Existing Network Resources ---
data "aws_vpc" "selected_vpc" {
  filter {
    name   = "tag:Name"
    values = [var.vpc_name]
  }
}

data "aws_subnet" "public_subnet" {
  vpc_id = data.aws_vpc.selected_vpc.id
  filter {
    name   = "map-public-ip-on-launch"
    values = ["true"]
  }
  filter {
    name   = "availability-zone"
    values = [var.subnet_availability_zone]
  }
}

# --- Find the most recent Ubuntu AMI ---
data "aws_ami" "ubuntu" {
  most_recent = true
  owners      = ["099720109477"] # Canonical
  filter {
    name   = "name"
    values = ["ubuntu/images/hvm-ssd/ubuntu-jammy-22.04-amd64-server-*"]
  }
  filter {
    name   = "virtualization-type"
    values = ["hvm"]
  }
}

# --- Find the EXISTING Security Group ---
data "aws_security_group" "existing_sg" {
  name   = var.security_group_name
  vpc_id = data.aws_vpc.selected_vpc.id
}

# --- Create the EC2 Instance ---
resource "aws_instance" "stress_test_server" {
  ami           = data.aws_ami.ubuntu.id
  instance_type = var.instance_type

  subnet_id                   = data.aws_subnet.public_subnet.id
  associate_public_ip_address = true
  key_name                    = var.ssh_key_name
  vpc_security_group_ids      = [data.aws_security_group.existing_sg.id]

  # Root storage
  root_block_device {
    volume_size = var.volume_size
    volume_type = var.volume_type
  }

  user_data = <<-EOT
              #!/bin/bash
              set -eux
              sleep 20

              # --- System update & essentials ---
              apt-get update -y
              apt-get install -y curl gpg make build-essential \
                libssl-dev zlib1g-dev libbz2-dev libreadline-dev \
                libsqlite3-dev wget llvm libncurses5-dev libncursesw5-dev \
                xz-utils tk-dev libffi-dev liblzma-dev python3-openssl git

              # --- Node.js v20 + PM2 ---
              curl -fsSL https://deb.nodesource.com/setup_20.x | bash -
              apt-get install -y nodejs
              npm install -g pm2

              # --- k6 via official repo ---
              curl -fsSL https://dl.k6.io/key.gpg | gpg --dearmor -o /usr/share/keyrings/k6-archive-keyring.gpg
              echo "deb [signed-by=/usr/share/keyrings/k6-archive-keyring.gpg] https://dl.k6.io/deb stable main" | tee /etc/apt/sources.list.d/k6.list
              apt-get update -y
              apt-get install -y k6

              # --- MongoDB tools + mongosh ---
              curl -fsSL https://pgp.mongodb.com/server-7.0.asc | gpg --dearmor -o /usr/share/keyrings/mongodb-server-7.0.gpg
              echo "deb [arch=amd64 signed-by=/usr/share/keyrings/mongodb-server-7.0.gpg] https://repo.mongodb.org/apt/ubuntu jammy/mongodb-org/7.0 multiverse" | tee /etc/apt/sources.list.d/mongodb-org-7.0.list
              apt-get update -y
              apt-get install -y mongodb-database-tools mongodb-mongosh

              # --- pyenv + Python 3.12.6 under ubuntu user ---
              sudo -i -u ubuntu bash << 'EOF'
              set -eux
              export HOME="/home/ubuntu"
              export PYENV_ROOT="$HOME/.pyenv"
              export PATH="$PYENV_ROOT/bin:$PATH"

              # Install pyenv
              curl https://pyenv.run | bash

              # Configure pyenv in .bashrc
              echo -e '\n# Pyenv setup\nexport PATH="$HOME/.pyenv/bin:$PATH"\neval "$(pyenv init -)"\neval "$(pyenv virtualenv-init -)"' >> ~/.bashrc

              # Initialize pyenv in this shell
              export PATH="$HOME/.pyenv/bin:$PATH"
              eval "$(pyenv init -)"
              eval "$(pyenv virtualenv-init -)"

              # Install Python 3.12.6
              pyenv install 3.12.6
              pyenv global 3.12.6

              # --- Clone the HRMS k6 loadtest repository ---
              cd /home/ubuntu
              
              # Clone the repository
              echo "🔄 Cloning HRMS k6 loadtest repository..."
              git clone https://github.com/vinodkrishnan23/hrms-k6-loadtest.git
              
              # Remove the infra folder and its contents
              if [ -d "hrms-k6-loadtest/infra" ]; then
                echo "🗑️  Removing infra folder..."
                rm -rf hrms-k6-loadtest/infra
                echo "✅ Infra folder removed successfully"
              else
                echo "⚠️  Infra folder not found"
              fi
              
              # Set proper ownership of the cloned repository
              chown -R ubuntu:ubuntu hrms-k6-loadtest
              
              # Create a setup completion marker
              echo "Repository cloned: $(date)" > hrms-k6-loadtest/CLONE_COMPLETE.txt
              echo "Infra folder removed: $(date)" >> hrms-k6-loadtest/CLONE_COMPLETE.txt
              
              # Make shell scripts executable
              find hrms-k6-loadtest -name "*.sh" -type f -exec chmod +x {} \;
              
              EOF
  EOT

  tags = {
    "purpose"   = var.purpose
    "expire-on" = var.expire_on
    "owner"     = var.owner
    "Name"      = var.instance_name
  }
}
