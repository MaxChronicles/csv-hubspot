# README.md

# HubSpot CSV Importer

A web application to upload CSV files and create HubSpot contacts (or leads) in batch or sequentially, with validation, duplicate checking, and logging.

---

## Table of Contents

- [README.md](#readmemd)
- [HubSpot CSV Importer](#hubspot-csv-importer)
  - [Table of Contents](#table-of-contents)
  - [Project Structure](#project-structure)
  - [Requirements](#requirements)
  - [Backend Setup](#backend-setup)
  - [Frontend Setup](#frontend-setup)
  - [Running the Project](#running-the-project)
    - [Backend](#backend)
    - [Frontend](#frontend)
  - [Environment Variables](#environment-variables)
  - [Logs](#logs)
  - [Notes](#notes)

---

## Project Structure

```
backend/
  ├── main.py                 # FastAPI app
  ├── models.py               # Pydantic models (UploadSummary, RowError)
  ├── services/
  │   ├── hubspot.py          # HubSpot API integration
  ├── utils.py                # CSV and email utilities
  ├── logger.py               # Log row function
  ├── logs/                   # CSV log folder
  └── venv/                   # Python virtual environment

frontend/
  ├── src/
  │   ├── components/
  │   │   ├── UploadFile.tsx
  │   │   ├── Summary.tsx
  │   ├── api.ts               # Axios CSV upload
  │   └── types.ts             # UploadSummary types
  ├── index.html
  └── package.json
```

---

## Requirements

- **Backend:**
  - Python 3.11+
  - `FastAPI`
  - `httpx`
  - `python-dotenv`
- **Frontend:**
  - Node.js 18+ (or managed via `nvm`)
  - Vite
  - React 18
  - Axios

---

## Backend Setup

1. Navigate to the backend folder:

```bash
cd backend
```

2. Create a virtual environment:

```bash
python -m venv venv
```

3. Activate the virtual environment:

- **Windows:**

```bash
venv\Scripts\activate
```

- **Mac/Linux:**

```bash
source venv/bin/activate
```

4. Install dependencies:

```bash
pip install -r requirements.txt
```

5. Create a `.env` file in `backend/`:

```env
HUBSPOT_PRIVATE_APP_TOKEN=your_hubspot_private_app_token
ALLOWED_ORIGINS=http://localhost:5173
LOG_DIR=./logs
```

6. Ensure the `logs` folder exists:

```bash
mkdir -p backend/logs
touch backend/logs/.gitkeep
```

---

## Frontend Setup

1. Navigate to the frontend folder:

```bash
cd frontend
```

2. Install dependencies:

```bash
npm install
```

3. Start the development server:

```bash
npm run dev
```

4. The frontend will be available at `http://localhost:5173`.

---

## Running the Project

### Backend

Run FastAPI with Uvicorn:

```bash
uvicorn main:app --reload
```

The backend will be available at `http://localhost:8000`.

### Frontend

```bash
npm run dev
```

The frontend communicates with the backend API at `/api/upload`.

---

## Environment Variables

- `HUBSPOT_PRIVATE_APP_TOKEN` – HubSpot private app token.
- `ALLOWED_ORIGINS` – Comma-separated list of allowed origins for CORS.
- `LOG_DIR` – Folder to store CSV log files.

---

## Logs

- Logs are stored in `backend/logs`.
- CSV logs can be ignored in Git with `.gitignore`:

```
backend/logs/*.csv
```

- Keep the folder with a `.gitkeep` placeholder.

---

## Notes

- The backend supports **batch** and **sequential** uploading to HubSpot.
- Validation includes:
  - Required fields: `name`, `email`, `company`, `phone`.
  - Email format check.
  - Duplicate detection within CSV.
- Error handling:
  - HubSpot API errors are logged.
  - Only the first error in a batch is returned if batch fails.
- Frontend:
  - `UploadFile` component handles CSV upload.
  - `Summary` component displays upload results.
  - Supports file re-uploads (with `key` trick for input reset).
