import argparse
from datetime import datetime
from typing import Optional

import boto3
from botocore.exceptions import BotoCoreError, ClientError


def get_latest_s3_key(bucket_name: str, key_prefix: str) -> str:
    s3_client = boto3.client("s3")
    paginator = s3_client.get_paginator("list_objects_v2")

    latest_key: Optional[str] = None
    latest_modified: Optional[datetime] = None

    for page in paginator.paginate(Bucket=bucket_name, Prefix=key_prefix):
        for obj in page.get("Contents", []):
            key = obj["Key"]
            # Skip pseudo-folder keys
            if key.endswith("/"):
                continue

            modified = obj["LastModified"]
            if latest_modified is None or modified > latest_modified:
                latest_modified = modified
                latest_key = key

    if not latest_key:
        raise FileNotFoundError(
            f"No artifacts found in s3://{bucket_name}/{key_prefix}"
        )

    return latest_key


def deploy_latest_artifact(bucket_name: str, key_prefix: str, lambda_name: str) -> str:
    latest_key = get_latest_s3_key(bucket_name=bucket_name, key_prefix=key_prefix)

    lambda_client = boto3.client("lambda")
    lambda_client.update_function_code(
        FunctionName=lambda_name,
        S3Bucket=bucket_name,
        S3Key=latest_key,
        Publish=True,
    )

    return latest_key


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Deploy latest Lambda artifact from S3 to a Lambda function."
    )
    parser.add_argument(
        "--s3-bucket-name",
        required=True,
        help="S3 bucket name containing Lambda artifacts.",
    )
    parser.add_argument(
        "--s3-key-prefix",
        required=True,
        help="S3 key prefix including artifact name pattern/path.",
    )
    parser.add_argument(
        "--lambda-name",
        required=True,
        help="Target Lambda function name.",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()

    try:
        deployed_key = deploy_latest_artifact(
            bucket_name=args.s3_bucket_name,
            key_prefix=args.s3_key_prefix,
            lambda_name=args.lambda_name,
        )
        print(
            f"Deployment successful. Lambda '{args.lambda_name}' updated with "
            f"s3://{args.s3_bucket_name}/{deployed_key}"
        )
    except (FileNotFoundError, BotoCoreError, ClientError) as exc:
        print(f"Deployment failed: {exc}")
        raise SystemExit(1)


if __name__ == "__main__":
    main()
