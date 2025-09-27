output "instance_public_ip" {
  description = "The public IP address of the EC2 instance."
  value       = aws_instance.stress_test_server.public_ip
}

output "ssh_command" {
  description = "The command to SSH into the instance."
  value       = "ssh -i ${var.ssh_private_key_path} ubuntu@${aws_instance.stress_test_server.public_ip}"
}

output "instance_id" {
  description = "The ID of the EC2 instance"
  value       = aws_instance.stress_test_server.id
}

output "instance_type" {
  description = "The instance type of the EC2 instance"
  value       = aws_instance.stress_test_server.instance_type
}

output "vpc_id" {
  description = "The VPC ID where the instance is deployed"
  value       = data.aws_vpc.selected_vpc.id
}

output "subnet_id" {
  description = "The subnet ID where the instance is deployed"
  value       = data.aws_subnet.public_subnet.id
}

output "repository_setup_verification" {
  description = "Commands to verify repository setup on the instance"
  value = <<-EOT
    # SSH into the instance:
    ssh -i ${var.ssh_private_key_path} ubuntu@${aws_instance.stress_test_server.public_ip}
    
    # Verify repository clone completion:
    cat /home/ubuntu/hrms-k6-loadtest/CLONE_COMPLETE.txt
    
    # Check repository structure:
    ls -la /home/ubuntu/hrms-k6-loadtest/
    
    # Verify infra folder is removed:
    ls /home/ubuntu/hrms-k6-loadtest/ | grep infra || echo "✅ Infra folder successfully removed"
    
    # Check available load test scripts:
    find /home/ubuntu/hrms-k6-loadtest -name "*.sh" -type f
  EOT
}

output "quick_start_guide" {
  description = "Quick start commands for load testing"
  value = <<-EOT
    # SSH into the instance:
    ssh -i ${var.ssh_private_key_path} ubuntu@${aws_instance.stress_test_server.public_ip}
    
    # Navigate to the repository:
    cd /home/ubuntu/hrms-k6-loadtest
    
    # Start all k6 endpoints (replace with your MongoDB connection string):
    cd k6-endpoints
    ./start-all-endpoints.sh "mongodb+srv://user:pass@cluster.mongodb.net/hrms"
    
    # Check endpoint status:
    ./status-all-endpoints.sh
    
    # Run load tests:
    cd ..
    # Your load test commands here
  EOT
}