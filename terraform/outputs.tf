output "aws_region" {
  description = "AWS region hosting EcomInsight infrastructure"
  value       = var.aws_region
}

output "ecr_repository_url" {
  description = "ECR repository URL for the Lambda container image"
  value       = aws_ecr_repository.lambda.repository_url
}

output "lambda_function_arn" {
  description = "Event generator Lambda ARN"
  value       = aws_lambda_function.event_generator.arn
}

output "lambda_execution_role_arn" {
  description = "Lambda execution IAM role ARN"
  value       = aws_iam_role.lambda.arn
}

output "generator_state_bucket" {
  description = "S3 bucket storing generator state"
  value       = aws_s3_bucket.generator_state.bucket
}

output "scheduler_arn" {
  description = "EventBridge Scheduler ARN"
  value       = aws_scheduler_schedule.event_generator.arn
}

output "scheduler_state" {
  description = "Current EventBridge Scheduler state"
  value       = aws_scheduler_schedule.event_generator.state
}

output "github_actions_deploy_role_arn" {
  description = "IAM role assumed by GitHub Actions for deployment"
  value       = aws_iam_role.github_actions_deploy.arn
}
