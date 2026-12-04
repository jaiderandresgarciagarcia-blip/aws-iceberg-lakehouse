terraform {
  required_version = ">= 1.10"

  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 6.0"
    }
  }

  backend "s3" {}
}

provider "aws" {
  region = "us-east-1"

  default_tags {
    tags = {
      Project     = "aws-iceberg-lakehouse"
      Environment = "qa"
    }
  }
}

module "lakehouse" {
  source               = "../../modules/lakehouse"
  environment          = "qa"
  force_destroy        = true
  bytes_scanned_cutoff = 1073741824
}

output "lakehouse" {
  value = module.lakehouse
}
