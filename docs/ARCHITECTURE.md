# Architecture — SchemePilot AI

## System Overview

SchemePilot AI uses a decoupled two-tier web architecture backed by a serverless PostgreSQL database and a server-side AI/RAG orchestration layer.

```
┌──────────────────────────────────────────────────────────────────────┐
│                   Frontend (Netlify / React + Vite)                  │
│  React Router (17 routes) • TanStack Query • Recharts • Tailwind     │
└──────────────────────────────────┬───────────────────────────────────┘
                                   │ HTTPS REST + JWT Bearer
┌──────────────────────────────────▼───────────────────────────────────┐
│                  Backend API (Render / FastAPI Python)               │
│  Auth & RBAC • Scheme Universe • Project Planner • Compliance Engine │
│  PDF Extraction (pypdf) • PDF Report Export (ReportLab)              │
│                                                                      │
│  ┌────────────────────────────────────────────────────────────────┐  │
│  │               8-Agent Backend Orchestration Layer              │  │
│  │  Discovery • Understanding • Matching • Funding • Convergence  │  │
│  │  Eligibility • Compliance Verification • DPR Roadmap Generator │  │
│  └───────────────────────┬────────────────────────┬───────────────┘  │
└──────────────────────────┼────────────────────────┼──────────────────┘
                           │                        │
            ┌──────────────▼───────────┐   ┌────────▼─────────────────┐
            │   Neon PostgreSQL + FTS  │   │  Google Gemini API       │
            │   20 Relational Tables   │   │  (Server-side only +     │
            │   & Document Chunks      │   │   Deterministic Fallback)│
            └──────────────────────────┘   └──────────────────────────┘
```

## Monorepo Layout

```
schemepilot-ai/
├── frontend/          # React + TypeScript + Vite SPA
├── backend/           # FastAPI + SQLAlchemy + Alembic + Pytest
├── docs/              # Technical, provenance, deployment, and demo docs
├── netlify.toml       # Netlify monorepo build & SPA fallback config
├── render.yaml        # Render Python web service blueprint
├── .env.example       # Safe environment variable template
└── README.md
```

## Security & Trust Boundaries

1. **No Frontend Secrets:** `GEMINI_API_KEY`, `JWT_SECRET`, and `DATABASE_URL` exist strictly on the backend server.
2. **RBAC Enforcement:** FastAPI dependency guards (`require_roles("admin")` and `require_roles("admin", "officer")`) enforce permissions at the API boundary.
3. **Upload Controls:** Document uploads validate `.pdf` / `.txt` MIME types and enforce a 10 MB ceiling.
4. **Rate Limiting & CORS:** `slowapi` rate-limits requests per IP and CORS restricts origins to configured frontend domains.
5. **Auditability:** Logins, scheme verifications, project analyses, compliance runs, and PDF exports append records to `audit_logs`.
