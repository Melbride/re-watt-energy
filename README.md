# Re-Watt Energy

## Project Overview

Re-Watt Energy is a marketplace prototype that connects suppliers of agricultural and organic materials with businesses looking for feedstock. Suppliers can list materials, buyers can post requirements, and the platform supports matching and transaction workflows. An optional AI service provides material and compatibility insights.

## Tech Stack

- **Frontend:** React, TypeScript, Vite
- **Backend:** Python, FastAPI, SQLAlchemy
- **Data:** SQLite for local development; PostgreSQL for deployment
- **AI:** Separate FastAPI service using Groq
- **Deployment:** Render Blueprint (`render.yaml`)

## Getting Started

You’ll need Python 3.12, Node.js, and npm. In the first terminal, start the backend from the repository root:

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
uvicorn app.main:app --reload
```

In a separate second terminal, start the frontend from the repository root:

```powershell
cd backend/frontend
npm ci
npm run dev -- --port 5174
```

Open `http://localhost:5174` to explore the app. The API runs at `http://localhost:8000`; browse its interactive docs at `http://localhost:8000/docs` or see [`API.md`](API.md). The AI service in `ai-service/` is optional and requires its own environment setup and Groq API key.

Copy settings from the `.env.example` files as needed. Keep actual credentials in local `.env` files and out of Git. The Render Blueprint deploys `backend/frontend/` as the static site and `backend/` as the API; the AI service is deployed separately.
