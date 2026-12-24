variable "global_name" {
  type    = string
  default = "portfolio-dr-lab"
}

variable "engine_version" {
  type = string
}

variable "primary_region" {
  type    = string
  default = "us-east-1"
}

variable "secondary_region" {
  type    = string
  default = "us-west-2"
}

variable "primary_network" {
  type = object({
    subnet_group       = string
    security_group_ids = set(string)
    kms_key_arn        = string
    azs                = list(string)
  })
}

variable "secondary_network" {
  type = object({
    subnet_group       = string
    security_group_ids = set(string)
    kms_key_arn        = string
    azs                = list(string)
  })
}

variable "primary_final_snapshot" {
  type = string
}

variable "secondary_final_snapshot" {
  type = string
}

variable "instance_class" {
  type    = string
  default = "db.r6g.large"
}

variable "initial_password" {
  type      = string
  sensitive = true
  ephemeral = true
}

variable "password_version" {
  type    = number
  default = 1
}
