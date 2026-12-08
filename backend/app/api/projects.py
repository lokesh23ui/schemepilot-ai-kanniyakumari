from typing import List
from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy.orm import Session

from app.agents.orchestrator import (
    FundingAnalysisAgent,
    SchemeConvergenceValidationAgent,
    run_full_project_analysis,
)
from app.core.security import get_current_user, require_roles
from app.db.session import get_db
from app.models.entities import Project, SchemeMatch, User
from app.schemas.schemas import (
    ProjectAnalysisOut,
    ProjectCreate,
    ProjectOut,
    SchemeDocumentOut,
    SchemeFundingDetailOut,
    SchemeMatchOut,
)
from app.services.audit_service import record_audit_log

router = APIRouter(prefix="/api/projects", tags=["Project Planning & Funding"])


def _serialize_match(sm: SchemeMatch) -> SchemeMatchOut:
    s = sm.scheme
    return SchemeMatchOut(
        id=sm.id,
        scheme_id=s.id,
        scheme_name=s.name,
        scheme_code=s.code,
        government_level=s.government_level,
        ministry_or_department=s.ministry_or_department,
        sector=s.sector,
        status=s.status,
        official_source_url=s.official_source_url,
        relevance_score=sm.relevance_score,
        eligibility_status=sm.eligibility_status,
        score_breakdown=sm.score_breakdown,
        matching_reasons=sm.matching_reasons,
        important_restrictions=sm.important_restrictions,
        unverified_conditions=sm.unverified_conditions,
        convergence_group=sm.convergence_group,
        recommended_share_inr=sm.recommended_share_inr,
        is_selected=sm.is_selected,
        funding_details=[SchemeFundingDetailOut.model_validate(f) for f in s.funding_details],
        required_documents=[SchemeDocumentOut.model_validate(d) for d in s.documents],
    )


def _build_analysis_response(project: Project) -> ProjectAnalysisOut:
    matches = sorted(project.scheme_matches, key=lambda m: m.relevance_score, reverse=True)
    ranked_dicts = [
        {
            "scheme": m.scheme,
            "relevance_score": m.relevance_score,
            "eligibility_status": m.eligibility_status,
            "recommended_share_inr": m.recommended_share_inr,
            "is_selected": m.is_selected,
        }
        for m in matches
    ]
    _, funding_summary = FundingAnalysisAgent.allocate_funding(project, ranked_dicts)
    convergence_recs = SchemeConvergenceValidationAgent.validate(ranked_dicts)

    extracted = project.requirement.structured_params if project.requirement else {}
    return ProjectAnalysisOut(
        project=ProjectOut.model_validate(project),
        extracted_parameters=extracted,
        matches=[_serialize_match(m) for m in matches],
        convergence_recommendations=convergence_recs,
        funding_summary=funding_summary,
    )


@router.get("", response_model=List[ProjectOut])
def list_projects(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    # Evaluators & admins see all demo/public projects; officers see demo + own projects
    role_name = current_user.role.name if current_user.role else "officer"
    q = db.query(Project)
    if role_name == "officer":
        q = q.filter((Project.user_id == current_user.id) | (Project.is_demo.is_(True)))
    projects = q.order_by(Project.created_at.desc()).all()
    return [ProjectOut.model_validate(p) for p in projects]


@router.post("", response_model=ProjectAnalysisOut, status_code=status.HTTP_201_CREATED)
def create_and_analyse_project(
    payload: ProjectCreate,
    request: Request,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("admin", "officer")),
):
    project = Project(
        user_id=current_user.id,
        title=payload.title,
        objective=payload.objective,
        location=payload.location,
        district=payload.district,
        panchayat_or_ulb=payload.panchayat_or_ulb,
        sector=payload.sector,
        estimated_budget_inr=payload.estimated_budget_inr,
        beneficiaries=payload.beneficiaries,
        components=payload.components,
        timeline_months=payload.timeline_months,
        requirements_notes=payload.requirements_notes,
        is_demo=False,
    )
    db.add(project)
    db.flush()

    run_full_project_analysis(db, project)
    record_audit_log(
        db,
        user_id=current_user.id,
        user_email=current_user.email,
        action="CREATE_AND_ANALYSE_PROJECT",
        resource_type="project",
        resource_id=project.id,
        details={"title": project.title, "budget_inr": project.estimated_budget_inr},
        ip_address=request.client.host if request.client else "127.0.0.1",
    )
    db.commit()
    db.refresh(project)
    return _build_analysis_response(project)


@router.get("/{project_id}", response_model=ProjectOut)
def get_project(
    project_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Project not found")
    return ProjectOut.model_validate(project)


@router.post("/{project_id}/analyse", response_model=ProjectAnalysisOut)
def reanalyse_project(
    project_id: str,
    request: Request,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("admin", "officer")),
):
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Project not found")

    run_full_project_analysis(db, project)
    record_audit_log(
        db,
        user_id=current_user.id,
        user_email=current_user.email,
        action="REANALYSE_PROJECT",
        resource_type="project",
        resource_id=project.id,
        ip_address=request.client.host if request.client else "127.0.0.1",
    )
    db.commit()
    db.refresh(project)
    return _build_analysis_response(project)


@router.get("/{project_id}/analysis", response_model=ProjectAnalysisOut)
def get_project_analysis(
    project_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Project not found")
    if not project.scheme_matches:
        run_full_project_analysis(db, project)
        db.commit()
        db.refresh(project)
    return _build_analysis_response(project)


@router.get("/{project_id}/funding")
def get_project_funding(
    project_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Project not found")
    analysis = _build_analysis_response(project)

    breakdown_items = []
    for m in analysis.matches:
        if m.recommended_share_inr > 0 or m.eligibility_status != "Ineligible":
            fd = m.funding_details[0] if m.funding_details else None
            breakdown_items.append({
                "scheme_id": m.scheme_id,
                "scheme_name": m.scheme_name,
                "scheme_code": m.scheme_code,
                "government_level": m.government_level,
                "assistance_type": fd.assistance_type if fd else "Grant",
                "funding_pattern": fd.funding_pattern if fd else "Verify G.O.",
                "central_share_pct": fd.central_share_pct if fd else 0.0,
                "state_share_pct": fd.state_share_pct if fd else 0.0,
                "beneficiary_share_pct": fd.beneficiary_share_pct if fd else 0.0,
                "financial_ceiling_inr": fd.financial_ceiling_inr if fd else None,
                "recommended_share_inr": m.recommended_share_inr,
                "eligible_components": fd.eligible_components if fd else [],
                "prohibited_components": fd.prohibited_components if fd else [],
                "convergence_group": m.convergence_group,
                "eligibility_status": m.eligibility_status,
            })

    return {
        "project": analysis.project,
        "funding_summary": analysis.funding_summary,
        "funding_breakdown": breakdown_items,
        "convergence_recommendations": analysis.convergence_recommendations,
    }
