import os
from datetime import datetime
from pathlib import Path
import boto3
from botocore.exceptions import ClientError
from dotenv import load_dotenv

# Load .env if present
BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")

# Config from env (required: S3_BUCKET)
AWS_REGION = os.getenv("AWS_REGION", "us-east-1")
S3_BUCKET = os.getenv("S3_BUCKET", "")  # REQUIRED
SOURCE_DIR = os.getenv("SOURCE_DIR", "./sample_source")
LOG_DIR = BASE_DIR / "logs"
LOG_DIR.mkdir(exist_ok=True)

def log(message: str):
    ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    line = f"[{ts}] {message}"
    print(line)
    with open(LOG_DIR / "backup_s3.log", "a", encoding="utf-8") as f:
        f.write(line + "\n")

def upload_dir_to_s3(local_dir: Path, bucket: str, prefix: str):
    s3 = boto3.client("s3", region_name=AWS_REGION)
    local_dir = Path(local_dir)
    if not local_dir.exists():
        log(f"ERROR: Source directory not found: {local_dir}")
        return

    for root, _, files in os.walk(local_dir):
        for name in files:
            local_path = Path(root) / name
            key = str(Path(prefix) / local_path.relative_to(local_dir)).replace("\\", "/")
            try:
                s3.upload_file(str(local_path), bucket, key)
                log(f"Uploaded: {local_path} -> s3://{bucket}/{key}")
            except ClientError as e:
                log(f"ERROR: {e}")

if __name__ == "__main__":
    if not S3_BUCKET:
        log("ERROR: S3_BUCKET is not set. Create a .env with S3_BUCKET=<your-bucket>")
        raise SystemExit(1)

    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    s3_prefix = f"backups/{stamp}"
    log(f"Starting S3 upload: {SOURCE_DIR} -> s3://{S3_BUCKET}/{s3_prefix}")
    upload_dir_to_s3(Path(SOURCE_DIR), S3_BUCKET, s3_prefix)
    log("S3 backup finished.")
