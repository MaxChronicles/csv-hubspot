from pydantic import BaseModel, EmailStr
from typing import Optional, List

REQUIRED_COLUMNS = ["name", "email", "company", "phone"]

class RowError(BaseModel):
    row: int
    email: Optional[str] = None
    error: str

class UploadSummary(BaseModel):
    total: int
    contacts_success: int
    leads_success: int
    duplicates: int
    errors: List[RowError]
    time: float