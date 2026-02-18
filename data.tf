data "aws_caller_identity" "current" {}

data "aws_region" "current" {}

data "aws_default_tags" "current" {}

data "aws_iam_policy_document" "bucket_policy" {
  statement {
    sid    = "AllowObjectActionsfromLambda"
    effect = "Allow"

    principals {
      type        = "AWS"
      identifiers = [aws_iam_role.lambda_execution_role.arn]
    }

    actions = [
      "s3:GetObject",
      "s3:PutObject",
      "s3:DeleteObject",
      "s3:GetObjectTagging",
      "s3:PutObjectTagging",
      "s3:DeleteObjectTagging"
    ]

    resources = [
      "arn:aws:s3:::${var.aws_s3_bucket_name}/*"
    ]
  }

  statement {
    sid    = "AllowBucketActionsfromLambda"
    effect = "Allow"

    principals {
      type        = "AWS"
      identifiers = [aws_iam_role.lambda_execution_role.arn]
    }

    actions = [
      "s3:ListBucket",
      "s3:GetBucketNotification",
      "s3:PutBucketNotification"
    ]

    resources = [
      "arn:aws:s3:::${var.aws_s3_bucket_name}"
    ]
  }

  statement {
    sid    = "AllowCreatorFullAccess"
    effect = "Allow"

    principals {
      type        = "AWS"
      identifiers = ["*"]
    }

    actions = ["s3:*"]

    resources = [
      "arn:aws:s3:::${var.aws_s3_bucket_name}",
      "arn:aws:s3:::${var.aws_s3_bucket_name}/*"
    ]

    condition {
      test     = "StringEquals"
      variable = "aws:PrincipalArn"
      values   = [data.aws_caller_identity.current.arn]
    }
  }

  dynamic "statement" {
    for_each = length(var.bucket_users) > 0 ? [1] : []

    content {
      sid    = "AllowConfiguredBucketUsersFullAccess"
      effect = "Allow"

      principals {
        type        = "AWS"
        identifiers = var.bucket_users
      }

      actions = ["s3:*"]

      resources = [
        "arn:aws:s3:::${var.aws_s3_bucket_name}",
        "arn:aws:s3:::${var.aws_s3_bucket_name}/*"
      ]
    }
  }
}