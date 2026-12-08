from typing import List
from fastapi import APIRouter, Depends, HTTPException, Request, Response, status
from sqlalchemy.orm import Session

from app.agents.orchestrator import DprRoadmapGenerationAgent, run_full_project_analysis
from app.core.security import get_current_user, require_roles
from app.db.session import get_db
from app.models.entities import (
    ImplementationRoadmap,
    Project,
    Report,
    RoadmapTask,
    User,
)
from app.schemas.schemas import (
    ImplementationRoadmapOut,
    ReportOut,
    RoadmapTaskOut,
    RoadmapTaskStatusUpdate,
)
from app.services.audit_service import record_audit_log
from app.services.pdf_service import build_roadmap_pdf

router = APIRouter(prefix="/api/roadmaps", tags=["DPR, Roadmaps & Reports"])


@router.post("/{project_id}/generate", response_model=ImplementationRoadmapOut)
def generate_roadmap(
    project_id: str,
    request: Request,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("admin", "officer")),
):
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Project not found")
    if not project.scheme_matches:
        run_full_project_analysis(db, project)

    roadmap = DprRoadmapGenerationAgent.generate(db, project, project.scheme_matches)
    record_audit_log(
        db,
        user_id=current_user.id,
        user_email=current_user.email,
        action="GENERATE_ROADMAP",
        resource_type="roadmap",
        resource_id=roadmap.id,
        details={"project_id": project.id},
        ip_address=request.client.host if request.client else "127.0.0.1",
    )
    db.commit()
    db.refresh(roadmap)
    return ImplementationRoadmapOut.model_validate(roadmap)


@router.get("/{project_id}", response_model=ImplementationRoadmapOut)
def get_roadmap(
    project_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Project not found")
    roadmap = (
        db.query(ImplementationRoadmap)
        .filter(ImplementationRoadmap.project_id == project_id)
        .order_by(ImplementationRoadmap.created_at.desc())
        .first()
    )
    if not roadmap:
        if not project.scheme_matches:
            run_full_project_analysis(db, project)
        roadmap = DprRoadmapGenerationAgent.generate(db, project, project.scheme_matches)
        db.commit()
        db.refresh(roadmap)
    return ImplementationRoadmapOut.model_validate(roadmap)


@router.patch("/tasks/{task_id}", response_model=RoadmapTaskOut)
def update_roadmap_task_status(
    task_id: str,
    payload: RoadmapTaskStatusUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("admin", "officer")),
):
    task = db.query(RoadmapTask).filter(RoadmapTask.id == task_id).first()
    if not task:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Roadmap task not found")
    allowed = {"Completed", "In Progress", "Pending", "Blocked"}
    if payload.status not in allowed:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=f"Status must be one of {allowed}")
    task.status = payload.status
    db.commit()
    db.refresh(task)
    return RoadmapTaskOut.model_validate(task)


@router.get("/{project_id}/export/pdf")
def export_roadmap_pdf(
    project_id: str,
    request: Request,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Project not found")

    roadmap = (
        db.query(ImplementationRoadmap)
        .filter(ImplementationRoadmap.project_id == project_id)
        .order_by(ImplementationRoadmap.created_at.desc())
        .first()
    )
    if not roadmap:
        if not project.scheme_matches:
            run_full_project_analysis(db, project)
        roadmap = DprRoadmapGenerationAgent.generate(db, project, project.scheme_matches)
        db.flush()

    matches_data = [
        {
            "scheme_name": m.scheme.name if m.scheme else "",
            "scheme_code": m.scheme.code if m.scheme else "",
            "government_level": m.scheme.government_level if m.scheme else "",
            "relevance_score": m.relevance_score,
            "eligibility_status": m.eligibility_status,
            "recommended_share_inr": m.recommended_share_inr,
        }
        for m in sorted(project.scheme_matches, key=lambda x: x.relevance_score, reverse=True)
    ]

    roadmap_data = {
        "title": roadmap.title,
        "tasks": [
            {
                "step_number": t.step_number,
                "phase_name": t.phase_name,
                "required_action": t.required_action,
                "responsible_authority": t.responsible_authority,
                "required_documents": t.required_documents,
                "status": t.status,
            }
            for t in roadmap.tasks
        ],
    }

    compliance_data = [
        {
            "scheme_name": ca.scheme.name if ca.scheme else "Scheme",
            "overall_status": ca.overall_status,
            "summary": ca.summary,
        }
        for ca in project.compliance_assessments
    ]

    pdf_bytes = build_roadmap_pdf(
        project={
            "title": project.title,
            "location": project.location,
            "panchayat_or_ulb": project.panchayat_or_ulb,
            "district": project.district,
            "sector": project.sector,
            "estimated_budget_inr": project.estimated_budget_inr,
            "timeline_months": project.timeline_months,
            "beneficiaries": project.beneficiaries,
            "objective": project.objective,
        },
        roadmap=roadmap_data,
        matches=matches_data,
        compliance_assessments=compliance_data,
    )

    # Record report generation in DB
    db.add(
        Report(
            project_id=project.id,
            user_id=current_user.id,
            report_type="DPR_ROADMAP_PDF",
            title=f"PDF Export — {project.title}",
            summary_json={"schemes_matched": len(matches_data), "roadmap_steps": len(roadmap.tasks)},
        )
    )
    record_audit_log(
        db,
        user_id=current_user.id,
        user_email=current_user.email,
        action="EXPORT_ROADMAP_PDF",
        resource_type="report",
        resource_id=project.id,
        ip_address=request.client.host if request.client else "127.0.0.1",
    )
    db.commit()

    safe_name = "".join(c if c.isalnum() or c in "-_" else "_" for c in project.title[:40])
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="SchemePilot_{safe_name}.pdf"'},
    )


@router.get("/reports/all", response_model=List[ReportOut])
def list_reports(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    reports = db.query(Report).order_by(Report.created_at.desc()).limit(50).all()
    return [ReportOut.model_validate(r) for r in reports]
