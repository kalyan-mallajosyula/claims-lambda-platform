data "aws_iam_policy_document" "lambda_assume_role" {
  statement {
    effect = "Allow"

    principals {
      type        = "Service"
      identifiers = ["lambda.amazonaws.com"]
    }

    actions = ["sts:AssumeRole"]
  }
}

data "aws_iam_policy_document" "lambda_execution" {
  statement {
    sid    = "S3ObjectActionsOnCreatedBucket"
    effect = "Allow"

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
    sid    = "ListBucketOnAllBuckets"
    effect = "Allow"

    actions = ["s3:ListBucket"]

    resources = [
      "arn:aws:s3:::*"
    ]
  }

  statement {
    sid    = "WriteLogsToCreatedLogGroup"
    effect = "Allow"

    actions = [
      "logs:CreateLogStream",
      "logs:PutLogEvents"
    ]

    resources = [
      "${aws_cloudwatch_log_group.lambda.arn}:*"
    ]
  }
}

resource "aws_iam_role" "lambda_execution_role" {
  name               = "agentic-claims-lambda-execution-role"
  assume_role_policy = data.aws_iam_policy_document.lambda_assume_role.json

  tags = merge(
    data.aws_default_tags.current.tags,
    {
      Name = "agentic-claims-lambda-execution-role"
    }
  )
}

resource "aws_iam_role_policy" "lambda_execution" {
  name   = "agentic-claims-lambda-execution-policy"
  role   = aws_iam_role.lambda_execution_role.id
  policy = data.aws_iam_policy_document.lambda_execution.json
}

resource "aws_cloudwatch_log_group" "lambda" {
  name              = var.lambda_function_name
  retention_in_days = var.retention_in_days

  tags = merge(
    data.aws_default_tags.current.tags,
    {
      Name = var.lambda_function_name
    }
  )
}

resource "aws_lambda_function" "this" {
  function_name = var.lambda_function_name
  role          = aws_iam_role.lambda_execution_role.arn
  runtime       = "python3.11"
  handler       = var.lambda_handler
  s3_bucket     = var.aws_s3_bucket_name
  s3_key        = var.lambda_s3_key
  s3_object_version = var.lambda_s3_object_version
  timeout       = var.lambda_timeout
  memory_size   = var.lambda_memory_size

  environment {
    variables = local.lambda_environment_variables
  }

  tags = merge(
    data.aws_default_tags.current.tags,
    {
      Name = var.lambda_function_name
    }
  )

  depends_on = [
    aws_cloudwatch_log_group.lambda,
    aws_iam_role_policy.lambda_execution
  ]
}
