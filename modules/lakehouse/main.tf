terraform {
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 6.0"
    }
  }
}

data "aws_caller_identity" "current" {}

locals {
  prefix = "${var.project}-${var.environment}"
  suffix = data.aws_caller_identity.current.account_id
}

module "raw" {
  source        = "git::https://github.com/jaiderandresgarciagarcia-blip/aws-terraform-data-platform.git//modules/s3_bucket?ref=v1.0.0"
  bucket_name   = "${local.prefix}-raw-${local.suffix}"
  force_destroy = var.force_destroy
}

module "lake" {
  source        = "git::https://github.com/jaiderandresgarciagarcia-blip/aws-terraform-data-platform.git//modules/s3_bucket?ref=v1.0.0"
  bucket_name   = "${local.prefix}-lake-${local.suffix}"
  force_destroy = var.force_destroy
}

module "athena_results" {
  source          = "git::https://github.com/jaiderandresgarciagarcia-blip/aws-terraform-data-platform.git//modules/s3_bucket?ref=v1.0.0"
  bucket_name     = "${local.prefix}-athena-${local.suffix}"
  force_destroy   = true
  expiration_days = 7
}

resource "aws_glue_catalog_database" "this" {
  name = replace("${local.prefix}_lakehouse", "-", "_")
}

resource "aws_athena_workgroup" "this" {
  name          = local.prefix
  force_destroy = var.force_destroy

  configuration {
    enforce_workgroup_configuration = true
    bytes_scanned_cutoff_per_query  = var.bytes_scanned_cutoff

    engine_version {
      selected_engine_version = "Athena engine version 3"
    }

    result_configuration {
      output_location = "s3://${module.athena_results.id}/"

      encryption_configuration {
        encryption_option = "SSE_S3"
      }
    }
  }
}
