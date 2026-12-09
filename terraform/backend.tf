terraform {
  backend "s3" {
    bucket       = "ecom-insight-terraform-state-dev"
    key          = "ecom-insight/dev/terraform.tfstate"
    region       = "ap-south-1"
    profile      = "ecom-insight"
    encrypt      = true
    use_lockfile = true
  }
}
