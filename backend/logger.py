import csv
import os
from datetime import datetime
from typing import Optional

LOG_DIR = os.getenv("LOG_DIR", "./logs")

os.makedirs(LOG_DIR, exist_ok=True)

_run_ts = datetime.now().strftime("%Y%m%d_%H%M%S")
RUN_LOG_PATH = os.path.join(LOG_DIR, f"import_{_run_ts}.csv")
ALL_LOG_PATH = os.path.join(LOG_DIR, "imports_all.csv")

_HEADERS = ["timestamp", "row", "name", "email", "status", "id", "message"]

for p in (RUN_LOG_PATH, ALL_LOG_PATH):
    if not os.path.exists(p):
        with open(p, "w", newline="", encoding="utf-8") as f:
            csv.writer(f).writerow(_HEADERS)

def log_row(row: int, name: Optional[str] = "", email: Optional[str] = "", status: str = "", id: Optional[str] = "", message: str = "") -> None:
    ts = datetime.now().isoformat(timespec="seconds")
    record = [ts, row, name, email, status, id, message]
    for p in (RUN_LOG_PATH, ALL_LOG_PATH):
        with open(p, "a", newline="", encoding="utf-8") as f:
            csv.writer(f).writerow(record)