# AI & RAG Workflow — SchemePilot AI

## 8-Agent Backend Orchestration

1. **SchemeDiscoveryAgent:** Hybrid RAG search over `document_chunks` using PostgreSQL full-text search (`to_tsvector` / `plainto_tsquery`) + vector cosine similarity.
2. **ProjectUnderstandingAgent:** Extracts structured parameters (`extracted_sector`, `jurisdiction_level`, `applicant_entity`, `building_types`, `key_components`) validated by Pydantic (`ExtractedProjectParams`).
3. **SchemeMatchingAgent:** Applies a transparent, non-arbitrary 100-point rubric:
   - **Sector Alignment (0–30)**
   - **Applicant & Jurisdiction Eligibility (0–30)** (e.g., flags PM Surya Ghar as `Ineligible` for standard public buildings because residential CFA applies only to homeowners)
   - **Component Coverage (0–25)**
   - **Financial & Status Readiness (0–15)**
4. **FundingAnalysisAgent:** Computes Central, State, and Local/Community shares respecting scheme financial ceilings.
5. **SchemeConvergenceValidationAgent:** Evaluates pairwise compatibility strictly against documented guideline rules (e.g., `XV-FC + AGAMT-II`, `XV-FC + MPLADS`, `NNT + XV-FC`, `PM-SHRI + NNT`), flagging anti-duplication guardrails.
6. **EligibilityAssessmentAgent:** Evaluates individual scheme rules against project parameters.
7. **ComplianceVerificationAgent:** Evaluates extracted PDF text + officer inputs against scheme rules and financial ceilings, outputting `Pass`, `Fail`, or `Needs Verification` with official citations.
8. **DprRoadmapGenerationAgent:** Generates the 9-stage DPR & Implementation Pathway tailored to Tamil Nadu & Central departments.

## RAG Pipeline

`Official Guideline / Uploaded PDF` → `pypdf extraction` → `Text cleaning` → `Paragraph-aware chunking` → `Embedding generation (text-embedding-004 or deterministic feature hash)` → `PostgreSQL storage` → `Hybrid FTS + Cosine Retrieval` → `Context-grounded response + Source citations`

## Transparent Mode Labeling

- When `GEMINI_API_KEY` is configured on the server, Gemini (`gemini-2.5-flash`) performs structured extraction and grounded synthesis (`mode = "gemini_rag"`).
- When `GEMINI_API_KEY` is absent, SchemePilot AI runs its deterministic rule + hybrid-RAG engine (`mode = "deterministic_demo"`) and explicitly labels the execution mode in both API responses and the **Agent Activity Timeline** UI.
