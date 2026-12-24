variable "cluster_name" {
  type = string
}

variable "global_id" {
  type = string
}

variable "engine_version" {
  type = string
}

variable "network" {
  type = object({
    subnet_group       = string
    security_group_ids = set(string)
    kms_key_arn        = string
    azs                = list(string)
  })
  validation {
    condition     = length(var.network.azs) == 2 && length(distinct(var.network.azs)) == 2 && length(var.network.security_group_ids) > 0
    error_message = "Provide two distinct AZs and at least one security group."
  }
}

variable "instance_class" {
  type = string
}

variable "is_initial_primary" {
  type = bool
}

variable "source_region" {
  type    = string
  default = null
}

variable "initial_password" {
  type      = string
  sensitive = true
  ephemeral = true
  default   = null
}

variable "password_version" {
  type    = number
  default = 1
}

variable "final_snapshot_identifier" {
  type = string
}
