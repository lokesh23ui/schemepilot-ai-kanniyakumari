# Testing & Verification — SchemePilot AI

## Automated Backend Tests (`pytest`)

Test file: `backend/tests/test_api.py`

Run command:
```bash
cd backend
.\.venv\Scripts\python.exe -m pytest -v
```

### Covered Scenarios
1. **Health & Root Endpoints:** Verifies `/health` returns `status: "ok"`, active dialect, and AI mode.
2. **Authentication & RBAC:** Tests demo login (`officer`, `admin`, `evaluator`), password login failures (`401`), and role-based protection (`403` when `officer` accesses `/api/admin/audit-logs`, `200` for `admin`).
3. **Scheme Universe, Comparison & AI Explorer:** Tests listing (>= 15 schemes), `Tamil Nadu` and `Verification Required` filters, detail view, bookmarking, 3-way scheme comparison, and RAG `/api/schemes/explore`.
4. **End-to-End Project, Funding, PDF Upload, Compliance & PDF Export:** Creates a Village Panchayat solarisation project, verifies the 6-stage Agent Activity Timeline and PM Surya Ghar public-building eligibility guardrail, tests `/funding`, uploads a generated in-memory PDF to `/api/compliance/documents/upload`, runs `/api/compliance/evaluate`, updates roadmap task status, and verifies `/api/roadmaps/{id}/export/pdf` returns valid `%PDF` bytes.
5. **Admin Verification & Dashboard Analytics:** Verifies admin status promotion from `Verification Required` to `Active` and checks `/api/dashboard/analytics` counts.

## Frontend Production Build Verification

Run command:
```bash
cd frontend
npm run build
```
Verifies strict TypeScript compilation (`tsc -b`) and Vite production bundling (`dist/`).
