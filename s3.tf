locals {
	bucket_tags = merge(
		data.aws_default_tags.current.tags,
		{
			Name      = var.aws_s3_bucket_name
			AccountId = data.aws_caller_identity.current.account_id
			Region    = data.aws_region.current.region
		}
	)
}

resource "aws_s3_bucket" "this" {
	bucket = var.aws_s3_bucket_name
	tags   = local.bucket_tags
}

resource "aws_s3_bucket_server_side_encryption_configuration" "this" {
	bucket = aws_s3_bucket.this.id

	rule {
		apply_server_side_encryption_by_default {
			sse_algorithm = "AES256"
		}
	}
}

resource "aws_s3_bucket_versioning" "this" {
	bucket = aws_s3_bucket.this.id

	versioning_configuration {
		status = "Enabled"
	}
}

resource "aws_s3_bucket_policy" "this" {
	bucket = aws_s3_bucket.this.id
	policy = data.aws_iam_policy_document.bucket_policy.json
}
