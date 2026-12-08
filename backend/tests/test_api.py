import io
import os
import tempfile

import pytest
from fastapi.testclient import TestClient
from reportlab.pdfgen import canvas

# Use an isolated temporary SQLite file per test session
_tmp_db = tempfile.NamedTemporaryFile(suffix=".db", delete=False)
_tmp_db.close()
os.environ["DATABASE_URL"] = f"sqlite:///{_tmp_db.name}"
os.environ["DEMO_MODE"] = "true"
os.environ["GEMINI_API_KEY"] = ""

from app.main import app  # noqa: E402


@pytest.fixture(scope="module")
def client():
    with TestClient(app) as c:
        yield c


def _auth_header(token: str) -> dict:
    return {"Authorization": f"Bearer {token}"}


def test_health_and_root(client: TestClient):
    r = client.get("/health")
    assert r.status_code == 200
    data = r.json()
    assert data["status"] == "ok"
    assert data["database_status"] == "connected"
    assert data["ai_mode"] == "deterministic_demo"

    r_root = client.get("/")
    assert r_root.status_code == 200


def test_cors_and_production_origin_settings(client: TestClient):
    from app.core.config import Settings

    prod_settings = Settings(
        APP_ENV="production",
        FRONTEND_ORIGIN="https://schemepilot-ai-kkh26.netlify.app/",
        ALLOWED_ORIGINS="*, https://schemepilot-ai-kkh26.netlify.app",
    )
    assert prod_settings.cors_origins == ["https://schemepilot-ai-kkh26.netlify.app"]
    assert "*" not in prod_settings.cors_origins

    # Verify OPTIONS preflight & Authorization header support
    preflight = client.options(
        "/api/auth/demo-login",
        headers={
            "Origin": "http://localhost:5173",
            "Access-Control-Request-Method": "POST",
            "Access-Control-Request-Headers": "Authorization, Content-Type",
        },
    )
    assert preflight.status_code == 200
    assert preflight.headers.get("access-control-allow-origin") == "http://localhost:5173"
    assert preflight.headers.get("access-control-allow-credentials") == "true"


def test_auth_demo_login_and_rbac(client: TestClient):
    r_officer = client.post("/api/auth/demo-login", json={"role": "officer"})
    assert r_officer.status_code == 200
    officer_token = r_officer.json()["access_token"]
    assert r_officer.json()["user"]["role"]["name"] == "officer"

    # Verify /api/auth/me with returned Bearer JWT
    r_me = client.get("/api/auth/me", headers=_auth_header(officer_token))
    assert r_me.status_code == 200
    assert r_me.json()["email"] == "officer@schemepilot.gov.in"

    r_admin = client.post("/api/auth/demo-login", json={"role": "admin"})
    assert r_admin.status_code == 200
    admin_token = r_admin.json()["access_token"]
    assert r_admin.json()["user"]["role"]["name"] == "admin"

    r_eval = client.post("/api/auth/demo-login", json={"role": "evaluator"})
    assert r_eval.status_code == 200
    eval_token = r_eval.json()["access_token"]
    assert r_eval.json()["user"]["role"]["name"] == "evaluator"
    assert client.get("/api/auth/me", headers=_auth_header(eval_token)).status_code == 200

    # Officer cannot access admin audit logs
    r_forbidden = client.get("/api/admin/audit-logs", headers=_auth_header(officer_token))
    assert r_forbidden.status_code == 403

    # Admin can access audit logs
    r_allowed = client.get("/api/admin/audit-logs", headers=_auth_header(admin_token))
    assert r_allowed.status_code == 200
    assert isinstance(r_allowed.json(), list)

    # Wrong password fails
    r_bad = client.post("/api/auth/login", json={"email": "officer@schemepilot.gov.in", "password": "wrong"})
    assert r_bad.status_code == 401


def test_scheme_universe_filters_compare_bookmark_and_explore(client: TestClient):
    token = client.post("/api/auth/demo-login", json={"role": "officer"}).json()["access_token"]
    headers = _auth_header(token)

    r_all = client.get("/api/schemes", headers=headers)
    assert r_all.status_code == 200
    schemes = r_all.json()
    assert len(schemes) >= 15

    # Filter by Tamil Nadu
    r_tn = client.get("/api/schemes?government_level=Tamil%20Nadu", headers=headers)
    assert r_tn.status_code == 200
    assert all(s["government_level"] == "Tamil Nadu" for s in r_tn.json())

    # Filter by Verification Required
    r_vr = client.get("/api/schemes?status=Verification%20Required", headers=headers)
    assert r_vr.status_code == 200
    assert len(r_vr.json()) >= 1

    # Detail retrieval
    sid = schemes[0]["id"]
    r_det = client.get(f"/api/schemes/{sid}", headers=headers)
    assert r_det.status_code == 200
    assert "eligibility_rules" in r_det.json()
    assert "verification_history" in r_det.json()

    # Bookmark toggle
    r_bm = client.post(f"/api/schemes/{sid}/bookmark", headers=headers)
    assert r_bm.status_code == 200
    assert r_bm.json()["bookmarked"] is True

    # Compare 3 schemes
    ids = ",".join(s["id"] for s in schemes[:3])
    r_cmp = client.get(f"/api/schemes/compare?ids={ids}", headers=headers)
    assert r_cmp.status_code == 200
    assert len(r_cmp.json()) == 3

    # AI Scheme Explorer
    r_exp = client.post(
        "/api/schemes/explore",
        json={"query": "Find funding opportunities for Village Panchayat solar and public buildings"},
        headers=headers,
    )
    assert r_exp.status_code == 200
    exp_data = r_exp.json()
    assert len(exp_data["matched_schemes"]) >= 1
    assert len(exp_data["citations"]) >= 1


def test_project_matching_funding_compliance_upload_and_pdf_export(client: TestClient):
    token = client.post("/api/auth/demo-login", json={"role": "officer"}).json()["access_token"]
    headers = _auth_header(token)

    # Create a new project
    r_proj = client.post(
        "/api/projects",
        headers=headers,
        json={
            "title": "Solarisation of Public Buildings in Kottaram Village Panchayat",
            "objective": "Solarise Panchayat office, Primary Health Centre, Anganwadi and Government School buildings with rooftop solar PV and LED lights.",
            "location": "Agastheeswaram Block, Kottaram VP",
            "district": "Kanniyakumari",
            "panchayat_or_ulb": "Village Panchayat",
            "sector": "Renewable Energy",
            "estimated_budget_inr": 1500000,
            "beneficiaries": "2,800 villagers and 350 school students",
            "components": ["Rooftop Solar PV", "LED Lighting", "Net Metering"],
            "timeline_months": 8,
        },
    )
    assert r_proj.status_code == 201
    analysis = r_proj.json()
    project_id = analysis["project"]["id"]
    assert len(analysis["project"]["agent_timeline"]) == 6
    assert all(stage["status"] == "completed" for stage in analysis["project"]["agent_timeline"])

    # Verify policy guardrail: PM Surya Ghar must be flagged Ineligible for public buildings
    matches_by_code = {m["scheme_code"]: m for m in analysis["matches"]}
    if "PM-SURYA-GHAR" in matches_by_code:
        assert matches_by_code["PM-SURYA-GHAR"]["eligibility_status"] == "Ineligible"

    # Funding & convergence endpoint
    r_fund = client.get(f"/api/projects/{project_id}/funding", headers=headers)
    assert r_fund.status_code == 200
    assert r_fund.json()["funding_summary"]["recommended_covered_inr"] > 0

    # Generate a real in-memory PDF & upload it
    pdf_buf = io.BytesIO()
    c = canvas.Canvas(pdf_buf)
    c.drawString(72, 750, "Gram Sabha Resolution Copy - Kottaram Village Panchayat")
    c.drawString(72, 730, "Approved Gram Panchayat Development Plan (GPDP) for Rooftop Solar.")
    c.drawString(72, 710, "Non-duplication declaration verified by Block Development Officer.")
    c.save()
    pdf_bytes = pdf_buf.getvalue()

    top_scheme_id = analysis["matches"][0]["scheme_id"]
    r_up = client.post(
        "/api/compliance/documents/upload",
        headers=headers,
        files={"file": ("gram_sabha_gpdp.pdf", pdf_bytes, "application/pdf")},
        data={"project_id": project_id, "scheme_id": top_scheme_id},
    )
    assert r_up.status_code == 201
    doc_id = r_up.json()["id"]
    assert "Gram Sabha Resolution" in r_up.json()["extracted_preview"]

    # Run Compliance Evaluation
    r_comp = client.post(
        "/api/compliance/evaluate",
        headers=headers,
        json={
            "project_id": project_id,
            "scheme_id": top_scheme_id,
            "uploaded_document_id": doc_id,
            "additional_notes": "Submitted with Block Engineer technical estimate.",
        },
    )
    assert r_comp.status_code == 201
    comp_data = r_comp.json()
    assert len(comp_data["checklist_items"]) >= 3
    assert "competent Government authority" in comp_data["authority_notice"]

    # Roadmap & task status update
    r_rm = client.get(f"/api/roadmaps/{project_id}", headers=headers)
    assert r_rm.status_code == 200
    tasks = r_rm.json()["tasks"]
    assert len(tasks) == 9
    r_task = client.patch(
        f"/api/roadmaps/tasks/{tasks[0]['id']}",
        headers=headers,
        json={"status": "Completed"},
    )
    assert r_task.status_code == 200
    assert r_task.json()["status"] == "Completed"

    # Export PDF
    r_pdf = client.get(f"/api/roadmaps/{project_id}/export/pdf", headers=headers)
    assert r_pdf.status_code == 200
    assert r_pdf.headers["content-type"] == "application/pdf"
    assert r_pdf.content.startswith(b"%PDF")


def test_admin_scheme_verification_and_dashboard(client: TestClient):
    admin_token = client.post("/api/auth/demo-login", json={"role": "admin"}).json()["access_token"]
    headers = _auth_header(admin_token)

    r_out = client.get("/api/admin/outdated-schemes", headers=headers)
    assert r_out.status_code == 200
    assert len(r_out.json()) >= 1
    target_id = r_out.json()[0]["id"]

    r_ver = client.post(
        f"/api/schemes/{target_id}/verify",
        headers=headers,
        json={"status": "Active", "notes": "Verified latest TN Energy Dept circular for FY 2026-27"},
    )
    assert r_ver.status_code == 200
    assert r_ver.json()["status"] == "Active"

    r_dash = client.get("/api/dashboard/analytics", headers=headers)
    assert r_dash.status_code == 200
    dash = r_dash.json()
    assert dash["total_schemes"] >= 15
    assert dash["central_schemes"] > 0
    assert dash["state_schemes"] > 0
    assert dash["projects_analysed"] >= 2
