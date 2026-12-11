resource "aws_s3_bucket" "generator_state" {
  bucket = "ecom-insight-state-ap-south-1-dev"

  lifecycle {
    prevent_destroy = false
  }
}

resource "aws_s3_bucket_versioning" "generator_state" {
  bucket = aws_s3_bucket.generator_state.id

  versioning_configuration {
    status = "Enabled"
  }
}

resource "aws_s3_bucket_server_side_encryption_configuration" "generator_state" {
  bucket = aws_s3_bucket.generator_state.id

  rule {
    apply_server_side_encryption_by_default {
      sse_algorithm = "AES256"
    }

    bucket_key_enabled = true

    blocked_encryption_types = ["SSE-C"]
  }
}

resource "aws_s3_bucket_public_access_block" "generator_state" {
  bucket = aws_s3_bucket.generator_state.id

  block_public_acls       = true
  ignore_public_acls      = true
  block_public_policy     = true
  restrict_public_buckets = true
}
