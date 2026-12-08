# SchemePilot AI

**Tagline:** *From Development Intent to Verified Government Funding.*  
**Hackathon:** Kanniyakumari Hackathon | **Problem Statement:** KKH-26 — Government Schemes Planning & Decision Support System | **Track:** Software & AI

---

## Overview

**SchemePilot AI** is an AI-native Government Technology (GovTech) SaaS platform built for District-level officers, Block Development Officers (BDOs), government departments, and compliance teams. It enables officials to move from a natural-language development objective to verified Central and Tamil Nadu scheme discovery, explainable eligibility scoring, documented multi-scheme funding convergence, PDF-grounded compliance verification, and 9-stage DPR implementation roadmaps.

> **Pure Software Focus:** SchemePilot AI contains zero hardware, IoT, or field-camera dependencies. Every workflow focuses on policy intelligence, RAG document grounding, relational data integrity, compliance auditing, and administrative decision support.

---

## Core Product Modules

1. **Scheme Universe (`/schemes`, `/schemes/:id`, `/schemes/compare`, `/explorer`)**
   - 19 verified Central Government and Tamil Nadu State Government schemes with original official source URLs and last-verified dates.
   - Multi-attribute filters (Central vs Tamil Nadu, Sector, Department, Beneficiary, Status, Assistance Type, Bookmarks).
   - 3-way side-by-side Scheme Comparison and RAG-powered AI Scheme Explorer.
2. **AI Project-to-Scheme Planning Engine (`/planner`, `/planner/:projectId/results`)**
   - 8-agent backend orchestration with an observable 6-stage **Agent Activity Timeline**.
   - Transparent 100-point scoring rubric (`Sector 30 + Jurisdiction/Applicant 30 + Components 25 + Financial/Status Fit 15`).
3. **Funding & Convergence Intelligence (`/funding`)**
   - Central, State, and Community/Local Body contribution breakdown with Recharts visualizations.
   - Strict convergence validation against documented scheme provisions and anti-duplication guardrails.
4. **AI Eligibility & Compliance Engine (`/compliance`, `/documents`)**
   - Upload supporting PDF/TXT documents (`pypdf` text extraction + RAG chunk indexing).
   - Generates itemized `Pass` / `Fail` / `Needs Verification` checklists with guideline citations and statutory authority notices.
5. **DPR & Implementation Roadmap Assistant (`/roadmaps`, `/reports`)**
   - 9-stage departmental pathway from Concept Preparation to Progress Monitoring with task status updates and one-click ReportLab PDF export.
6. **Government Intelligence Dashboard & Admin Console (`/dashboard`, `/admin`, `/admin/verifications`)**
   - Live SQL-computed KPIs, sector/level/funding charts, role-based access control (`admin`, `officer`, `evaluator`), scheme verification queue, and immutable audit logs.

---

## Technology Stack

- **Frontend:** React 18, TypeScript, Vite, Tailwind CSS, shadcn/ui-style components, React Router, TanStack Query, Recharts, Lucide Icons, Zod.
- **Backend:** Python 3.11+, FastAPI, Pydantic v2, SQLAlchemy 2.0, Alembic, JWT (`pyjwt` + `bcrypt`), `pypdf`, `reportlab`, `slowapi`.
- **Database:** PostgreSQL (Neon serverless in production; SQLite fallback for isolated unit testing).
- **AI / RAG:** Google Gemini API (`gemini-2.5-flash` + `text-embedding-004`) via server-side provider abstraction, hybrid PostgreSQL Full-Text Search + vector cosine similarity, and deterministic demo mode when `GEMINI_API_KEY` is unset.

---

## Quick Local Setup

### 1. Backend
```bash
cd backend
python -m venv .venv
# Windows: .venv\Scripts\activate  |  Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
alembic upgrade head
python -m app.db.seed
uvicorn app.main:app --reload --port 8000
```
- OpenAPI Swagger UI: `http://localhost:8000/docs`
- Health Check: `http://localhost:8000/health`

### 2. Frontend
```bash
cd frontend
npm install
npm run dev
```
- App URL: `http://localhost:5173`

### 3. Environment Configuration
Copy `.env.example` to `.env` (in `backend/.env` or `frontend/.env` as needed):
- `DATABASE_URL` — Neon PostgreSQL connection string (`postgresql+psycopg://...`)
- `JWT_SECRET` — Strong random signing secret
- `GEMINI_API_KEY` — Optional server-side Gemini API key (if omitted, deterministic demo mode runs cleanly and labels its mode transparently)
- `FRONTEND_ORIGIN` — Deployed Netlify URL for CORS
- `VITE_API_BASE_URL` — Deployed Render API URL for frontend

---

## Demo Login Instructions

Evaluators and judges can explore immediately without creating an account using the one-click **Demo Login** buttons on `/` or `/login`, or via credentials:

| Role | Email | Password | Capabilities |
| :--- | :--- | :--- | :--- |
| **Development Officer** | `officer@schemepilot.gov.in` | `SchemePilot@2026` | Create projects, run AI analysis, upload PDFs, audit compliance, export PDF roadmaps |
| **Administrator** | `admin@schemepilot.gov.in` | `AdminPilot@2026` | Verify/edit schemes, add records, manage user roles, view audit logs |
| **Evaluator (Read-Only)** | `evaluator@schemepilot.gov.in` | `Evaluate@2026` | Browse schemes, inspect preloaded demo analyses, export PDF reports |

**Preloaded Demo Project:** *"Solarisation of Public Buildings in a Village Panchayat"* (Theroor Village Panchayat, Kanniyakumari — ₹18,50,000).

---

## Documentation Index

- [Architecture](docs/ARCHITECTURE.md)
- [Database Schema](docs/DATABASE_SCHEMA.md)
- [AI & RAG Workflow](docs/AI_WORKFLOW.md)
- [Data Provenance & Verification](docs/DATA_PROVENANCE.md)
- [Deployment Guide](docs/DEPLOYMENT.md)
- [Demo & Video Script](docs/DEMO_SCRIPT.md)
- [Testing & Verification](docs/TESTING.md)
