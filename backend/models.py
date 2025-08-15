from pydantic import BaseModel, EmailStr
from typing import Optional, List

REQUIRED_COLUMNS = ["name", "email", "company", "phone"]

# class Lead(BaseModel):
#     name: str
#     email: EmailStr
#     company: str
#     phone: str

class RowError(BaseModel):
    row: int
    email: Optional[str] = None
    error: str

class UploadSummary(BaseModel):
    total: int
    success: int
    duplicates: int
    errors: List[RowError]
    time: float