import os
import shutil
from datetime import datetime

# Directories
SOURCE_DIR = os.getenv("SOURCE_DIR", "./sample_source")
DEST_DIR = os.getenv("DEST_DIR", "./sample_backup")
LOG_DIR = "logs"
os.makedirs(LOG_DIR, exist_ok=True)

def log(message):
    """Write log messages to a file."""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    line = f"[{timestamp}] {message}"
    print(line)
    with open(os.path.join(LOG_DIR, "backup_local.log"), "a") as f:
        f.write(line + "\n")

def backup_once():
    """Perform a one-time folder backup."""
    if not os.path.exists(SOURCE_DIR):
        log(f"ERROR: Source directory not found: {SOURCE_DIR}")
        return
    os.makedirs(DEST_DIR, exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    destination = os.path.join(DEST_DIR, f"backup_{timestamp}")
    shutil.copytree(SOURCE_DIR, destination)
    log(f"Backup completed successfully: {destination}")

if __name__ == "__main__":
    log(f"Starting local backup: {SOURCE_DIR} -> {DEST_DIR}")
    backup_once()
    log("Backup finished.")
