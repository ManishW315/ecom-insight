resource "aws_scheduler_schedule" "event_generator" {
  name        = "GenerateEcomEvents"
  description = ""

  group_name                   = "default"
  schedule_expression          = "rate(5 minutes)"
  schedule_expression_timezone = "Asia/Calcutta"
  state                        = "DISABLED"

  flexible_time_window {
    mode = "OFF"
  }

  target {
    arn      = aws_lambda_function.event_generator.arn
    role_arn = aws_iam_role.scheduler.arn

    retry_policy {
      maximum_event_age_in_seconds = 86400
      maximum_retry_attempts       = 0
    }
  }
}
