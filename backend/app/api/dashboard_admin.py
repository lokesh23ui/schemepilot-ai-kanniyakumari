from collections import Counter
from typing import List
from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy.orm import Session

from app.core.security import get_current_user, require_roles
from app.db.session import get_db
from app.models.entities import (
    AuditLog,
    ComplianceAssessment,
    Project,
    RoadmapTask,
    Role,
    Scheme,
    SchemeMatch,
    User,
)
from app.schemas.schemas import (
    AuditLogOut,
    DashboardAnalyticsOut,
    SchemeSummaryOut,
    UserOut,
    UserRoleUpdate,
)
from app.services.audit_service import record_audit_log

router = APIRouter(prefix="/api", tags=["Dashboard & Administration"])


@router.get("/dashboard/analytics", response_model=DashboardAnalyticsOut)
def get_dashboard_analytics(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    schemes = db.query(Scheme).all()
    projects = db.query(Project).order_by(Project.updated_at.desc()).all()
    matches = db.query(SchemeMatch).filter(SchemeMatch.is_selected.is_(True)).all()
    assessments = db.query(ComplianceAssessment).all()
    pending_tasks = db.query(RoadmapTask).filter(RoadmapTask.status.in_(["Pending", "In Progress"])).count()
    logs = db.query(AuditLog).order_by(AuditLog.created_at.desc()).limit(10).all()

    central_count = sum(1 for s in schemes if s.government_level == "Central")
    state_count = sum(1 for s in schemes if s.government_level == "Tamil Nadu")
    verify_count = sum(1 for s in schemes if s.status in ("Verification Required", "Under Revision"))

    sector_counts = Counter(s.sector for s in schemes)
    sector_dist = [{"sector": k, "count": v} for k, v in sector_counts.most_common()]

    level_dist = [
        {"level": "Central Government", "count": central_count},
        {"level": "Tamil Nadu State", "count": state_count},
    ]

    comp_counts = Counter(a.overall_status for a in assessments)
    comp_dist = [
        {"status": "Pass", "count": comp_counts.get("Pass", 0)},
        {"status": "Needs Verification", "count": comp_counts.get("Needs Verification", 0)},
        {"status": "Fail", "count": comp_counts.get("Fail", 0)},
    ]

    # Aggregate funding opportunity by scheme across selected matches
    scheme_funding_map = {}
    for m in matches:
        name = m.scheme.code if m.scheme else m.scheme_id[:8]
        scheme_funding_map[name] = scheme_funding_map.get(name, 0.0) + float(m.recommended_share_inr or 0.0)
    funding_analysis = [
        {"scheme": k, "allocated_inr": round(v, 0)}
        for k, v in sorted(scheme_funding_map.items(), key=lambda x: x[1], reverse=True)[:6]
    ]

    recent_projects = [
        {
            "id": p.id,
            "title": p.title,
            "location": p.location,
            "sector": p.sector,
            "estimated_budget_inr": p.estimated_budget_inr,
            "status": p.status,
            "is_demo": p.is_demo,
            "updated_at": p.updated_at.isoformat(),
        }
        for p in projects[:5]
    ]

    return DashboardAnalyticsOut(
        total_schemes=len(schemes),
        central_schemes=central_count,
        state_schemes=state_count,
        verification_required_schemes=verify_count,
        projects_analysed=len(projects),
        recommended_funding_opportunities=len(matches),
        compliance_assessments=len(assessments),
        pending_approvals=pending_tasks,
        scheme_distribution_by_level=level_dist,
        sector_distribution=sector_dist,
        compliance_status_distribution=comp_dist,
        funding_opportunity_analysis=funding_analysis,
        recent_projects=recent_projects,
        recent_activity=[AuditLogOut.model_validate(l) for l in logs],
        data_label="Calculated directly from live SchemePilot database & verified demo seed records",
    )


@router.get("/admin/users", response_model=List[UserOut])
def list_users(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("admin")),
):
    users = db.query(User).order_by(User.created_at.asc()).all()
    return [UserOut.model_validate(u) for u in users]


@router.patch("/admin/users/{user_id}", response_model=UserOut)
def update_user_role(
    user_id: str,
    payload: UserRoleUpdate,
    request: Request,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("admin")),
):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    role = db.query(Role).filter(Role.name == payload.role_name).first()
    if not role:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Role not found")

    user.role_id = role.id
    if payload.is_active is not None:
        user.is_active = payload.is_active

    record_audit_log(
        db,
        user_id=current_user.id,
        user_email=current_user.email,
        action="UPDATE_USER_ROLE",
        resource_type="user",
        resource_id=user.id,
        details={"target_email": user.email, "new_role": role.name, "is_active": user.is_active},
        ip_address=request.client.host if request.client else "127.0.0.1",
    )
    db.commit()
    db.refresh(user)
    return UserOut.model_validate(user)


@router.get("/admin/audit-logs", response_model=List[AuditLogOut])
def get_audit_logs(
    limit: int = 50,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("admin")),
):
    logs = db.query(AuditLog).order_by(AuditLog.created_at.desc()).limit(min(limit, 200)).all()
    return [AuditLogOut.model_validate(l) for l in logs]


@router.get("/admin/outdated-schemes", response_model=List[SchemeSummaryOut])
def get_outdated_or_unverified_schemes(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("admin")),
):
    schemes = (
        db.query(Scheme)
        .filter(Scheme.status.in_(["Verification Required", "Under Revision", "Closed"]))
        .order_by(Scheme.last_verified_at.asc())
        .all()
    )
    return [SchemeSummaryOut.model_validate(s) for s in schemes]
