# IT Backup Automation
_Automated local snapshots with optional S3 off-site copies, built in Python._

This project gives you a compact, auditable toolkit for protecting folders that change frequently (Excel financials, SQL dumps, CAD projects, lab exports, and similar assets). Each run creates a timestamped copy on local storage and, when configured, mirrors the same files to Amazon S3 so you always have a point-in-time version you can roll back to.

---

## Why it matters for IT
- **Change safety net:** snapshot configs or shared drives before updates, patches, or user-driven edits.
- **Off-site compliance:** mirror to S3 with your own IAM controls for disaster recovery without vendor lock-in.
- **Auditability:** every run is logged with timestamps and destinations.
- **Training value:** demonstrates environment management, logging, scheduling, and AWS SDK usage in a small repo.

---

## Components

| File | Purpose |
| --- | --- |
| `backup_local.py` | Copies `SOURCE_DIR` into `DEST_DIR/backup_<timestamp>` using `shutil.copytree`. |
| `backup_s3.py` | Uploads the same directory tree to `s3://S3_BUCKET/backups/<timestamp>/` via `boto3`. |
| `auto_backup_demo.py` | Test harness that mutates a file and triggers both backup scripts on a schedule. |
| `logs/backup_*.log` | Rolling text logs capturing every backup start/end, success, and error. |
| `.env` | Personal configuration for credentials, regions, and folder paths (ignored by Git). |

---

## Requirements
- Python 3.12 or newer
- Pip packages from `requirements.txt` (`boto3`, `python-dotenv`)
- AWS credentials with permission to write to the chosen bucket (only needed for S3 uploads)

---

## Quick start

```bash
python -m venv .venv
.venv\Scripts\activate       # Windows
# source .venv/bin/activate  # macOS/Linux
pip install -r requirements.txt
```

Create `.env` (copy/paste and customize):

```
AWS_ACCESS_KEY_ID=your_access_key
AWS_SECRET_ACCESS_KEY=your_secret
AWS_REGION=us-east-1
S3_BUCKET=your_bucket_name
SOURCE_DIR=./sample_source
DEST_DIR=./sample_backup      # optional override
```

> Keep `.env` private; the file is already ignored by Git.

---

## Running backups

### Local snapshot
```bash
python backup_local.py
```
- Output directory: `DEST_DIR/backup_YYYYMMDD_HHMMSS/`
- Log file: `logs/backup_local.log`

### S3 upload
```bash
python backup_s3.py
```
- Upload prefix: `s3://S3_BUCKET/backups/YYYMMDD_HHMMSS/`
- Log file: `logs/backup_s3.log`
- Script exits early if `S3_BUCKET` is missing from `.env`.

### Continuous demo / rapid testing
```bash
python auto_backup_demo.py --interval 60 --iterations 0
```
- Appends a random timestamped line to `sample_source/test1.txt` (override with `--mutate-file`).
- Executes `backup_local.py` every loop and `backup_s3.py` when `S3_BUCKET` is set (skip with `--skip-s3`).
- `--interval` sets the delay in seconds; `--iterations 0` runs until Ctrl+C.

Use this script when you want to see backups appear every minute without manually changing files.

---

## Scheduling examples

**Windows Task Scheduler**
1. Action: `Program/script = python`
2. Add arguments: `backup_local.py` (create a second task for `backup_s3.py` if needed)
3. Start in: path to the repository
4. Trigger: Daily, On logon, or Repeat task every X minutes.

**Linux/macOS cron**
```
0 * * * * cd /path/to/it-backup-automation && /usr/bin/python3 backup_local.py >> logs/cron.log 2>&1
```
Adjust the cadence (for example `*/15 * * * *`) and duplicate the entry for the S3 script if desired.

---

## Verifying backups
- Check `logs/backup_local.log` and `logs/backup_s3.log` for timestamps or errors.
- Inspect `sample_backup/backup_<timestamp>/` (or your custom `DEST_DIR`) to confirm files exist.
- In S3, files appear under `backups/<timestamp>/...` mirroring your local folder structure.
- To review changes, diff two timestamped folders or download two S3 prefixes and compare with your preferred tool (`fc`, `diff`, `WinMerge`, etc.).

---

## Project layout
```
it-backup-automation/
|-- backup_local.py
|-- backup_s3.py
|-- auto_backup_demo.py
|-- requirements.txt
|-- .env                # you create this; never commit
|-- sample_source/
|-- sample_backup/
|-- logs/
`-- README.md
```

---

## Troubleshooting
- **Missing folder errors:** ensure `SOURCE_DIR` in `.env` exists; destination folders are created automatically.
- **S3 uploads skipped:** the demo harness only runs `backup_s3.py` when `S3_BUCKET` is set; verify env vars and IAM permissions.
- **Long or unicode paths on Windows:** keep folder names simple ASCII or prefix with `\\?\` for very long paths.
- **Credential problems:** test via `aws sts get-caller-identity` or `aws s3 ls s3://your-bucket` using the same keys.

---

## Ideas for extension
- Email or chat alerts on failure
- Incremental backups or pruning policies
- Restore helper script for copying a timestamped folder back into production
- Packaging as a CLI tool or Windows service for easier deployment
