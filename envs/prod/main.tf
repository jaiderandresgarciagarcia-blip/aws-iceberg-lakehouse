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
      Environment = "prod"
    }
  }
}

module "lakehouse" {
  source               = "../../modules/lakehouse"
  environment          = "prod"
  force_destroy        = false
  bytes_scanned_cutoff = 10737418240
}

output "lakehouse" {
  value = module.lakehouse
}
