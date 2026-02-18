import argparse
from pathlib import Path

import boto3
from boto3.s3.transfer import TransferConfig
from botocore.exceptions import BotoCoreError, ClientError


def build_s3_key(prefix: str, relative_path: Path) -> str:
    normalized_rel = str(relative_path).replace("\\", "/")
    cleaned_prefix = (prefix or "").strip().strip("/")
    return f"{cleaned_prefix}/{normalized_rel}" if cleaned_prefix else normalized_rel


def upload_directory_multipart(folder_path: str, bucket_name: str, bucket_prefix: str) -> int:
    root = Path(folder_path).expanduser().resolve()
    if not root.exists() or not root.is_dir():
        raise NotADirectoryError(f"Directory not found: {root}")

    files = [p for p in root.rglob("*") if p.is_file()]
    if not files:
        raise FileNotFoundError(f"No files found in directory: {root}")

    transfer_config = TransferConfig(
        multipart_threshold=1,
        multipart_chunksize=8 * 1024 * 1024,
        max_concurrency=10,
        use_threads=True,
    )

    s3_client = boto3.client("s3")

    uploaded_count = 0
    for file_path in files:
        relative = file_path.relative_to(root)
        key = build_s3_key(bucket_prefix, relative)

        s3_client.upload_file(
            Filename=str(file_path),
            Bucket=bucket_name,
            Key=key,
            Config=transfer_config,
        )
        uploaded_count += 1
        print(f"Uploaded: {file_path} -> s3://{bucket_name}/{key}")

    return uploaded_count


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Upload all files in a directory to S3 using multipart upload."
    )
    parser.add_argument(
        "--folder-path",
        required=True,
        help="Path to local folder containing multiple objects (Windows path supported).",
    )
    parser.add_argument(
        "--bucket-name",
        required=True,
        help="Target S3 bucket name.",
    )
    parser.add_argument(
        "--bucket-prefix",
        required=True,
        help="Target S3 key prefix.",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()

    try:
        count = upload_directory_multipart(
            folder_path=args.folder_path,
            bucket_name=args.bucket_name,
            bucket_prefix=args.bucket_prefix,
        )
        print(f"Upload successful. Total files uploaded: {count}")
    except (NotADirectoryError, FileNotFoundError, BotoCoreError, ClientError) as exc:
        print(f"Upload failed: {exc}")
        raise SystemExit(1)


if __name__ == "__main__":
    main()
