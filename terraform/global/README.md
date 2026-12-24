# Global Database Terraform deployment

Creates a global cluster, two regional clusters and **four billable instances**. Existing approved private DB subnet group and SGs, two distinct matching AZs, KMS key in each region, and supported engine/instance class are required. Verify same compatible engine version in both regions and cost/quotas. Separate application secrets must be available in the recovery region.

Global Database does not support RDS-managed master password integration. Terraform 1.11+ uses an ephemeral input and AWS provider write-only argument; inject TF_VAR_initial_password securely for plan and apply. Do not store it in tfvars. Secondary inherits credentials. Coordinate password_version increments as a separate approved rotation.

```bash
cd terraform/global
cp terraform.tfvars.example terraform.tfvars
# Edit sandbox inputs and securely inject ephemeral password.
aws sts get-caller-identity
terraform fmt -recursive
terraform init
terraform validate
terraform plan -out=review.tfplan
terraform show review.tfplan
# Only after approval of the exact sandbox plan:
terraform apply review.tfplan
```

Use encrypted restricted state and locking for teams, provider lock file and secure plan handling. Labels primary/secondary reflect initial placement, not permanent writer. After role change freeze IaC, inspect topology, and reconcile state/configuration before any apply. Do not use Terraform to force failover or blindly fix drift. Deletion protection is deliberately enabled, force_destroy disabled. Cleanup requires documented detach/deletion order, final snapshots, backup retention and approval. No live Terraform deployment or provider test has been performed at publication.
