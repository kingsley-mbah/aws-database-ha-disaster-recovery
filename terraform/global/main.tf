terraform {
  required_version = ">= 1.11, < 2.0"
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 6.0"
    }
  }
}

provider "aws" {
  region = var.primary_region
}

provider "aws" {
  alias  = "secondary"
  region = var.secondary_region
}

resource "aws_rds_global_cluster" "database" {
  global_cluster_identifier = var.global_name
  engine                    = "aurora-postgresql"
  engine_version            = var.engine_version
  storage_encrypted         = true
  deletion_protection       = true
  force_destroy             = false

  lifecycle {
    precondition {
      condition     = var.primary_region != var.secondary_region
      error_message = "Choose distinct AWS regions."
    }
  }
}

module "primary" {
  source                    = "./modules/member"
  cluster_name              = "${var.global_name}-primary"
  global_id                 = aws_rds_global_cluster.database.id
  engine_version            = var.engine_version
  network                   = var.primary_network
  instance_class            = var.instance_class
  is_initial_primary        = true
  initial_password          = var.initial_password
  password_version          = var.password_version
  final_snapshot_identifier = var.primary_final_snapshot
}

module "secondary" {
  source    = "./modules/member"
  providers = {
    aws = aws.secondary
  }

  cluster_name              = "${var.global_name}-secondary"
  global_id                 = aws_rds_global_cluster.database.id
  engine_version            = var.engine_version
  network                   = var.secondary_network
  instance_class            = var.instance_class
  is_initial_primary        = false
  source_region             = var.primary_region
  final_snapshot_identifier = var.secondary_final_snapshot

  depends_on = [module.primary]
}

output "global_cluster_id" {
  value = aws_rds_global_cluster.database.id
}
