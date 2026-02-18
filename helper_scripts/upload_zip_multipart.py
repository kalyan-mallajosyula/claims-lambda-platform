import argparse
from pathlib import Path

import boto3
from boto3.s3.transfer import TransferConfig
from botocore.exceptions import BotoCoreError, ClientError


def build_s3_key(prefix: str, file_name: str) -> str:
    cleaned_prefix = (prefix or "").strip().strip("/")
    return f"{cleaned_prefix}/{file_name}" if cleaned_prefix else file_name


def upload_zip_multipart(zip_file_path: str, bucket_name: str, bucket_prefix: str) -> str:
    zip_path = Path(zip_file_path).expanduser().resolve()

    if not zip_path.exists() or not zip_path.is_file():
        raise FileNotFoundError(f"Zip file not found: {zip_path}")

    key = build_s3_key(bucket_prefix, zip_path.name)

    # Force multipart strategy for all uploads by setting a very low threshold.
    # S3/Boto3 handles minimum-part-size constraints internally.
    transfer_config = TransferConfig(
        multipart_threshold=1,
        multipart_chunksize=8 * 1024 * 1024,
        max_concurrency=10,
        use_threads=True,
    )

    s3_client = boto3.client("s3")
    s3_client.upload_file(
        Filename=str(zip_path),
        Bucket=bucket_name,
        Key=key,
        Config=transfer_config,
    )

    return key


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Upload a zip file to S3 using multipart upload."
    )
    parser.add_argument(
        "--zip-file-path",
        required=True,
        help="Full path to the zip file on the host machine (Windows path supported).",
    )
    parser.add_argument(
        "--bucket-name",
        required=True,
        help="Target S3 bucket name.",
    )
    parser.add_argument(
        "--bucket-prefix",
        required=True,
        help="Target S3 key prefix (folder path inside bucket).",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()

    try:
        object_key = upload_zip_multipart(
            zip_file_path=args.zip_file_path,
            bucket_name=args.bucket_name,
            bucket_prefix=args.bucket_prefix,
        )
        print(f"Upload successful: s3://{args.bucket_name}/{object_key}")
    except (FileNotFoundError, BotoCoreError, ClientError) as exc:
        print(f"Upload failed: {exc}")
        raise SystemExit(1)


if __name__ == "__main__":
    main()
