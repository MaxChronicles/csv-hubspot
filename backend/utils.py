import csv
import io
import re
from typing import Dict, Iterable, Tuple

EMAIL_REGEX = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")

REQUIRED = ["name", "email", "company", "phone"]

def iter_csv_rows(file_bytes: bytes) -> Tuple[Iterable[Dict[str, str]], Dict[str, int]]:
    text = file_bytes.decode("utf-8", errors="replace")
    reader = csv.DictReader(io.StringIO(text))
    if not reader.fieldnames:
        raise ValueError("CSV has no header row")
    missing = [c for c in REQUIRED if c not in [h.strip().lower() for h in reader.fieldnames]]
    if missing:
        raise ValueError(f"Missing required columns: {', '.join(missing)}")
    def _normalize_row(r: Dict[str, str]) -> Dict[str, str]:
        return {k.strip().lower(): (v or "").strip() for k, v in r.items()}
    return ( (_normalize_row(r) for r in reader), {"total": 0} )

def is_valid_email(email: str) -> bool:
    return bool(EMAIL_REGEX.match(email))