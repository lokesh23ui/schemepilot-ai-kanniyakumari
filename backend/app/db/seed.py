from datetime import datetime, timezone
from sqlalchemy.orm import Session

from app.agents.orchestrator import ComplianceVerificationAgent, run_full_project_analysis
from app.core.security import hash_password
from app.db.seed_data import VERIFIED_SCHEMES
from app.db.session import Base, SessionLocal, engine
from app.models.entities import (
    AuditLog,
    Project,
    Report,
    Role,
    Scheme,
    SchemeDocument,
    SchemeEligibilityRule,
    SchemeFundingDetail,
    SchemeSource,
    SchemeVerificationHistory,
    User,
    UserBookmark,
)
from app.services.rag_service import index_scheme_chunks


def seed_database(db: Session) -> dict:
    """Idempotent seed for roles, demo accounts, verified schemes, RAG chunks, and demo projects."""
    # 1. Roles
    role_defs = [
        (
            "admin",
            "System Administrator — full access to scheme verification, user management, and audit logs.",
            ["schemes:read", "schemes:write", "schemes:verify", "projects:all", "users:manage", "audit:read"],
        ),
        (
            "officer",
            "Government Development Officer — create projects, run AI analysis, compliance checks, and DPR roadmaps.",
            ["schemes:read", "projects:all", "compliance:run", "roadmaps:generate", "reports:export"],
        ),
        (
            "evaluator",
            "Hackathon / Read-Only Evaluator — explore schemes, run demo projections, and view reports.",
            ["schemes:read", "projects:read", "reports:export"],
        ),
    ]
    roles = {}
    for rname, rdesc, rperms in role_defs:
        role = db.query(Role).filter(Role.name == rname).first()
        if not role:
            role = Role(name=rname, description=rdesc, permissions=rperms)
            db.add(role)
            db.flush()
        roles[rname] = role

    # 2. Demo Users
    user_defs = [
        (
            "officer@schemepilot.gov.in",
            "Anitha Selvaraj, BDO (Demo Officer)",
            "SchemePilot@2026",
            "Block Development Officer",
            "Rural Development & Panchayat Raj (Kanniyakumari)",
            "Kanniyakumari",
            roles["officer"].id,
            True,
        ),
        (
            "admin@schemepilot.gov.in",
            "Karthik Narayanan (Demo Admin)",
            "AdminPilot@2026",
            "District Planning & Verification Officer",
            "District Planning Authority, Kanniyakumari",
            "Kanniyakumari",
            roles["admin"].id,
            True,
        ),
        (
            "evaluator@schemepilot.gov.in",
            "Hackathon Evaluator (Read-Only Demo)",
            "Evaluate@2026",
            "Jury & Compliance Observer",
            "KKH-26 Evaluation Panel",
            "Kanniyakumari",
            roles["evaluator"].id,
            True,
        ),
    ]
    users = {}
    for email, name, pwd, desig, dept, dist, rid, is_demo in user_defs:
        u = db.query(User).filter(User.email == email).first()
        if not u:
            u = User(
                email=email,
                full_name=name,
                hashed_password=hash_password(pwd),
                designation=desig,
                department=dept,
                district=dist,
                role_id=rid,
                is_active=True,
                is_demo=is_demo,
            )
            db.add(u)
            db.flush()
        users[email] = u

    # 3. Schemes + RAG Indexing
    schemes_created = 0
    for sdata in VERIFIED_SCHEMES:
        existing = db.query(Scheme).filter(Scheme.code == sdata["code"]).first()
        if existing:
            continue
        scheme = Scheme(
            code=sdata["code"],
            name=sdata["name"],
            government_level=sdata["government_level"],
            ministry_or_department=sdata["ministry_or_department"],
            sector=sdata["sector"],
            category=sdata["category"],
            objective=sdata["objective"],
            description=sdata["description"],
            beneficiaries=sdata["beneficiaries"],
            application_process=sdata["application_process"],
            application_url=sdata["application_url"],
            official_source_url=sdata["official_source_url"],
            status=sdata["status"],
            last_verified_at=datetime.now(timezone.utc),
            is_illustrative=sdata["is_illustrative"],
            tags=sdata["tags"],
        )
        db.add(scheme)
        db.flush()

        for er in sdata.get("eligibility_rules", []):
            db.add(SchemeEligibilityRule(scheme_id=scheme.id, **er))
        for fd in sdata.get("funding_details", []):
            db.add(SchemeFundingDetail(scheme_id=scheme.id, **fd))
        for doc in sdata.get("documents", []):
            db.add(SchemeDocument(scheme_id=scheme.id, **doc))
        for src in sdata.get("sources", []):
            db.add(SchemeSource(scheme_id=scheme.id, **src))

        db.add(
            SchemeVerificationHistory(
                scheme_id=scheme.id,
                previous_status="Draft",
                new_status=scheme.status,
                verified_by_user_id=users["admin@schemepilot.gov.in"].id,
                notes=f"Initial verification against official portal {scheme.official_source_url}.",
                source_url=scheme.official_source_url,
            )
        )
        db.flush()
        index_scheme_chunks(db, scheme)
        schemes_created += 1

    # 4. Bookmarks for Demo Officer
    officer = users["officer@schemepilot.gov.in"]
    for code in ("XV-FC-RLB", "NNT-TN", "MPLADS"):
        sch = db.query(Scheme).filter(Scheme.code == code).first()
        if sch:
            bm = db.query(UserBookmark).filter(
                UserBookmark.user_id == officer.id, UserBookmark.scheme_id == sch.id
            ).first()
            if not bm:
                db.add(UserBookmark(user_id=officer.id, scheme_id=sch.id))

    # 5. Preloaded Demo Projects
    demo_title = "Solarisation of Public Buildings in a Village Panchayat"
    demo_proj = db.query(Project).filter(Project.title == demo_title).first()
    if not demo_proj:
        demo_proj = Project(
            user_id=officer.id,
            title=demo_title,
            objective=(
                "I want to solarise all suitable public buildings in a Village Panchayat with a limited "
                "government budget, covering the Panchayat Office Bhavan, Primary Health Centre, "
                "two Anganwadi Centres, Village Library, and Government Panchayat Union School, plus LED retrofits."
            ),
            location="Agastheeswaram Block, Theroor Village Panchayat",
            district="Kanniyakumari",
            panchayat_or_ulb="Village Panchayat",
            sector="Renewable Energy",
            estimated_budget_inr=1850000.0,
            beneficiaries="3,400 rural residents, 420 school students, and Panchayat public service visitors (Synthetic Demo Data)",
            components=[
                "Rooftop Solar PV Systems (22 kWp cumulative)",
                "Net Metering & TANGEDCO Grid Tie",
                "Energy-Efficient LED Lighting Retrofit",
                "Solar Street Lighting at Public Junctions",
            ],
            timeline_months=9,
            requirements_notes="Publicly owned Panchayat & Government buildings with shadow-free RCC roofs.",
            is_demo=True,
        )
        db.add(demo_proj)
        db.flush()
        analysis = run_full_project_analysis(db, demo_proj)

        # Run an initial compliance assessment on top eligible scheme (XV-FC-RLB)
        xv_fc = db.query(Scheme).filter(Scheme.code == "XV-FC-RLB").first()
        if xv_fc:
            ComplianceVerificationAgent.run_compliance_check(
                db=db,
                project=demo_proj,
                scheme=xv_fc,
                user_id=officer.id,
                additional_notes="Gram Sabha resolution passed in demo seed scenario; UC verification pending.",
                confirmed_inputs={"Gram Sabha Resolution Copy": True},
            )

        db.add(
            Report(
                project_id=demo_proj.id,
                user_id=officer.id,
                report_type="DPR_ROADMAP",
                title=f"Executive Convergence & DPR Brief — {demo_proj.title}",
                summary_json=analysis["funding_summary"],
            )
        )

    second_title = "Rural Drinking Water & Greywater Convergence for Coastal Panchayat"
    if not db.query(Project).filter(Project.title == second_title).first():
        p2 = Project(
            user_id=officer.id,
            title=second_title,
            objective="Ensure 100% functional household tap connections (FHTCs) and greywater soak-pit management across 4 coastal habitations.",
            location="Rajakkamangalam Block, Ganapathipuram Village Panchayat",
            district="Kanniyakumari",
            panchayat_or_ulb="Village Panchayat",
            sector="Drinking Water & Sanitation",
            estimated_budget_inr=3200000.0,
            beneficiaries="1,250 rural households and 2 Anganwadi centres (Synthetic Demo Data)",
            components=["Piped Drinking Water Distribution", "Greywater Soak Pits & Drainage", "School Tap Connections"],
            timeline_months=12,
            is_demo=True,
        )
        db.add(p2)
        db.flush()
        run_full_project_analysis(db, p2)

    # 6. Initial Audit Logs
    if db.query(AuditLog).count() == 0:
        db.add(
            AuditLog(
                user_id=users["admin@schemepilot.gov.in"].id,
                user_email="admin@schemepilot.gov.in",
                action="SEED_SCHEME_UNIVERSE",
                resource_type="scheme",
                details={"schemes_seeded": len(VERIFIED_SCHEMES), "note": "Verified Central & Tamil Nadu scheme records initialized"},
            )
        )
        db.add(
            AuditLog(
                user_id=officer.id,
                user_email=officer.email,
                action="ANALYSE_DEMO_PROJECT",
                resource_type="project",
                resource_id=demo_proj.id,
                details={"title": demo_proj.title, "budget_inr": demo_proj.estimated_budget_inr},
            )
        )

    db.commit()
    return {
        "schemes_created": schemes_created,
        "total_schemes": db.query(Scheme).count(),
        "total_projects": db.query(Project).count(),
    }


def main() -> None:
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        res = seed_database(db)
        print(f"Seed complete: {res}")
    finally:
        db.close()


if __name__ == "__main__":
    main()
