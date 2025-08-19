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
    if not HUBSPOT_TOKEN:
        return {"row": contact.get("row"), "name": contact["name"], "email": contact["email"], "status": "error", "message": "Missing HUBSPOT_PRIVATE_APP_TOKEN"}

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
        data = response.json()
        return {
            "row": contact.get("row"),
            "name": data.get("properties", {}).get("firstname"),
            "email": data.get("email"),
            "status": "success",
            "message": "Created",
            "id": data.get("id")
        }
    elif response.status_code == 409:
        return {"row": contact.get("row"), "name": contact["name"],"email": contact["email"], "status": "duplicate", "message": "Already exists"}
    else:
        try:
            data = response.json()
            if "errors" in data and len(data["errors"]) > 0:
                message = data["errors"][0].get("message", "Unknown error")
            else:
                message = data.get("message", "Unknown error")
        except Exception:
            message = response.text

        return {
            "row": contact.get("row"),
            "name": contact["name"],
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

async def create_contacts_batch(contacts: List[Dict]) -> List[Dict]:
    if not HUBSPOT_TOKEN:
        return [{
            "row": c.get("row"),
            "name": c["name"],
            "email": c["email"],
            "status": "error",
            "message": "Missing HUBSPOT_PRIVATE_APP_TOKEN"
        } for c in contacts]

    payload = {
        "inputs": [
            {
                "properties": {
                    "email": c["email"],
                    "firstname": c.get("name", ""),
                    "company": c.get("company", ""),
                    "phone": c.get("phone", "")
                }
            }
            for c in contacts
        ]
    }
    headers = {
        "Authorization": f"Bearer {HUBSPOT_TOKEN}",
        "Content-Type": "application/json"
    }

    async with httpx.AsyncClient(timeout=15) as client:
        response = await client.post(HUBSPOT_API_CONTACTS_BATCH_URL, json=payload, headers=headers)

    results: List[Dict] = []

    if response.status_code == 201:
        data = response.json()
        for i, obj in enumerate(data.get("results", [])):
            results.append({
                "row": contacts[i].get("row"),
                "name": obj.get("properties", {}).get("firstname"),
                "email": contacts[i]["email"],
                "status": "success",
                "message": "Created",
                "id": obj.get("id")
            })
    elif response.status_code == 409:
        for c in contacts:
            results.append({
                "row": c.get("row"),
                "name": c["name"],
                "email": c["email"],
                "status": "duplicate",
                "message": "Already exists"
            })
    else:
        try:
            data = response.json()
            if "results" in data:
                for i, res in enumerate(data["results"]):
                    if "errors" in res:
                        err_msg = res["errors"][0].get("message", "Unknown error")
                        results.append({
                            "row": contacts[i].get("row"),
                            "name": contacts[i]["name"],
                            "email": contacts[i]["email"],
                            "status": "error",
                            "message": f"HubSpot error {response.status_code}: {err_msg}"
                        })
                    else:
                        results.append({
                            "row": contacts[i].get("row"),
                            "name": contacts[i]["name"],
                            "email": contacts[i]["email"],
                            "status": "success",
                            "message": "Created",
                            "id": res.get("id")
                        })
            else:
                message = data.get("message", response.text)
                for c in contacts:
                    results.append({
                        "row": c.get("row"),
                        "name": c["name"],
                        "email": c["email"],
                        "status": "error",
                        "message": f"HubSpot error {response.status_code}: {message}"
                    })
        except Exception:
            for c in contacts:
                results.append({
                    "row": c.get("row"),
                    "name": c["name"],
                    "email": c["email"],
                    "status": "error",
                    "message": response.text
                })

    return results

async def create_lead(contact_id: str, lead_name: str = None) -> Dict:
    if not HUBSPOT_TOKEN:
        return {"status": "error", "message": "Missing HUBSPOT_PRIVATE_APP_TOKEN"}

    payload = {
        "properties": {
            "hs_lead_name": lead_name or f"Lead for {contact_id}",
            "hs_lead_type": "NEW_BUSINESS",
            "hs_lead_label": "HOT"
        },
        "associations": [
            {
                "to": { "id": contact_id },
                "types": [
                    { "associationCategory": "HUBSPOT_DEFINED", "associationTypeId": 578 }
                ]
            }
        ]
    }

    headers = {
        "Authorization": f"Bearer {HUBSPOT_TOKEN}",
        "Content-Type": "application/json"
    }

    async with httpx.AsyncClient(timeout=15) as client:
        response = await client.post(HUBSPOT_API_LEADS_URL, json=payload, headers=headers)

    if response.status_code == 201:
        return {"status": "success", "message": "Lead created", "id": response.json().get("id")}
    else:
        try:
            data = response.json()
            message = data.get("message", response.text)
        except Exception:
            message = response.text
        return {"status": "error", "message": f"HubSpot error {response.status_code}: {message}"}

async def create_leads_batch(contacts: List[Dict]) -> List[Dict]:
    if not HUBSPOT_TOKEN:
        return [{
            "row": c.get("row"),
            "name": c.get("name"),
            "email": c.get("email"),
            "status": "error",
            "message": "Missing HUBSPOT_PRIVATE_APP_TOKEN"
        } for c in contacts]

    payload = {
        "inputs": [
            {
                "properties": {
                    "hs_lead_name": c.get("name", f"Lead for {c['email']}"),
                    "hs_lead_type": "NEW_BUSINESS",
                    "hs_lead_label": "HOT"
                },
                "associations": [
                    {
                        "to": { "id": c["id"] },
                        "types": [
                            { "associationCategory": "HUBSPOT_DEFINED", "associationTypeId": 578 }
                        ]
                    }
                ]
            }
            for c in contacts if "id" in c
        ]
    }

    headers = {
        "Authorization": f"Bearer {HUBSPOT_TOKEN}",
        "Content-Type": "application/json"
    }

    async with httpx.AsyncClient(timeout=15) as client:
        response = await client.post(HUBSPOT_API_LEADS_BATCH_URL, json=payload, headers=headers)

    results: List[Dict] = []

    if response.status_code == 201:
        data = response.json()
        for i, obj in enumerate(data.get("results", [])):
            results.append({
                "row": contacts[i].get("row"),
                "name": contacts[i]["name"],
                "email": contacts[i]["email"],
                "status": "success",
                "message": "Lead created",
                "id": obj.get("id")
            })
    else:
        try:
            data = response.json()
            if "results" in data:
                for i, res in enumerate(data["results"]):
                    if "errors" in res:
                        err_msg = res["errors"][0].get("message", "Unknown error")
                        results.append({
                            "row": contacts[i].get("row"),
                            "name": contacts[i]["name"],
                            "email": contacts[i]["email"],
                            "status": "error",
                            "message": f"HubSpot error {response.status_code}: {err_msg}"
                        })
                    else:
                        results.append({
                            "row": contacts[i].get("row"),
                            "name": contacts[i]["name"],
                            "email": contacts[i]["email"],
                            "status": "success",
                            "message": "Lead created",
                            "id": res.get("id")
                        })
            else:
                message = data.get("message", response.text)
                for c in contacts:
                    results.append({
                        "row": c.get("row"),
                        "name": c.get("name"),
                        "email": c.get("email"),
                        "status": "error",
                        "message": f"HubSpot error {response.status_code}: {message}"
                    })
        except Exception:
            for c in contacts:
                results.append({
                    "row": c.get("row"),
                    "name": c.get("name"),
                    "email": c.get("email"),
                    "status": "error",
                    "message": response.text
                })

    return results