import argparse
import os
import secrets
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path

from dotenv import load_dotenv

# Base paths and environment loading
BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env", override=True)


def append_random_line(file_path: Path) -> str:
    """Create the file (if needed) and append a timestamped random line."""
    file_path.parent.mkdir(parents=True, exist_ok=True)
    line = f"{datetime.now().isoformat()} :: {secrets.token_hex(8)}"
    with open(file_path, "a", encoding="utf-8") as handle:
        handle.write(line + "\n")
    return line


def run_backup(script_name: str, env: dict):
    """Invoke one of the backup scripts as a subprocess."""
    subprocess.run([sys.executable, str(BASE_DIR / script_name)], check=True, env=env)


def main():
    parser = argparse.ArgumentParser(
        description="Continuously mutate a file and trigger the backup scripts."
    )
    parser.add_argument(
        "--interval",
        type=int,
        default=60,
        help="Seconds to wait between iterations (default: 60).",
    )
    parser.add_argument(
        "--iterations",
        type=int,
        default=5,
        help="How many rounds to run; 0 means run until interrupted (default: 5).",
    )
    parser.add_argument(
        "--mutate-file",
        default="sample_source/test1.txt",
        help="Relative path of the file to edit before each backup.",
    )
    parser.add_argument(
        "--skip-s3",
        action="store_true",
        help="Only run the local backup script (skip the S3 upload).",
    )
    args = parser.parse_args()

    mutate_path = (BASE_DIR / args.mutate_file).resolve()
    env = os.environ.copy()

    print(
        f"Starting auto backup demo.\n"
        f"  Mutating: {mutate_path}\n"
        f"  Interval: {args.interval}s\n"
        f"  Iterations: {'infinite' if args.iterations == 0 else args.iterations}\n",
        flush=True,
    )

    iteration = 0
    try:
        while True:
            iteration += 1
            line = append_random_line(mutate_path)
            print(f"[{iteration}] Wrote line: {line}", flush=True)

            run_backup("backup_local.py", env)

            if not args.skip_s3:
                if env.get("S3_BUCKET"):
                    run_backup("backup_s3.py", env)
                else:
                    print(
                        "[warn] S3_BUCKET not set: skipping backup_s3.py. "
                        "Set it in .env to enable uploads.",
                        flush=True,
                    )

            if args.iterations and iteration >= args.iterations:
                break

            time.sleep(args.interval)
    except KeyboardInterrupt:
        print("Canceled by user.", flush=True)


if __name__ == "__main__":
    main()
