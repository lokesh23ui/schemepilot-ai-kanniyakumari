from typing import List, Optional
from fastapi import APIRouter, Depends, File, Form, HTTPException, Query, Request, UploadFile, status
from sqlalchemy.orm import Session

from app.agents.orchestrator import ComplianceVerificationAgent
from app.core.config import get_settings
from app.core.security import get_current_user, require_roles
from app.db.session import get_db
from app.models.entities import (
    ComplianceAssessment,
    DocumentChunk,
    Project,
    Scheme,
    UploadedDocument,
    User,
)
from app.schemas.schemas import (
    ComplianceAssessmentOut,
    ComplianceEvaluateRequest,
    UploadedDocumentOut,
)
from app.services.audit_service import record_audit_log
from app.services.gemini_client import gemini_provider
from app.services.pdf_service import extract_pdf_text
from app.services.rag_service import chunk_text

router = APIRouter(prefix="/api/compliance", tags=["Compliance & Document Intelligence"])


def _serialize_assessment(ca: ComplianceAssessment) -> ComplianceAssessmentOut:
    out = ComplianceAssessmentOut.model_validate(ca)
    out.scheme_name = ca.scheme.name if ca.scheme else None
    return out


@router.post("/documents/upload", response_model=UploadedDocumentOut, status_code=status.HTTP_201_CREATED)
async def upload_document(
    request: Request,
    file: UploadFile = File(...),
    project_id: Optional[str] = Form(default=None),
    scheme_id: Optional[str] = Form(default=None),
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("admin", "officer")),
):
    settings = get_settings()
    allowed_types = {"application/pdf", "text/plain"}
    filename = (file.filename or "document.pdf").strip()
    is_pdf = filename.lower().endswith(".pdf") or file.content_type == "application/pdf"
    is_txt = filename.lower().endswith(".txt") or file.content_type == "text/plain"

    if not (is_pdf or is_txt) or (file.content_type and file.content_type not in allowed_types and not is_pdf):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Only PDF (.pdf) or plain text (.txt) supporting documents are accepted.",
        )

    raw = await file.read()
    if not raw:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Uploaded file is empty")
    if len(raw) > settings.MAX_UPLOAD_BYTES:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail=f"File exceeds maximum allowed size of {settings.MAX_UPLOAD_BYTES // (1024 * 1024)} MB",
        )

    if is_pdf:
        try:
            extracted_text, page_count = extract_pdf_text(raw)
        except Exception as exc:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Unable to parse PDF file: {exc}",
            ) from exc
    else:
        extracted_text = raw.decode("utf-8", errors="ignore").strip() or "Empty text document"
        page_count = 1

    doc = UploadedDocument(
        user_id=current_user.id,
        project_id=project_id or None,
        scheme_id=scheme_id or None,
        filename=filename,
        content_type=file.content_type or ("application/pdf" if is_pdf else "text/plain"),
        file_size_bytes=len(raw),
        extracted_text=extracted_text,
        page_count=page_count,
    )
    db.add(doc)
    db.flush()

    # Index uploaded guideline/supporting document chunks for RAG
    if scheme_id:
        for idx, part in enumerate(chunk_text(extracted_text)[:20]):
            db.add(
                DocumentChunk(
                    scheme_id=scheme_id,
                    source_title=f"Uploaded: {filename}",
                    source_url=f"uploaded://{doc.id}",
                    section_ref=f"Uploaded Document Page/Section {idx + 1}",
                    chunk_index=100 + idx,
                    content=part,
                    embedding_json=gemini_provider.embed_text(part),
                    token_count=len(part.split()),
                )
            )

    record_audit_log(
        db,
        user_id=current_user.id,
        user_email=current_user.email,
        action="UPLOAD_DOCUMENT",
        resource_type="document",
        resource_id=doc.id,
        details={"filename": filename, "pages": page_count, "bytes": len(raw)},
        ip_address=request.client.host if request.client else "127.0.0.1",
    )
    db.commit()
    db.refresh(doc)

    return UploadedDocumentOut(
        id=doc.id,
        project_id=doc.project_id,
        scheme_id=doc.scheme_id,
        filename=doc.filename,
        content_type=doc.content_type,
        file_size_bytes=doc.file_size_bytes,
        page_count=doc.page_count,
        extracted_preview=doc.extracted_text[:600],
        created_at=doc.created_at,
    )


@router.get("/documents", response_model=List[UploadedDocumentOut])
def list_documents(
    project_id: Optional[str] = Query(default=None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    q = db.query(UploadedDocument)
    if project_id:
        q = q.filter(UploadedDocument.project_id == project_id)
    docs = q.order_by(UploadedDocument.created_at.desc()).all()
    return [
        UploadedDocumentOut(
            id=d.id,
            project_id=d.project_id,
            scheme_id=d.scheme_id,
            filename=d.filename,
            content_type=d.content_type,
            file_size_bytes=d.file_size_bytes,
            page_count=d.page_count,
            extracted_preview=d.extracted_text[:600],
            created_at=d.created_at,
        )
        for d in docs
    ]


@router.post("/evaluate", response_model=ComplianceAssessmentOut, status_code=status.HTTP_201_CREATED)
def evaluate_compliance(
    payload: ComplianceEvaluateRequest,
    request: Request,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("admin", "officer")),
):
    project = db.query(Project).filter(Project.id == payload.project_id).first()
    if not project:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Project not found")
    scheme = db.query(Scheme).filter(Scheme.id == payload.scheme_id).first()
    if not scheme:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Scheme not found")

    uploaded_doc = None
    if payload.uploaded_document_id:
        uploaded_doc = db.query(UploadedDocument).filter(
            UploadedDocument.id == payload.uploaded_document_id
        ).first()

    assessment = ComplianceVerificationAgent.run_compliance_check(
        db=db,
        project=project,
        scheme=scheme,
        user_id=current_user.id,
        uploaded_doc=uploaded_doc,
        additional_notes=payload.additional_notes,
        confirmed_inputs=payload.confirmed_inputs,
    )
    record_audit_log(
        db,
        user_id=current_user.id,
        user_email=current_user.email,
        action="RUN_COMPLIANCE_ASSESSMENT",
        resource_type="compliance",
        resource_id=assessment.id,
        details={"project_id": project.id, "scheme_code": scheme.code, "overall_status": assessment.overall_status},
        ip_address=request.client.host if request.client else "127.0.0.1",
    )
    db.commit()
    db.refresh(assessment)
    return _serialize_assessment(assessment)


@router.get("/assessments", response_model=List[ComplianceAssessmentOut])
def list_assessments(
    project_id: Optional[str] = Query(default=None),
    scheme_id: Optional[str] = Query(default=None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    q = db.query(ComplianceAssessment)
    if project_id:
        q = q.filter(ComplianceAssessment.project_id == project_id)
    if scheme_id:
        q = q.filter(ComplianceAssessment.scheme_id == scheme_id)
    items = q.order_by(ComplianceAssessment.created_at.desc()).all()
    return [_serialize_assessment(a) for a in items]


@router.get("/assessments/{assessment_id}", response_model=ComplianceAssessmentOut)
def get_assessment(
    assessment_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    assessment = db.query(ComplianceAssessment).filter(ComplianceAssessment.id == assessment_id).first()
    if not assessment:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Compliance assessment not found")
    return _serialize_assessment(assessment)
