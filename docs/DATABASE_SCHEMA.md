# Database Schema — SchemePilot AI

All tables use **UUID primary keys** (`sqlalchemy.Uuid(as_uuid=False)` mapping to native `UUID` on PostgreSQL), indexed foreign keys, and UTC timestamps.

## Core Relational Tables (20 Tables)

| Group | Table | Purpose |
| :--- | :--- | :--- |
| **Auth & RBAC** | `roles` | Role definitions (`admin`, `officer`, `evaluator`) and permission lists |
| | `users` | Officer/admin/evaluator accounts with bcrypt password hashes |
| **Scheme Universe** | `schemes` | Core scheme metadata, level (`Central` / `Tamil Nadu`), status, official URLs |
| | `scheme_eligibility_rules` | Structured applicant, location, income, age, and technical rules |
| | `scheme_funding_details` | Assistance type, Centre:State:Beneficiary shares, ceilings, eligible/prohibited items |
| | `scheme_documents` | Required application documents and official guidelines |
| | `scheme_sources` | Circular numbers, publication dates, and verification sources |
| | `scheme_verification_history` | Chronological status transitions (`Draft` → `Active` / `Verification Required`) |
| | `user_bookmarks` | Officer scheme bookmarks (`UNIQUE(user_id, scheme_id)`) |
| **RAG Storage** | `document_chunks` | Cleaned guideline & uploaded PDF chunks with embedding vectors & section citations |
| **Project Planning** | `projects` | Development intent, location, budget, components, status, and `agent_timeline` JSON |
| | `project_requirements` | Structured parameters extracted by `ProjectUnderstandingAgent` |
| | `scheme_matches` | Explainable 4-factor score breakdown, reasons, restrictions, and indicative share |
| **Compliance & Docs** | `uploaded_documents` | Uploaded PDF/TXT metadata, page count, and extracted text |
| | `compliance_assessments` | Overall `Pass` / `Fail` / `Needs Verification` audit and authority notice |
| | `compliance_checklist_items` | Per-requirement audit result, explanation, evidence, and guideline section |
| **Roadmaps & Audit** | `implementation_roadmaps` | 9-phase DPR roadmap header |
| | `roadmap_tasks` | Steps 1–9 with responsible authority, required docs, dependencies, and status |
| | `reports` | Tracked executive & PDF report export history |
| | `audit_logs` | Immutable security and compliance audit trail |

## Migrations & Seeding

- Managed via Alembic (`backend/alembic/versions/`).
- Idempotent seed script (`python -m app.db.seed`) initializes roles, demo accounts, 19 verified schemes, RAG chunks, and 2 preloaded demo projects.
