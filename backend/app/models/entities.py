from datetime import datetime, timezone
from typing import Any, Dict, List, Optional
import uuid

from sqlalchemy import (
    Boolean,
    DateTime,
    Float,
    ForeignKey,
    Index,
    Integer,
    JSON,
    String,
    Text,
    UniqueConstraint,
    Uuid,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.session import Base


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


def new_uuid() -> str:
    return str(uuid.uuid4())


class Role(Base):
    __tablename__ = "roles"

    id: Mapped[str] = mapped_column(Uuid(as_uuid=False), primary_key=True, default=new_uuid)
    name: Mapped[str] = mapped_column(String(50), unique=True, nullable=False, index=True)
    description: Mapped[str] = mapped_column(String(255), nullable=False)
    permissions: Mapped[List[str]] = mapped_column(JSON, default=list, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)

    users: Mapped[List["User"]] = relationship("User", back_populates="role")


class User(Base):
    __tablename__ = "users"

    id: Mapped[str] = mapped_column(Uuid(as_uuid=False), primary_key=True, default=new_uuid)
    email: Mapped[str] = mapped_column(String(255), unique=True, nullable=False, index=True)
    full_name: Mapped[str] = mapped_column(String(150), nullable=False)
    hashed_password: Mapped[str] = mapped_column(String(255), nullable=False)
    designation: Mapped[str] = mapped_column(String(150), default="Development Officer", nullable=False)
    department: Mapped[str] = mapped_column(String(150), default="Rural Development & Panchayat Raj", nullable=False)
    district: Mapped[str] = mapped_column(String(100), default="Kanniyakumari", nullable=False)
    role_id: Mapped[str] = mapped_column(Uuid(as_uuid=False), ForeignKey("roles.id"), nullable=False, index=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    is_demo: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)

    role: Mapped["Role"] = relationship("Role", back_populates="users")
    projects: Mapped[List["Project"]] = relationship("Project", back_populates="user")
    bookmarks: Mapped[List["UserBookmark"]] = relationship("UserBookmark", back_populates="user", cascade="all, delete-orphan")


class Scheme(Base):
    __tablename__ = "schemes"

    id: Mapped[str] = mapped_column(Uuid(as_uuid=False), primary_key=True, default=new_uuid)
    code: Mapped[str] = mapped_column(String(80), unique=True, nullable=False, index=True)
    name: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    government_level: Mapped[str] = mapped_column(String(50), nullable=False, index=True)  # Central | Tamil Nadu
    ministry_or_department: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    sector: Mapped[str] = mapped_column(String(120), nullable=False, index=True)
    category: Mapped[str] = mapped_column(String(120), nullable=False, index=True)
    objective: Mapped[str] = mapped_column(Text, nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    beneficiaries: Mapped[str] = mapped_column(Text, nullable=False)
    application_process: Mapped[str] = mapped_column(Text, nullable=False)
    application_url: Mapped[str] = mapped_column(String(500), nullable=False)
    official_source_url: Mapped[str] = mapped_column(String(500), nullable=False)
    status: Mapped[str] = mapped_column(String(50), default="Active", nullable=False, index=True)  # Active | Closed | Under Revision | Verification Required
    last_verified_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)
    is_illustrative: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    tags: Mapped[List[str]] = mapped_column(JSON, default=list, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False)

    eligibility_rules: Mapped[List["SchemeEligibilityRule"]] = relationship(
        "SchemeEligibilityRule", back_populates="scheme", cascade="all, delete-orphan"
    )
    funding_details: Mapped[List["SchemeFundingDetail"]] = relationship(
        "SchemeFundingDetail", back_populates="scheme", cascade="all, delete-orphan"
    )
    documents: Mapped[List["SchemeDocument"]] = relationship(
        "SchemeDocument", back_populates="scheme", cascade="all, delete-orphan"
    )
    sources: Mapped[List["SchemeSource"]] = relationship(
        "SchemeSource", back_populates="scheme", cascade="all, delete-orphan"
    )
    verification_history: Mapped[List["SchemeVerificationHistory"]] = relationship(
        "SchemeVerificationHistory", back_populates="scheme", cascade="all, delete-orphan", order_by="SchemeVerificationHistory.created_at.desc()"
    )
    chunks: Mapped[List["DocumentChunk"]] = relationship(
        "DocumentChunk", back_populates="scheme", cascade="all, delete-orphan"
    )

    __table_args__ = (
        Index("ix_schemes_level_sector_status", "government_level", "sector", "status"),
    )


class SchemeEligibilityRule(Base):
    __tablename__ = "scheme_eligibility_rules"

    id: Mapped[str] = mapped_column(Uuid(as_uuid=False), primary_key=True, default=new_uuid)
    scheme_id: Mapped[str] = mapped_column(Uuid(as_uuid=False), ForeignKey("schemes.id", ondelete="CASCADE"), nullable=False, index=True)
    rule_title: Mapped[str] = mapped_column(String(200), nullable=False)
    rule_type: Mapped[str] = mapped_column(String(80), nullable=False)  # applicant, location, income, age, asset, technical
    condition_text: Mapped[str] = mapped_column(Text, nullable=False)
    income_limit: Mapped[Optional[str]] = mapped_column(String(120), nullable=True)
    age_limit: Mapped[Optional[str]] = mapped_column(String(120), nullable=True)
    location_scope: Mapped[str] = mapped_column(String(150), default="Rural / Urban as specified", nullable=False)
    applicant_type: Mapped[str] = mapped_column(String(150), default="Local Body / Individual", nullable=False)
    is_mandatory: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    source_reference: Mapped[str] = mapped_column(String(255), nullable=False)

    scheme: Mapped["Scheme"] = relationship("Scheme", back_populates="eligibility_rules")


class SchemeFundingDetail(Base):
    __tablename__ = "scheme_funding_details"

    id: Mapped[str] = mapped_column(Uuid(as_uuid=False), primary_key=True, default=new_uuid)
    scheme_id: Mapped[str] = mapped_column(Uuid(as_uuid=False), ForeignKey("schemes.id", ondelete="CASCADE"), nullable=False, index=True)
    assistance_type: Mapped[str] = mapped_column(String(120), nullable=False)  # Grant, Subsidy (CFA), Tied Grant, Untied Grant, Works Convergence
    funding_pattern: Mapped[str] = mapped_column(String(255), nullable=False)
    central_share_pct: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    state_share_pct: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    beneficiary_share_pct: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    financial_ceiling_inr: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    ceiling_description: Mapped[str] = mapped_column(Text, nullable=False)
    eligible_components: Mapped[List[str]] = mapped_column(JSON, default=list, nullable=False)
    prohibited_components: Mapped[List[str]] = mapped_column(JSON, default=list, nullable=False)
    convergence_notes: Mapped[str] = mapped_column(Text, nullable=False)

    scheme: Mapped["Scheme"] = relationship("Scheme", back_populates="funding_details")


class SchemeDocument(Base):
    __tablename__ = "scheme_documents"

    id: Mapped[str] = mapped_column(Uuid(as_uuid=False), primary_key=True, default=new_uuid)
    scheme_id: Mapped[str] = mapped_column(Uuid(as_uuid=False), ForeignKey("schemes.id", ondelete="CASCADE"), nullable=False, index=True)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    document_type: Mapped[str] = mapped_column(String(80), nullable=False)  # Required Application Doc | Official Guideline
    is_required: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    source_url: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    scheme: Mapped["Scheme"] = relationship("Scheme", back_populates="documents")


class SchemeSource(Base):
    __tablename__ = "scheme_sources"

    id: Mapped[str] = mapped_column(Uuid(as_uuid=False), primary_key=True, default=new_uuid)
    scheme_id: Mapped[str] = mapped_column(Uuid(as_uuid=False), ForeignKey("schemes.id", ondelete="CASCADE"), nullable=False, index=True)
    source_name: Mapped[str] = mapped_column(String(255), nullable=False)
    source_url: Mapped[str] = mapped_column(String(500), nullable=False)
    circular_number: Mapped[Optional[str]] = mapped_column(String(150), nullable=True)
    published_date: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    verified_by: Mapped[str] = mapped_column(String(150), default="SchemePilot Verification Desk", nullable=False)
    verified_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)

    scheme: Mapped["Scheme"] = relationship("Scheme", back_populates="sources")


class SchemeVerificationHistory(Base):
    __tablename__ = "scheme_verification_history"

    id: Mapped[str] = mapped_column(Uuid(as_uuid=False), primary_key=True, default=new_uuid)
    scheme_id: Mapped[str] = mapped_column(Uuid(as_uuid=False), ForeignKey("schemes.id", ondelete="CASCADE"), nullable=False, index=True)
    previous_status: Mapped[str] = mapped_column(String(50), nullable=False)
    new_status: Mapped[str] = mapped_column(String(50), nullable=False)
    verified_by_user_id: Mapped[Optional[str]] = mapped_column(Uuid(as_uuid=False), ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    notes: Mapped[str] = mapped_column(Text, nullable=False)
    source_url: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)

    scheme: Mapped["Scheme"] = relationship("Scheme", back_populates="verification_history")


class DocumentChunk(Base):
    __tablename__ = "document_chunks"

    id: Mapped[str] = mapped_column(Uuid(as_uuid=False), primary_key=True, default=new_uuid)
    scheme_id: Mapped[Optional[str]] = mapped_column(Uuid(as_uuid=False), ForeignKey("schemes.id", ondelete="CASCADE"), nullable=True, index=True)
    source_title: Mapped[str] = mapped_column(String(255), nullable=False)
    source_url: Mapped[str] = mapped_column(String(500), nullable=False)
    section_ref: Mapped[str] = mapped_column(String(150), nullable=False)
    chunk_index: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    content: Mapped[str] = mapped_column(Text, nullable=False)
    embedding_json: Mapped[Optional[List[float]]] = mapped_column(JSON, nullable=True)
    token_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)

    scheme: Mapped[Optional["Scheme"]] = relationship("Scheme", back_populates="chunks")


class UserBookmark(Base):
    __tablename__ = "user_bookmarks"

    id: Mapped[str] = mapped_column(Uuid(as_uuid=False), primary_key=True, default=new_uuid)
    user_id: Mapped[str] = mapped_column(Uuid(as_uuid=False), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    scheme_id: Mapped[str] = mapped_column(Uuid(as_uuid=False), ForeignKey("schemes.id", ondelete="CASCADE"), nullable=False, index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)

    user: Mapped["User"] = relationship("User", back_populates="bookmarks")

    __table_args__ = (UniqueConstraint("user_id", "scheme_id", name="uq_user_scheme_bookmark"),)


class Project(Base):
    __tablename__ = "projects"

    id: Mapped[str] = mapped_column(Uuid(as_uuid=False), primary_key=True, default=new_uuid)
    user_id: Mapped[str] = mapped_column(Uuid(as_uuid=False), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    title: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    objective: Mapped[str] = mapped_column(Text, nullable=False)
    location: Mapped[str] = mapped_column(String(255), nullable=False)
    district: Mapped[str] = mapped_column(String(100), default="Kanniyakumari", nullable=False)
    panchayat_or_ulb: Mapped[str] = mapped_column(String(150), default="Village Panchayat", nullable=False)
    sector: Mapped[str] = mapped_column(String(120), nullable=False, index=True)
    estimated_budget_inr: Mapped[float] = mapped_column(Float, nullable=False)
    beneficiaries: Mapped[str] = mapped_column(Text, nullable=False)
    components: Mapped[List[str]] = mapped_column(JSON, default=list, nullable=False)
    timeline_months: Mapped[int] = mapped_column(Integer, default=12, nullable=False)
    requirements_notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    status: Mapped[str] = mapped_column(String(50), default="Draft", nullable=False, index=True)  # Draft | Analysed | Compliance Checked | Roadmap Ready
    agent_timeline: Mapped[List[Dict[str, Any]]] = mapped_column(JSON, default=list, nullable=False)
    analysis_mode: Mapped[str] = mapped_column(String(50), default="deterministic_demo", nullable=False)
    is_demo: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False)

    user: Mapped["User"] = relationship("User", back_populates="projects")
    requirement: Mapped[Optional["ProjectRequirement"]] = relationship(
        "ProjectRequirement", back_populates="project", uselist=False, cascade="all, delete-orphan"
    )
    scheme_matches: Mapped[List["SchemeMatch"]] = relationship(
        "SchemeMatch", back_populates="project", cascade="all, delete-orphan"
    )
    compliance_assessments: Mapped[List["ComplianceAssessment"]] = relationship(
        "ComplianceAssessment", back_populates="project", cascade="all, delete-orphan"
    )
    roadmaps: Mapped[List["ImplementationRoadmap"]] = relationship(
        "ImplementationRoadmap", back_populates="project", cascade="all, delete-orphan"
    )


class ProjectRequirement(Base):
    __tablename__ = "project_requirements"

    id: Mapped[str] = mapped_column(Uuid(as_uuid=False), primary_key=True, default=new_uuid)
    project_id: Mapped[str] = mapped_column(Uuid(as_uuid=False), ForeignKey("projects.id", ondelete="CASCADE"), unique=True, nullable=False)
    extracted_sector: Mapped[str] = mapped_column(String(120), nullable=False)
    extracted_scope: Mapped[str] = mapped_column(Text, nullable=False)
    building_types: Mapped[List[str]] = mapped_column(JSON, default=list, nullable=False)
    funding_gap_inr: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    convergence_needed: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    structured_params: Mapped[Dict[str, Any]] = mapped_column(JSON, default=dict, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)

    project: Mapped["Project"] = relationship("Project", back_populates="requirement")


class SchemeMatch(Base):
    __tablename__ = "scheme_matches"

    id: Mapped[str] = mapped_column(Uuid(as_uuid=False), primary_key=True, default=new_uuid)
    project_id: Mapped[str] = mapped_column(Uuid(as_uuid=False), ForeignKey("projects.id", ondelete="CASCADE"), nullable=False, index=True)
    scheme_id: Mapped[str] = mapped_column(Uuid(as_uuid=False), ForeignKey("schemes.id", ondelete="CASCADE"), nullable=False, index=True)
    relevance_score: Mapped[float] = mapped_column(Float, nullable=False)
    eligibility_status: Mapped[str] = mapped_column(String(60), nullable=False)  # Eligible | Conditional / Partial | Needs Verification | Ineligible
    score_breakdown: Mapped[Dict[str, Any]] = mapped_column(JSON, default=dict, nullable=False)
    matching_reasons: Mapped[List[str]] = mapped_column(JSON, default=list, nullable=False)
    important_restrictions: Mapped[List[str]] = mapped_column(JSON, default=list, nullable=False)
    unverified_conditions: Mapped[List[str]] = mapped_column(JSON, default=list, nullable=False)
    convergence_group: Mapped[Optional[str]] = mapped_column(String(120), nullable=True)
    recommended_share_inr: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    is_selected: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)

    project: Mapped["Project"] = relationship("Project", back_populates="scheme_matches")
    scheme: Mapped["Scheme"] = relationship("Scheme")


class UploadedDocument(Base):
    __tablename__ = "uploaded_documents"

    id: Mapped[str] = mapped_column(Uuid(as_uuid=False), primary_key=True, default=new_uuid)
    user_id: Mapped[str] = mapped_column(Uuid(as_uuid=False), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    project_id: Mapped[Optional[str]] = mapped_column(Uuid(as_uuid=False), ForeignKey("projects.id", ondelete="SET NULL"), nullable=True, index=True)
    scheme_id: Mapped[Optional[str]] = mapped_column(Uuid(as_uuid=False), ForeignKey("schemes.id", ondelete="SET NULL"), nullable=True, index=True)
    filename: Mapped[str] = mapped_column(String(255), nullable=False)
    content_type: Mapped[str] = mapped_column(String(120), nullable=False)
    file_size_bytes: Mapped[int] = mapped_column(Integer, nullable=False)
    extracted_text: Mapped[str] = mapped_column(Text, nullable=False)
    page_count: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)


class ComplianceAssessment(Base):
    __tablename__ = "compliance_assessments"

    id: Mapped[str] = mapped_column(Uuid(as_uuid=False), primary_key=True, default=new_uuid)
    project_id: Mapped[str] = mapped_column(Uuid(as_uuid=False), ForeignKey("projects.id", ondelete="CASCADE"), nullable=False, index=True)
    scheme_id: Mapped[str] = mapped_column(Uuid(as_uuid=False), ForeignKey("schemes.id", ondelete="CASCADE"), nullable=False, index=True)
    user_id: Mapped[str] = mapped_column(Uuid(as_uuid=False), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    uploaded_document_id: Mapped[Optional[str]] = mapped_column(Uuid(as_uuid=False), ForeignKey("uploaded_documents.id", ondelete="SET NULL"), nullable=True)
    overall_status: Mapped[str] = mapped_column(String(50), nullable=False)  # Pass | Needs Verification | Fail
    summary: Mapped[str] = mapped_column(Text, nullable=False)
    authority_notice: Mapped[str] = mapped_column(
        Text,
        default="Advisory Notice: This automated compliance verification is a decision-support assessment based on documented guidelines. Final technical sanction and administrative approval rest solely with the competent Government authority.",
        nullable=False,
    )
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)

    project: Mapped["Project"] = relationship("Project", back_populates="compliance_assessments")
    scheme: Mapped["Scheme"] = relationship("Scheme")
    checklist_items: Mapped[List["ComplianceChecklistItem"]] = relationship(
        "ComplianceChecklistItem", back_populates="assessment", cascade="all, delete-orphan"
    )


class ComplianceChecklistItem(Base):
    __tablename__ = "compliance_checklist_items"

    id: Mapped[str] = mapped_column(Uuid(as_uuid=False), primary_key=True, default=new_uuid)
    assessment_id: Mapped[str] = mapped_column(Uuid(as_uuid=False), ForeignKey("compliance_assessments.id", ondelete="CASCADE"), nullable=False, index=True)
    requirement: Mapped[str] = mapped_column(String(255), nullable=False)
    result: Mapped[str] = mapped_column(String(40), nullable=False)  # Pass | Fail | Needs Verification
    explanation: Mapped[str] = mapped_column(Text, nullable=False)
    supporting_evidence: Mapped[str] = mapped_column(Text, nullable=False)
    source_reference: Mapped[str] = mapped_column(String(500), nullable=False)
    guideline_section: Mapped[str] = mapped_column(String(200), nullable=False)

    assessment: Mapped["ComplianceAssessment"] = relationship("ComplianceAssessment", back_populates="checklist_items")


class ImplementationRoadmap(Base):
    __tablename__ = "implementation_roadmaps"

    id: Mapped[str] = mapped_column(Uuid(as_uuid=False), primary_key=True, default=new_uuid)
    project_id: Mapped[str] = mapped_column(Uuid(as_uuid=False), ForeignKey("projects.id", ondelete="CASCADE"), nullable=False, index=True)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    total_steps: Mapped[int] = mapped_column(Integer, default=9, nullable=False)
    estimated_duration_months: Mapped[int] = mapped_column(Integer, default=12, nullable=False)
    summary: Mapped[str] = mapped_column(Text, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)

    project: Mapped["Project"] = relationship("Project", back_populates="roadmaps")
    tasks: Mapped[List["RoadmapTask"]] = relationship(
        "RoadmapTask", back_populates="roadmap", cascade="all, delete-orphan", order_by="RoadmapTask.step_number.asc()"
    )


class RoadmapTask(Base):
    __tablename__ = "roadmap_tasks"

    id: Mapped[str] = mapped_column(Uuid(as_uuid=False), primary_key=True, default=new_uuid)
    roadmap_id: Mapped[str] = mapped_column(Uuid(as_uuid=False), ForeignKey("implementation_roadmaps.id", ondelete="CASCADE"), nullable=False, index=True)
    step_number: Mapped[int] = mapped_column(Integer, nullable=False)
    phase_name: Mapped[str] = mapped_column(String(150), nullable=False)
    required_action: Mapped[str] = mapped_column(Text, nullable=False)
    responsible_authority: Mapped[str] = mapped_column(String(200), nullable=False)
    required_documents: Mapped[List[str]] = mapped_column(JSON, default=list, nullable=False)
    dependencies: Mapped[List[str]] = mapped_column(JSON, default=list, nullable=False)
    status: Mapped[str] = mapped_column(String(50), default="Pending", nullable=False)  # Completed | In Progress | Pending | Blocked
    pending_requirements: Mapped[List[str]] = mapped_column(JSON, default=list, nullable=False)

    roadmap: Mapped["ImplementationRoadmap"] = relationship("ImplementationRoadmap", back_populates="tasks")


class Report(Base):
    __tablename__ = "reports"

    id: Mapped[str] = mapped_column(Uuid(as_uuid=False), primary_key=True, default=new_uuid)
    project_id: Mapped[str] = mapped_column(Uuid(as_uuid=False), ForeignKey("projects.id", ondelete="CASCADE"), nullable=False, index=True)
    user_id: Mapped[str] = mapped_column(Uuid(as_uuid=False), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    report_type: Mapped[str] = mapped_column(String(80), nullable=False)  # DPR_ROADMAP | FUNDING_CONVERGENCE | COMPLIANCE_AUDIT | EXECUTIVE_BRIEF
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    summary_json: Mapped[Dict[str, Any]] = mapped_column(JSON, default=dict, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)


class AuditLog(Base):
    __tablename__ = "audit_logs"

    id: Mapped[str] = mapped_column(Uuid(as_uuid=False), primary_key=True, default=new_uuid)
    user_id: Mapped[Optional[str]] = mapped_column(Uuid(as_uuid=False), ForeignKey("users.id", ondelete="SET NULL"), nullable=True, index=True)
    user_email: Mapped[str] = mapped_column(String(255), default="system", nullable=False)
    action: Mapped[str] = mapped_column(String(120), nullable=False, index=True)
    resource_type: Mapped[str] = mapped_column(String(80), nullable=False)
    resource_id: Mapped[Optional[str]] = mapped_column(String(120), nullable=True)
    details: Mapped[Dict[str, Any]] = mapped_column(JSON, default=dict, nullable=False)
    ip_address: Mapped[str] = mapped_column(String(64), default="127.0.0.1", nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False, index=True)
