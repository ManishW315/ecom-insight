variable "aws_region" {
  description = "AWS region for EcomInsight infrastructure"
  type        = string
  default     = "ap-south-1"
}

variable "aws_profile" {
  description = "AWS CLI profile used by Terraform"
  type        = string
  default     = "ecom-insight"
}

variable "environment" {
  description = "Deployment environment"
  type        = string
  default     = "dev"
}
