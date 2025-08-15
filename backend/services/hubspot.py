# services/hubspot.py
import os
import httpx
from typing import List, Dict
from dotenv import load_dotenv

load_dotenv()

HUBSPOT_TOKEN = os.getenv("HUBSPOT_PRIVATE_APP_TOKEN")
HUBSPOT_API_CONTACTS_URL = "https://api.hubapi.com/crm/v3/objects/contacts"
HUBSPOT_API_CONTACTS_BATCH_URL = "https://api.hubapi.com/crm/v3/objects/contacts/batch/create"
HUBSPOT_API_LEADS_URL = "https://api.hubapi.com/crm/v3/objects/leads"
HUBSPOT_API_LEADS_BATCH_URL = "https://api.hubapi.com/crm/v3/objects/leads/batch/create"

async def create_contact(contact: Dict) -> Dict:
    """
    Create a single contact in HubSpot.
    Returns a dict with row, email, status, message
    """
    if not HUBSPOT_TOKEN:
        return {"row": contact.get("row"), "email": contact["email"], "status": "error", "message": "Missing HUBSPOT_PRIVATE_APP_TOKEN"}

    payload = {
        "properties": {
            "email": contact["email"],
            "firstname": contact.get("name", ""),
            "company": contact.get("company", ""),
            "phone": contact.get("phone", "")
        }
    }

    headers = {
        "Authorization": f"Bearer {HUBSPOT_TOKEN}",
        "Content-Type": "application/json"
    }

    async with httpx.AsyncClient(timeout=15) as client:
        response = await client.post(HUBSPOT_API_CONTACTS_URL, json=payload, headers=headers)
    if response.status_code == 201:
        return {"row": contact.get("row"), "email": contact["email"], "status": "success", "message": "Created"}
    elif response.status_code == 409:
        return {"row": contact.get("row"), "email": contact["email"], "status": "duplicate", "message": "Already exists"}
    else:
        try:
            data = response.json()
            if "errors" in data and len(data["errors"]) > 0:
                message = data["errors"][0].get("message", "Unknown error")
            else:
                message = data.get("message", "Unknown error")
        except json.JSONDecodeError:
            message = response.text

        return {
            "row": contact.get("row"),
            "email": contact["email"],
            "status": "error",
            "message": f"HubSpot error {response.status_code}: {message}"
        }
    
async def create_contacts_sequential(contacts: List[Dict]) -> List[Dict]:
    """
    Calls create_contact for each contact one by one
    """
    results = []
    for c in contacts:
        res = await create_contact(c)
        results.append(res)
    return results

async def create_contacts_batch(contacts: List[Dict]) -> Dict:
    if not HUBSPOT_TOKEN:
        return "error", "Missing HUBSPOT_PRIVATE_APP_TOKEN"

    payload = {
        "inputs": [
            {"properties": {
                "email": c["email"],
                "firstname": c.get("name", ""),
                "company": c.get("company", ""),
                "phone": c.get("phone", "")
            }}
            for c in contacts
        ]
    }
    headers = {
        "Authorization": f"Bearer {HUBSPOT_TOKEN}",
        "Content-Type": "application/json"
    }

    async with httpx.AsyncClient(timeout=15) as client:
        response = await client.post(HUBSPOT_API_CONTACTS_BATCH_URL, json=payload, headers=headers)

    if response.status_code == 201:
        return {"row": None, "email": None, "status": "success", "message": f"Created {len(contacts)} contacts"}
    elif response.status_code == 409:
        return {"row": None, "email": None, "status": "duplicate", "message": "Some contacts already exist"}
    else:
        # Try to get first failing contact
        row, email, message = None, None, None
        try:
            data = response.json()
            if "results" in data and "errors" in data["results"][0]:
                first_error = data["results"][0]["errors"][0]
                index = first_error.get("index", 0)
                row = contacts[index].get("row")
                email = contacts[index]["email"]
                message = first_error.get("message", "Unknown error")
            elif "errors" in data and len(data["errors"]) > 0:
                first_error = data["errors"][0]
                message = first_error.get("message", data.get("message", "Unknown error"))
        except json.JSONDecodeError:
            message = response.text

        return {"row": row, "email": email, "status": "error", "message": f"HubSpot error {response.status_code}: {message}"}