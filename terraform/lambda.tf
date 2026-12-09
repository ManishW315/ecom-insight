resource "aws_lambda_function" "event_generator" {
  function_name = "ecom-insight-event-generator"
  role          = "arn:aws:iam::044408705251:role/ecom-insight-lambda-role"

  package_type = "Image"
  image_uri    = "044408705251.dkr.ecr.ap-south-1.amazonaws.com/ecom-insight/lambda@sha256:c40b3216a3543dca67bd0ab509ee10daf7b2db9534ec25c41e9b42d4aeab0898"

  timeout     = 300
  memory_size = 512

  publish = false

  lifecycle {
    ignore_changes = [
      image_uri,
      environment,
    ]
  }
}
