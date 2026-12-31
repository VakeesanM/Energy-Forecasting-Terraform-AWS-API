terraform {
  required_version = ">= 1.5"

  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
    archive = {
      source  = "hashicorp/archive"
      version = "~> 2.4"
    }
  }
}


provider "aws" {
  region = "us-east-1"
}

data "aws_caller_identity" "current" {}

resource "aws_s3_bucket" "data_bucket" {
  bucket = "energy-data-${data.aws_caller_identity.current.account_id}"
  force_destroy = true
  tags = {
    Name        = "Model Data"
    Environment = "Dev"
  }
}
