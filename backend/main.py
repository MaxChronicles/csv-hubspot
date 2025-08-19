import os
import time
from fastapi import FastAPI, UploadFile, File, HTTPException, Form
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
from typing import Set

from models import UploadSummary, RowError
from utils import iter_csv_rows, is_valid_email
from logger import log_row
from services.hubspot import create_contacts_batch, create_contacts_sequential, create_lead, create_leads_batch

load_dotenv()

ALLOWED = os.getenv("ALLOWED_ORIGINS", "http://localhost:5173").split(",")

app = FastAPI(title="HubSpot CSV Importer")
app.add_middleware(
    CORSMiddleware,
    allow_origins=[o.strip() for o in ALLOWED if o.strip()],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)

BATCH_SIZE = 100

@app.post("/api/upload", response_model=UploadSummary)
async def upload_csv(file: UploadFile = File(...), method: str = Form("batch")):
    start_time = time.time()
    if not file.filename.lower().endswith(".csv"):
        raise HTTPException(status_code=400, detail="Only .csv files are supported")

    bytes_data = await file.read()
    try:
        rows_iter, counts = iter_csv_rows(bytes_data)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    seen_emails: Set[str] = set()
    contacts_success = leads_success = duplicates = 0
    errors: list[RowError] = []
    valid_contacts = []
    
    for idx, row in enumerate(rows_iter, start=2):
        counts["total"] += 1
        name = row.get("name", "").strip()
        email = row.get("email", "").strip()
        company = row.get("company", "").strip()
        phone = row.get("phone", "").strip()
        row_errors = []

        # For checking missing fields
        missing = [f for f in ("name", "email", "company", "phone") if not row.get(f)]
        if missing:
            row_errors.append(f"Missing required fields: {', '.join(missing)}")

        # For checking email format is valid
        if email and not is_valid_email(email):
            row_errors.append("Invalid email format")

        # For checking if email already exists in seen emails
        if email in seen_emails:
            duplicates += 1
            row_errors.append("Duplicate in CSV")

        # If any errors in the row, log them
        if row_errors:
            for err in row_errors:
                errors.append(RowError(row=idx, email=email or None, error=err))
                log_row(idx, name or None, email or None, None, "error", err)
            continue

        # Adding to seen emails and appending current contact's details to valid_contacts
        seen_emails.add(email)
        valid_contacts.append({    
            "row": idx,
            "name": name,
            "email": email,
            "company": company,
            "phone": phone
        })

    ####################
    #     CONTACTS     #
    ####################
    if method == "sequential":
        results = await create_contacts_sequential(valid_contacts)
        for res in results:
            log_row(res["row"], res["name"], res["email"], res["status"], res.get("id", "N/A"), res.get("message", ""))

            if res["status"] == "success":
                contacts_success += 1
                if "id" in res:
                    lead_res = await create_lead(res["id"], res["name"])
                    log_row(res["row"], res["name"], res["email"], lead_res["status"], res.get("id", "N/A"), lead_res["message"])
                    if lead_res["status"] == "success":
                        leads_success += 1
                    else:
                        errors.append(RowError(row=res["row"], email=res["email"], error=lead_res["message"]))
            elif res["status"] == "duplicate":
                duplicates += 1
                errors.append(RowError(row=res["row"], email=res["email"], error="Duplicate Contact in HubSpot"))
            else:
                errors.append(RowError(row=res["row"], email=res["email"], error=res["message"]))

    else:
        results = await create_contacts_batch(valid_contacts)

        for res in results:
            log_row(res["row"], res["name"], res["email"], res["status"], res.get("id", "N/A"), res.get("message", ""))
            if res["status"] == "success":
                contacts_success += 1
            elif res["status"] == "duplicate":
                duplicates += 1
                errors.append(RowError(row=res["row"], email=res["email"], error="Duplicate Contact in Hubspot"))
            else:
                errors.append(RowError(row=res["row"], email=res["email"], error=res["message"]))

        new_contacts = [c for c in results if c["status"] == "success" and "id" in c]
        lead_results = await create_leads_batch(new_contacts)

        for res in lead_results:
            log_row(res["row"], res["name"], res["email"], res["status"], res.get("id", "N/A"), res["message"])
            if res["status"] == "success":
                leads_success += 1
            else:
                errors.append(RowError(row=res["row"], email=res["email"], error=res["message"]))

    elapsed_time = time.time() - start_time
    print(f"CSV upload and processing took {elapsed_time:.2f} seconds")

    return UploadSummary(
        total=counts.get("total", 0),
        contacts_success=contacts_success,
        leads_success=leads_success,
        duplicates=duplicates,
        errors=errors,
        time=elapsed_time,
    )