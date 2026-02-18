variable "aws_s3_bucket_name" {
  description = "S3 bucket name"
  type        = string
  default     = "ct-proclaim-dev-benadj-agentic-ai"
}

variable "bucket_users" {
  description = "List of IAM user/role ARNs to grant full S3 access on this bucket"
  type        = list(string)
  default     = []
}

variable "lambda_function_name" {
  description = "Lambda function name and CloudWatch log group name"
  type        = string
  default     = "agentic-claims-sop-reasoner-lambda"
}

variable "retention_in_days" {
  description = "CloudWatch log retention period in days"
  type        = number
  default     = 365
}

variable "lambda_s3_key" {
  description = "S3 object key for the Lambda deployment package"
  type        = string
  default     = "artifacts/sop_reasoner_lambda_1/sop_reasoner.zip"
}

variable "lambda_s3_object_version" {
  description = "Optional S3 object version for the Lambda deployment package"
  type        = string
  default     = null
}

variable "lambda_handler" {
  description = "Lambda handler entry point"
  type        = string
  default     = "lambda_function.lambda_handler"
}

variable "lambda_timeout" {
  description = "Lambda timeout in seconds"
  type        = number
  default     = 300
}

variable "lambda_memory_size" {
  description = "Lambda memory size in MB"
  type        = number
  default     = 2048
}