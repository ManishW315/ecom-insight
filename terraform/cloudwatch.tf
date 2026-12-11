resource "aws_cloudwatch_log_group" "lambda" {
  name              = "/aws/lambda/ecom-insight-event-generator"
  retention_in_days = 30

  lifecycle {
    prevent_destroy = false
  }
}
