resource "aws_ecr_repository" "lambda" {
  name                 = "ecom-insight/lambda"
  image_tag_mutability = "MUTABLE"

  image_scanning_configuration {
    scan_on_push = false
  }
}
