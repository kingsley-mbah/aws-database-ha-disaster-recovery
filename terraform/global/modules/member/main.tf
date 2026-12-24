resource "aws_rds_cluster" "member" {
  cluster_identifier              = var.cluster_name
  global_cluster_identifier       = var.global_id
  engine                          = "aurora-postgresql"
  engine_version                  = var.engine_version
  database_name                   = var.is_initial_primary ? "dr_lab" : null
  master_username                 = var.is_initial_primary ? "dbadmin" : null
  master_password_wo              = var.is_initial_primary ? var.initial_password : null
  master_password_wo_version      = var.is_initial_primary ? var.password_version : null
  source_region                   = var.source_region
  db_subnet_group_name            = var.network.subnet_group
  vpc_security_group_ids          = var.network.security_group_ids
  storage_encrypted               = true
  kms_key_id                      = var.network.kms_key_arn
  deletion_protection             = true
  skip_final_snapshot             = false
  final_snapshot_identifier       = var.final_snapshot_identifier
  delete_automated_backups        = false
  backup_retention_period         = 7
  copy_tags_to_snapshot           = true
  enabled_cloudwatch_logs_exports = ["postgresql"]
  apply_immediately               = false

  tags = {
    Project     = "aws-database-ha-disaster-recovery"
    Environment = "sandbox"
  }
}

resource "aws_rds_cluster_instance" "member" {
  count                = 2
  identifier           = "${var.cluster_name}-${count.index + 1}"
  cluster_identifier   = aws_rds_cluster.member.id
  engine               = aws_rds_cluster.member.engine
  engine_version       = aws_rds_cluster.member.engine_version
  instance_class       = var.instance_class
  availability_zone    = var.network.azs[count.index]
  db_subnet_group_name = var.network.subnet_group
  publicly_accessible  = false
  promotion_tier       = count.index
  apply_immediately    = false
}
