from datetime import datetime, timezone
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, Request, status
from sqlalchemy.orm import Session

from app.agents.orchestrator import SchemeDiscoveryAgent
from app.core.security import get_current_user, get_optional_user, require_roles
from app.db.session import get_db
from app.models.entities import (
    Scheme,
    SchemeDocument,
    SchemeEligibilityRule,
    SchemeFundingDetail,
    SchemeSource,
    SchemeVerificationHistory,
    User,
    UserBookmark,
)
from app.schemas.schemas import (
    SchemeCreate,
    SchemeDetailOut,
    SchemeExplorerRequest,
    SchemeExplorerResponse,
    SchemeSummaryOut,
    SchemeUpdate,
    SchemeVerifyRequest,
)
from app.services.audit_service import record_audit_log
from app.services.rag_service import index_scheme_chunks

router = APIRouter(prefix="/api/schemes", tags=["Scheme Universe"])


def _serialize_summary(scheme: Scheme, bookmarked_ids: set) -> SchemeSummaryOut:
    out = SchemeSummaryOut.model_validate(scheme)
    out.is_bookmarked = scheme.id in bookmarked_ids
    return out


@router.get("", response_model=List[SchemeSummaryOut])
def list_schemes(
    q: Optional[str] = Query(default=None),
    government_level: Optional[str] = Query(default=None),
    sector: Optional[str] = Query(default=None),
    status_filter: Optional[str] = Query(default=None, alias="status"),
    department: Optional[str] = Query(default=None),
    beneficiary: Optional[str] = Query(default=None),
    assistance_type: Optional[str] = Query(default=None),
    bookmarked_only: bool = Query(default=False),
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_optional_user),
):
    bookmarked_ids = set()
    if current_user:
        bookmarked_ids = {
            bm.scheme_id
            for bm in db.query(UserBookmark).filter(UserBookmark.user_id == current_user.id).all()
        }

    query = db.query(Scheme)
    if government_level:
        query = query.filter(Scheme.government_level == government_level)
    if sector:
        query = query.filter(Scheme.sector == sector)
    if status_filter:
        query = query.filter(Scheme.status == status_filter)
    if department:
        query = query.filter(Scheme.ministry_or_department.ilike(f"%{department}%"))
    if beneficiary:
        query = query.filter(Scheme.beneficiaries.ilike(f"%{beneficiary}%"))

    schemes = query.order_by(Scheme.government_level.asc(), Scheme.name.asc()).all()

    results = []
    for s in schemes:
        if bookmarked_only and s.id not in bookmarked_ids:
            continue
        if assistance_type:
            if not any(assistance_type.lower() in fd.assistance_type.lower() for fd in s.funding_details):
                continue
        if q:
            q_low = q.lower()
            hay = f"{s.code} {s.name} {s.objective} {s.description} {s.sector} {s.ministry_or_department} {' '.join(s.tags)}".lower()
            if q_low not in hay and not any(tok in hay for tok in q_low.split() if len(tok) > 2):
                continue
        results.append(_serialize_summary(s, bookmarked_ids))
    return results


@router.get("/compare", response_model=List[SchemeDetailOut])
def compare_schemes(
    ids: str = Query(..., description="Comma-separated list of 2 to 3 scheme UUIDs"),
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_optional_user),
):
    id_list = [x.strip() for x in ids.split(",") if x.strip()]
    if not id_list or len(id_list) > 3:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Provide between 1 and 3 scheme IDs")

    bookmarked_ids = set()
    if current_user:
        bookmarked_ids = {
            bm.scheme_id
            for bm in db.query(UserBookmark).filter(UserBookmark.user_id == current_user.id).all()
        }

    schemes = db.query(Scheme).filter(Scheme.id.in_(id_list)).all()
    if not schemes:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="No matching schemes found")

    details = []
    for s in schemes:
        d = SchemeDetailOut.model_validate(s)
        d.is_bookmarked = s.id in bookmarked_ids
        details.append(d)
    return details


@router.post("/explore", response_model=SchemeExplorerResponse)
def explore_schemes_ai(
    payload: SchemeExplorerRequest,
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_optional_user),
):
    bookmarked_ids = set()
    if current_user:
        bookmarked_ids = {
            bm.scheme_id
            for bm in db.query(UserBookmark).filter(UserBookmark.user_id == current_user.id).all()
        }
    res = SchemeDiscoveryAgent.explore(
        db,
        query=payload.query,
        government_level=payload.government_level,
        sector=payload.sector,
    )
    return SchemeExplorerResponse(
        query=res["query"],
        mode=res["mode"],
        answer_summary=res["answer_summary"],
        interpreted_intent=res["interpreted_intent"],
        matched_schemes=[_serialize_summary(s, bookmarked_ids) for s in res["matched_schemes"]],
        citations=res["citations"],
    )


@router.get("/{scheme_id}", response_model=SchemeDetailOut)
def get_scheme_detail(
    scheme_id: str,
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_optional_user),
):
    scheme = db.query(Scheme).filter(Scheme.id == scheme_id).first()
    if not scheme:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Scheme not found")

    bookmarked_ids = set()
    if current_user:
        bookmarked_ids = {
            bm.scheme_id
            for bm in db.query(UserBookmark).filter(UserBookmark.user_id == current_user.id).all()
        }

    related = (
        db.query(Scheme)
        .filter(Scheme.id != scheme.id, Scheme.sector == scheme.sector)
        .limit(4)
        .all()
    )
    detail = SchemeDetailOut.model_validate(scheme)
    detail.is_bookmarked = scheme.id in bookmarked_ids
    detail.related_schemes = [_serialize_summary(r, bookmarked_ids) for r in related]
    return detail


@router.post("/{scheme_id}/bookmark", status_code=status.HTTP_200_OK)
def bookmark_scheme(
    scheme_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    scheme = db.query(Scheme).filter(Scheme.id == scheme_id).first()
    if not scheme:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Scheme not found")
    existing = db.query(UserBookmark).filter(
        UserBookmark.user_id == current_user.id, UserBookmark.scheme_id == scheme_id
    ).first()
    if not existing:
        db.add(UserBookmark(user_id=current_user.id, scheme_id=scheme_id))
        db.commit()
    return {"bookmarked": True, "scheme_id": scheme_id}


@router.delete("/{scheme_id}/bookmark", status_code=status.HTTP_200_OK)
def unbookmark_scheme(
    scheme_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    db.query(UserBookmark).filter(
        UserBookmark.user_id == current_user.id, UserBookmark.scheme_id == scheme_id
    ).delete()
    db.commit()
    return {"bookmarked": False, "scheme_id": scheme_id}


@router.post("", response_model=SchemeDetailOut, status_code=status.HTTP_201_CREATED)
def create_scheme(
    payload: SchemeCreate,
    request: Request,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("admin")),
):
    if db.query(Scheme).filter(Scheme.code == payload.code).first():
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Scheme code already exists")

    scheme = Scheme(
        code=payload.code,
        name=payload.name,
        government_level=payload.government_level,
        ministry_or_department=payload.ministry_or_department,
        sector=payload.sector,
        category=payload.category,
        objective=payload.objective,
        description=payload.description,
        beneficiaries=payload.beneficiaries,
        application_process=payload.application_process,
        application_url=payload.application_url,
        official_source_url=payload.official_source_url,
        status=payload.status,
        last_verified_at=datetime.now(timezone.utc),
        is_illustrative=payload.is_illustrative,
        tags=payload.tags,
    )
    db.add(scheme)
    db.flush()

    for er in payload.eligibility_rules:
        db.add(SchemeEligibilityRule(scheme_id=scheme.id, **er.model_dump()))
    for fd in payload.funding_details:
        db.add(SchemeFundingDetail(scheme_id=scheme.id, **fd.model_dump()))
    for doc in payload.documents:
        db.add(SchemeDocument(scheme_id=scheme.id, **doc.model_dump()))
    for src in payload.sources:
        db.add(SchemeSource(scheme_id=scheme.id, **src.model_dump()))

    db.add(
        SchemeVerificationHistory(
            scheme_id=scheme.id,
            previous_status="New",
            new_status=scheme.status,
            verified_by_user_id=current_user.id,
            notes="Created by Administrator",
            source_url=scheme.official_source_url,
        )
    )
    db.flush()
    index_scheme_chunks(db, scheme)
    record_audit_log(
        db,
        user_id=current_user.id,
        user_email=current_user.email,
        action="CREATE_SCHEME",
        resource_type="scheme",
        resource_id=scheme.id,
        details={"code": scheme.code, "name": scheme.name},
        ip_address=request.client.host if request.client else "127.0.0.1",
    )
    db.commit()
    db.refresh(scheme)
    return SchemeDetailOut.model_validate(scheme)


@router.patch("/{scheme_id}", response_model=SchemeDetailOut)
def update_scheme(
    scheme_id: str,
    payload: SchemeUpdate,
    request: Request,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("admin")),
):
    scheme = db.query(Scheme).filter(Scheme.id == scheme_id).first()
    if not scheme:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Scheme not found")

    prev_status = scheme.status
    data = payload.model_dump(exclude_unset=True)
    notes = data.pop("verification_notes", None)
    for key, val in data.items():
        setattr(scheme, key, val)
    scheme.last_verified_at = datetime.now(timezone.utc)

    if "status" in data or notes:
        db.add(
            SchemeVerificationHistory(
                scheme_id=scheme.id,
                previous_status=prev_status,
                new_status=scheme.status,
                verified_by_user_id=current_user.id,
                notes=notes or f"Updated scheme fields ({', '.join(data.keys())})",
                source_url=scheme.official_source_url,
            )
        )
    db.flush()
    index_scheme_chunks(db, scheme)
    record_audit_log(
        db,
        user_id=current_user.id,
        user_email=current_user.email,
        action="UPDATE_SCHEME",
        resource_type="scheme",
        resource_id=scheme.id,
        details={"updated_fields": list(data.keys())},
        ip_address=request.client.host if request.client else "127.0.0.1",
    )
    db.commit()
    db.refresh(scheme)
    return SchemeDetailOut.model_validate(scheme)


@router.post("/{scheme_id}/verify", response_model=SchemeDetailOut)
def verify_scheme(
    scheme_id: str,
    payload: SchemeVerifyRequest,
    request: Request,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("admin")),
):
    scheme = db.query(Scheme).filter(Scheme.id == scheme_id).first()
    if not scheme:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Scheme not found")

    prev_status = scheme.status
    scheme.status = payload.status
    scheme.last_verified_at = datetime.now(timezone.utc)
    if payload.source_url:
        scheme.official_source_url = payload.source_url

    db.add(
        SchemeVerificationHistory(
            scheme_id=scheme.id,
            previous_status=prev_status,
            new_status=payload.status,
            verified_by_user_id=current_user.id,
            notes=payload.notes,
            source_url=payload.source_url or scheme.official_source_url,
        )
    )
    record_audit_log(
        db,
        user_id=current_user.id,
        user_email=current_user.email,
        action="VERIFY_SCHEME",
        resource_type="scheme",
        resource_id=scheme.id,
        details={"previous_status": prev_status, "new_status": payload.status, "notes": payload.notes},
        ip_address=request.client.host if request.client else "127.0.0.1",
    )
    db.commit()
    db.refresh(scheme)
    return SchemeDetailOut.model_validate(scheme)
